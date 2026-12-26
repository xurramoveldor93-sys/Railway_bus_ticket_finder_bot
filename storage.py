"""SQLite: foydalanuvchilar, kuzatuvlar, yo'lovchi profillari, bronlar va qaysi joy haqida xabar berilgani."""
from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

from config import now
from people import Person, Vault
from settings import Settings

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
CREATE TABLE IF NOT EXISTS payments(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, days INTEGER, amount INTEGER, state TEXT, file TEXT, created REAL,
  done REAL);
CREATE TABLE IF NOT EXISTS wipe(user_id INTEGER, msg_id INTEGER, at REAL);
CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, admin_msg INTEGER, created REAL,
  answered INTEGER DEFAULT 0);
"""

# keyingi versiyalarda qo'shilgan ustunlar: eski baza ochilganda o'zi to'ldiriladi
ADDED = {"users": {"lang": "TEXT DEFAULT ''", "pro_until": "REAL DEFAULT 0", "person": "INTEGER DEFAULT 0",
                   "pro_ask": "REAL DEFAULT 0", "username": "TEXT DEFAULT ''", "last": "REAL DEFAULT 0"},
         "watches": {"berths": "TEXT DEFAULT '[]'", "person": "INTEGER DEFAULT 0"},
         "seen": {"since": "REAL DEFAULT 0"},
         # page: shu bronga berilgan to'lov sahifalari (vergul bilan, oxirgisi hozirgisi), bank: bankdagi to'lov raqami (booking.py),
         # msgs: to'lash tugmasi bor boshqa xabarlar (msg_id dan tashqari)
         "bookings": {"pay_id": "TEXT DEFAULT ''", "page": "TEXT DEFAULT ''", "bank": "TEXT DEFAULT ''", "msgs": "TEXT DEFAULT ''"}}
FOREVER = -1            # Pro muddatsiz
SHARED = 0              # bron hisobi bitta, hamma uchun umumiy: accounts jadvalida shu raqam bilan turadi
MAX_WATCHES, MAX_DAYS = 15, 31      # Pro uchun ham shundan oshmaydi: saytga ortiqcha so'rov ketmasin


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
    person: int = 0                                    # avto-bron kimning nomiga (0 = faqat xabar)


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
        self.c = sqlite3.connect(path, isolation_level=None)
        self.c.row_factory = sqlite3.Row
        self.c.execute("PRAGMA journal_mode=WAL")
        self.prepare()

    def prepare(self) -> None:
        """Jadvallarni yaratadi yoki eski bazani yangi ko'rinishga keltiradi (baza tiklangandan keyin ham chaqiriladi)."""
        self._people.clear()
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

    def lang(self, uid: int) -> str:
        row = self.c.execute("SELECT lang FROM users WHERE id=?", (uid,)).fetchone()
        return (row["lang"] or "") if row else ""

    def set_lang(self, uid: int, name: str, lang: str) -> None:
        self.c.execute("INSERT INTO users(id,name,status,created,lang) VALUES(?,?,'',?,?) ON CONFLICT(id) DO UPDATE SET "
                       "lang=excluded.lang", (uid, name, time.time(), lang))

    def set_status(self, uid: int, status: str) -> None:
        self.c.execute("UPDATE users SET status=? WHERE id=?", (status, uid))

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

    # --- to'lovlar (karta orqali: chekni admin tasdiqlaydi)
    def add_payment(self, uid: int, days: int, amount: int, file: str) -> int:
        return self.c.execute("INSERT INTO payments(user_id,days,amount,state,file,created) VALUES(?,?,?,'wait',?,?)",
                              (uid, days, amount, file, time.time())).lastrowid

    def payment(self, pid: int) -> sqlite3.Row | None:
        return self.c.execute("SELECT * FROM payments WHERE id=?", (pid,)).fetchone()

    def payments(self, state: str) -> list[sqlite3.Row]:
        return self.c.execute("SELECT * FROM payments WHERE state=? ORDER BY id", (state,)).fetchall()

    def settle(self, pid: int, ok: bool) -> bool:
        """To'lovga javob. False: bunga allaqachon javob berilgan."""
        return self.c.execute("UPDATE payments SET state=?, done=? WHERE id=? AND state='wait'",
                              ("ok" if ok else "no", time.time(), pid)).rowcount > 0

    def income(self, since: float = 0, uid: int | None = None) -> int:
        who = "" if uid is None else f" AND user_id={int(uid)}"
        return self.c.execute(f"SELECT COALESCE(SUM(amount),0) FROM payments WHERE state='ok' AND done>=?{who}", (since,)).fetchone()[0]

    # --- bron hisoblari: poyezd va avtobusga bittadan (shifrlangan)
    def account(self, mode: str) -> tuple[str, str] | None:
        row = self.c.execute("SELECT data FROM accounts WHERE user_id=? AND mode=?", (SHARED, mode)).fetchone()
        data = self.vault.unseal(row["data"]) if row and self.vault else None
        return (data["login"], data["password"]) if data else None

    def set_account(self, mode: str, login: str, password: str) -> None:
        self.c.execute("INSERT OR REPLACE INTO accounts(user_id,mode,data,created) VALUES(?,?,?,?)",
                       (SHARED, mode, self.vault.seal({"login": login, "password": password}), time.time()))

    def drop_account(self, mode: str) -> None:
        self.c.execute("DELETE FROM accounts WHERE user_id=? AND mode=?", (SHARED, mode))

    # --- Pro tarif
    def pro_until(self, uid: int) -> float:
        """0 = oddiy tarif, FOREVER = muddatsiz, aks holda tugash vaqti. Admin doim Pro."""
        row = self.user(uid)
        return 0 if not row else FOREVER if row["status"] == "owner" else row["pro_until"] or 0

    def pro(self, uid: int) -> bool:
        until = self.pro_until(uid)
        return until == FOREVER or until > time.time()

    def can(self, uid: int, service: str) -> bool:
        """Shu xizmat unga ochiqmi: admin uni bepul qilgan yoki odam Pro."""
        return self.conf.free(service) or self.pro(uid)

    def limits(self, uid: int) -> tuple[int, int]:
        """(nechta qidiruv, har birida necha kun)."""
        return (MAX_WATCHES, MAX_DAYS) if self.pro(uid) else (self.conf["watches"], self.conf["days"])

    def set_pro(self, uid: int, until: float) -> None:
        self.c.execute("UPDATE users SET pro_until=?, pro_ask=0 WHERE id=?", (until, uid))

    def ask_pro(self, uid: int, ts: float) -> None:
        self.c.execute("UPDATE users SET pro_ask=? WHERE id=?", (ts, uid))

    def pro_ended(self) -> list[int]:
        """Pro muddati endigina tugaganlar (bir marta qaytadi)."""
        ended = [r["id"] for r in self.c.execute("SELECT id FROM users WHERE pro_until>0 AND pro_until<=?", (time.time(),))]
        for uid in ended:
            self.set_pro(uid, 0)
        return ended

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
        """Profil butunlay o'chadi; uning qidiruvlari oddiy xabar berishga o'tadi."""
        self.c.execute("DELETE FROM people WHERE id=?", (pid,))
        self.c.execute("UPDATE watches SET person=0 WHERE person=?", (pid,))
        self.c.execute("UPDATE users SET person=0 WHERE person=?", (pid,))
        self._people.pop(pid, None)

    def active(self, uid: int) -> int:
        """Hozir qaysi yo'lovchi profili ichida (0 = hech qaysi)."""
        row = self.user(uid)
        return row["person"] or 0 if row else 0

    def set_active(self, uid: int, pid: int) -> None:
        self.c.execute("UPDATE users SET person=? WHERE id=?", (pid, uid))

    # --- bronlar
    def add_booking(self, w: Watch, person: int, mode: str, date: str, title: str, seat: str, order: str, url: str,
                    amount: int, until: float) -> int:
        """`url`: to'lov sahifasi (poyezdda bir oz keyin tayyor bo'ladi)."""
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

    def set_booking(self, bid: int, **values) -> None:
        names = ",".join(f"{k}=?" for k in values)
        self.c.execute(f"UPDATE bookings SET {names} WHERE id=?", (*values.values(), bid))

    def keep_message(self, bid: int, msg_id: int | None) -> None:
        """To'lash tugmasi bor xabar: muddat tugaganda tugma undan ham olib tashlanadi."""
        if msg_id:
            self.c.execute("UPDATE bookings SET msgs=msgs || ? || ',' WHERE id=?", (str(msg_id), bid))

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
        return self.watch(cur.lastrowid)

    def watch(self, wid: int) -> Watch | None:
        row = self.c.execute("SELECT * FROM watches WHERE id=?", (wid,)).fetchone()
        return self._watch(row) if row else None

    def watches(self, uid: int | None = None, active: bool = False) -> list[Watch]:
        rows = self.c.execute("SELECT * FROM watches ORDER BY id").fetchall()
        items = [self._watch(r) for r in rows]
        allowed = {r["id"] for r in self.c.execute("SELECT id FROM users WHERE status IN('owner','ok')")}
        return [w for w in items if (uid is None or w.user_id == uid)
                and (not active or (not w.paused and w.user_id in allowed))]

    def save(self, w: Watch) -> None:
        self.c.execute("UPDATE watches SET modes=?,dates=?,need=?,only_trips=?,classes=?,paused=?,berths=?,person=? WHERE id=?",
                       (json.dumps(w.modes), json.dumps(w.dates), w.need, json.dumps(w.only), json.dumps(w.classes),
                        int(w.paused), json.dumps(w.berths), w.person, w.id))

    def delete(self, wid: int) -> None:
        self.c.execute("DELETE FROM seen WHERE watch_id=?", (wid,))
        self.c.execute("DELETE FROM watches WHERE id=?", (wid,))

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

    def tally(self, what: str, add: int = 0) -> int:
        """Bugungi sanoq (masalan, nechta signal ketgani). Kun almashsa, noldan boshlanadi."""
        day, _, n = self.meta(f"n_{what}").partition(":")
        today = now().date().isoformat()
        total = (int(n) if day == today and n else 0) + add
        if add:
            self.set_meta(f"n_{what}", f"{today}:{total}")
        return total

    def starts(self, new: bool = False) -> int:
        """So'nggi 24 soatda bot necha marta ishga tushgani (`new`: hozir yana bir marta)."""
        times = [float(x) for x in self.meta("starts").split() if float(x) > time.time() - 86400]
        if new:
            times.append(time.time())
            self.set_meta("starts", " ".join(f"{x:.0f}" for x in times[-50:]))
        return len(times)
