"""Botning asosiy yo'llari: kirish, qidiruv, signal, tarif, to'lov, savol, admin."""
from __future__ import annotations

import asyncio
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


async def test_kirish_va_poyezd_signali(world, day):
    w, tg, sites, d = world, world.tg, world.sites, day(2)
    sites.train(d, "129Ф", "23:15", [("Plaskartli", 202920, {"07": []})])
    await w.start()
    await w.enter(ADMIN)
    # begona odam: parol so'ralmaydi, tilni tanlab darhol qidiradi, admin xabar topadi
    await w.enter(ALI)
    assert any("Assalomu alaykum" in x for x in tg.texts(ALI, 5))
    note = await tg.see(ADMIN, "Yangi foydalanuvchi")
    assert note["_silent"]
    await search(tg, ALI, "Poyezd", "Toshkent", "Boysun", short(d))
    await tg.see(ALI, "Nechta joy kerak?")
    await tg.press(ALI, "1")
    await tg.see(ALI, "Yangi joy chiqsa, darhol yozaman")
    assert not any("JOY CHIQDI" in x for x in tg.texts(ALI, 20))

    began = time.monotonic()
    sites.places[f"{d}|129Ф"][0][2]["07"] = [5, 38]
    m = await tg.see(ALI, "POYEZDDA JOY CHIQDI")
    assert time.monotonic() - began < 6
    assert "129Ф" in m["text"] and "Plaskart: <b>2 ta" in m["text"] and "pastki 1" in m["text"] and "yon yuqori 1" in m["text"]
    assert not any("Bron qilish" in b for b in tg.buttons(ALI))         # oddiy tarif: faqat xabar

    sites.places[f"{d}|129Ф"][0][2]["07"] = []
    m = await tg.see(ALI, "Bu joyni boshqa odam oldi")
    assert "129Ф" in m["text"] and "da chiqdi" in m["text"] and "Plaskart 2" in m["text"]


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
    assert "o'rin: 13" in m["text"]
    sites.free[131144] = []
    await tg.see(ADMIN, "Bu joyni boshqa odam oldi")


async def test_tarif_karta_va_chek(world):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    # karta yo'q: Pro so'rovi adminga boradi
    await tg.say(ALI, "⭐️ Tarif")
    m = await tg.see(ALI, "Tarifingiz: Oddiy")
    assert "3 ta qidiruv" in m["text"] and "15 ta qidiruv" in m["text"]
    await tg.press(ALI, "30 kun")
    await tg.see(ADMIN, "Pro so'rovi")
    await tg.see(ALI, "administratorga yuborildi")

    # admin narx va kartani o'zi kiritadi
    await tg.say(ADMIN, "👑 Admin")
    m = await tg.see(ADMIN, "Admin bo'limi")
    assert "Karta raqami kiritilmagan" in m["text"] and "Foydalanuvchilar: <b>2</b>" in m["text"]
    await tg.press(ADMIN, "Narxlar va karta")
    await tg.see(ADMIN, "Narxni o'zgartirish uchun")
    await tg.press(ADMIN, "30 kun")
    await tg.see(ADMIN, "Yangi narxni so'mda yozing")
    await tg.say(ADMIN, "45 000 so'm")
    await w.until(lambda: any("45 000 so'm" in b for b in tg.buttons(ADMIN)), "yangi narx")
    await tg.press(ADMIN, "Karta raqamini kiritish")
    await tg.see(ADMIN, "16 ta raqam")
    await tg.say(ADMIN, "8600 1234 1234")
    await tg.see(ADMIN, "Karta raqami 16 ta raqamdan iborat")
    await tg.say(ADMIN, "8600 1234 1234 1234")
    await tg.see(ADMIN, "karta egasining ismini")
    await tg.say(ADMIN, "SINOV KARTA")
    await tg.see(ADMIN, "8600 1234 1234 1234")

    # foydalanuvchi to'laydi
    await tg.say(ALI, "⭐️ Tarif")
    await w.until(lambda: any("45 000" in b for b in tg.buttons(ALI)), "tarifda yangi narx")
    await tg.press(ALI, "30 kun")
    m = await tg.see(ALI, "Shu kartaga o'tkazing")
    assert "8600 1234 1234 1234" in m["text"] and "SINOV KARTA" in m["text"] and "45 000" in m["text"]
    await tg.say(ALI, "to'ladim")
    await tg.see(ALI, "Chekning rasmini")
    await tg.say(ALI, photo=[{"file_id": "chek1", "file_unique_id": "u", "width": 10, "height": 10}])
    await tg.see(ALI, "Chek qabul qilindi")
    m = await tg.see(ADMIN, "To'lov cheki")
    assert m["photo"] and "45 000" in m["caption"]
    assert not w.db.pro(ALI)
    await tg.press(ADMIN, "Tasdiqlash")
    await tg.see(ALI, "Sizga Pro ochildi")
    assert w.db.pro(ALI) and 29.9 < (w.db.pro_until(ALI) - time.time()) / 86400 < 30.1
    assert w.db.income() == 45000
    await tg.see(ADMIN, "Tasdiqlandi, Pro ochildi")


async def test_savol_va_javob(world):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await tg.say(ALI, "✍️ Adminga yozish")
    await tg.see(ALI, "Administratorga savol")
    await tg.say(ALI, "Pro necha pul?")
    await tg.see(ALI, "Savolingiz yuborildi")
    await tg.see(ADMIN, "Pro necha pul?")
    await tg.press(ADMIN, "Javob berish")
    await tg.see(ADMIN, "javobingizni yozing")
    await tg.say(ADMIN, "Tarif bo'limida yozilgan")
    await tg.see(ALI, "Administrator javobi")
    await tg.see(ALI, "Tarif bo'limida yozilgan")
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


async def test_admin_bloklash_va_xizmatlar(world, day):
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    await tg.say(ADMIN, "👑 Admin")
    await tg.see(ADMIN, "Admin bo'limi")
    await tg.press(ADMIN, "Foydalanuvchilar")
    await tg.see(ADMIN, "Batafsil ko'rish")
    await tg.press(ADMIN, f"Odam{ALI}")
    m = await tg.see(ADMIN, "Oxirgi faollik")
    assert str(ALI) in m["text"] and "@odam200" in m["text"]
    await tg.press(ADMIN, "Bloklash")
    await tg.see(ALI, "Administrator sizni bloklagan")
    n = len(tg.chats[ALI])
    await tg.say(ALI, "🎫 Chipta qidirish")
    await asyncio.sleep(0.7)
    assert len(tg.chats[ALI]) == n + 1                          # bot javob bermadi
    await tg.press(ADMIN, "Blokdan chiqarish")
    await w.until(lambda: w.db.status(ALI) == "ok", "blokdan chiqdi")
    # muddatsiz Pro
    await tg.press(ADMIN, "Muddatsiz")
    await tg.see(ALI, "Sizga Pro ochildi")
    # xizmatni pullik qilish darhol ta'sir qiladi
    await tg.press(ADMIN, "Foydalanuvchilar")
    await asyncio.sleep(0.3)
    await tg.press(ADMIN, "Orqaga")
    await asyncio.sleep(0.3)
    await tg.press(ADMIN, "Bepul va pullik")
    await tg.see(ADMIN, "Qaysi xizmat bepul")
    await tg.press(ADMIN, "Joy chiqishi bilan xabar")
    await w.until(lambda: '"tell": false' in w.db.meta("settings"), "sozlama saqlandi")
    await tg.say(VALI, "/start")
    await tg.see(VALI, "Choose your language")
    await tg.press(VALI, "O'zbekcha")
    await tg.see(VALI, "Bu xizmat Pro tarifda ishlaydi")
    await tg.press(ADMIN, "Tavsiya holatiga")
    await w.until(lambda: '"tell": true' in w.db.meta("settings"), "tavsiya qaytdi")
    await tg.press(ADMIN, "Orqaga")
    await asyncio.sleep(0.3)
    await tg.press(ADMIN, "Statistika")
    m = await tg.see(ADMIN, "Eng ko'p qidirilgan")
    assert "Jami 3" in m["text"]


async def test_bepul_cheklovlar(world, day):
    w, tg, sites = world, world.tg, world.sites
    sites.bus_trip(day(2), 1, 20, [])
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    for n in range(2, 5):
        w.db.add_watch(ALI, "toshkent", "termiz", ["bus"], [day(n)])
    await tg.say(ALI, "🎫 Chipta qidirish")
    await tg.see(ALI, "Bepul tarifda bir vaqtda 3 ta")
    w.db.delete(w.db.watches(ALI)[0].id)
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
    await tg.see(ALI, "ko'pi bilan 7 kun belgilanadi")


async def test_chek_kutilmaganda_kelsa(world):
    """Odam avval to'lab, keyin chek yubordi yoki shu orada bot qayta yongan: chek baribir yo'qolmaydi."""
    w, tg = world, world.tg
    await w.start()
    await w.enter(ADMIN)
    await w.enter(ALI)
    w.db.set_meta("settings", '{"card": "8600123412341234", "holder": "SINOV", "prices": {"365": 0}}')
    await w.stop()
    await w.start()
    n = await tg.say(ALI, photo=[{"file_id": "chek7", "file_unique_id": "u", "width": 10, "height": 10}])
    m = await tg.see(ALI, "Qaysi muddatga to'ladingiz?")
    assert m["reply_to_message"]["message_id"] == n and not any("1 yil" in b for b in tg.buttons(ALI))
    await tg.press(ALI, "7 kun")
    await tg.see(ALI, "Chek qabul qilindi")
    m = await tg.see(ADMIN, "To'lov cheki")
    assert m["photo"][0]["file_id"] == "chek7" and "15 000" in m["caption"]
    await tg.press(ADMIN, "Pul tushmagan")
    await tg.see(ALI, "To'lovingiz tasdiqlanmadi")
    assert not w.db.pro(ALI) and w.db.income() == 0
    # ikkinchi marta bosilsa, to'lov ikki marta hisoblanmaydi
    pid = w.db.add_payment(ALI, 7, 15000, "photo:chek8")
    assert w.db.settle(pid, True) and not w.db.settle(pid, True)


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
    # boshqa bo'lim ochilsa, yarmida qolgan savol suhbatdan olinadi
    await tg.say(ADMIN, "📖 Инструкция")
    await tg.see(ADMIN, "Три шага")
    assert not any("Откуда поедете?" in x for x in tg.texts(ADMIN, 50))
    for page in ("Найти билет", "Когда пришёл сигнал", "Автобронь", "Студентам", "Тариф", "Вопрос"):
        if not any(page in b for b in tg.buttons(ADMIN)):
            continue
        await tg.press(ADMIN, page)
        await asyncio.sleep(0.2)
        await tg.press(ADMIN, "Назад")
        await asyncio.sleep(0.2)
    await tg.see(ADMIN, "Три шага")
