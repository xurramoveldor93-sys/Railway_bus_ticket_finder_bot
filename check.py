"""Telegramsiz tez tekshiruv: saytlar shu kompyuterdan ochilyaptimi va hozir joy bormi.

Misol:  python check.py Toshkent Sherobod 2026-12-28
Natija ekranda va data/tekshir.log faylida qoladi.
"""
from __future__ import annotations

import asyncio
import logging
import sys
from datetime import date, timedelta

import places
import texts
from config import Config, now
from sites import Avtoticket, Browser, Railway, SiteError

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


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    args = sys.argv[1:]
    tomorrow = (now().date() + timedelta(days=1)).isoformat()
    if len(args) >= 2:
        when = args[2] if len(args) > 2 else tomorrow
        date.fromisoformat(when)
        sys.exit(asyncio.run(run([(args[0], args[1])], when)))
    sys.exit(asyncio.run(run([("Toshkent", "Sherobod"), ("Toshkent", "Termiz")], max("2026-12-28", tomorrow))))
