"""Telegramsiz tez tekshiruv: saytlar shu kompyuterdan ochilyaptimi va hozir joy bormi.

Misol:  python check.py Toshkent Sherobod 2026-12-28
        python check.py --bron          avto-bronni (avtobus) haqiqiy saytda sinaydi, lekin joyni BAND QILMAYDI (bron_sinov.bat)
Natija ekranda va data/tekshir.log faylida qoladi.
"""
from __future__ import annotations

import asyncio
import logging
import sys
import time
from datetime import date, timedelta
from getpass import getpass

import places
import texts
from booking import BookError, BusDesk, RailDesk
from config import Config, now
from people import Person
from sites import Avtoticket, Browser, Railway, SiteError, Trip

CFG = Config.load()
LOG = CFG.data_dir / "tekshir.log"


def say(text: str = "") -> None:
    print(text)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(text + "\n")


def pick(name: str) -> places.Place:
    found = places.search(name)
    if not found:
        raise SystemExit(f"Bekat topilmadi: {name}")
    return found[0]


async def main(browser: Browser, frm: places.Place, dest: places.Place, day: str) -> int:
    bad = 0
    if frm.bus and dest.bus:
        say(f"\n🚌 avtoticket.uz: {frm.name} → {dest.name}, {texts.day(day)}")
        bus = Avtoticket(browser, CFG.avto_url)
        try:
            trips = [t for t in (await bus.trips(frm.bus, dest.bus, day))[0] if t.date == day and t.depart > now()]
            for t in trips:
                seats = await bus.seats(t) if t.open and t.checkable else ()
                held = max(0, t.open - len(seats))
                line = f"   {t.label:<32} bo'sh: {len(seats)}"
                line += f"  o'rin: {', '.join(map(str, seats))}" if seats else ""
                say(line + (f"  (band, to'lanmagan: {held})" if held else ""))
            say("   ✅ sayt o'qildi" + ("" if trips else ", lekin reys topilmadi"))
        except SiteError as e:
            bad += 1
            say(f"   ❌ {e}")
    if frm.rail and dest.rail:
        say(f"\n🚆 eticket.uzrailpass.uz: {frm.name} → {dest.name}, {texts.day(day)}")
        try:
            trains = await Railway(browser, CFG.rail_url).trains(frm.rail, dest.rail, day)
            for t in trains:
                kinds = ", ".join(f"{c.name} {c.free}" for c in t.classes if c.free) or "joy yo'q"
                say(f"   {t.depart:%H:%M} {t.label:<26} {kinds}")
            say("   ✅ sayt o'qildi" + ("" if trains else ", lekin poyezd topilmadi"))
        except SiteError as e:
            bad += 1
            say(f"   ❌ {e}")
    return bad


async def run(routes: list[tuple[str, str]], day: str) -> int:
    LOG.write_text(f"{now():%Y-%m-%d %H:%M:%S}\n", "utf-8")
    browser = Browser(CFG.browser)
    try:
        bad = sum([await main(browser, pick(a), pick(b), day) for a, b in routes])
        say(f"\nBrauzer: {browser.name}")
    except SiteError as e:
        bad = 1
        say(f"❌ {e}")
    finally:
        await browser.close()
    say("Hammasi joyida: endi start.bat ni ishga tushiring." if not bad else
        "Sayt o'qilmadi. Internetni tekshiring yoki Claude'ga ayting: natija data/tekshir.log faylida qoldi.")
    return bad


# ---------------------------------------------------------------- avto-bron sinovi

SOMEONE = Person(last="SINOVCHI", first="SINOV", mid="", birth="1999-06-15", sex="M", kind="pass", doc="AA0000000", phone="+998900000000")


async def with_seats(browser: Browser, mode: str, frm: places.Place, dest: places.Place) -> Trip | None:
    """Yaqin kunlardagi joyi bor birinchi reys."""
    client = Avtoticket(browser, CFG.avto_url) if mode == "bus" else Railway(browser, CFG.rail_url)
    for n in range(1, 30):
        day = (now().date() + timedelta(days=n)).isoformat()
        trips = (await client.trips(frm.bus, dest.bus, day))[0] if mode == "bus" else await client.trains(frm.rail, dest.rail, day)
        if good := [t for t in trips if t.open > 0 and t.checkable]:
            return good[0]
        print(f"   {texts.day(day)}: joy yo'q")
    return None


async def try_booking() -> int:
    print("Avto-bron sinovi. Brauzer oynasi ochiladi, bot hisobingizga kiradi, joy tanlaydi va o'ylab topilgan yo'lovchi ma'lumotini\n"
          "to'ldiradi. Oxirgi tugma (band qilish) BOSILMAYDI. Login va parol hech qayerga yozilmaydi.\n")
    mode = "train" if CFG.rail_desk and input("1 = poyezd, 2 = avtobus: ").strip() != "2" else "bus"
    login, password = input("Saytga kiradigan email yoki telefon (+998...): ").strip(), getpass("Parol (yozganingiz ko'rinmaydi): ")
    LOG.write_text(f"{now():%Y-%m-%d %H:%M:%S} bron sinovi, {mode}\n", "utf-8")
    browser = Browser(CFG.browser, window=True)
    desk = BusDesk(browser, CFG.avto_url, login, password) if mode == "bus" else RailDesk(browser, CFG.rail_url, login, password)
    try:
        trip = await with_seats(browser, mode, pick("Toshkent"), pick("Termiz"))
        if not trip:
            say("Joyi bor reys topilmadi, keyinroq urinib ko'ring.")
            return 1
        say(f"Reys: {texts.day(trip.date)}, {trip.label}, {trip.open} ta joy")
        began = time.monotonic()
        held = await desk.book(trip, SOMEONE, dry=True)
        say(f"✅ Hammasi to'ldirildi: {texts.seat_name(held.place, 'uz')}; {held.note}. {time.monotonic() - began:.0f} soniya ketdi.")
        await asyncio.sleep(5)
        return 0
    except (BookError, SiteError) as e:
        say(f"❌ {desk.step or 'reys qidirish'}: {e}\nShu yozuvni Claude'ga ko'rsating.")
        await asyncio.sleep(20)          # oynada nima turganini ko'rib olish uchun
        return 1
    finally:
        await browser.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    args = sys.argv[1:]
    if args == ["--bron"]:
        sys.exit(asyncio.run(try_booking()))
    tomorrow = (now().date() + timedelta(days=1)).isoformat()
    if len(args) >= 2:
        when = args[2] if len(args) > 2 else tomorrow
        date.fromisoformat(when)
        sys.exit(asyncio.run(run([(args[0], args[1])], when)))
    sys.exit(asyncio.run(run([("Toshkent", "Sherobod"), ("Toshkent", "Termiz")], max("2026-12-28", tomorrow))))
