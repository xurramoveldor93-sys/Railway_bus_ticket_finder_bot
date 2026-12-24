"""SQLite: foydalanuvchilar, kuzatuvlar va qaysi joy haqida xabar berilgani."""
from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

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
CREATE TABLE IF NOT EXISTS tries(user_id INTEGER PRIMARY KEY, n INTEGER, until REAL);
CREATE TABLE IF NOT EXISTS asks(user_id INTEGER PRIMARY KEY, name TEXT, text TEXT, open INTEGER, day TEXT, n INTEGER,
  msg_id INTEGER, created REAL);
"""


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


class DB:
    def __init__(self, path: Path | str):
        self.path = path
        self.c = sqlite3.connect(path, isolation_level=None)
        self.c.row_factory = sqlite3.Row
        self.c.execute("PRAGMA journal_mode=WAL")
        self.c.executescript(SCHEMA)
        if "lang" not in [r["name"] for r in self.c.execute("PRAGMA table_info(users)")]:   # eski versiya bazasi
            self.c.execute("ALTER TABLE users ADD COLUMN lang TEXT DEFAULT ''")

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

    def let_in(self, uid: int, name: str) -> None:
        """Parolni to'g'ri kiritdi: bot unga butunlay ochiladi."""
        self.set_user(uid, name, "ok")
        self.c.execute("UPDATE users SET created=? WHERE id=?", (time.time(), uid))
        self.c.execute("DELETE FROM tries WHERE user_id=?", (uid,))

    # --- parolni noto'g'ri kiritishlar
    def locked(self, uid: int) -> float:
        """Shu vaqtgacha parol qabul qilinmaydi (0 = mumkin)."""
        row = self.c.execute("SELECT until FROM tries WHERE user_id=?", (uid,)).fetchone()
        return row["until"] if row and row["until"] > time.time() else 0

    def wrong(self, uid: int, limit: int, pause: float) -> int:
        """Xato urinishni yozadi va nechta urinish qolganini qaytaradi (0 = vaqtincha yopildi)."""
        row = self.c.execute("SELECT * FROM tries WHERE user_id=?", (uid,)).fetchone()
        n = 1 if not row or row["until"] else row["n"] + 1
        self.c.execute("INSERT OR REPLACE INTO tries VALUES(?,?,?)", (uid, n, time.time() + pause if n >= limit else 0))
        return limit - n

    def owner(self) -> int:
        row = self.c.execute("SELECT id FROM users WHERE status='owner'").fetchone()
        return row["id"] if row else 0

    # --- administratorga so'rovlar: har kimda bittadan ortiq kutayotgan so'rov bo'lmaydi
    def ask(self, uid: int) -> sqlite3.Row | None:
        return self.c.execute("SELECT * FROM asks WHERE user_id=?", (uid,)).fetchone()

    def asks(self) -> list[sqlite3.Row]:
        return self.c.execute("SELECT * FROM asks WHERE open=1 ORDER BY created").fetchall()

    def asking(self, uid: int) -> bool:
        row = self.ask(uid)
        return bool(row and row["open"])

    def asked(self, uid: int, day: str) -> int:
        """Shu kuni nechta so'rov yuborgan."""
        row = self.ask(uid)
        return row["n"] if row and row["day"] == day else 0

    def add_ask(self, uid: int, name: str, text: str, day: str) -> None:
        self.c.execute("INSERT OR REPLACE INTO asks VALUES(?,?,?,1,?,?,NULL,?)",
                       (uid, name, text, day, self.asked(uid, day) + 1, time.time()))

    def set_ask_msg(self, uid: int, msg_id: int | None) -> None:
        self.c.execute("UPDATE asks SET msg_id=? WHERE user_id=?", (msg_id, uid))

    def close_ask(self, uid: int) -> sqlite3.Row | None:
        """Kutayotgan so'rovni yopadi va uni qaytaradi (yo'q bo'lsa, None)."""
        row = self.ask(uid)
        if not row or not row["open"]:
            return None
        self.c.execute("UPDATE asks SET open=0 WHERE user_id=?", (uid,))
        return row

    # --- kuzatuvlar
    @staticmethod
    def _watch(r: sqlite3.Row) -> Watch:
        return Watch(r["id"], r["user_id"], r["frm"], r["dest"], json.loads(r["modes"]), json.loads(r["dates"]),
                     r["need"], json.loads(r["only_trips"]), json.loads(r["classes"]), bool(r["paused"]))

    def add_watch(self, uid: int, frm: str, dest: str, modes: list[str], dates: list[str], need: int = 1,
                  classes: list[str] | None = None) -> Watch:
        cur = self.c.execute(
            "INSERT INTO watches(user_id,frm,dest,modes,dates,need,classes,created) VALUES(?,?,?,?,?,?,?,?)",
            (uid, frm, dest, json.dumps(modes), json.dumps(sorted(dates)), need, json.dumps(classes or []), time.time()))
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
        self.c.execute("UPDATE watches SET modes=?,dates=?,need=?,only_trips=?,classes=?,paused=? WHERE id=?",
                       (json.dumps(w.modes), json.dumps(w.dates), w.need, json.dumps(w.only), json.dumps(w.classes),
                        int(w.paused), w.id))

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
        self.c.execute("INSERT OR REPLACE INTO seen(watch_id,mode,key,date,state,msg_id,text,alerts,alert_at,acked,held_at) "
                       "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                       (s.watch_id, s.mode, s.key, s.date, s.state, s.msg_id, s.text, s.alerts, s.alert_at, s.acked,
                        s.held_at))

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
