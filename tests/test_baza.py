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
from people import Person, Vault

AZIZ = dict(last="KARIMOV", first="AZIZ", mid="ANVAR O'G'LI", birth="1999-06-15", sex="M", kind="pass", doc="AB1234567", phone="+998901234567")
MALIKA = dict(last="KARIMOVA", first="MALIKA", mid="", birth="2005-03-31", sex="F", kind="id", doc="AD7654321", phone="+998907654321",
              student=True, pinfl="43103055550017")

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


# Pro, to'lov va avto-bron bo'lgan versiyaning bazasi (2026-12-26 gacha Render'da shu ishlagan)
PRO_ERA = """
CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT, status TEXT, created REAL, lang TEXT DEFAULT '', pro_until REAL DEFAULT 0,
  person INTEGER DEFAULT 0, pro_ask REAL DEFAULT 0, username TEXT DEFAULT '', last REAL DEFAULT 0);
CREATE TABLE watches(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, frm TEXT, dest TEXT, modes TEXT, dates TEXT,
  need INTEGER DEFAULT 1, only_trips TEXT DEFAULT '[]', classes TEXT DEFAULT '[]', paused INTEGER DEFAULT 0, created REAL,
  berths TEXT DEFAULT '[]', person INTEGER DEFAULT 0);
CREATE TABLE seen(watch_id INTEGER, mode TEXT, key TEXT, date TEXT, state TEXT DEFAULT 'no', msg_id INTEGER, text TEXT DEFAULT '',
  alerts INTEGER DEFAULT 0, alert_at REAL DEFAULT 0, acked INTEGER DEFAULT 0, held_at REAL DEFAULT 0, since REAL DEFAULT 0,
  PRIMARY KEY(watch_id, mode, key, date));
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE people(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, data TEXT, created REAL);
CREATE TABLE bookings(id INTEGER PRIMARY KEY AUTOINCREMENT, watch_id INTEGER, user_id INTEGER, person INTEGER, mode TEXT, date TEXT, title TEXT,
  seat TEXT, order_id TEXT, url TEXT, amount INTEGER, state TEXT, until REAL, msg_id INTEGER, reminded INTEGER DEFAULT 0, created REAL,
  pay_id TEXT DEFAULT '', page TEXT DEFAULT '', bank TEXT DEFAULT '', msgs TEXT DEFAULT '');
CREATE TABLE accounts(user_id INTEGER, mode TEXT, data TEXT, created REAL, PRIMARY KEY(user_id, mode));
CREATE TABLE payments(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, days INTEGER, amount INTEGER, state TEXT, file TEXT, created REAL,
  done REAL);
CREATE TABLE wipe(user_id INTEGER, msg_id INTEGER, at REAL);
CREATE TABLE questions(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, admin_msg INTEGER, created REAL, answered INTEGER DEFAULT 0);
"""


def fill(db, day) -> None:
    """Ichida hamma turdagi yozuv bor baza."""
    db.save_person(ADMIN, Person(**AZIZ))
    p = db.save_person(ALI, Person(**MALIKA))
    w = db.add_watch(ALI, "toshkent", "boysun", ["train"], [day(3)], classes=["Kupe"], berths=["down"], person=p.id)
    db.log(ALI, "watch_add", "🚆 Toshkent → Boysun")
    db.log(ALI, "signal", "🚆 Toshkent → Boysun · 129Ф · 2 joy")
    db.set_account("bus", "bron@example.com", "maxfiy1")
    db.set_booking(db.add_booking(w, p.id, "bus", day(3), "🚌 Toshkent → Termiz", "3-joy", "UO9", "https://x/payments/1", 205000, time.time()), state="paid")
    db.count_opened(ALI)
    db.step_limit(ALI)
    db.conf.step("daily")


def check(db) -> None:
    assert [p.full for p in db.people(ALI)] == ["KARIMOVA MALIKA"] and db.people(ALI)[0].pinfl == MALIKA["pinfl"]
    w = db.watches(ALI)[0]
    assert (w.classes, w.berths, w.person) == (["Kupe"], ["down"], db.people(ALI)[0].id)
    assert json.loads(db.meta("settings")) == {"daily": 10, "days": 7} and db.days_limit(ALI) == 7
    assert db.personal_limit(ALI) == 10 and db.opened_today(ALI) == 1 and db.left_today(ALI) == 9
    assert db.account("bus") == ("bron@example.com", "maxfiy1") and db.booking(1)["state"] == "paid" and db.bookings_count(ALI) == {"paid": 1}
    assert [e["kind"] for e in db.events(ALI, ("watch_add", "signal"))] == ["signal", "watch_add"]
    assert db.tally(uid=ALI)["signal"] == 1 and sum(r["n"] for r in db.days() if r["kind"] == "signal") == 1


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


async def test_pro_davridagi_bazadan_otish(world, day):
    """Tarif, to'lov va avto-bron bo'lgan versiyaning bazasi: foydalanuvchi, qidiruv va profillar joyida qoladi, Pro esa endi hech narsani
    cheklamaydi. Eski jadvallar (to'lovlar, bronlar) o'chirilmaydi, ularga shunchaki tegilmaydi."""
    w, tg, sites, d = world, world.tg, world.sites, day(4)
    sites.train(d, "129Ф", "23:15", [("Kupe", 310000, {"03": []})])
    path = w.folder / "pro.db"
    c = sqlite3.connect(path)
    c.executescript(PRO_ERA)
    ts, vault = time.time(), Vault("", "1:" + "A" * 35)
    c.executemany("INSERT INTO users(id,name,status,created,lang,pro_until,person,username,last) VALUES(?,?,?,?,?,?,?,?,?)",
                  [(ADMIN, "Admin", "owner", ts, "uz", 0, 0, "admin", ts), (ALI, "Ali", "ok", ts, "uz", ts + 86400 * 20, 1, "ali", ts),
                   (VALI, "Vali", "ok", ts, "ru", 0, 0, "", ts)])
    c.execute("INSERT INTO people(user_id,data,created) VALUES(?,?,?)", (ALI, vault.lock(Person(**MALIKA)), ts))
    c.execute("INSERT INTO watches(user_id,frm,dest,modes,dates,need,classes,berths,person,created) VALUES(?,?,?,?,?,?,?,?,?,?)",
              (ALI, "toshkent", "boysun", '["train"]', json.dumps([d]), 1, '["Kupe"]', '["down"]', 1, ts))
    c.execute("INSERT INTO watches(user_id,frm,dest,modes,dates,need,created) VALUES(?,?,?,?,?,?,?)",
              (VALI, "toshkent", "boysun", '["train"]', json.dumps([d]), 1, ts))
    c.execute("INSERT INTO payments(user_id,days,amount,state,file,created,done) VALUES(?,30,39000,'ok','photo:x',?,?)", (ALI, ts, ts))
    c.execute("INSERT INTO bookings(watch_id,user_id,person,mode,date,title,seat,order_id,url,amount,state,until,created) "
              "VALUES(1,?,1,'train',?,'x','y','UO1','',99120,'held',?,?)", (ALI, d, ts + 600, ts))
    c.execute("INSERT INTO accounts VALUES(0,'bus',?,?)", (vault.seal({"login": "a@b.uz", "password": "maxfiy1"}), ts))
    c.executemany("INSERT INTO meta VALUES(?,?)", [("menu", "5"), ("n_signal", "2026-12-25:7"), ("settings", json.dumps({
        "free": {"tell": True, "auto": False}, "watches": 3, "days": 14, "prices": {"30": 39000}, "card": "8600123412341234", "holder": "X"}))])
    c.commit()
    c.close()
    m = tg._message(ADMIN, document={"file_id": "pro", "file_unique_id": "u", "file_name": backup.FILE}, **{"from": {"id": 1, "is_bot": True, "first_name": "Bot"}})
    tg.files["pro"], tg.pinned[ADMIN] = path.read_bytes(), m["message_id"]
    await w.start(fresh=True)
    assert w.db.count() == 3 and w.db.people(ALI)[0].pinfl == MALIKA["pinfl"] and len(w.db.watches()) == 2
    assert w.db.days_limit(ALI) == w.db.days_limit(VALI) == 14              # admin qo'ygan kun cheklovi qoladi
    assert w.db.left_today(ALI) == w.db.left_today(VALI) == 5              # kunlik cheklov hammaga bir xil: Pro bo'lgani ham, bo'lmagani ham
    assert w.db.account("bus") == ("a@b.uz", "maxfiy1")                    # ulangan avtobus bron hisobi joyida
    assert w.db.c.execute("SELECT COUNT(*) FROM payments").fetchone()[0] == 1                # eski yozuvlar o'chmagan
    news = await tg.see(ALI, "Bot yangilandi")                             # menyu yangilandi: tarif o'rnida avto-bron bo'limi
    assert "bepul" in news["text"]
    await tg.see(VALI, "Бот обновился")
    # Pro bo'lmagan odam ham, Pro bo'lgani ham bir xil xizmat oladi: ikkalasiga signal va nusxalash tugmasi
    sites.places[f"{d}|129Ф"][0][2]["03"] = [1]
    for uid in (ALI, VALI):
        await tg.see(uid, "JOY CHIQDI" if uid == ALI else "ПОЯВИЛОСЬ МЕСТО")
        assert len(tg.buttons(uid)) == 4 and not any("Bron" in b or "Брон" in b for b in tg.buttons(uid))
    await tg.press(ALI, "Yo'lovchi ma'lumoti")                               # eski qidiruvda kimga ekani aytilgan: o'shaning ma'lumoti
    m = await tg.see(ALI, "Poyezd sayti uchun")
    assert "<code>KARIMOVA</code>" in m["text"] and f"<code>{MALIKA['pinfl']}</code>" in m["text"]
    # sozlamalar saqlanganda eski narx va karta bazadan ketadi
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi")
    await tg.press(ADMIN, "Cheklovlar")
    await asyncio.sleep(0.3)
    await tg.press(ADMIN, "Bitta qidiruvda kunlar")
    await w.until(lambda: json.loads(w.db.meta("settings")) == {"daily": 5, "days": 31}, "yangi sozlama")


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
    assert "2 foydalanuvchi" in m["caption"] and "2 profil" in m["caption"] and m["document"]["file_name"].endswith(".db")
    assert "1 bron" in m["caption"]
    e = await tg.see(ADMIN, "Foydalanuvchilar, yo'lovchilar (ism va telefon), qidiruvlar, bronlar va kunlik statistika")
    await asyncio.sleep(1)
    assert sum("Bazaning to'liq nusxasi" in x for x in tg.texts(ADMIN, 50)) == 1      # kuniga bir marta
    book = openpyxl.load_workbook(io.BytesIO(tg.files[e["document"]["file_name"]]))
    assert book.sheetnames == ["Foydalanuvchilar", "Qidiruvlar", "Yo'lovchilar", "Bronlar", "Kunlik statistika"]
    cells = [str(c.value) for s in book for row in s.iter_rows() for c in row if c.value is not None]
    assert "Odam200" in cells and "pastki" in cells and "Signal oldi" in cells and "to'langan" in cells and "205000" in cells
    folk = list(book["Yo'lovchilar"].iter_rows(values_only=True))
    assert (ALI, "Odam200", "KARIMOVA MALIKA", MALIKA["phone"], 2005, "ha") in folk          # admin bog'lana olishi uchun: ism va telefon
    people = list(book["Foydalanuvchilar"].iter_rows(values_only=True))
    ali = dict(zip(people[0], next(r for r in people if r[0] == ALI)))
    assert (ali["Qidiruvlar"], ali["Profillar"], ali["Ochgan qidiruvlari"], ali["Olgan signallari"]) == (1, 1, 1, 1)
    assert ali["Telefon (profildan)"] == MALIKA["phone"]
    assert not [x for x in cells if any(secret in x for secret in (MALIKA["doc"], MALIKA["pinfl"], AZIZ["doc"], "maxfiy1"))]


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
    for table in ("people", "events", "daily", "watches", "accounts", "bookings", "opened"):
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
    n = await tg.say(ALI, "📋 Kuzatuvlarim")
    await tg.see(ALI, "Kuzatuvlaringiz", after=n)
    assert any("Toshkent → Boysun" in b for b in tg.buttons(ALI))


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
    assert len(w.db.watches(ALI)) == 1 and w.db.people(ALI) == []
