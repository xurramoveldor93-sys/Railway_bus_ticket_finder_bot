"""Bazani yo'qotmaslik: qayta yonish, eski versiyadan o'tish, kunlik nusxa, Excel va fayldan tiklash."""
from __future__ import annotations

import asyncio
import io
import json
import sqlite3
import time

import openpyxl

import backup
from conftest import ADMIN, ALI, VALI
from people import Person
from test_bron import AZIZ, MALIKA

OLD = """
CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT, status TEXT, created REAL, lang TEXT DEFAULT '');
CREATE TABLE watches(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, frm TEXT, dest TEXT, modes TEXT, dates TEXT,
  need INTEGER DEFAULT 1, only_trips TEXT DEFAULT '[]', classes TEXT DEFAULT '[]', paused INTEGER DEFAULT 0, created REAL);
CREATE TABLE seen(watch_id INTEGER, mode TEXT, key TEXT, date TEXT, state TEXT DEFAULT 'no', msg_id INTEGER, text TEXT DEFAULT '',
  alerts INTEGER DEFAULT 0, alert_at REAL DEFAULT 0, acked INTEGER DEFAULT 0, held_at REAL DEFAULT 0, PRIMARY KEY(watch_id, mode, key, date));
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE tries(user_id INTEGER PRIMARY KEY, n INTEGER, until REAL);
CREATE TABLE asks(user_id INTEGER PRIMARY KEY, name TEXT, text TEXT, open INTEGER, day TEXT, n INTEGER, msg_id INTEGER, created REAL);
"""


def fill(db, day) -> None:
    """Ichida hamma turdagi yozuv bor baza."""
    db.save_person(ADMIN, Person(**AZIZ))
    p = db.save_person(ALI, Person(**MALIKA))
    db.set_account("bus", "bron@example.com", "maxfiy1")
    db.set_pro(ALI, time.time() + 86400 * 10)
    w = db.add_watch(ALI, "toshkent", "boysun", ["train"], [day(3)], classes=["Kupe"], berths=["down"], person=p.id)
    db.settle(db.add_payment(ALI, 30, 39000, "photo:chek"), True)
    db.set_booking(db.add_booking(w, p.id, "train", day(3), "🚆 Toshkent → Boysun", "01-vagon, 3-joy", "UO9", "https://x", 99120, time.time()), state="paid")
    db.conf.set("card", "8600123412341234")


def check(db) -> None:
    assert [p.full for p in db.people(ALI)] == ["KARIMOVA MALIKA"] and db.people(ALI)[0].pinfl == MALIKA["pinfl"]
    assert db.account("bus") == ("bron@example.com", "maxfiy1")
    assert db.pro(ALI) and db.income() == 39000 and db.booking(1)["state"] == "paid"
    w = db.watches(ALI)[0]
    assert (w.classes, w.berths, w.person) == (["Kupe"], ["down"], db.people(ALI)[0].id)
    assert db.meta("settings") and json.loads(db.meta("settings"))["card"] == "8600123412341234"


async def test_server_qayta_yonsa_hech_kimga_yozmaydi(world, day):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    fill(w.db, day)
    await asyncio.sleep(0.5)
    await w.stop()                                              # o'chayotganda oxirgi holat qadalgan nusxaga yoziladi
    assert tg.pinned.get(ADMIN)
    count = {uid: len(x) for uid, x in tg.chats.items()}
    for _ in range(3):                                          # server disksiz uch marta qayta yondi
        await w.start(fresh=True)
        check(w.db)
        await asyncio.sleep(1)
        await w.stop()
    assert {uid: len(x) for uid, x in tg.chats.items()} == count, "qayta yonganda xabar yuborildi"


async def test_eski_versiyadan_otish(world, day):
    """Hozir Render'da ishlab turgan versiyaning bazasi (kirish paroli bor payti) yo'qolmasdan o'tadi."""
    w, tg = world, world.tg
    path = w.folder / "eski.db"
    c = sqlite3.connect(path)
    c.executescript(OLD)
    ts = time.time()
    c.executemany("INSERT INTO users VALUES(?,?,?,?,?)", [(ADMIN, "Admin", "owner", ts, "uz"), (ALI, "Ali", "ok", ts, "ru"),
                                                          (VALI, "Vali", "", ts, "uz"), (400, "Bloklangan", "no", ts, "uz")])
    c.execute("INSERT INTO watches(user_id,frm,dest,modes,dates,need,created) VALUES(?,?,?,?,?,?,?)",
              (ALI, "toshkent", "termiz", '["train","bus"]', json.dumps([day(5)]), 2, ts))
    c.execute("INSERT INTO seen(watch_id,mode,key,date,state,msg_id,text,alerts,alert_at) VALUES(1,'train','080Ф',?,'yes',5,'matn',1,?)", (day(5), ts))
    c.executemany("INSERT INTO meta VALUES(?,?)", [("menu", "4"), ("code", "abc"), ("password", "12345")])
    c.execute("INSERT INTO asks VALUES(?,?,?,1,?,1,7,?)", (VALI, "Vali", "Meni ham kiriting", day(0), ts))
    c.commit()
    c.close()
    m = tg._message(ADMIN, document={"file_id": "eski", "file_unique_id": "u", "file_name": backup.FILE}, **{"from": {"id": 1, "is_bot": True, "first_name": "Bot"}})
    tg.files["eski"], tg.pinned[ADMIN] = path.read_bytes(), m["message_id"]
    await w.start(fresh=True)
    assert w.db.owner() == ADMIN and w.db.status(ALI) == "ok" and w.db.status(400) == "no"
    x = w.db.watches(ALI)[0]
    assert (x.frm, x.dest, x.modes, x.need, x.berths, x.person) == ("toshkent", "termiz", ["train", "bus"], 2, [], 0)
    # yangi menyu hammaga bir marta, o'z tilida
    await tg.see(ALI, "Бот обновился")
    await tg.see(ADMIN, "Bot yangilandi")
    assert 400 not in tg.chats
    # parol kutib turgan odam endi parolsiz kiradi
    await tg.say(VALI, "salom")
    await tg.see(VALI, "Choose your language")
    await tg.press(VALI, "O'zbekcha")
    await tg.see(VALI, "Nimada borasiz?")
    assert w.db.status(VALI) == "ok"


async def test_kunlik_nusxa_va_excel(world, day, monkeypatch):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    fill(w.db, day)
    await w.stop()
    monkeypatch.setattr(backup, "DAILY", 0)
    c = sqlite3.connect(w.folder / "data" / "bot.db")
    c.execute("INSERT OR REPLACE INTO meta VALUES('daily','2026-01-01')")
    c.commit()
    c.close()
    await w.start()
    m = await tg.see(ADMIN, "Bazaning to'liq nusxasi")
    assert "2 foydalanuvchi" in m["caption"] and "1 to'lov" in m["caption"] and m["document"]["file_name"].endswith(".db")
    e = await tg.see(ADMIN, "Foydalanuvchilar, qidiruvlar, to'lovlar va bronlar")
    await asyncio.sleep(1)
    assert sum("Bazaning to'liq nusxasi" in x for x in tg.texts(ADMIN, 50)) == 1      # kuniga bir marta
    book = openpyxl.load_workbook(io.BytesIO(tg.files[e["document"]["file_name"]]))
    assert book.sheetnames == ["Foydalanuvchilar", "Qidiruvlar", "To'lovlar", "Bronlar"]
    cells = [str(c.value) for s in book for row in s.iter_rows() for c in row if c.value is not None]
    assert "Odam200" in cells and "39000" in cells and "pastki" in cells
    assert not [x for x in cells if any(secret in x for secret in (MALIKA["doc"], MALIKA["pinfl"], AZIZ["doc"], "maxfiy1", "8600123412341234"))]


async def test_nusxadan_tiklash(world, day):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    fill(w.db, day)
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi")
    await tg.press(ADMIN, "Baza")
    await tg.see(ADMIN, "har kuni soat 9:00 da")
    await tg.press(ADMIN, "To'liq nusxani olish")
    dump = await tg.see(ADMIN, "Bazaning to'liq nusxasi")
    # hammasi o'chib ketdi
    for table in ("people", "accounts", "payments", "bookings", "watches"):
        w.db.c.execute(f"DELETE FROM {table}")
    w.db.c.execute("DELETE FROM users WHERE id=?", (ALI,))
    # begona fayl qabul qilinmaydi
    await tg.press(ADMIN, "Nusxadan tiklash")
    await tg.see(ADMIN, "Baza faylini shu yerga yuboring")
    tg.files["rasm.db"] = b"bu baza emas"
    await tg.say(ADMIN, document={"file_id": "rasm.db", "file_unique_id": "u", "file_name": "rasm.db", "file_size": 12})
    await tg.see(ADMIN, "Bu fayl bot bazasi emas")
    await tg.say(ADMIN, document=dump["document"] | {"file_size": 5000})
    m = await tg.see(ADMIN, "Fayldagi baza")
    assert "2 foydalanuvchi" in m["text"] and "profillari ochiladi" in m["text"]
    await tg.press(ADMIN, "Ha, almashtirilsin")
    await w.until(lambda: w.db.count() == 2, "baza tiklandi")
    from storage import DB
    check(DB(w.folder / "data" / "bot.db", w.db.vault))
    assert sum("Bazaning to'liq nusxasi" in x for x in tg.texts(ADMIN, 50)) == 2      # almashtirishdan oldin ehtiyot nusxa
    # tiklangandan keyin bot ishlayveradi
    await tg.say(ALI, "⭐️ Tarif")
    await tg.see(ALI, "Tarifingiz: Pro")


async def test_boshqa_kalit_bilan_tiklash(world, day):
    """Boshqa token yoki KALIT bilan ochilmaydigan profillar haqida oldindan ogohlantiradi, qolgani tiklanadi."""
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    fill(w.db, day)
    data = backup.snapshot(w.db)
    await w.stop()
    tg.pinned.clear()
    await w.start(fresh=True, BOT_TOKEN="1:" + "B" * 35)
    await w.enter(ADMIN)
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Foydalanuvchilar: <b>1</b>")
    await tg.press(ADMIN, "Baza")
    await asyncio.sleep(0.4)
    await tg.press(ADMIN, "Nusxadan tiklash")
    await tg.see(ADMIN, "Baza faylini shu yerga yuboring")
    tg.files["nusxa.db"] = data
    await tg.say(ADMIN, document={"file_id": "nusxa.db", "file_unique_id": "u", "file_name": "nusxa.db", "file_size": len(data)})
    await tg.see(ADMIN, "boshqa kalit bilan shifrlangan")
    await tg.press(ADMIN, "Ha, almashtirilsin")
    await w.until(lambda: w.db.count() == 2, "baza tiklandi")
    assert w.db.income() == 39000 and w.db.people(ALI) == []
