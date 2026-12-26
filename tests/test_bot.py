"""Botning asosiy yo'llari: kirish, qidiruv, signal, yo'lovchi ma'lumoti, savol, admin, jurnal va statistika."""
from __future__ import annotations

import asyncio
import io
import time

from conftest import ADMIN, ALI, VALI


def short(day: str) -> str:
    return "{2}.{1}".format(*day.split("-"))


async def search(tg, uid: int, mode: str, frm: str, dest: str, days: str) -> None:
    """Qidiruv oynasini oxirigacha to'ldiradi (birinchi savol ochiq turibdi)."""
    await tg.press(uid, mode)
    await tg.see(uid, "Qayerdan jo'naysiz?")
    await tg.say(uid, frm)
    if frm == "Toshkent" and "Avtobus" not in mode:           # poyezdda uchta: Toshkent, Shimoliy, Janubiy
        await tg.see(uid, "Topilganlar")
        await tg.press(uid, frm)
    await tg.see(uid, "Qayerga borasiz?")
    await tg.say(uid, dest)
    await tg.see(uid, "Qayerga: <b>")
    await tg.press(uid, "Davom etish")
    if "Avtobus" not in mode:
        await tg.see(uid, "Qaysi vagonlar?")
        await tg.press(uid, "Farqi yo'q, hammasi")
    await tg.see(uid, "Qaysi kunlar?")
    await tg.say(uid, days)
    await tg.see(uid, "kun)")
    await asyncio.sleep(0.3)
    await tg.press(uid, "Davom etish")


def kinds(db, uid: int, taps: bool = False) -> list[str]:
    """Shu odamning jurnaldagi harakatlari, eskisidan yangisiga. `taps`: har bir bosilgan tugma va yozilgan matn bilan birga."""
    return [e["kind"] for e in reversed(db.events(uid, limit=500)) if taps or e["kind"] not in ("tap", "text", "menu")]


async def test_kirish_va_poyezd_signali(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    # begona odam: parol ham, to'lov ham so'ralmaydi, tilni tanlab darhol qidiradi, admin xabar topadi
    await w.enter(ALI)
    assert any("Assalomu alaykum" in x for x in tg.texts(ALI, 5))
    note = await tg.see(ADMIN, "Yangi foydalanuvchi")
    assert note["_silent"]
    await search(tg, ALI, "Poyezd", "Toshkent", "Boysun", short(d))
    await tg.see(ALI, "Nechta joy kerak?")
    await tg.press(ALI, "1")
    m = await tg.see(ALI, "Yangi joy chiqsa, darhol yozaman")
    assert "saytga oldindan qo'shib qo'ying" in m["text"]               # poyezd: yo'lovchini saytga oldindan kiritish maslahati
    assert not any("JOY CHIQDI" in x for x in tg.texts(ALI, 20))

    began = time.monotonic()
    sites.places[f"{d}|129Ф"][0][2]["07"] = [5, 38]
    m = await tg.see(ALI, "POYEZDDA JOY CHIQDI")
    assert time.monotonic() - began < 6
    assert "129Ф" in m["text"] and "Plaskart: <b>2 ta" in m["text"] and "pastki 1" in m["text"] and "yon yuqori 1" in m["text"]
    assert "o'z hisobingiz bilan kiring" in m["text"]
    keys = tg.buttons(ALI)
    assert any("Joyni tanlash" in b for b in keys) and any("Yo'lovchi ma'lumoti" in b for b in keys)
    assert not any("Bron" in b or "To'lash" in b for b in keys)         # poyezdda bot o'zi band qilmaydi: avto-bron qo'shilish jarayonida

    sites.places[f"{d}|129Ф"][0][2]["07"] = []
    m = await tg.see(ALI, "Bu joyni boshqa odam oldi")
    assert "129Ф" in m["text"] and "da chiqdi" in m["text"] and "Plaskart 2" in m["text"]
    assert kinds(w.db, ALI)[:2] == ["join", "watch_add"] and "signal" in kinds(w.db, ALI)
    # jurnalda har bir qadam: bosilgan tugmalar va yozilgan matn ham
    said = [(e["kind"], e["detail"]) for e in reversed(w.db.events(ALI, limit=500))]
    for step in (("tap", "🇺🇿 O'zbekcha"), ("tap", "🚆 Poyezd"), ("text", "Toshkent"), ("text", "Boysun"), ("tap", "Farqi yo'q, hammasi"), ("tap", "1")):
        assert step in said, step


async def test_avtobus_signali_va_tayyor_turing(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    await w.start()
    await w.enter(ADMIN)
    await search(tg, ADMIN, "Avtobus", "Toshkent", "Termiz", short(d))
    await tg.see(ADMIN, "Nechta joy kerak?")
    await tg.press(ADMIN, "1")
    await tg.see(ADMIN, "Yangi joy chiqsa, darhol yozaman")
    sites.free[131144] = [13]
    m = await tg.see(ADMIN, "AVTOBUSDA JOY CHIQDI")
    assert "o'rin: 13" in m["text"] and "o'z emailingiz bilan kiring" in m["text"]
    await tg.press(ADMIN, "Ko'rdim")
    await w.until(lambda: "seen" in kinds(w.db, ADMIN), "«Ko'rdim» jurnalga tushdi")
    sites.free[131144] = []
    await tg.see(ADMIN, "Bu joyni boshqa odam oldi")


async def test_avto_bron_bolimi_va_bot_bepul(world):
    """Tarif, karta va Pro yo'q. «Avto-bron» bo'limi (eski «Tarif» tugmasi ham): avtobusda ishlaydi, poyezdda qo'shilish jarayonida."""
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    menu = [b["text"] for row in tg.chats[ALI][max(k for k, m in tg.chats[ALI].items() if (m.get("_kb") or {}).get("keyboard"))]["_kb"]["keyboard"]
            for b in row]
    assert "🤖 Avto-bron" in menu and not any("Tarif" in x for x in menu)
    for text in ("🤖 Avto-bron", "⭐️ Tarif", "/pro"):
        n = await tg.say(ALI, text)
        m = await tg.see(ALI, "Avtobusda ishlaydi", after=n)
        assert "Poyezdda: qo'shilish jarayonida" in m["text"] and "bepul" in m["text"] and "Pro" not in m["text"]
    assert w.db.reached("menu", "menu_auto") == 1
    # eski versiyadan qolgan tugmalar (tarif, chek) endi "eskirgan" deb javob beradi, xato bermaydi
    await tg._push(callback_query={"id": "1", "from": tg._from(ALI), "chat_instance": "1", "data": "pay:ok:1",
                                   "message": {k: v for k, v in tg.chats[ALI][max(tg.chats[ALI])].items() if k[0] != "_"}})
    await w.until(lambda: any(m == "answerCallbackQuery" and "eskirgan" in str(d.get("text")) for m, d in tg.calls), "eskirgan tugma")


async def test_yolovchi_malumotini_nusxalash(world, day, monkeypatch):
    """Odam o'z emaili bilan saytga kiradi, yo'lovchi ma'lumotini esa botdan bir bosishda nusxalaydi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    monkeypatch.setattr("watcher.TIDY", 1)
    monkeypatch.setattr("watcher.IDLE", 0.3)                    # sinovda qidiruv to'g'ridan-to'g'ri bazaga qo'shiladi
    sites.bus_trip(d, 7, 20, [])
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await tg.say(ALI, "👤 Yo'lovchilar")
    await tg.see(ALI, "Hali profil yo'q")
    await tg.press(ALI, "Yo'lovchi qo'shish")
    for ask, value in (("Familiyasini", "KARIMOV"), ("Ismini", "AZIZ")):
        await tg.see(ALI, ask)
        await tg.say(ALI, value)
    await tg.see(ALI, "Sharifini")
    await tg.press(ALI, "Sharifi yo'q")
    await tg.see(ALI, "Tug'ilgan sanasini")
    await tg.say(ALI, "15.06.1999")
    await tg.see(ALI, "Jinsini")
    await tg.press(ALI, "Erkak")
    await tg.see(ALI, "Qaysi hujjat")
    await tg.press(ALI, "Biometrik pasport")
    await tg.see(ALI, "Seriya va raqamini")
    await tg.say(ALI, "AB1234567")
    await tg.see(ALI, "Telefon raqamini")
    await tg.say(ALI, "90 123 45 67")
    await tg.see(ALI, "Talabami?")
    await tg.press(ALI, "Yo'q")
    await tg.see(ALI, "Tekshiring")
    await tg.press(ALI, "Saqlash")
    m = await tg.see(ALI, "KARIMOV A. saqlandi")
    assert "AB1234567" not in m["text"] and "AB•••4567" in m["text"]       # hujjat raqami ekranda to'liq turmaydi
    assert not any("AB1234567" in x or "90 123" in x for x in tg.texts(ALI, 40))   # yozilgani ham suhbatdan o'chirilgan

    # signal ostidagi tugma: avtobus saytining shakli tartibida, har bir qiymat alohida nusxalanadi
    w.db.add_watch(ALI, "toshkent", "termiz", ["bus"], [d])
    sites.free[7] = [4]
    await tg.see(ALI, "AVTOBUSDA JOY CHIQDI")
    await tg.press(ALI, "Yo'lovchi ma'lumoti")
    m = await tg.see(ALI, "Avtobus sayti uchun")
    for value in ("<code>KARIMOV AZIZ</code>", "<code>AB1234567</code>", "<code>15-06-1999</code>", "<code>+998901234567</code>"):
        assert value in m["text"], value
    assert "Poyezd sayti uchun" not in m["text"] and "daqiqadan keyin o'zi o'chadi" in m["text"]
    # profil kartasidan: ikkala sayt uchun ham
    n = await tg.say(ALI, "👤 Yo'lovchilar")
    await tg.see(ALI, "Profilni ochish uchun", after=n)
    await tg.press(ALI, "KARIMOV AZIZ")
    await w.until(lambda: any("Saytga oldindan" in b for b in tg.buttons(ALI)), "profil kartasi")
    await tg.press(ALI, "Yo'lovchi ma'lumoti")
    m = await tg.see(ALI, "Poyezd sayti uchun")
    assert "<code>15/06/1999</code>" in m["text"] and "Avtobus sayti uchun" in m["text"]
    did = kinds(w.db, ALI)
    assert "person_add" in did and did.count("copy") == 2
    # jurnalda ism va telefon bor (admin bog'lana olsin), hujjat raqami esa yo'q: profil to'ldirilayotganda yozilgan matn jurnalga tushmaydi
    everything = [e["detail"] or "" for e in w.db.events(limit=500)]
    assert "KARIMOV AZIZ, +998901234567" in everything and not any("AB1234567" in x or "15.06.1999" in x for x in everything)
    assert "👨 Erkak" in everything and "📘 Biometrik pasport" in everything
    # ko'rsatilgan ma'lumot muddati kelganda suhbatdan o'chadi
    shown = [k for k, x in tg.chats[ALI].items() if "<code>AB1234567</code>" in (x.get("text") or "")]
    assert len(shown) == 2
    w.db.c.execute("UPDATE wipe SET at=0")
    await w.until(lambda: not any(k in tg.chats[ALI] for k in shown), "nusxalash xabarlari o'chdi")


async def test_savol_va_javob(world):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await tg.say(ALI, "✍️ Adminga yozish")
    await tg.see(ALI, "Administratorga savol")
    await tg.say(ALI, "Bot pullikmi?")
    await tg.see(ALI, "Savolingiz yuborildi")
    await tg.see(ADMIN, "Bot pullikmi?")
    await tg.press(ADMIN, "Javob berish")
    await tg.see(ADMIN, "javobingizni yozing")
    await tg.say(ADMIN, "Yo'q, bepul")
    await tg.see(ALI, "Administrator javobi")
    await tg.see(ALI, "Yo'q, bepul")
    assert not w.db.questions()
    # ikkinchi savolga admin oddiy "reply" bilan javob beradi
    await tg.press(ALI, "Yana yozish")
    await asyncio.sleep(0.3)
    await tg.say(ALI, "Rahmat, tushundim")
    m = await tg.see(ADMIN, "Rahmat, tushundim")
    # javobsiz savol admin panelida turadi va qaytadan chiqarsa bo'ladi
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi")
    n = max(tg.chats[ADMIN])
    await tg.press(ADMIN, "Javobsiz savollar (1)")
    m = await tg.see(ADMIN, "Rahmat, tushundim", after=n)
    await tg.say(ADMIN, "Omad!", reply_to_message={k: v for k, v in m.items() if k[0] != "_"})
    await tg.see(ALI, "Omad!")
    assert not w.db.questions()
    did = kinds(w.db, ALI)
    assert did.count("ask") == 2 and did.count("answer") == 2
    assert [e["detail"] for e in w.db.events(ALI, ("text",))] == ["Rahmat, tushundim", "Bot pullikmi?", "/start"]     # nima deb yozgani ham jurnalda


async def test_admin_bloklash_va_qidirish(world, day):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    for uid in range(1000, 1030):                                # odam ko'p: ro'yxat sahifalanadi, ism bo'yicha qidirsa bo'ladi
        w.member(uid)
    await tg.say(ADMIN, "👑 Admin")
    m = await tg.see(ADMIN, "Admin bo'limi")
    assert "Foydalanuvchilar: <b>32</b>" in m["text"] and "Pro" not in m["text"] and "Karta" not in m["text"]
    assert "Avtobus bron hisobi ulanmagan" in m["text"] and not any("Narx" in b or "pullik" in b for b in tg.buttons(ADMIN))
    await tg.press(ADMIN, "Foydalanuvchilar")
    await tg.see(ADMIN, "Batafsil ko'rish")
    assert any("▶️" in b for b in tg.buttons(ADMIN)) and not any(f"Odam{ALI}" in b for b in tg.buttons(ADMIN))
    await tg.press(ADMIN, "Ism yoki ID bo'yicha qidirish")
    await tg.see(ADMIN, "ID raqamini yozing")
    await tg.say(ADMIN, f"@odam{ALI}")
    await w.until(lambda: any(f"Odam{ALI}" in b for b in tg.buttons(ADMIN)), "qidiruv natijasi")
    await tg.press(ADMIN, f"Odam{ALI}")
    m = await tg.see(ADMIN, "Oxirgi faollik")
    assert str(ALI) in m["text"] and "@odam200" in m["text"] and "Tarif" not in m["text"]
    await tg.press(ADMIN, "Bloklash")
    await tg.see(ALI, "Administrator sizni bloklagan")
    n = len(tg.chats[ALI])
    await tg.say(ALI, "🎫 Chipta qidirish")
    await asyncio.sleep(0.7)
    assert len(tg.chats[ALI]) == n + 1                          # bot javob bermadi
    await tg.press(ADMIN, "Blokdan chiqarish")
    await w.until(lambda: w.db.status(ALI) == "ok", "blokdan chiqdi")
    assert kinds(w.db, ALI)[-2:] == ["block", "unblock"]


async def test_kunlik_cheklov_va_admin(world, day):
    """Bir odam bir kunda 5 ta qidiruv ochadi, hisob har kuni yangilanadi. Admin buni hammaga yoki bitta odamga uzaytiradi, olib tashlaydi."""
    w, tg, sites = world, world.tg, world.sites
    sites.bus_trip(day(2), 1, 20, [])
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    assert w.db.left_today(ALI) == 5 and w.db.left_today(ADMIN) is None       # admin o'ziga cheklov qo'ymaydi
    for _ in range(4):
        w.db.count_opened(ALI)
    # beshinchisi ochiladi va shu yerning o'zida "bugun yana 0 ta" deb aytiladi; kunlar soni ham cheklangan
    await tg.say(ALI, "🎫 Chipta qidirish")
    await asyncio.sleep(0.5)
    await tg.press(ALI, "Avtobus")
    await tg.see(ALI, "Qayerdan jo'naysiz?")
    await tg.say(ALI, "Toshkent")
    await tg.see(ALI, "Qayerga borasiz?")
    await tg.say(ALI, "Termiz")
    await tg.see(ALI, "Qayerga: <b>")
    await tg.press(ALI, "Davom etish")
    await tg.see(ALI, "ko'pi bilan 7 kun")
    await tg.say(ALI, f"{short(day(2))}-{short(day(12))}")
    await tg.see(ALI, "Ko'pi bilan 7 kun kuzatish mumkin")
    await search_days(tg, ALI, short(day(2)))
    await tg.see(ALI, "Nechta joy kerak?")
    await tg.press(ALI, "1")
    await tg.see(ALI, "Bugun yana 0 ta qidiruv ochishingiz mumkin (kuniga 5 ta)")
    assert w.db.opened_today(ALI) == 5
    n = await tg.say(ALI, "🎫 Chipta qidirish")
    m = await tg.see(ALI, "Bugun 5 ta qidiruv ochdingiz", after=n)
    assert "Pro" not in m["text"] and tg.buttons(ALI) == ["✍️ Adminga yozish"]      # hech narsa sotilmaydi: ko'proq kerak bo'lsa, adminga yozadi
    # o'chirib, qayta ochish bilan cheklovni aylanib bo'lmaydi
    w.db.delete(w.db.watches(ALI)[0].id)
    n = await tg.say(ALI, "🎫 Chipta qidirish")
    await tg.see(ALI, "Bugun 5 ta qidiruv ochdingiz", after=n)
    assert kinds(w.db, ALI).count("watch_full") == 2

    # admin: shu odamning kartasidan uzaytiradi
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi")
    await tg.press(ADMIN, "Foydalanuvchilar")
    await w.until(lambda: any(f"Odam{ALI}" in b for b in tg.buttons(ADMIN)), "ro'yxat")
    await tg.press(ADMIN, f"Odam{ALI}")
    m = await tg.see(ADMIN, "Kunlik cheklov: kuniga 5 ta · bugun 5 ta ochdi")
    await tg.press(ADMIN, "Kunlik cheklov: hamma qatori")
    await w.until(lambda: w.db.daily_limit(ALI) == 10, "bitta odamga 10 ta")
    await tg.see(ADMIN, "Kunlik cheklov: kuniga 10 ta (alohida qo'yilgan)")
    assert w.db.left_today(ALI) == 5
    for want in (20, 50, 0):
        await tg.press(ADMIN, "🎚 Kunlik cheklov")
        await w.until(lambda: w.db.personal_limit(ALI) == want, f"cheklov {want}")
    assert w.db.left_today(ALI) is None                                       # cheksiz: cheklov shu odamdan olib tashlandi
    await tg.press(ADMIN, "🎚 Kunlik cheklov")
    await w.until(lambda: w.db.personal_limit(ALI) == -1 and w.db.left_today(ALI) == 0, "yana hamma qatori")
    await tg.press(ADMIN, "Bugungi hisobni nolga tushirish (5)")
    await w.until(lambda: w.db.left_today(ALI) == 5, "bugungi hisob nolga tushdi")
    assert kinds(w.db, ALI).count("limit") == 6
    # admin: hammaga birdan
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi")
    await tg.press(ADMIN, "Cheklovlar")
    await tg.see(ADMIN, "hisob har kuni yarim tunda")
    assert any("kunlik qidiruvlar: kuniga 5 ta" in b for b in tg.buttons(ADMIN)) and any("kunlar: 7 ta" in b for b in tg.buttons(ADMIN))
    await tg.press(ADMIN, "Bir odamga kunlik qidiruvlar")
    await w.until(lambda: any("kuniga 10 ta" in b for b in tg.buttons(ADMIN)), "hammaga 10 ta")
    w.db.conf.load()                                    # sinovning o'z ulanishi: sozlamani bazadan qayta o'qiydi
    assert '"daily": 10' in w.db.meta("settings") and w.db.left_today(ALI) == 10
    for _ in range(3):
        await tg.press(ADMIN, "Bir odamga kunlik qidiruvlar")
        await asyncio.sleep(0.3)
    await w.until(lambda: any("kunlik qidiruvlar: cheksiz" in b for b in tg.buttons(ADMIN)), "hammaga cheksiz")
    w.db.conf.load()
    assert w.db.left_today(ALI) is None
    await tg.press(ADMIN, "Tavsiya holatiga")
    await w.until(lambda: any("kuniga 5 ta" in b for b in tg.buttons(ADMIN)), "tavsiya qaytdi")
    w.db.conf.load()
    # hisob har kuni yangilanadi: kechagi ochilganlar bugunga o'tmaydi
    for _ in range(5):
        w.db.count_opened(ALI)
    assert w.db.left_today(ALI) == 0
    w.db.c.execute("UPDATE opened SET day='2000-01-01'")
    assert w.db.left_today(ALI) == 5
    n = await tg.say(ALI, "🎫 Chipta qidirish")
    await tg.see(ALI, "Nimada borasiz?", after=n)


async def search_days(tg, uid: int, days: str) -> None:
    """Kunlar so'ralgan joyda: kunni yozadi va davom etadi."""
    await tg.say(uid, days)
    await tg.see(uid, "kun)")
    await asyncio.sleep(0.3)
    await tg.press(uid, "Davom etish")


async def test_kop_odamga_signal_bir_vaqtda(world, day, monkeypatch):
    """Bitta reysni ko'p odam kutsa, xabar hammaga birdan ketadi: Telegram sekin javob bersa ham, oxirgi odam uzoq kutib qolmaydi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    monkeypatch.setattr("watcher.IDLE", 0.3)
    sites.bus_trip(d, 9, 20, [])
    await w.start()
    await w.enter(ADMIN)
    crowd = list(range(1000, 1040))
    for uid in crowd:
        w.member(uid)
        w.db.add_watch(uid, "toshkent", "termiz", ["bus"], [d])
    await w.until(lambda: sites.calls.count("/api/api-trips") >= 2, "yangi qidiruvlar tekshirildi")
    await asyncio.sleep(1.5)
    assert sites.calls.count("/api/api-trips") < 12               # 40 kishi bitta yo'nalishni kutsa ham, saytga bitta so'rov ketadi
    tg.slow = 0.3                                                 # birin-ketin yuborilsa, 40 ta xabar 12 soniya olardi
    began = time.monotonic()
    sites.free[9] = [3, 4]
    await w.until(lambda: all(any("JOY CHIQDI" in x for x in tg.texts(uid, 3)) for uid in crowd), "hammaga signal", 20)
    assert time.monotonic() - began < 7
    tg.slow = 0
    assert all(sum("JOY CHIQDI" in x for x in tg.texts(uid, 9)) == 1 for uid in crowd)      # hech kimga ikki marta ketmadi
    assert w.db.tally(w.db.days(1)[0]["day"])["signal"] == len(crowd)


async def test_jurnal_va_statistika(world, day):
    """Admin kim, qachon, nima qilganini ko'radi: umumiy jurnal, bitta odamniki, Excel va to'liq statistika."""
    from openpyxl import load_workbook

    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 5, 20, [])
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await search(tg, ALI, "Avtobus", "Toshkent", "Termiz", short(d))
    await tg.see(ALI, "Nechta joy kerak?")
    await tg.press(ALI, "2")
    await tg.see(ALI, "Yangi joy chiqsa, darhol yozaman")
    sites.free[5] = [1, 2, 3]
    await tg.see(ALI, "AVTOBUSDA JOY CHIQDI")
    await tg.say(ALI, "📋 Kuzatuvlarim")
    await tg.say(ALI, "🔄 Hozir tekshirish")
    await tg.see(ALI, "3 ta joy")
    await tg.press(ALI, "Chipta oldim")
    await tg.see(ALI, "Oq yo'l")
    n = await tg.say(VALI, "/start")
    await tg.see(VALI, "Choose your language", after=n)
    await tg.press(VALI, "Русский")
    await tg.see(VALI, "Здравствуйте", after=n)

    await tg.say(ADMIN, "👑 Admin")
    m = await tg.see(ADMIN, "Admin bo'limi")
    assert "Bugungi signallar: <b>1</b>" in m["text"]
    await tg.press(ADMIN, "Jurnal")
    m = await tg.see(ADMIN, "kim, qachon, nima qildi")
    assert "Botga qo'shildi: 🇷🇺 Русский" in m["text"] and f"Odam{VALI}" in m["text"] and "Tugmani bosdi: 🇷🇺 Русский" in m["text"]
    last = lambda: tg.texts(ADMIN, 1)[0]

    async def tab(name: str, *parts: str, without: str = "") -> str:
        """Jurnalning bitta bo'limini ochadi va unda shu yozuvlar borligini tekshiradi."""
        await tg.press(ADMIN, name)
        await w.until(lambda: all(x in last() for x in parts) and (not without or without not in last()), f"{name}: {parts}")
        return last()

    text = await tab("Signallar", "Signal oldi: 🚌 Toshkent → Termiz", "3 joy", "«Chipta oldim» ni bosdi", f"Odam{ALI}", without="Qidiruv ochdi")
    assert text.index("«Chipta oldim»") < text.index("Signal oldi")                          # oxirgisi tepada
    await tab("Qidiruvlar", "Qidiruv ochdi: 🚌 Toshkent → Termiz", "kamida 2 ta joy", "Hozir tekshirdi", without="Signal oldi")
    await tab("Odamlar", "Botga qo'shildi: 🇷🇺 Русский", "Botga qo'shildi: 🇺🇿 O'zbekcha", "Tilni almashtirdi", without="Qidiruv ochdi")
    await tab("Tugmalar", "Menyu: 📋 Kuzatuvlarim", "Menyu: 🔄 Hozir tekshirish", "Tugmani bosdi: ✅ Chipta oldim", "Yozdi: Termiz",
              "Tugmani bosdi: 2", without="Signal oldi")
    await tab("Hammasi", "Botga qo'shildi: 🇷🇺 Русский")
    # bitta odamning kartasi va jurnali
    await tg.press(ADMIN, "Orqaga")
    await tg.see(ADMIN, "Admin bo'limi")
    await tg.press(ADMIN, "Foydalanuvchilar")
    await w.until(lambda: any(f"Odam{ALI}" in b for b in tg.buttons(ADMIN)), "ro'yxat")
    await tg.press(ADMIN, f"Odam{ALI}")
    m = await tg.see(ADMIN, "Oxirgi faollik")
    for part in ("Ochgan qidiruvlari: 1", "Olgan signallari: 1", "«Chipta oldim»: 1", "Tekshiruvlar: 1", "Til: 🇺🇿", "⏸ 🚌 Toshkent → Termiz",
                 "Kunlik cheklov: kuniga 5 ta · bugun 1 ta ochdi", "Bronlari: 0 ta"):
        assert part in m["text"], part
    await tg.press(ADMIN, "Nima qilgani")
    await w.until(lambda: "Jurnal</b>: " in tg.texts(ADMIN, 1)[0], "odamning jurnali")
    assert f"Odam{VALI}" not in last() and "Русский" not in last()
    await tab("Qidiruvlar", "Qidiruv ochdi: 🚌 Toshkent → Termiz")
    await tab("Odamlar", "Botga qo'shildi: 🇺🇿")
    # statistika
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi")
    await tg.press(ADMIN, "Statistika")
    await w.until(lambda: "Eng ko'p qidirilgan" in tg.texts(ADMIN, 1)[0], "statistika")
    text = tg.texts(ADMIN, 1)[0]
    for part in ("Foydalanuvchilar</b>: 3", "Yangi: +3 · +3 · +3", "Ochilgan: 1 · 1 · 1", "Yuborilgan: 1 · 1 · 1", "«Chipta oldim»: 1 · 1 · 1",
                 "🇺🇿 2 · 🇷🇺 1", "to'xtatilgan: 1", f"Odam{ALI}</a>", "1. Toshkent → Termiz (1)", "Band qilingan: 0 · 0 · 0",
                 "Kunlik cheklovga yetganlar: 0 · 0 · 0"):
        assert part in text, part
    # jurnal Excel faylida
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi")
    await tg.press(ADMIN, "Jurnal")
    await asyncio.sleep(0.3)
    await tg.press(ADMIN, "Excel")
    m = await tg.see(ADMIN, "Jurnal va kunlik statistika")
    book = load_workbook(io.BytesIO(tg.files[m["document"]["file_name"]]))
    assert book.sheetnames == ["Jurnal", "Kunlik statistika"]
    rows = list(book["Jurnal"].iter_rows(values_only=True))
    assert rows[0][:6] == ("Vaqt", "Foydalanuvchi ID", "Ism", "Username", "Telefon (profildan)", "Harakat")
    acts = {(r[1], r[5]) for r in rows[1:]}
    assert {(ALI, "qidiruv ochdi"), (ALI, "signal oldi"), (ALI, "«Chipta oldim» ni bosdi"), (VALI, "botga qo'shildi")} <= acts
    assert any(r[5] == "menyu" and r[6] == "📋 Kuzatuvlarim" for r in rows) and (ALI, "tugmani bosdi") in acts and (ALI, "yozdi") in acts
    daily = list(book["Kunlik statistika"].iter_rows(values_only=True))
    assert daily[1][daily[0].index("Signal oldi")] == 1 and daily[1][daily[0].index("Botga qo'shildi")] == 2
    # jurnal server qayta yonganda ham yo'qolmaydi (qadalgan nusxadan tiklanadi)
    before = w.db.events_total()
    await w.stop()
    await w.start(fresh=True)
    assert w.db.events_total() >= before and "signal" in kinds(w.db, ALI)


async def test_ketma_ket_tekshirish_navbatni_toldirmaydi(world, day):
    w, tg, sites = world, world.tg, world.sites
    sites.bus_trip(day(2), 1, 20, [])
    sites.delay = 1.5
    await w.start()
    await w.enter(ADMIN)
    w.db.add_watch(ADMIN, "toshkent", "termiz", ["bus"], [day(2)])
    for _ in range(5):
        await tg.say(ADMIN, "🔄 Hozir tekshirish")
    await tg.see(ADMIN, "Oldingi tekshiruv hali tugamadi")
    await tg.see(ADMIN, "joy yo'q", 30)
    assert sites.calls.count("/api/api-trips") <= 3


async def test_til_almashganda_qidiruv_davom_etadi(world):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await tg.press(ADMIN, "Poyezd")
    await tg.see(ADMIN, "Qayerdan jo'naysiz?")
    n = await tg.say(ADMIN, "🌐 Til")
    await tg.see(ADMIN, "Choose your language", after=n)
    await tg.press(ADMIN, "Русский")
    await tg.see(ADMIN, "Откуда поедете?", after=n)
    m = await tg.see(ADMIN, "Готово!", after=n)                 # til almashgani haqidagi xabar: ichida to'ldirilmagan {joy} qolmagan
    assert "{" not in m["text"]
    # boshqa bo'lim ochilsa, yarmida qolgan savol suhbatdan olinadi
    await tg.say(ADMIN, "📖 Инструкция")
    await tg.see(ADMIN, "Три шага")
    assert not any("Откуда поедете?" in x for x in tg.texts(ADMIN, 50))
    for page in ("Поиск билета", "Когда пришёл сигнал", "Данные пассажира", "Студентам", "Автобронь", "Вопросы"):
        await tg.press(ADMIN, page)
        await asyncio.sleep(0.2)
        assert "Pro" not in tg.texts(ADMIN, 1)[0] and "Тариф" not in tg.texts(ADMIN, 1)[0]
        await tg.press(ADMIN, "Назад")
        await asyncio.sleep(0.2)
    await tg.see(ADMIN, "Три шага")
