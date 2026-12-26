"""Pro: yo'lovchi profili, hisob ulash, joyni avtomatik band qilish, to'lovni kuzatish."""
from __future__ import annotations

import asyncio
import re
import time

import texts
from conftest import ADMIN, ALI, VALI
from people import Person
from test_bot import search, short

AZIZ = dict(last="KARIMOV", first="AZIZ", mid="ANVAR O'G'LI", birth="1999-06-15", sex="M", kind="pass", doc="AB1234567", phone="+998901234567")
MALIKA = dict(last="KARIMOVA", first="MALIKA", mid="", birth="2005-03-31", sex="F", kind="id", doc="AD7654321", phone="+998907654321",
              student=True, pinfl="43103055550017")


DONE = "ORDER_COMPLETED_SUCCESSFULLY"                                # sayt chiptani tayyorladi
BANK = "https://acq-invoice.hamkor.example/?inv_type=4&key="          # Hamkorbank sahifasi: kaliti bor odam uni kirmasdan ochadi


async def connect(tg, mode: str, login: str, password: str, good: bool = True) -> None:
    """Admin umumiy bron hisobini panelda ulaydi."""
    n = await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi", after=n)
    await tg.press(ADMIN, "Bron hisoblari")
    await tg.see(ADMIN, "Hamma foydalanuvchining joyi shu ikki hisobdan", after=n)
    await tg.press(ADMIN, f"{mode} hisobi")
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


async def ready(w, uid: int, day: str, person: dict) -> None:
    """Pro foydalanuvchi: yo'lovchisi va qidiruvi bor, joy chiqishini kutyapti."""
    await w.enter(uid)
    await w.pro(uid)
    await watch(w, uid, "boysun", "train", day, w.db.save_person(uid, Person(**person)).id)


async def watch(w, uid: int, dest: str, mode: str, day: str, person: int = 0):
    """Kuzatuvni bazaga yozib, uni birinchi marta tekshirtiradi (shundan keyin fonda davom etadi)."""
    made = w.db.add_watch(uid, "toshkent", dest, [mode], [day], person=person)
    n = await w.tg.say(uid, "🔄 Hozir tekshirish")
    m = await w.tg.see(uid, "Toshkent → ", after=n)
    await w.until(lambda: m.get("_kb") and "joy yo'q" in m["text"], "birinchi tekshiruv tugadi", 40)
    await asyncio.sleep(1)
    return made


async def test_profil_ochish_va_poyezdni_avtomatik_band_qilish(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []}), ("Kupe", 310000, {"01": [4]})])
    await w.start()
    await w.enter(ADMIN)
    # umumiy hisob: avval noto'g'ri parol, keyin to'g'risi
    await connect(tg, "Poyezd", "bron@example.com", "xato", good=False)
    assert not w.db.account("train")
    await connect(tg, "Poyezd", "bron@example.com", "maxfiy1")
    assert w.db.account("train") == ("bron@example.com", "maxfiy1")
    await w.enter(ALI)
    # oddiy tarifda yo'lovchilar bo'limi yopiq
    await tg.say(ALI, "👤 Yo'lovchilar")
    await tg.see(ALI, "Bu Pro tarifda ishlaydi")
    await w.pro(ALI)

    # profil: yozilganlar suhbatdan o'chib boradi, xatolar tushuntiriladi
    await tg.say(ALI, "👤 Yo'lovchilar")
    await tg.see(ALI, "Hali profil yo'q")
    await tg.press(ALI, "Yo'lovchi qo'shish")
    await tg.see(ALI, "Familiyasini")
    await tg.say(ALI, "Каримов")
    await tg.see(ALI, "Lotin harflarida yozing")
    typed = [await tg.say(ALI, "karimov")]
    await tg.see(ALI, "Ismini</b> yozing")
    typed.append(await tg.say(ALI, "Aziz"))
    await tg.see(ALI, "Sharifini")
    typed.append(await tg.say(ALI, "Anvar o‘g‘li"))
    await tg.see(ALI, "Tug'ilgan sanasini")
    typed.append(await tg.say(ALI, "15.06.1999"))
    await tg.see(ALI, "Jinsini")
    await tg.press(ALI, "Erkak")
    await tg.see(ALI, "Qaysi hujjat")
    await tg.press(ALI, "Biometrik pasport")
    await tg.see(ALI, "Seriya va raqamini")
    typed.append(await tg.say(ALI, "ab 1234567"))
    await tg.see(ALI, "Telefon raqamini")
    typed.append(await tg.say(ALI, "90 123 45 67"))
    await tg.see(ALI, "Talabami?")
    await tg.press(ALI, "Yo'q")
    await tg.see(ALI, "hammasi hujjatdagidek bo'lishi shart")
    await tg.press(ALI, "Saqlash")
    card = await tg.see(ALI, "KARIMOV A. saqlandi")
    assert "AB1234567" not in card["text"], "hujjat raqami yulduzchalanmagan"
    assert not [n for n in typed if n in tg.chats[ALI]], "pasport ma'lumoti suhbatda qolib ketdi"
    p = w.db.people(ALI)[0]
    assert (p.last, p.first, p.mid, p.birth, p.sex, p.kind, p.doc, p.phone) == (
        "KARIMOV", "AZIZ", "ANVAR O'G'LI", "1999-06-15", "M", "pass", "AB1234567", "+998901234567")
    raw = w.db.c.execute("SELECT data FROM people").fetchone()["data"]
    assert "KARIMOV" not in raw and "AB1234567" not in raw

    # profilga kirib, shu odam uchun qidiruv: faqat pastki joy
    await tg.press(ALI, "Orqaga")
    await tg.see(ALI, "Bron shu odamlarning nomiga")
    assert not any("hisob" in x for x in tg.buttons(ALI)), "foydalanuvchidan temir yo'l hisobi so'raldi"
    await tg.press(ALI, "KARIMOV AZIZ")
    await tg.see(ALI, "🪪 Pasport")
    await tg.press(ALI, "Shu odamga chipta qidirish")
    await asyncio.sleep(0.5)
    assert sum("Nimada borasiz?" in x for x in tg.texts(ALI, 50)) == 1, "eski savol suhbatda qolib ketdi"
    await tg.press(ALI, "Poyezd")
    await tg.see(ALI, "Qayerdan jo'naysiz?")
    await tg.say(ALI, "Toshkent")
    await tg.see(ALI, "Topilganlar")
    await tg.press(ALI, "Toshkent")
    await tg.see(ALI, "Qayerga borasiz?")
    await tg.say(ALI, "Boysun")
    await tg.see(ALI, "Qayerga: <b>Boysun")
    await tg.press(ALI, "Davom etish")
    await tg.see(ALI, "Qaysi vagonlar?")
    await tg.press(ALI, "Plaskart")
    await asyncio.sleep(0.2)
    await tg.press(ALI, "⬇️ pastki")
    await tg.see(ALI, "💺 Joy: pastki")
    await tg.press(ALI, "Davom etish")
    await tg.see(ALI, "Qaysi kunlar?")
    await tg.say(ALI, short(d))
    await tg.see(ALI, "kun)")
    await asyncio.sleep(0.3)
    await tg.press(ALI, "Davom etish")
    await tg.see(ALI, "Kimga bron qilay?")
    assert any(b.startswith("✅ 👤 KARIMOV") for b in tg.buttons(ALI)), "ichida turgan profil belgilanmagan"
    await tg.press(ALI, "Davom etish")
    m = await tg.see(ALI, "darhol KARIMOV")
    assert "Avto-bron" in m["text"]
    assert not sites.log

    # yuqori joy chiqdi: bizga to'g'ri kelmaydi. Keyin pastkisi chiqdi: darhol band qilinadi
    cars = sites.places[f"{d}|129Ф"][0][2]
    cars["07"] = [6]
    await asyncio.sleep(2.5)
    assert not sites.log and not any("JOY CHIQDI" in x for x in tg.texts(ALI, 20))
    began = time.monotonic()
    cars["07"] = [6, 25]
    m = await tg.see(ALI, "JOY BAND QILINDI", 40)
    print(f"band qilishga {time.monotonic() - began:.1f} soniya")
    kind, body = sites.log[0]
    assert kind == "train" and len(sites.log) == 1
    assert body == {"trainNumber": "129Ф", "carNumber": "07", "seatsRange": "25-25", "fullName": "KARIMOV AZIZ ANVAR O'G'LI",
                    "birthday": "15/06/1999", "gender": "M", "documentType": "ПУ", "documentId": "AB1234567", "referenceDocument": ""}
    assert "07-vagon, 25-joy (pastki), Plaskart" in m["text"] and "202 920" in m["text"] and "KARIMOV AZIZ" in m["text"]
    assert "10 daqiqa" in m["text"] and texts.clock(w.db.booking(1)["until"] - 90) in m["text"]      # saytda 11:40, to'lash 1,5 daqiqa oldin yopiladi
    assert w.db.watches(ALI)[0].paused, "band qilingandan keyin qidiruv to'xtashi kerak"
    # to'lash tugmasi bitta va o'sha xabarning o'ziga qo'shiladi: bank sahifasini saytga kirmagan odam ham ochadi
    m = await tg.see(ALI, "bank sahifasi ochiladi. Kartangiz raqami va muddatini o'zingiz yozing", 30)
    assert "JOY BAND QILINDI" in m["text"] and "tayyorlayapman" not in m["text"]
    assert links(m) == {"💳 To'lash": BANK + "S1", "✅ To'ladim": "", "🔁 Kartam o'tmadi": "", "✖️ Bekor qilish": ""}
    b = w.db.booking(1)
    assert (b["pay_id"], b["url"], b["page"], b["bank"], b["state"]) == ("UO1_PAYMENT", BANK + "S1", "Korporativ", "S1", "held")
    await asyncio.sleep(2)
    assert len(sites.log) == 1, "ikkinchi marta band qilib yubordi"
    assert not any("JOY CHIQDI" in x or "boshqa odam oldi" in x for x in tg.texts(ALI, 30)), "ortiqcha xabar qoldi"

    # hali to'lanmagan. Keyin bankda to'landi, lekin sayt buni bilmaydi: odam saytga kirmagan, uning o'rniga bankdan bot so'rattiradi
    await tg.press(ALI, "To'ladim")
    await tg.see(ALI, "Sayt to'lovni hali ko'rsatmayapti", 40)
    assert w.db.booking(1)["state"] == "held" and sites.orders["UO1"]["state"] != DONE
    sites.paid_at_bank, sites.older = {"S1"}, 4                        # hisobda keyinroq olingan yana 4 ta chipta bor
    await tg.press(ALI, "To'ladim")
    m = await tg.see(ALI, "Chipta olindi!", 30)
    assert m["document"]["file_name"] == "chipta_UO1.pdf" and tg.files["chipta_UO1.pdf"] == b"%PDF-1.4 UO1" and "UO1" in m["caption"]
    assert w.db.booking(1)["state"] == "paid"
    await w.until(lambda: not links(tg.chats[ALI][w.db.booking(1)["msg_id"]]), "to'langach, to'lash tugmasi yo'qoldi")
    assert sites.calls.count("/api/v1/auth/login") == 2, "hisobga ortiqcha kirildi"       # noto'g'ri parol va to'g'risi


async def test_bitta_hisob_navbat_bilan(world, day):
    """Sayt bitta hisobda bir vaqtda bitta to'lanmagan bronga ruxsat beradi. Ikkinchi odam navbatda turadi, lekin joy haqida darhol biladi.
    Har kimning o'z yo'lovchisi, o'z buyurtmasi, o'z to'lov sahifasi va o'z chiptasi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    w.db.set_account("train", "bron@example.com", "maxfiy1")
    folk = {ALI: AZIZ, VALI: MALIKA}
    for uid, data in folk.items():
        await ready(w, uid, d, data)
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1, 3]
    a = await w.until(lambda: next((b for b in w.db.held() if b["url"]), None), "birinchi bron", 60)
    one, two = a["user_id"], next(x for x in folk if x != a["user_id"])
    m = await tg.see(one, "bank sahifasi ochiladi", 30)
    assert folk[one]["first"] in m["text"] and links(m)["💳 To'lash"] == BANK + a["bank"] and sites.chosen[a["bank"]] == a["order_id"] == "UO1"
    m = await tg.see(two, "Avto-bron hozir band", 30)
    assert "POYEZDDA JOY CHIQDI" in m["text"] and "/uz/pages/controller?" in links(m)["🎫 Joyni tanlash"]
    assert any(texts.clock(a["until"] + 60 * n) in m["text"] for n in range(-1, 3))      # birinchisi hali band qilinayotganda aytilgan bo'lishi mumkin
    await tg.press(two, "Bron qilish")                               # tugma ham saytga bekorga bormaydi
    await w.until(lambda: any("hozir boshqa bron to'lovni kutyapti" in str(x.get("text")) for m, x in tg.calls if m == "answerCallbackQuery"), "sababi aytildi")
    # birovning bronini hech kim boshqara olmaydi
    await tg._push(callback_query={"id": "x", "from": tg._from(two), "chat_instance": "1", "data": f"hb:foreign:{a['id']}", "message": {
        k: v for k, v in m.items() if k[0] != "_"}})
    await w.until(lambda: any("o'chirilgan" in str(x.get("text")) for m, x in tg.calls if m == "answerCallbackQuery"), "rad etildi")
    await asyncio.sleep(2)
    assert len(sites.log) == 1 and w.db.booking(a["id"])["page"] == "Korporativ"

    # birinchisi bankda to'ladi, lekin "o'tmadi" deb boshqa sahifa so'radi: ikki marta to'lamasin, chiptasi yuboriladi
    sites.paid_at_bank = {a["bank"]}
    await tg.press(one, "Kartam o'tmadi")
    await tg.see(one, "Karta o'tmadimi?")
    await tg.press(one, "Visa / Mastercard uchun sahifa")
    m = await tg.see(one, "Chipta olindi!", 40)
    assert m["document"]["file_name"] == "chipta_UO1.pdf" and sites.orders["UO1"]["type"] == "HamkorbankWebView"
    # hisob bo'shadi, joy hali turibdi: navbatdagi odamga o'zi band qilinadi
    m = await tg.see(two, "bank sahifasi ochiladi", 60)
    b = w.db.held()[0]
    assert (b["user_id"], b["order_id"]) == (two, "UO2") and folk[two]["first"] in m["text"] and links(m)["💳 To'lash"] == BANK + b["bank"]
    assert [x["fullName"].split()[1] for _, x in sites.log] == [folk[one]["first"], folk[two]["first"]]
    assert not any("Avto-bron hozir band" in x for x in tg.texts(two, 30)), "eskirgan signal qolib ketdi"

    # ikkinchisi to'ladi, lekin botga qaytmadi: muddat tugashidan oldin bot bankdan o'zi so'raydi, chipta faqat unga boradi
    w.db.set_booking(b["id"], until=time.time() + 265)
    m = await tg.see(two, "To'lashga 3 daqiqa qoldi", 40)
    assert links(m)["💳 To'lash"] == BANK + b["bank"]
    sites.paid_at_bank.add(b["bank"])
    w.db.set_booking(b["id"], until=time.time() + 85)
    m = await tg.see(two, "Chipta olindi!", 60)
    assert "UO2" in m["caption"] and m["document"]["file_name"] == "chipta_UO2.pdf" and not open_links(tg, two)
    assert sum("Chipta olindi" in x for x in tg.texts(one, 30)) == 1 and not any("To'lashga" in x for x in tg.texts(one, 30))
    assert sites.calls.count("/api/v1/auth/login") == 1


async def test_bronni_bekor_qilish(world, day):
    """Odam fikridan qaytdi: hisob 12 daqiqa band turmaydi, joy navbatdagi odamga darrov band qilinadi. To'langan joy esa bo'shatilmaydi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    w.db.set_account("train", "bron@example.com", "maxfiy1")
    for uid, data in {ALI: AZIZ, VALI: MALIKA}.items():
        await ready(w, uid, d, data)
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1, 3]
    a = await w.until(lambda: next((b for b in w.db.held() if b["url"]), None), "birinchi bron", 60)
    one, two = a["user_id"], ALI + VALI - a["user_id"]
    await tg.see(one, "bank sahifasi ochiladi", 30)
    await tg.see(two, "Avto-bron hozir band", 30)

    await tg.press(one, "Bekor qilish")                              # adashib bosdi
    await tg.see(one, "Bron bekor qilinsinmi?")
    await tg.press(one, "Yo'q, joy qolsin")
    await w.until(lambda: not any("Bron bekor qilinsinmi?" in x for x in tg.texts(one, 9)), "savol o'chdi")
    sites.broken = True                                              # to'langan-to'lanmagani noma'lum: tegmaymiz
    await tg.press(one, "Bekor qilish")
    await tg.see(one, "Bron bekor qilinsinmi?")
    await tg.press(one, "Ha, bekor qilinsin")
    await tg.see(one, "Sayt hozir bekor qilmadi", 40)
    assert w.db.booking(a["id"])["state"] == "held" and "/api/v3/universal-orders/cancel" not in sites.calls
    sites.broken = False
    await tg.press(one, "Bekor qilish")
    m = await tg.see(one, "Bron bekor qilindi", 40)
    assert "endi to'lamang" in m["text"] and "davom ettirish" in str(m["_kb"])
    assert sites.orders["UO1"]["state"] == "RESERVATION_CANCELLED" and w.db.booking(a["id"])["state"] == "ended"
    assert not open_links(tg, one), "to'lash tugmasi qolib ketdi"

    m = await tg.see(two, "bank sahifasi ochiladi", 60)               # navbatdagi odam
    b = w.db.held()[0]
    assert (b["user_id"], b["order_id"]) == (two, "UO2")
    sites.paid_at_bank = {b["bank"]}                                 # to'lab bo'lib, "bekor qilish" ni bosdi
    await tg.press(two, "Bekor qilish")
    await tg.see(two, "Bron bekor qilinsinmi?")
    await tg.press(two, "Ha, bekor qilinsin")
    m = await tg.see(two, "Chipta olindi!", 60)
    assert m["document"]["file_name"] == "chipta_UO2.pdf" and sites.orders["UO2"]["state"] == DONE
    assert sites.calls.count("/api/v3/universal-orders/cancel") == 1


async def test_hisobda_begona_bron_tursa(world, day, monkeypatch):
    """Admin saytda o'zi joy band qilib qo'ygan: sayt botga ruxsat bermaydi. Bir marta aytamiz, hisob bo'shashi bilan o'zi band qilinadi."""
    import booking
    monkeypatch.setattr(booking, "FULL_WAIT", 2)
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    sites.orders["UO0"] = {"state": "RESERVATION_PROCESSING"}
    await w.start()
    await w.enter(ADMIN)
    w.db.set_account("train", "bron@example.com", "maxfiy1")
    await ready(w, ALI, d, AZIZ)
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1]
    m = await tg.see(ALI, "umumiy hisobda to'lanmagan boshqa bron turibdi", 40)
    assert "/uz/pages/controller?" in links(m)["🎫 Joyni tanlash"]
    refused = lambda: sites.calls.count("/api/v3/universal-orders/reserve")
    await w.until(lambda: refused() >= 3, "yana urinib ko'rdi", 60)
    assert sum("umumiy hisobda to'lanmagan" in x for x in tg.texts(ALI, 50)) == 1 and not sites.log
    del sites.orders["UO0"]
    await tg.see(ALI, "JOY BAND QILINDI", 60)
    assert len(sites.log) == 1


async def test_karta_otmasa_boshqa_bank_sahifasi(world, day):
    """Karta turi oldindan so'ralmaydi. Karta o'tmasa, odam boshqa sahifa oladi, joy esa qayta band qilinmaydi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    w.db.set_account("train", "bron@example.com", "maxfiy1")
    await ready(w, ALI, d, AZIZ)
    sites.foreign = ["OctoBankFC", "StripeIntegration"]
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1]
    first = await tg.see(ALI, "bank sahifasi ochiladi", 60)
    await tg.press(ALI, "Kartam o'tmadi")
    m = await tg.see(ALI, "Bu sahifa <b>Uzcard va Humo</b> kartalari uchun")
    assert links(m) == {"💳 To'lash": BANK + "S1", "💳 Visa / Mastercard uchun sahifa": "", "✍️ Adminga yozish": ""}
    assert len(sites.chosen) == 1, "odam so'ramasdan usul almashib ketdi"

    await tg.press(ALI, "Visa / Mastercard uchun sahifa")
    m = await tg.see(ALI, "<b>Visa va Mastercard</b> uchun sahifa tayyor", 40)
    octo = "https://pay.octo.example/pay/UO1"
    assert links(m) == {"💳 To'lash": octo, "✅ To'ladim": "", "🔁 Kartam o'tmadi": "", "✖️ Bekor qilish": ""}
    assert links(first)["💳 To'lash"] == octo, "birinchi xabardagi tugma eski sahifada qoldi"
    b = w.db.booking(1)
    assert (b["url"], b["page"], b["bank"]) == (octo, "Korporativ,Xalqaro", "")

    # bu ham o'tmadi: yana bir bank, keyin yana Uzcard/Humo sahifasi
    await tg.press(ALI, "Kartam o'tmadi")
    await tg.see(ALI, "Bu sahifa <b>Visa va Mastercard</b> kartalari uchun")
    await tg.press(ALI, "Boshqa bank sahifasi")
    await w.until(lambda: w.db.booking(1)["page"].endswith("Trainhub"), "yana bir bank sahifasi", 40)
    assert w.db.booking(1)["url"].startswith("https://buy.trainhub.example/pages/stripe-web-payment/7/UO1/")
    await asyncio.sleep(0.5)
    n = max(tg.chats[ALI])
    await tg.press(ALI, "Kartam o'tmadi")
    await tg.see(ALI, "Bu sahifa <b>Visa va Mastercard</b> kartalari uchun", after=n)
    await tg.press(ALI, "Uzcard / Humo uchun sahifa")
    m = await tg.see(ALI, "<b>Uzcard va Humo</b> uchun sahifa tayyor", 40)
    b = w.db.booking(1)
    assert links(m)["💳 To'lash"] == links(first)["💳 To'lash"] == b["url"] == BANK + b["bank"]
    assert (b["page"], sites.chosen[b["bank"]]) == ("Xalqaro,Trainhub,Korporativ", "UO1") and len(sites.log) == 1
    assert not any("tayyorlayapman" in x or "so'rayapman, bir daqiqacha" in x for x in tg.texts(ALI, 30)), "vaqtinchalik xabar qolib ketdi"

    # to'lash vaqti tugadi: havola hamma xabardan olib tashlanadi, muddati o'tgan bronga to'lab bo'lmaydi
    assert len(open_links(tg, ALI)) >= 4
    w.db.set_booking(1, until=time.time() + 80)
    m = await tg.see(ALI, "To'lash vaqti tugadi", 60)
    assert "endi to'lamang" in m["text"] and not open_links(tg, ALI), "eski to'lov havolasi suhbatda qolib ketdi"
    assert w.db.booking(1)["state"] == "held", "saytda hali 1 daqiqa bor: hisob band hisoblanadi"

    # sayt to'lovni o'zi bilgan bo'lsa, bankdan so'rattirilmaydi
    sites.orders["UO1"]["state"] = DONE
    asked = sites.calls.count("/api/v1/hamkorbank-web-view/callback-status")
    await tg.press(ALI, "To'ladim")
    await tg.see(ALI, "Chipta olindi!", 30)
    assert sites.calls.count("/api/v1/hamkorbank-web-view/callback-status") == asked
    assert not any("cancel" in x for x in sites.calls), "bot bronni bekor qilib yubordi"


async def test_tolov_sahifasi_ochilmasa_bron_buzilmaydi(world, day):
    """To'lov bosqichidagi xato joyni yo'qotmaydi va ikkinchi marta band qildirmaydi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    sites.hamkor, sites.foreign, sites.drop = False, [], True          # sayt sahifa bermadi, ustiga hisobdan ham chiqarib yubordi
    await w.start()
    await w.enter(ADMIN)
    w.db.set_account("train", "bron@example.com", "maxfiy1")
    await ready(w, ALI, d, AZIZ)
    aziz = w.db.people(ALI)[0]
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1]
    m = await tg.see(ALI, "Joy sizda turibdi", 60)
    assert "JOY BAND QILINDI" in m["text"] and links(m) == {"🔄 To'lov sahifasini so'rash": "", "✅ To'ladim": "", "✖️ Bekor qilish": ""}
    assert len(sites.log) == 1 and w.db.booking(1)["pay_id"] == "UO1_PAYMENT"
    sites.expired = sites.drop = False
    await tg.press(ALI, "To'lov sahifasini so'rash")
    m = await tg.see(ALI, "❌ Sayt to'lov sahifasini hozir bermadi", 40)
    assert links(m) == {"🔄 To'lov sahifasini so'rash": "", "✍️ Adminga yozish": ""}
    sites.foreign = ["StripeIntegration"]                             # endi biri ochildi: joy qayta band qilinmaydi, faqat havola olinadi
    await tg.press(ALI, "To'lov sahifasini so'rash")
    m = await tg.see(ALI, "<b>Visa va Mastercard</b> uchun sahifa tayyor", 40)
    assert "/stripe-web-payment/7/UO1/" in links(m)["💳 To'lash"] and len(sites.log) == 1
    await tg.press(ALI, "Kartam o'tmadi")
    await tg.see(ALI, "Karta o'tmadimi?")
    await tg.press(ALI, "Uzcard / Humo uchun sahifa")                 # Hamkorbank hali ishlamayapti: ishlaydigan havola qoladi
    m = await tg.see(ALI, "Sayt Uzcard va Humo uchun sahifa bermadi", 40)
    assert links(m)["💳 To'lash"] == w.db.booking(1)["url"] and "/stripe-web-payment/7/UO1/" in w.db.booking(1)["url"]
    # sayt to'lov holatini aytmasa, "chipta olindi" deb adashtirmaydi
    sites.broken = True
    await tg.press(ALI, "To'ladim")
    m = await tg.see(ALI, "to'lovni tekshira olmadim", 30)
    assert "UO1" in m["text"] and "📄 Saytda yuklab olish" in links(m) and w.db.booking(1)["state"] == "held"
    assert not any("tekshiryapman" in x for x in tg.texts(ALI, 20)), "vaqtinchalik xabar qolib ketdi"
    sites.broken = False
    # to'lanmay qolgan bronlar ko'paysa, umumiy hisobdan band qilish shu odamga to'xtaydi, xabar esa kelaveradi
    w.db.set_booking(1, state="ended")
    for n in range(3):
        w.db.set_booking(w.db.add_booking(w.db.watches(ALI)[0], aziz.id, "train", d, "x", "x", f"UO7{n}", "x", 1, time.time()), state="ended")
    n = await tg.say(ALI, "📋 Kuzatuvlarim")
    await tg.see(ALI, "Kuzatuvlaringiz", after=n)
    await tg.press(ALI, "Toshkent → Boysun")
    await tg.see(ALI, "Avto-bron: <b>KARIMOV", after=n)
    await tg.press(ALI, "▶️ Davom etish")
    await w.until(lambda: not w.db.watches(ALI)[0].paused, "qidiruv davom etyapti")
    await tg.see(ALI, "yetib borish", after=n)
    await asyncio.sleep(3)                                            # keyingi tekshiruvda joy yo'qligi ko'rinadi
    sites.places[f"{d}|129Ф"][0][2]["07"] = [3]
    await tg.see(ALI, "POYEZDDA JOY CHIQDI", 30)
    await asyncio.sleep(1)
    assert len(sites.log) == 1
    await tg.press(ALI, "Bron qilish")
    await asyncio.sleep(1)
    assert len(sites.log) == 1 and any("vaqtincha yopildi" in str(x.get("text")) for m, x in tg.calls if m == "answerCallbackQuery")


async def test_talaba_chegirmasi_va_profil_almashtirish(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(3)
    sites.train(d, "129Ф", "23:15", [("Kupe", 310000, {"01": []})])
    sites.students = {MALIKA["pinfl"]}
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await w.pro(ALI)
    aziz, malika = w.db.save_person(ALI, Person(**AZIZ)), w.db.save_person(ALI, Person(**MALIKA))
    w.db.set_account("train", "bron@example.com", "maxfiy1")
    # talabalar bo'limi
    await tg.say(ALI, "🎓 Talabalarga 50%")
    await tg.see(ALI, "50% chegirma bilan")
    assert "✅ KARIMOVA M.: tayyor" in tg.buttons(ALI) and "🎓 KARIMOV A.: JSHSHIR qo'shish" in tg.buttons(ALI)
    # profilga kirish, chiqish, boshqasiga kirish
    await tg.say(ALI, "👤 Yo'lovchilar")
    await asyncio.sleep(0.3)
    await tg.press(ALI, "KARIMOV AZIZ")
    await tg.see(ALI, "erkak")
    await tg.press(ALI, "Shu profilga kirish")
    await tg.see(ALI, "Hozir shu profil ichidasiz")
    assert w.db.active(ALI) == aziz.id
    await tg.press(ALI, "Profildan chiqish")
    await w.until(lambda: w.db.active(ALI) == 0, "profildan chiqdi")
    await asyncio.sleep(0.3)
    await tg.press(ALI, "KARIMOVA MALIKA")
    await tg.see(ALI, "ayol")
    await tg.press(ALI, "Shu profilga kirish")
    await w.until(lambda: w.db.active(ALI) == malika.id, "boshqa profilga kirdi")
    # ikki kishiga birdan: har biriga alohida joy
    await tg.press(ALI, "Shu odamga chipta qidirish")
    await asyncio.sleep(0.5)
    await search(tg, ALI, "Poyezd", "Toshkent", "Boysun", short(d))
    await tg.see(ALI, "Kimga bron qilay?")
    await tg.press(ALI, "KARIMOV A.")
    await asyncio.sleep(0.3)
    await tg.press(ALI, "Davom etish")
    await w.until(lambda: len(w.db.watches(ALI)) == 2, "har bir yo'lovchiga alohida qidiruv")
    await tg.see(ALI, "darhol KARIMOVA")
    await asyncio.sleep(1.5)
    sites.places[f"{d}|129Ф"][0][2]["01"] = [11, 12]
    await tg.see(ALI, "bank sahifasi ochiladi", 60)                  # navbat bilan: birinchisi to'langach, ikkinchisi
    first = tg.texts(ALI, 30)
    assert len(sites.log) == 1 and any("Avval oldingi joyingizni to'lang" in x for x in first)
    sites.orders["UO1"]["state"] = DONE
    await tg.press(ALI, "To'ladim")
    await tg.see(ALI, "Chipta olindi!", 30)
    await w.until(lambda: len(sites.log) == 2 and w.db.held() and w.db.held()[0]["url"], "ikkinchisiga ham joy band qilindi", 60)
    by_name = {b["fullName"].split()[0]: b for _, b in sites.log}
    assert by_name["KARIMOVA"]["referenceDocument"] == MALIKA["pinfl"] and by_name["KARIMOVA"]["documentType"] == "УЛ"
    assert by_name["KARIMOVA"]["gender"] == "F" and by_name["KARIMOVA"]["fullName"] == "KARIMOVA MALIKA"
    assert by_name["KARIMOV"]["referenceDocument"] == ""
    assert {b["seatsRange"] for b in by_name.values()} == {"11-11", "12-12"}
    assert any("Talaba chegirmasi qo'llandi" in x and "155 000" in x for x in tg.texts(ALI, 30) + first)


async def test_poyezdda_odam_ozi_band_qiladi(world, day):
    """Odatiy holat (POYEZD_BRON yo'q): bot poyezd saytiga hisob bilan umuman kirmaydi, odamga sahifa va nusxalanadigan ma'lumot beradi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    sites.bus_trip(d, 131144, 20, [])
    await w.start(POYEZD_BRON="")
    await w.enter(ADMIN)
    w.db.set_account("train", "bron@example.com", "maxfiy1")          # oldingi versiyadan qolgan hisob ham ishlatilmaydi
    # admin paneli: poyezdga hisob so'ralmaydi, avtobusniki eslatiladi
    n = await tg.say(ADMIN, "👑 Admin")
    m = await tg.see(ADMIN, "Admin bo'limi", after=n)
    assert "ulanmagan (🚌 Avtobus)" in m["text"], m["text"]
    await tg.press(ADMIN, "Bron hisoblari")
    m = await tg.see(ADMIN, "Poyezdda hisob ulanmaydi", after=n)
    assert "🚌 Avtobus hisobi" in links(m) and not any("🚆" in x for x in links(m))
    w.db.set_account("bus", "bron@example.com", "maxfiy1")

    # ALI: Pro, bitta talaba profili bilan poyezd va avtobusni kutadi. VALI: bepul tarif
    await ready(w, ALI, d, AZIZ | {"student": True, "pinfl": "31506995550012"})
    await w.enter(VALI)
    await watch(w, VALI, "boysun", "train", d)
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1, 3]
    m = await tg.see(ALI, "POYEZDDA JOY CHIQDI", 30)
    assert "/uz/pages/controller?" in links(m)["🎫 Joyni tanlash"] and "📋 Yo'lovchi ma'lumoti" in links(m) and "⚡️ Bron qilish" not in links(m)
    assert "nomiga band qilyapman" not in m["text"] and "Avto-bron" not in m["text"]
    await tg.press(ALI, "Yo'lovchi ma'lumoti")
    m = await tg.see(ALI, "Bosing, nusxalanadi")
    assert re.findall(r"<code>(.+?)</code>", m["text"]) == ["KARIMOV", "AZIZ", "ANVAR O'G'LI", "15/06/1999", "AB1234567", "31506995550012"]
    assert "Men talabaman" in m["text"] and "10 daqiqadan keyin" in m["text"]
    m = await tg.see(VALI, "POYEZDDA JOY CHIQDI", 30)
    assert "📋 Yo'lovchi ma'lumoti" not in links(m)
    # ikki profil bo'lsa, kimligi so'raladi; muddati o'tgan ma'lumot suhbatdan o'chadi
    w.db.save_person(ALI, Person(**MALIKA))
    w.db.c.execute("UPDATE watches SET person=0")
    await tg.press(ALI, "Yo'lovchi ma'lumoti")
    await tg.see(ALI, "Kimning ma'lumoti kerak?")
    await tg.press(ALI, "KARIMOVA MALIKA")
    m = await tg.see(ALI, "AD7654321")
    assert "ID-karta" in m["text"] and "Sharif" not in m["text"]     # sharifi yo'q
    w.db.c.execute("UPDATE wipe SET at=0")
    await w.until(lambda: not any("Bosing, nusxalanadi" in x for x in tg.texts(ALI, 50)), "pasport ma'lumoti suhbatdan o'chdi", 25)

    # yo'lovchini odamning o'z saytdagi ro'yxatiga oldindan qo'shish: joy chiqqanda shaklni sayt o'zi to'ldiradi
    n = await tg.say(ALI, "👤 Yo'lovchilar")
    await tg.see(ALI, "Profilni ochish uchun", after=n)
    await tg.press(ALI, "KARIMOV AZIZ")
    m = await tg.see(ALI, "15.06.1999", after=n)
    assert "🚆 Saytga oldindan qo'shish" in links(m), links(m)
    await tg.press(ALI, "Saytga oldindan qo'shish")
    m = await tg.see(ALI, "Saytga bir marta qo'shib qo'ying", after=n)
    assert links(m)["🌐 Saytni ochish"].endswith("/uz/cabinet/new-passenger")
    assert re.findall(r"<code>(.+?)</code>", m["text"]) == ["KARIMOV", "AZIZ", "ANVAR O'G'LI", "15/06/1999", "AB1234567"]
    assert "O'zbekiston passporti" in m["text"] and "erkak" in m["text"] and "JSHSHIR ni sayt eslab qolmaydi" in m["text"]
    w.db.c.execute("UPDATE wipe SET at=0")
    await w.until(lambda: not any("Saytga bir marta" in x for x in tg.texts(ALI, 50)), "pasport ma'lumoti suhbatdan o'chdi", 25)

    # poyezd qidiruvi ostida ham shu tugma, avto-bron esa va'da qilinmaydi
    n = await tg.say(ALI, "📋 Kuzatuvlarim")
    m = await tg.see(ALI, "Kuzatuvlaringiz", after=n)
    assert not any("KARIMOV" in x for x in links(m))
    await tg.press(ALI, "Toshkent → Boysun")
    m = await tg.see(ALI, "yetib borish", after=n)
    assert "📋 Yo'lovchi ma'lumoti" in links(m) and not any("ron" in x and "📋" not in x for x in links(m)), links(m)
    # avtobusda avto-bron joyida
    await watch(w, ALI, "termiz", "bus", d, w.db.people(ALI)[0].id)
    sites.free[131144] = [3]
    await tg.see(ALI, "JOY BAND QILINDI", 40)
    assert [k for k, _ in sites.log] == ["bus"]
    assert not any(x in sites.calls for x in ("/api/v1/auth/login", "/api/soxta/check")), "poyezd saytiga hisob bilan kirmoqchi bo'ldi"


async def test_talaba_tasdiqlanmasa_toliq_narxda(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(3)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    malika = w.db.save_person(ADMIN, Person(**MALIKA))
    w.db.set_account("train", "bron@example.com", "maxfiy1")
    await watch(w, ADMIN, "boysun", "train", d, malika.id)
    sites.places[f"{d}|129Ф"][0][2]["07"] = [45]
    m = await tg.see(ADMIN, "JOY BAND QILINDI", 40)
    assert "tasdiqlanmadi (Talabalar ro'yxatida topilmadi)" in m["text"] and "202 920" in m["text"] and "yon pastki" in m["text"]


async def test_avtobus_umumiy_hisobdan(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    sites.busy_seats = {7}
    await w.start()
    await w.enter(ADMIN)
    await connect(tg, "Avtobus", "bron@example.com", "maxfiy1")
    assert w.db.account("bus") == ("bron@example.com", "maxfiy1")

    # hisobni uzish: avval tasdiq so'raladi, keyin login va parol bazadan ham o'chadi
    w.db.set_account("train", "+998901112233", "poyezd1")
    n = await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi", after=n)
    await tg.press(ADMIN, "Bron hisoblari")
    m = await tg.see(ADMIN, "🚆 eticket.uzrailpass.uz: <b>+9•••2233</b> ✅", after=n)
    assert m["_kb"]["inline_keyboard"][0][1]["callback_data"] == "adm:accoff:train"
    m["_kb"]["inline_keyboard"][1].pop()                             # oxirgi "Uzish" avtobusniki: poyezdnikini bosamiz
    await tg.press(ADMIN, "Uzish")
    await w.until(lambda: "🗑 Ha, o'chirilsin" in links(m), "tasdiq so'raldi")
    assert w.db.account("train")
    await tg.press(ADMIN, "Ha, o'chirilsin")
    await tg.see(ADMIN, "Hisob uzildi", after=n)
    assert not w.db.account("train") and w.db.account("bus")

    await w.enter(ALI)
    await w.pro(ALI)
    w.db.save_person(ALI, Person(**AZIZ))
    await tg.say(ALI, "🎫 Chipta qidirish")
    await asyncio.sleep(0.4)
    await search(tg, ALI, "Avtobus", "Toshkent", "Termiz", short(d))
    await tg.see(ALI, "Kimga bron qilay?")
    await tg.press(ALI, "KARIMOV A.")
    await asyncio.sleep(0.3)
    await tg.press(ALI, "Davom etish")
    await tg.see(ALI, "darhol KARIMOV")
    sites.free[131144] = [7, 9]                                      # 7-joyni sayt "boshqa odam oldi" deydi, 9 ga o'tishi kerak
    m = await tg.see(ALI, "JOY BAND QILINDI", 40)
    assert "9-joy" in m["text"] and "205 000" in m["text"]
    kind, body = sites.log[0]
    p = body["passengers"][0]
    assert kind == "bus" and len(sites.log) == 1
    assert p == {"seat_number": 9, "full_name": "KARIMOV AZIZ ANVAR O'G'LI", "passport_number": "AB1234567", "birth_date": "15061999",
                 "phone": "+998901234567", "email": "", "gender": 1}
    assert "kartangizni o'sha yerda o'zingiz kiritasiz" in m["text"] and list(links(m)) == ["💳 To'lash", "✅ To'ladim"]
    assert links(m)["💳 To'lash"].endswith(f"/payments/1726/1722401/{d}/f1f73680-aaaa/0")

    # hali to'lanmagan, keyin to'landi
    await tg.press(ALI, "To'ladim")
    await tg.see(ALI, "Sayt to'lovni hali ko'rsatmayapti")
    sites.orders["f1f73680-aaaa"]["paid"] = True
    w.db.set_booking(1, until=time.time() + 100)                     # eslatma vaqti: bot saytdan o'zi so'raydi
    m = await tg.see(ALI, "Chipta olindi!", 25)
    assert "/bought-tickets/" in m["_kb"]["inline_keyboard"][0][0]["url"]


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
    await tg.press(ADMIN, "Qidiruvni davom ettirish")
    await tg.see(ADMIN, "darhol KARIMOV")
    assert not w.db.watches(ADMIN)[0].paused


async def test_tugma_bilan_bron_qilish(world, day):
    """Avto-bronsiz qidiruv: joy chiqqanda tugma bosiladi, kimga ekanini bot so'raydi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await w.pro(ALI)
    w.db.save_person(ALI, Person(**AZIZ))
    w.db.save_person(ALI, Person(**MALIKA))
    w.db.set_account("train", "bron@example.com", "maxfiy1")
    sites.hamkor = False                                             # Hamkorbank sahifasi ochilmadi: boshqasi o'zi olinadi
    await watch(w, ALI, "boysun", "train", d)
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1, 2]
    await tg.see(ALI, "POYEZDDA JOY CHIQDI")
    await tg.press(ALI, "Bron qilish")
    await tg.see(ALI, "Kimning nomiga band qilay?")
    await tg.press(ALI, "KARIMOVA MALIKA")
    await tg.see(ALI, "nomiga band qilyapman")
    await tg.see(ALI, "JOY BAND QILINDI", 40)
    assert sites.log[0][1]["fullName"] == "KARIMOVA MALIKA" and sites.log[0][1]["seatsRange"] == "1-1"
    m = await tg.see(ALI, "Sayt hozir faqat <b>Visa va Mastercard</b> uchun sahifa berdi", 40)
    assert "/stripe-web-payment/7/UO1/" in links(m)["💳 To'lash"] and len(sites.log) == 1


async def test_hisob_ishlamasa(world, day):
    """Parol almashgan: bot yopilib qolmaydi, egasiga aytadi va bir soat urinmaydi. Joy haqidagi xabar baribir keladi."""
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await w.pro(ALI)
    aziz = w.db.save_person(ALI, Person(**AZIZ))
    w.db.set_account("train", "+998901112233", "eski-parol")
    await watch(w, ALI, "boysun", "train", d, aziz.id)
    m = await tg.see(ADMIN, "Avto-bron vaqtincha to'xtadi", 40)      # oldindan kirib ko'rganda bilindi: hisob adminniki
    assert "bron hisobiga kirib bo'lmadi (Noto'g'ri parol!)" in m["text"]
    logins = sites.calls.count("/api/v1/auth/login")
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1]
    await tg.see(ALI, "POYEZDDA JOY CHIQDI")
    await asyncio.sleep(2)
    assert sites.calls.count("/api/v1/auth/login") == logins and not sites.log


async def test_sayt_hisobdan_chiqarib_yuborsa(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    aziz = w.db.save_person(ADMIN, Person(**AZIZ))
    w.db.set_account("train", "+998901112233", "poyezd1")
    await watch(w, ADMIN, "boysun", "train", d, aziz.id)
    await w.until(lambda: "/api/v1/auth/login" in sites.calls, "oldindan kirib qo'ydi", 40)
    await asyncio.sleep(2)
    sites.kick = 1                                                   # birinchi so'rovga 401
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1]
    await tg.see(ADMIN, "JOY BAND QILINDI", 60)
    assert sites.calls.count("/api/v1/auth/login") == 2


async def test_poyezd_saytining_korinmas_tekshiruvi(world, day):
    """Kirish sahifasidagi ko'rinmas tekshiruv: bot tugashini kutadi, eskirgan bo'lsa, bir marta qayta bosadi, rad etilsa, to'xtaydi."""
    w, tg, sites = world, world.tg, world.sites
    tries = lambda: sites.calls.count("/api/v1/auth/login")
    await w.start()
    await w.enter(ADMIN)
    await connect(tg, "Poyezd", "bron@example.com", "maxfiy1")
    assert tries() == 1, "tekshiruv tugamasdan bosib yubordi"
    w.db.drop_account("train")
    sites.stale = 1
    await connect(tg, "Poyezd", "bron@example.com", "maxfiy1")
    assert tries() == 3 and w.db.account("train")
    w.db.drop_account("train")
    sites.robot = True
    await connect(tg, "Poyezd", "bron@example.com", "maxfiy1", good=False)
    await tg.see(ADMIN, "Email va parol xato emas")
    await asyncio.sleep(3)
    assert tries() == 5 and not w.db.account("train"), "rad etilgach ham urinaverdi"


async def test_captcha_chetlab_otilmaydi(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.bus_trip(d, 131144, 20, [])
    sites.captcha = True
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await w.pro(ALI)
    aziz = w.db.save_person(ALI, Person(**AZIZ))
    w.db.set_account("bus", "bron@example.com", "maxfiy1")
    await watch(w, ALI, "termiz", "bus", d, aziz.id)
    m = await tg.see(ADMIN, "Avto-bron vaqtincha to'xtadi", 40)      # umumiy hisob: adminga aytiladi
    assert "odam ekanini tasdiqlash" in m["text"]
    assert sites.calls.count("/api/v2/web/login") == 1
    sites.free[131144] = [3]
    await tg.see(ALI, "AVTOBUSDA JOY CHIQDI")
    assert not sites.log


async def test_kichik_serverda_kirish_eslab_qolinadi(world, day, monkeypatch):
    """Render rejimi: brauzer tez-tez yangilanadi, sahifalar yopiladi, lekin hisobga qayta-qayta kirilmaydi."""
    import sites as module
    monkeypatch.setattr(module, "FRESH_LIGHT", 4)
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    sites.bus_trip(d, 131144, 20, [])
    await w.start(LIGHT="1", MEMORY_MB="100000")
    await w.enter(ADMIN)
    aziz, malika = (w.db.save_person(ADMIN, Person(**x)) for x in (AZIZ, MALIKA))
    w.db.set_account("train", "+998901112233", "poyezd1")
    w.db.set_account("bus", "bron@example.com", "maxfiy1")
    for p in (aziz, malika):
        w.db.add_watch(ADMIN, "toshkent", "boysun", ["train"], [d], person=p.id)
    w.db.add_watch(ADMIN, "toshkent", "termiz", ["bus"], [d], person=aziz.id)
    await tg.say(ADMIN, "🔄 Hozir tekshirish")
    await w.until(lambda: "/api/v1/auth/login" in sites.calls and "/api/v2/web/login" in sites.calls, "oldindan kirib qo'ydi", 60)
    await asyncio.sleep(5)
    sites.places[f"{d}|129Ф"][0][2]["07"] = [1, 2]
    sites.free[131144] = [3]
    train = await w.until(lambda: len(sites.log) == 2 and next((b for b in w.db.held() if b["mode"] == "train" and b["url"]), None), "poyezd va avtobus band qilindi", 90)
    sites.orders["UO1"]["state"] = DONE                              # poyezdda ikkinchi yo'lovchi birinchisi to'langach
    w.db.set_booking(train["id"], state="paid")
    await w.until(lambda: len(sites.log) == 3, "uchalasi ham band qilindi", 90)
    assert sites.calls.count("/api/v1/auth/login") == 1 and sites.calls.count("/api/v2/web/login") == 1
