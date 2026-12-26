"""SQLite: foydalanuvchilar, kuzatuvlar, yo'lovchi profillari, qaysi joy haqida xabar berilgani va harakatlar jurnali."""
from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

from config import now
from people import Person, Vault
from settings import PERSONAL, Settings, after

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, status TEXT, created REAL, lang TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS watches(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, frm TEXT, dest TEXT, modes TEXT, dates TEXT,
  need INTEGER DEFAULT 1, only_trips TEXT DEFAULT '[]', classes TEXT DEFAULT '[]', paused INTEGER DEFAULT 0, created REAL);
CREATE TABLE IF NOT EXISTS seen(
  watch_id INTEGER, mode TEXT, key TEXT, date TEXT, state TEXT DEFAULT 'no', msg_id INTEGER, text TEXT DEFAULT '',
  alerts INTEGER DEFAULT 0, alert_at REAL DEFAULT 0, acked INTEGER DEFAULT 0, held_at REAL DEFAULT 0,
  PRIMARY KEY(watch_id, mode, key, date));
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS people(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, data TEXT, created REAL);
CREATE TABLE IF NOT EXISTS bookings(
  id INTEGER PRIMARY KEY AUTOINCREMENT, watch_id INTEGER, user_id INTEGER, person INTEGER, mode TEXT, date TEXT, title TEXT,
  seat TEXT, order_id TEXT, url TEXT, amount INTEGER, state TEXT, until REAL, msg_id INTEGER, reminded INTEGER DEFAULT 0,
  created REAL);
CREATE TABLE IF NOT EXISTS accounts(user_id INTEGER, mode TEXT, data TEXT, created REAL, PRIMARY KEY(user_id, mode));
CREATE TABLE IF NOT EXISTS opened(user_id INTEGER, day TEXT, n INTEGER DEFAULT 0, PRIMARY KEY(user_id, day));
CREATE TABLE IF NOT EXISTS wipe(user_id INTEGER, msg_id INTEGER, at REAL);
CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, admin_msg INTEGER, created REAL,
  answered INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT, at REAL, user_id INTEGER, kind TEXT, detail TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS events_user ON events(user_id, id);
CREATE TABLE IF NOT EXISTS daily(day TEXT, kind TEXT, n INTEGER DEFAULT 0, PRIMARY KEY(day, kind));
"""
# Eski versiyalarning jadvali (payments) va ustunlari (pro_until, pro_ask) bazada qolsa, ularga tegilmaydi.

# keyingi versiyalarda qo'shilgan ustunlar: eski baza ochilganda o'zi to'ldiriladi
ADDED = {"users": {"lang": "TEXT DEFAULT ''", "person": "INTEGER DEFAULT 0", "username": "TEXT DEFAULT ''", "last": "REAL DEFAULT 0",
                   "day_limit": "INTEGER DEFAULT -1"},          # shu odamning kunlik cheklovi: -1 = hamma qatori, 0 = cheksiz
         "watches": {"berths": "TEXT DEFAULT '[]'", "person": "INTEGER DEFAULT 0"},
         "seen": {"since": "REAL DEFAULT 0"},
         # msgs: to'lash tugmasi bor boshqa xabarlar (msg_id dan tashqari); pay_id, page, bank: eski versiyadan qolgan ustunlar
         "bookings": {"pay_id": "TEXT DEFAULT ''", "page": "TEXT DEFAULT ''", "bank": "TEXT DEFAULT ''", "msgs": "TEXT DEFAULT ''"}}
SHARED = 0              # bron hisobi bitta, hamma uchun umumiy: accounts jadvalida shu raqam bilan turadi
MAX_DAYS = 31           # bitta qidiruvda bundan ko'p kun bo'lmaydi: saytga ortiqcha so'rov ketmasin

# Harakatlar jurnali. Nomlari i18n_admin.py da: ev_join, ev_signal, ...
KINDS = ("join", "lang", "menu", "tap", "text", "watch_add", "watch_del", "watch_pause", "watch_resume", "watch_days", "watch_filter",
         "watch_end", "watch_full", "check", "signal", "remind", "seen", "got", "book", "booked", "book_fail", "paid", "unpaid",
         "person_add", "person_edit", "person_del", "copy", "ask", "answer", "block", "unblock", "limit", "desk", "left")
GROUPS = {"all": (),
          "sig": ("signal", "remind", "seen", "got"),
          "find": ("watch_add", "watch_del", "watch_pause", "watch_resume", "watch_days", "watch_filter", "watch_end", "watch_full", "check"),
          "book": ("book", "booked", "book_fail", "paid", "unpaid", "desk"),
          "ppl": ("join", "lang", "left", "block", "unblock", "limit", "person_add", "person_edit", "person_del", "copy"),
          "talk": ("ask", "answer"),
          "tap": ("menu", "tap", "text")}
QUIET = ("signal", "remind", "watch_end", "left", "booked", "book_fail", "paid", "unpaid")     # bot o'zi qilgani: odamning faolligi emas
KEEP_DAYS, KEEP_ROWS = 60, 50_000   # jurnal shundan eski yoki ko'p bo'lsa, eskisi o'chadi (kunlik sanoq qoladi): baza Telegramga sig'sin


@dataclass
class Watch:
    id: int
    user_id: int
    frm: str
    dest: str
    modes: list[str]
    dates: list[str]
    need: int = 1
    only: list[str] = field(default_factory=list)      # faqat shu reyslar (bo'sh = hammasi)
    classes: list[str] = field(default_factory=list)   # faqat shu vagon turlari (bo'sh = hammasi)
    paused: bool = False
    berths: list[str] = field(default_factory=list)    # down | up | side_down | side_up (bo'sh = farqi yo'q)
    person: int = 0                                    # eski versiyadan: qaysi yo'lovchi uchun ochilgan (0 = aytilmagan)

    def copy(self) -> "Watch":
        return Watch(self.id, self.user_id, self.frm, self.dest, list(self.modes), list(self.dates), self.need, list(self.only),
                     list(self.classes), self.paused, list(self.berths), self.person)


@dataclass
class Seen:
    watch_id: int
    mode: str
    key: str
    date: str
    state: str = "no"
    msg_id: int | None = None
    text: str = ""
    alerts: int = 0
    alert_at: float = 0
    acked: int = 0
    held_at: float = 0
    since: float = 0      # joy qachon chiqqan


class DB:
    def __init__(self, path: Path | str, vault: Vault | None = None):
        self.path, self.vault = path, vault
        self._people: dict[int, Person | None] = {}      # ochilgan profillar (har safar shifrdan chiqarmaslik uchun)
        self._watches: tuple[int, list[tuple[Watch, bool]]] | None = None      # kuzatuvlar keshi: (baza versiyasi, [(kuzatuv, faolmi)])
        self.c = sqlite3.connect(path, isolation_level=None)
        self.c.row_factory = sqlite3.Row
        self.c.execute("PRAGMA journal_mode=WAL")
        self.c.execute("PRAGMA synchronous=NORMAL")      # WAL bilan xavfsiz, har bir yozuvda diskni kutib o'tirmaydi
        self.prepare()

    def prepare(self) -> None:
        """Jadvallarni yaratadi yoki eski bazani yangi ko'rinishga keltiradi (baza tiklangandan keyin ham chaqiriladi)."""
        self._people.clear()
        self._watches = None
        self.c.executescript(SCHEMA)
        for table, columns in ADDED.items():
            have = {r["name"] for r in self.c.execute(f"PRAGMA table_info({table})")}
            for column, kind in columns.items():
                if column not in have:
                    self.c.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
        self.conf = Settings(self)
        if self.vault:                                   # hamma yozuv hozirgi asosiy kalit bilan shifrlangan bo'lsin
            for table in ("people", "accounts"):
                for r in self.c.execute(f"SELECT rowid AS n, data FROM {table}").fetchall():
                    if (fresh := self.vault.renew(r["data"])) != r["data"]:
                        self.c.execute(f"UPDATE {table} SET data=? WHERE rowid=?", (fresh, r["n"]))

    # --- foydalanuvchilar
    def status(self, uid: int) -> str:
        row = self.c.execute("SELECT status FROM users WHERE id=?", (uid,)).fetchone()
        return row["status"] if row else ""

    def set_user(self, uid: int, name: str, status: str) -> None:
        self.c.execute("INSERT INTO users(id,name,status,created) VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET "
                       "name=excluded.name, status=excluded.status", (uid, name, status, time.time()))
        self._watches = None

    def lang(self, uid: int) -> str:
        row = self.c.execute("SELECT lang FROM users WHERE id=?", (uid,)).fetchone()
        return (row["lang"] or "") if row else ""

    def set_lang(self, uid: int, name: str, lang: str) -> None:
        self.c.execute("INSERT INTO users(id,name,status,created,lang) VALUES(?,?,'',?,?) ON CONFLICT(id) DO UPDATE SET "
                       "lang=excluded.lang", (uid, name, time.time(), lang))

    def set_status(self, uid: int, status: str) -> None:
        self.c.execute("UPDATE users SET status=? WHERE id=?", (status, uid))
        self._watches = None

    def users(self, *status: str) -> list[sqlite3.Row]:
        marks = ",".join("?" * len(status))
        return self.c.execute(f"SELECT * FROM users WHERE status IN({marks}) ORDER BY created DESC", status).fetchall()

    def user(self, uid: int) -> sqlite3.Row | None:
        return self.c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()

    def touch(self, uid: int, name: str, username: str) -> None:
        """Odam botdan foydalanyapti: ismi va oxirgi faolligi yangilanadi (bazani har bosishda yozavermaymiz)."""
        row = self.user(uid)
        if row and (time.time() - (row["last"] or 0) > 600 or (row["name"], row["username"]) != (name, username)):
            self.c.execute("UPDATE users SET name=?, username=?, last=? WHERE id=?", (name, username, time.time(), uid))

    def count(self, where: str = "1", *values) -> int:
        """Bloklanmagan foydalanuvchilar soni."""
        return self.c.execute(f"SELECT COUNT(*) FROM users WHERE status IN('owner','ok') AND {where}", values).fetchone()[0]

    def owner(self) -> int:
        row = self.c.execute("SELECT id FROM users WHERE status='owner'").fetchone()
        return row["id"] if row else 0

    # --- administratorga savollar
    def add_question(self, uid: int, admin_msg: int) -> int:
        return self.c.execute("INSERT INTO questions(user_id,admin_msg,created) VALUES(?,?,?)", (uid, admin_msg, time.time())).lastrowid

    def question(self, qid: int = 0, admin_msg: int = 0) -> sqlite3.Row | None:
        field, value = ("id", qid) if qid else ("admin_msg", admin_msg)
        return self.c.execute(f"SELECT * FROM questions WHERE {field}=? ORDER BY id DESC", (value,)).fetchone()

    def answered(self, uid: int) -> None:
        self.c.execute("UPDATE questions SET answered=1 WHERE user_id=?", (uid,))

    def questions_since(self, uid: int, ts: float) -> int:
        return self.c.execute("SELECT COUNT(*) FROM questions WHERE user_id=? AND created>?", (uid, ts)).fetchone()[0]

    def questions(self) -> list[sqlite3.Row]:
        """Javob berilmagan savollar."""
        return self.c.execute("SELECT * FROM questions WHERE answered=0 ORDER BY id").fetchall()

    def move_question(self, qid: int, admin_msg: int) -> None:
        self.c.execute("UPDATE questions SET admin_msg=? WHERE id=?", (admin_msg, qid))

    # --- kunlik cheklov: bir odam bir kunda nechta qidiruv ochadi (har kuni yarim tunda noldan)
    def daily_limit(self, uid: int) -> int:
        """0 = cheksiz. Admin o'ziga cheklov qo'ymaydi; bitta odamga alohida qo'yilgani hammanikidan ustun."""
        row = self.user(uid)
        if not row or row["status"] == "owner":
            return 0
        own = row["day_limit"]
        return self.conf["daily"] if own is None or own < 0 else own

    def personal_limit(self, uid: int) -> int:
        """-1 = alohida qo'yilmagan."""
        row = self.user(uid)
        return -1 if not row or row["day_limit"] is None else row["day_limit"]

    def step_limit(self, uid: int) -> int:
        """Shu odamning cheklovini navbatdagisiga o'tkazadi: hamma qatori → 10 → 20 → 50 → cheksiz → hamma qatori."""
        value = after(PERSONAL, self.personal_limit(uid))
        self.c.execute("UPDATE users SET day_limit=? WHERE id=?", (value, uid))
        return value

    def opened_today(self, uid: int) -> int:
        row = self.c.execute("SELECT n FROM opened WHERE user_id=? AND day=?", (uid, now().date().isoformat())).fetchone()
        return row["n"] if row else 0

    def left_today(self, uid: int) -> int | None:
        """Bugun yana nechta qidiruv ochsa bo'ladi (None = cheksiz)."""
        limit = self.daily_limit(uid)
        return max(0, limit - self.opened_today(uid)) if limit else None

    def count_opened(self, uid: int) -> None:
        self.c.execute("INSERT INTO opened(user_id,day,n) VALUES(?,?,1) ON CONFLICT(user_id,day) DO UPDATE SET n=n+1",
                       (uid, now().date().isoformat()))

    def reset_opened(self, uid: int) -> None:
        """Admin bugungi hisobni nolga tushirdi: odam yana ocha oladi."""
        self.c.execute("DELETE FROM opened WHERE user_id=?", (uid,))

    def days_limit(self, uid: int) -> int:
        """Bitta qidiruvda ko'pi bilan necha kun."""
        return MAX_DAYS if uid == self.owner() else self.conf["days"]

    # --- avtobus bron hisobi: bitta, hamma uchun umumiy (shifrlangan)
    def account(self, mode: str) -> tuple[str, str] | None:
        row = self.c.execute("SELECT data FROM accounts WHERE user_id=? AND mode=?", (SHARED, mode)).fetchone()
        data = self.vault.unseal(row["data"]) if row and self.vault else None
        return (data["login"], data["password"]) if data else None

    def set_account(self, mode: str, login: str, password: str) -> None:
        self.c.execute("INSERT OR REPLACE INTO accounts(user_id,mode,data,created) VALUES(?,?,?,?)",
                       (SHARED, mode, self.vault.seal({"login": login, "password": password}), time.time()))

    def drop_account(self, mode: str) -> None:
        self.c.execute("DELETE FROM accounts WHERE user_id=? AND mode=?", (SHARED, mode))

    # --- yo'lovchi profillari (shifrlangan)
    def person(self, pid: int, uid: int | None = None) -> Person | None:
        """`uid` berilsa, faqat shu odamga tegishli profil qaytadi."""
        if not pid or not self.vault:
            return None
        row = self.c.execute("SELECT * FROM people WHERE id=?", (pid,)).fetchone()
        if not row or (uid is not None and row["user_id"] != uid):
            return None
        if pid not in self._people:
            self._people[pid] = self.vault.open(row["data"], pid)
        return self._people[pid]

    def people(self, uid: int) -> list[Person]:
        ids = [r["id"] for r in self.c.execute("SELECT id FROM people WHERE user_id=? ORDER BY id", (uid,))]
        return [p for p in map(self.person, ids) if p]

    def save_person(self, uid: int, p: Person) -> Person:
        data = self.vault.lock(p)
        if p.id and self.person(p.id, uid):
            self.c.execute("UPDATE people SET data=? WHERE id=? AND user_id=?", (data, p.id, uid))
        else:
            p.id = self.c.execute("INSERT INTO people(user_id,data,created) VALUES(?,?,?)", (uid, data, time.time())).lastrowid
        self._people.pop(p.id, None)
        return p

    def delete_person(self, pid: int) -> None:
        """Profil bazadan butunlay o'chadi."""
        self.c.execute("DELETE FROM people WHERE id=?", (pid,))
        self.c.execute("UPDATE watches SET person=0 WHERE person=?", (pid,))
        self.c.execute("UPDATE users SET person=0 WHERE person=?", (pid,))
        self._people.pop(pid, None)
        self._watches = None

    def people_count(self) -> int:
        return self.c.execute("SELECT COUNT(*) FROM people").fetchone()[0]

    # --- bronlar
    def add_booking(self, w: Watch, person: int, mode: str, date: str, title: str, seat: str, order: str, url: str,
                    amount: int, until: float) -> int:
        """`url`: saytning to'lov sahifasi."""
        return self.c.execute(
            "INSERT INTO bookings(watch_id,user_id,person,mode,date,title,seat,order_id,url,amount,state,until,created) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,'held',?,?)",
            (w.id, w.user_id, person, mode, date, title, seat, order, url, amount, until, time.time())).lastrowid

    def booking(self, bid: int) -> sqlite3.Row | None:
        return self.c.execute("SELECT * FROM bookings WHERE id=?", (bid,)).fetchone()

    def held(self, uid: int | None = None) -> list[sqlite3.Row]:
        """To'lovi kutilayotgan bronlar."""
        rows = self.c.execute("SELECT * FROM bookings WHERE state='held' ORDER BY id").fetchall()
        return [r for r in rows if uid is None or r["user_id"] == uid]

    def unpaid(self, uid: int, since: float) -> int:
        """Band qilinib, to'lanmay qolgan bronlari soni."""
        return self.c.execute("SELECT COUNT(*) FROM bookings WHERE user_id=? AND state='ended' AND created>?", (uid, since)).fetchone()[0]

    def bookings_count(self, uid: int | None = None) -> dict[str, int]:
        """{holat: nechta}: held (to'lov kutilmoqda), paid (to'langan), ended (to'lanmagan)."""
        who = "" if uid is None else f" WHERE user_id={int(uid)}"
        return {state: n for state, n in self.c.execute(f"SELECT state, COUNT(*) FROM bookings{who} GROUP BY state")}

    def set_booking(self, bid: int, **values) -> None:
        names = ",".join(f"{k}=?" for k in values)
        self.c.execute(f"UPDATE bookings SET {names} WHERE id=?", (*values.values(), bid))

    def keep_message(self, bid: int, msg_id: int | None) -> None:
        """To'lash tugmasi bor xabar: muddat tugaganda tugma undan ham olib tashlanadi."""
        if msg_id:
            self.c.execute("UPDATE bookings SET msgs=msgs || ? || ',' WHERE id=?", (str(msg_id), bid))

    # --- o'zi o'chadigan xabarlar
    def wipe_later(self, uid: int, msg_id: int, seconds: float) -> None:
        """Ichida pasport ma'lumoti bor xabar: suhbatda qolib ketmasin (server shu orada qayta yonsa ham)."""
        self.c.execute("INSERT INTO wipe VALUES(?,?,?)", (uid, msg_id, time.time() + seconds))

    def wipe_due(self) -> list[tuple[int, int]]:
        rows = self.c.execute("DELETE FROM wipe WHERE at<=? RETURNING user_id, msg_id", (time.time(),)).fetchall()
        return [(r["user_id"], r["msg_id"]) for r in rows]

    # --- kuzatuvlar
    @staticmethod
    def _watch(r: sqlite3.Row) -> Watch:
        return Watch(r["id"], r["user_id"], r["frm"], r["dest"], json.loads(r["modes"]), json.loads(r["dates"]),
                     r["need"], json.loads(r["only_trips"]), json.loads(r["classes"]), bool(r["paused"]),
                     json.loads(r["berths"] or "[]"), r["person"] or 0)

    def add_watch(self, uid: int, frm: str, dest: str, modes: list[str], dates: list[str], need: int = 1,
                  classes: list[str] | None = None, berths: list[str] | None = None, person: int = 0) -> Watch:
        cur = self.c.execute(
            "INSERT INTO watches(user_id,frm,dest,modes,dates,need,classes,berths,person,created) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (uid, frm, dest, json.dumps(modes), json.dumps(sorted(dates)), need, json.dumps(classes or []),
             json.dumps(berths or []), person, time.time()))
        self._watches = None
        return self.watch(cur.lastrowid)

    def watch(self, wid: int) -> Watch | None:
        row = self.c.execute("SELECT * FROM watches WHERE id=?", (wid,)).fetchone()
        return self._watch(row) if row else None

    def watches(self, uid: int | None = None, active: bool = False) -> list[Watch]:
        """Kuzatuvchi buni har bir reys uchun so'raydi, shuning uchun ro'yxat xotirada turadi va baza o'zgargandagina qayta o'qiladi
        (boshqa ulanish o'zgartirganini PRAGMA data_version bildiradi). Qaytgani nusxa: o'zgartirsangiz, save() ni chaqiring."""
        version = self.c.execute("PRAGMA data_version").fetchone()[0]
        if self._watches is None or self._watches[0] != version:
            allowed = {r["id"] for r in self.c.execute("SELECT id FROM users WHERE status IN('owner','ok')")}
            rows = self.c.execute("SELECT * FROM watches ORDER BY id").fetchall()
            self._watches = (version, [(w, not w.paused and w.user_id in allowed) for w in map(self._watch, rows)])
        return [w.copy() for w, on in self._watches[1] if (uid is None or w.user_id == uid) and (on or not active)]

    def save(self, w: Watch) -> None:
        self.c.execute("UPDATE watches SET modes=?,dates=?,need=?,only_trips=?,classes=?,paused=?,berths=?,person=? WHERE id=?",
                       (json.dumps(w.modes), json.dumps(w.dates), w.need, json.dumps(w.only), json.dumps(w.classes),
                        int(w.paused), json.dumps(w.berths), w.person, w.id))
        self._watches = None

    def delete(self, wid: int) -> None:
        self.c.execute("DELETE FROM seen WHERE watch_id=?", (wid,))
        self.c.execute("DELETE FROM watches WHERE id=?", (wid,))
        self._watches = None

    # --- xabarlar holati
    @staticmethod
    def _seen(r: sqlite3.Row) -> Seen:
        return Seen(**{k: r[k] for k in r.keys()})

    def seen(self, wid: int, mode: str, key: str, date: str) -> Seen:
        row = self.c.execute("SELECT * FROM seen WHERE watch_id=? AND mode=? AND key=? AND date=?",
                             (wid, mode, key, date)).fetchone()
        return self._seen(row) if row else Seen(wid, mode, key, date)

    def seen_open(self, wid: int, mode: str) -> list[Seen]:
        rows = self.c.execute("SELECT * FROM seen WHERE watch_id=? AND mode=? AND state='yes'", (wid, mode))
        return [self._seen(r) for r in rows]

    def waiting(self, wid: int) -> int:
        """Foydalanuvchi hali javob bermagan signallar soni."""
        return self.c.execute("SELECT COUNT(*) FROM seen WHERE watch_id=? AND state='yes' AND acked=0", (wid,)).fetchone()[0]

    def save_seen(self, s: Seen) -> None:
        self.c.execute("INSERT OR REPLACE INTO seen(watch_id,mode,key,date,state,msg_id,text,alerts,alert_at,acked,held_at,since) "
                       "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                       (s.watch_id, s.mode, s.key, s.date, s.state, s.msg_id, s.text, s.alerts, s.alert_at, s.acked,
                        s.held_at, s.since))

    def ack(self, wid: int, mode: str, key: str, date: str) -> None:
        self.c.execute("UPDATE seen SET acked=1 WHERE watch_id=? AND mode=? AND key=? AND date=?", (wid, mode, key, date))

    def forget(self, wid: int) -> None:
        """Filtr o'zgarganda holatni noldan boshlaymiz."""
        self.c.execute("DELETE FROM seen WHERE watch_id=?", (wid,))

    # --- turli belgilar
    def meta(self, key: str) -> str:
        row = self.c.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return row["value"] if row else ""

    def set_meta(self, key: str, value: str) -> None:
        self.c.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (key, value))

    def starts(self, new: bool = False) -> int:
        """So'nggi 24 soatda bot necha marta ishga tushgani (`new`: hozir yana bir marta)."""
        times = [float(x) for x in self.meta("starts").split() if float(x) > time.time() - 86400]
        if new:
            times.append(time.time())
            self.set_meta("starts", " ".join(f"{x:.0f}" for x in times[-50:]))
        return len(times)

    # --- harakatlar jurnali: kim nima qilgani (admin paneli) va kunlik sanoq (statistika)
    def log(self, uid: int, kind: str, detail: str = "") -> None:
        """Hujjat (pasport) raqami, JSHSHIR va sayt paroli bu yerga YOZILMAYDI. Ism va telefon yoziladi: admin odam bilan bog'lana olsin."""
        self.c.execute("INSERT INTO events(at,user_id,kind,detail) VALUES(?,?,?,?)", (time.time(), uid, kind, detail[:200]))
        self.c.execute("INSERT INTO daily(day,kind,n) VALUES(?,?,1) ON CONFLICT(day,kind) DO UPDATE SET n=n+1",
                       (now().date().isoformat(), kind))

    @staticmethod
    def _events_where(uid: int | None, kinds: tuple[str, ...]) -> tuple[str, list]:
        where, values = [], []
        if uid is not None:
            where.append("user_id=?")
            values.append(uid)
        if kinds:
            where.append(f"kind IN({','.join('?' * len(kinds))})")
            values += kinds
        return (" WHERE " + " AND ".join(where) if where else ""), values

    def events(self, uid: int | None = None, kinds: tuple[str, ...] = (), limit: int = 15, offset: int = 0) -> list[sqlite3.Row]:
        """Oxirgisi birinchi."""
        where, values = self._events_where(uid, kinds)
        return self.c.execute(f"SELECT * FROM events{where} ORDER BY id DESC LIMIT ? OFFSET ?", (*values, limit, offset)).fetchall()

    def events_total(self, uid: int | None = None, kinds: tuple[str, ...] = ()) -> int:
        where, values = self._events_where(uid, kinds)
        return self.c.execute(f"SELECT COUNT(*) FROM events{where}", values).fetchone()[0]

    def tally(self, since_day: str = "", uid: int | None = None) -> dict[str, int]:
        """{harakat: necha marta}. Hamma uchun: kunlik sanoqdan (`since_day` dan beri, jurnal tozalansa ham qoladi);
        bitta odam uchun: jurnalning o'zidan."""
        if uid is not None:
            rows = self.c.execute("SELECT kind, COUNT(*) FROM events WHERE user_id=? GROUP BY kind", (uid,))
        else:
            rows = self.c.execute("SELECT kind, SUM(n) FROM daily WHERE day>=? GROUP BY kind", (since_day,))
        return {kind: n for kind, n in rows}

    def days(self, limit: int = 60) -> list[sqlite3.Row]:
        """Kunlik sanoq, oxirgi kun birinchi (Excel uchun)."""
        return self.c.execute("SELECT * FROM daily WHERE day IN(SELECT DISTINCT day FROM daily ORDER BY day DESC LIMIT ?) "
                              "ORDER BY day DESC, kind", (limit,)).fetchall()

    def busiest(self, since: float, limit: int = 5) -> list[tuple[int, int]]:
        """Eng faol foydalanuvchilar: [(kim, nechta harakat)]. Bot o'zi yuborgan signallar hisobga kirmaydi."""
        marks = ",".join("?" * len(QUIET))
        rows = self.c.execute(f"SELECT user_id, COUNT(*) AS n FROM events WHERE at>=? AND kind NOT IN({marks}) "
                              "GROUP BY user_id ORDER BY n DESC, user_id LIMIT ?", (since, *QUIET, limit))
        return [(r["user_id"], r["n"]) for r in rows]

    def reached(self, kind: str, detail: str) -> int:
        """Shu harakatni necha kishi qilgan (jurnal saqlanadigan muddat ichida)."""
        return self.c.execute("SELECT COUNT(DISTINCT user_id) FROM events WHERE kind=? AND detail=?", (kind, detail)).fetchone()[0]

    def prune_events(self) -> None:
        self.c.execute("DELETE FROM events WHERE at<? OR id<=(SELECT MAX(id) FROM events)-?", (time.time() - KEEP_DAYS * 86400, KEEP_ROWS))
        self.c.execute("DELETE FROM opened WHERE day<?", (now().date().isoformat(),))
