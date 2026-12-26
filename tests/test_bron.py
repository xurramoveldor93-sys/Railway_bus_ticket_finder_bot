"""Avtobusda avto-bron: hisob ulash, joyni avtomatik band qilish, to'lovni kuzatish. Poyezdda avto-bron yo'q (qo'shilish jarayonida)."""
from __future__ import annotations

import asyncio
import time

from conftest import ADMIN, ALI
from people import Person
from test_bot import kinds, search, short

AZIZ = dict(last="KARIMOV", first="AZIZ", mid="ANVAR O'G'LI", birth="1999-06-15", sex="M", kind="pass", doc="AB1234567", phone="+998901234567")
MALIKA = dict(last="KARIMOVA", first="MALIKA", mid="", birth="2005-03-31", sex="F", kind="id", doc="AD7654321", phone="+998907654321",
              student=True, pinfl="43103055550017")


async def connect(tg, login: str, password: str, good: bool = True) -> None:
    """Admin umumiy bron hisobini panelda ulaydi."""
    n = await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi", after=n)
    await tg.press(ADMIN, "Bron hisobi")
    await tg.see(ADMIN, "shu bitta hisobdan band qilinadi", after=n)
    await tg.press(ADMIN, "Hisobni ulash")
    await tg.see(ADMIN, "kiradigan", after=n)
    n = await tg.say(ADMIN, login)
    await tg.see(ADMIN, "Endi shu hisobning", after=n)
    k = await tg.say(ADMIN, password)
    await tg.see(ADMIN, "Hisob ulandi" if good else "Ulanmadi", 30, after=n)
    assert n not in tg.chats[ADMIN] and k not in tg.chats[ADMIN], "login va parol suhbatda qolib ketdi"


def links(m) -> dict[str, str]:
    """Xabar ostidagi tugmalar: yozuvi -> havolasi yoki ''."""
    return {b["text"]: b.get("url", "") for row in (m.get("_kb") or {}).get("inline_keyboard", []) for b in row}


def open_links(tg, uid: int) -> list[str]:
    """Suhbatda turgan "To'lash" havolalari."""
    return [url for m in tg.chats[uid].values() for name, url in links(m).items() if name == "💳 To'lash"]


async def watch(w, uid: int, dest: str, mode: str, day: str, person: int = 0):
    """Kuzatuvni bazaga yozib, uni birinchi marta tekshirtiradi (shundan keyin fonda davom etadi)."""
    made = w.db.add_watch(uid, "toshkent", dest, [mode], [day], person=person)
    n = await w.tg.say(uid, "🔄 Hozir tekshirish")
    m = await w.tg.see(uid, "Toshkent → ", after=n)
    await w.until(lambda: m.get("_kb") and "joy yo'q" in m["text"], "birinchi tekshiruv tugadi", 40)
    await asyncio.sleep(1)
    return made


async def test_avtobusda_avto_bron(world, day):
    """Hamma uchun bepul: admin bitta hisob ulaydi, odam profil ochadi va qidiruvda kimga bron qilishni belgilaydi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    sites.busy_seats = {7}
    await w.start()
    await w.enter(ADMIN)
    await connect(tg, "bron@example.com", "maxfiy1")
    assert w.db.account("bus") == ("bron@example.com", "maxfiy1")
    n = await tg.say(ADMIN, "👑 Admin")
    m = await tg.see(ADMIN, "Admin bo'limi", after=n)
    assert "hisobi ulanmagan" not in m["text"]
    await tg.press(ADMIN, "Bron hisobi")
    await tg.see(ADMIN, "🚌 avtoticket.uz: <b>br•••@example.com</b> ✅", after=n)

    await w.enter(ALI)                                               # oddiy foydalanuvchi: tarif ham, to'lov ham yo'q
    w.db.save_person(ALI, Person(**AZIZ))
    await tg.say(ALI, "🎫 Chipta qidirish")
    await asyncio.sleep(0.4)
    await search(tg, ALI, "Avtobus", "Toshkent", "Termiz", short(d))
    await tg.see(ALI, "Avtobusda kimga bron qilay?")
    await tg.press(ALI, "KARIMOV A.")
    await asyncio.sleep(0.3)
    await tg.press(ALI, "Davom etish")
    m = await tg.see(ALI, "darhol KARIMOV")
    assert "Avto-bron: <b>KARIMOV A.</b>" in m["text"]
    sites.free[131144] = [7, 9]                                      # 7-joyni sayt "boshqa odam oldi" deydi, 9 ga o'tishi kerak
    m = await tg.see(ALI, "JOY BAND QILINDI", 40)
    assert "9-joy" in m["text"] and "205 000" in m["text"] and "KARIMOV AZIZ" in m["text"]
    kind, body = sites.log[0]
    p = body["passengers"][0]
    assert kind == "bus" and len(sites.log) == 1
    assert p == {"seat_number": 9, "full_name": "KARIMOV AZIZ ANVAR O'G'LI", "passport_number": "AB1234567", "birth_date": "15061999",
                 "phone": "+998901234567", "email": "", "gender": 1}
    assert "kartangizni o'sha yerda o'zingiz kiritasiz" in m["text"] and list(links(m)) == ["💳 To'lash", "✅ To'ladim"]
    assert links(m)["💳 To'lash"].endswith(f"/payments/1726/1722401/{d}/f1f73680-aaaa/0")
    assert w.db.watches(ALI)[0].paused                               # joy olindi: qidiruv o'zi qayta band qilavermaydi

    # hali to'lanmagan, keyin to'landi
    await tg.press(ALI, "To'ladim")
    await tg.see(ALI, "Sayt to'lovni hali ko'rsatmayapti")
    sites.orders["f1f73680-aaaa"]["paid"] = True
    w.db.set_booking(1, until=time.time() + 100)                     # eslatma vaqti: bot saytdan o'zi so'raydi
    m = await tg.see(ALI, "Chipta olindi!", 25)
    assert "/bought-tickets/" in m["_kb"]["inline_keyboard"][0][0]["url"]
    # jurnal va statistika
    did = kinds(w.db, ALI)
    assert [x for x in did if x in ("watch_add", "book", "booked", "paid")] == ["watch_add", "book", "booked", "paid"]
    booked = w.db.events(ALI, ("booked",))[0]["detail"]
    assert "9-joy" in booked and "KARIMOV A." in booked and "AB1234567" not in booked
    assert w.db.events(ADMIN, ("desk",))[0]["detail"] == "hisob ulandi: br•••@example.com"
    n = await tg.say(ADMIN, "👑 Admin")
    m = await tg.see(ADMIN, "Admin bo'limi", after=n)
    assert "Bugungi bronlar: <b>1</b>" in m["text"]
    await tg.press(ADMIN, "Jurnal")
    await asyncio.sleep(0.3)
    await tg.press(ADMIN, "Bronlar")
    await w.until(lambda: all(x in tg.texts(ADMIN, 1)[0] for x in ("Bron boshlandi", "Joy band qilindi", "Chipta to'landi", "Bron hisobi: hisob ulandi")),
                  "jurnalda bronlar")
    # foydalanuvchi kartasida ism va telefon ko'rinadi, hujjat raqami esa yo'q
    n = await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi", after=n)
    await tg.press(ADMIN, "Foydalanuvchilar")
    await w.until(lambda: any(f"Odam{ALI}" in b for b in tg.buttons(ADMIN)), "ro'yxat")
    await tg.press(ADMIN, f"Odam{ALI}")
    m = await tg.see(ADMIN, "Yo'lovchi profillari", after=n)
    assert "KARIMOV AZIZ ANVAR O'G'LI · <code>+998901234567</code>" in m["text"] and "AB1234567" not in m["text"]
    assert "Bronlari: 1 ta (to'langan 1)" in m["text"]

    # hisobni uzish: avval tasdiq so'raladi, keyin login va parol bazadan ham o'chadi
    n = await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi", after=n)
    await tg.press(ADMIN, "Bron hisobi")
    m = await tg.see(ADMIN, "br•••@example.com", after=n)
    await tg.press(ADMIN, "Uzish")
    await w.until(lambda: "🗑 Ha, o'chirilsin" in links(m), "tasdiq so'raldi")
    assert w.db.account("bus")
    await tg.press(ADMIN, "Ha, o'chirilsin")
    await tg.see(ADMIN, "Hisob uzildi", after=n)
    assert not w.db.account("bus")


async def test_bron_muddati_tugadi_va_davom_etish(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    await w.start()
    await w.enter(ADMIN)
    aziz = w.db.save_person(ADMIN, Person(**AZIZ))
    w.db.set_account("bus", "bron@example.com", "maxfiy1")
    await watch(w, ADMIN, "termiz", "bus", d, aziz.id)
    sites.free[131144] = [3]
    m = await tg.see(ADMIN, "JOY BAND QILINDI", 40)
    assert "8 daqiqa" in m["text"]                                   # saytda 9:58, to'lash 1,5 daqiqa oldin yopiladi
    w.db.set_booking(1, until=time.time() + 215)
    await tg.see(ADMIN, "To'lashga 2 daqiqa qoldi", 25)
    assert len(open_links(tg, ADMIN)) == 2
    w.db.set_booking(1, until=time.time() + 60)                      # to'lash yopildi: havola ikkala xabardan ham olib tashlanadi
    await tg.see(ADMIN, "To'lash vaqti tugadi", 25)
    assert not open_links(tg, ADMIN)
    await tg.press(ADMIN, "To'ladim")
    m = await tg.see(ADMIN, "Pul yechilgan bo'lsa, qayta to'lamang", 25)
    assert "f1f73680-aaaa" in m["text"] and "✍️ Adminga yozish" in links(m)
    w.db.set_booking(1, until=time.time() - 10)
    await w.until(lambda: w.db.booking(1)["state"] == "ended", "saytda ham muddat tugadi", 25)
    assert sum("To'lash vaqti tugadi" in x for x in tg.texts(ADMIN, 20)) == 1
    assert w.db.watches(ADMIN)[0].paused and len(sites.log) == 1     # o'zi qayta band qilmaydi
    assert "unpaid" in kinds(w.db, ADMIN)
    await tg.press(ADMIN, "Qidiruvni davom ettirish")
    await tg.see(ADMIN, "darhol KARIMOV")
    assert not w.db.watches(ADMIN)[0].paused


async def test_tugma_bilan_bron_va_poyezdda_yoq(world, day):
    """Avto-bronsiz avtobus qidiruvi: joy chiqqanda tugma bosiladi, kimga ekanini bot so'raydi. Poyezdda esa bot hech qachon band
    qilmaydi: profil biriktirilgan bo'lsa ham, saytdagi hisobga kirmaydi, faqat xabar va tayyor ma'lumot beradi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    w.db.save_person(ALI, Person(**AZIZ))
    malika = w.db.save_person(ALI, Person(**MALIKA))
    w.db.set_account("bus", "bron@example.com", "maxfiy1")
    w.db.add_watch(ALI, "toshkent", "boysun", ["train"], [d], person=malika.id)
    await watch(w, ALI, "termiz", "bus", d)
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1, 2]
    m = await tg.see(ALI, "POYEZDDA JOY CHIQDI")
    assert not any("Bron" in x for x in links(m)) and "📋 Yo'lovchi ma'lumoti" in links(m) and "band qilyapman" not in m["text"]
    sites.free[131144] = [3]
    m = await tg.see(ALI, "AVTOBUSDA JOY CHIQDI")
    assert "⚡️ Bron qilish" in links(m)
    await tg.press(ALI, "Bron qilish")
    await tg.see(ALI, "Kimning nomiga band qilay?")
    await tg.press(ALI, "KARIMOVA MALIKA")
    await tg.see(ALI, "nomiga band qilyapman")
    await tg.see(ALI, "JOY BAND QILINDI", 40)
    assert sites.log[0][1]["passengers"][0]["full_name"] == "KARIMOVA MALIKA" and len(sites.log) == 1
    await asyncio.sleep(2)
    assert "/api/v1/auth/login" not in sites.calls and all(kind == "bus" for kind, _ in sites.log)      # poyezd saytiga kirilmadi
    # poyezd qidiruvidagi eski "bron" tugmasi bosilsa ham, bot buni tushuntiradi
    await tg._push(callback_query={"id": "9", "from": tg._from(ALI), "chat_instance": "1", "data": "bk:list:1",
                                   "message": {k: v for k, v in tg.chats[ALI][max(tg.chats[ALI])].items() if k[0] != "_"}})
    await w.until(lambda: any(x == "answerCallbackQuery" and "Poyezdda avto-bron qo'shilish jarayonida" in str(v.get("text")) for x, v in tg.calls),
                  "poyezdda bron yo'qligi aytildi")


async def test_hisob_ishlamasa(world, day):
    """Parol almashgan: bot yopilib qolmaydi, egasiga aytadi va bir soat urinmaydi. Joy haqidagi xabar baribir keladi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    aziz = w.db.save_person(ALI, Person(**AZIZ))
    w.db.set_account("bus", "bron@example.com", "eski-parol")
    await watch(w, ALI, "termiz", "bus", d, aziz.id)
    m = await tg.see(ADMIN, "Avtobusda avto-bron vaqtincha to'xtadi", 40)      # oldindan kirib ko'rganda bilindi: hisob adminniki
    assert "bron hisobiga kirib bo'lmadi" in m["text"]
    logins = sites.calls.count("/api/v2/web/login")
    sites.free[131144] = [3]
    m = await tg.see(ALI, "AVTOBUSDA JOY CHIQDI")
    assert "band qilyapman" not in m["text"] and "⚡️ Bron qilish" not in links(m)
    await asyncio.sleep(2)
    assert sites.calls.count("/api/v2/web/login") == logins and not sites.log
    n = await tg.say(ADMIN, "/status")
    await tg.see(ADMIN, "Avtobus avto-broni: vaqtincha to'xtagan", after=n)


async def test_sayt_hisobdan_chiqarib_yuborsa(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    await w.start()
    await w.enter(ADMIN)
    aziz = w.db.save_person(ADMIN, Person(**AZIZ))
    w.db.set_account("bus", "bron@example.com", "maxfiy1")
    await watch(w, ADMIN, "termiz", "bus", d, aziz.id)
    await w.until(lambda: "/api/v2/web/login" in sites.calls, "oldindan kirib qo'ydi", 40)
    await asyncio.sleep(2)
    sites.kick = 1                                                   # sayt hisobdan chiqarib yuborgan (birinchi so'rovga 401): bot bir marta qayta kiradi
    sites.free[131144] = [3]
    await tg.see(ADMIN, "JOY BAND QILINDI", 60)
    assert sites.calls.count("/api/v2/web/login") == 2


async def test_captcha_chetlab_otilmaydi(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    sites.captcha = True
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    aziz = w.db.save_person(ALI, Person(**AZIZ))
    w.db.set_account("bus", "bron@example.com", "maxfiy1")
    await watch(w, ALI, "termiz", "bus", d, aziz.id)
    m = await tg.see(ADMIN, "Avtobusda avto-bron vaqtincha to'xtadi", 40)      # umumiy hisob: adminga aytiladi
    assert "odam ekanini tasdiqlash" in m["text"]
    assert sites.calls.count("/api/v2/web/login") == 1
    sites.free[131144] = [3]
    await tg.see(ALI, "AVTOBUSDA JOY CHIQDI")
    await asyncio.sleep(2)
    assert not sites.log and sites.calls.count("/api/v2/web/login") == 1       # qayta urinmadi, chetlab ham o'tmadi


async def test_kichik_serverda_kirish_eslab_qolinadi(world, day, monkeypatch):
    """Render rejimi: brauzer tez-tez yangilanadi, sahifalar yopiladi, lekin hisobga qayta-qayta kirilmaydi."""
    import sites as module
    monkeypatch.setattr(module, "FRESH_LIGHT", 4)
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    sites.bus_trip(day(3), 131145, 20, [])
    await w.start(LIGHT="1", MEMORY_MB="100000")
    await w.enter(ADMIN)
    aziz, malika = (w.db.save_person(ADMIN, Person(**x)) for x in (AZIZ, MALIKA))
    w.db.set_account("bus", "bron@example.com", "maxfiy1")
    w.db.add_watch(ADMIN, "toshkent", "termiz", ["bus"], [d], person=aziz.id)
    w.db.add_watch(ADMIN, "toshkent", "termiz", ["bus"], [day(3)], person=malika.id)
    await tg.say(ADMIN, "🔄 Hozir tekshirish")
    await w.until(lambda: "/api/v2/web/login" in sites.calls, "oldindan kirib qo'ydi", 60)
    await asyncio.sleep(5)
    sites.free[131144] = [3]
    await w.until(lambda: len(sites.log) == 1, "birinchisi band qilindi", 90)
    await asyncio.sleep(5)                                           # shu orada brauzer yangilanadi
    sites.free[131145] = [4]
    await w.until(lambda: len(sites.log) == 2, "ikkinchisi ham band qilindi", 90)
    assert sites.calls.count("/api/v2/web/login") == 1
