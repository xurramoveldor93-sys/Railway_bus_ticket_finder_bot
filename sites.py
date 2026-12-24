"""Saytlardan bo'sh joylarni o'qish.

Ikkala sayt ham fonda ochilgan oddiy brauzer (Edge/Chrome) orqali o'qiladi:
  * avtoticket.uz  — bot odam kabi reyslar sahifasini ochadi va sahifaning o'zi yuklagan javobni o'qiydi.
    (Sayt API'si begona dasturlarga yopiq: "origin is not allowed", shuning uchun uni chetlab o'tmaymiz.)
  * eticket.uzrailpass.uz — bot sahifani ochadi, saytning o'z formasida "Izlash" ni bosadi va chiqqan natijani o'qiydi.
    (To'g'ridan-to'g'ri so'rovni sayt rad etadi: "sahifani yangilang va qidiruvni qaytadan boshlang".)
Bot hech narsa band qilmaydi, tizimga kirmaydi va to'lov qilmaydi, faqat ko'radi.
"""
from __future__ import annotations

import asyncio
import json
import logging
import subprocess
import sys
import time
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime
from urllib.parse import urlencode

from playwright.async_api import Error as PlaywrightError
from playwright.async_api import TimeoutError as PlaywrightTimeout
from playwright.async_api import async_playwright

import i18n
import places

log = logging.getLogger("sayt")


class SiteError(Exception):
    """Sayt javob bermadi yoki kutilmagan javob berdi. Matni i18n.py dagi kalit, tafsiloti faqat jurnal uchun."""

    def __init__(self, key: str, detail: str = "", **values):
        super().__init__(i18n.t("uz", key, **values) + (f" [{detail}]" if detail else ""))
        self.key, self.values = key, values

    def text(self, lang: str) -> str:
        return i18n.t(lang, self.key, **self.values)


class SiteBlocked(SiteError):
    """Sayt vaqtincha to'xtatdi (429/403) — tanaffus qilamiz."""

    def __init__(self, key: str, detail: str = "", retry_after: float = 0, **values):
        super().__init__(key, detail, **values)
        self.retry_after = retry_after


@dataclass(frozen=True)
class SeatClass:
    name: str        # Plaskart, Kupe, SV, O'tirish joyi, Umumiy
    free: int
    price: int | None
    down: int = 0    # pastki joylar
    up: int = 0      # yuqori joylar


@dataclass(frozen=True)
class Trip:
    mode: str                 # "bus" | "train"
    key: str                  # shu kungi reysning belgisi
    label: str                # o'zgarmas nomi (filtr shu bo'yicha saqlanadi)
    depart: datetime
    arrive: datetime | None
    open: int                 # avtobus: to'lanmagan joylar soni; poyezd: bo'sh joylar soni
    price: int | None
    info: str                 # avtobus modeli
    url: str
    classes: tuple[SeatClass, ...] = ()
    checkable: bool = True    # joylar xaritasini ochib bo'ladimi
    names: tuple[str, str, str] = ("", "", "")   # reys nomi: o'zbekcha, ruscha, inglizcha

    @property
    def date(self) -> str:
        return self.depart.date().isoformat()


@dataclass(frozen=True)
class Status:
    trip: Trip
    free: int                              # hozir haqiqatan tanlab bo'ladigan joylar
    seats: tuple[int, ...] = ()            # avtobusdagi o'rin raqamlari
    held: int = 0                          # kimdir band qilib turgan, lekin hali to'lanmagan
    verified: bool = field(default=True)   # joylar xaritasida tekshirilganmi


# ---------------------------------------------------------------- brauzer

# kichik serverda (512 MB) brauzer kamroq xotira olsin
LIGHT_ARGS = ["--disable-gpu", "--in-process-gpu", "--renderer-process-limit=1", "--disable-site-isolation-trials",
              "--js-flags=--max-old-space-size=160,--max-semi-space-size=2"]


class Browser:
    """Bitta ko'rinmas brauzer, har bir sayt uchun alohida sahifa."""

    def __init__(self, choice: str = "auto", light: bool = False):
        self.choice, self.light = choice, light
        self._turn = asyncio.Semaphore(1 if light else 2)     # kichik serverda bir vaqtda faqat bitta sahifa
        self._pw = None
        self._browser = None
        self._pages: dict[str, tuple] = {}
        self._lock = asyncio.Lock()
        self.name = ""

    def _channels(self) -> list[str | None]:
        if self.choice != "auto":
            return [None if self.choice == "chromium" else self.choice]
        return ["msedge", "chrome", None] if sys.platform == "win32" else [None, "chrome", "msedge"]

    async def _launch(self):
        errors = []
        for attempt in range(2):
            errors.clear()
            for channel in self._channels():
                try:
                    self._pw = self._pw or await async_playwright().start()
                    browser = await self._pw.chromium.launch(
                        channel=channel, headless=True,
                        args=["--blink-settings=imagesEnabled=false", *(LIGHT_ARGS if self.light else [])])
                    self.name = channel or "chromium"
                    log.info("Brauzer ishga tushdi: %s %s", self.name, browser.version)
                    return browser
                except Exception as e:           # Playwright yordamchisi o'chib qolsa, xatosi har xil bo'ladi
                    errors.append(f"{channel or 'chromium'}: {(str(e) or repr(e)).splitlines()[0]}")
            if attempt:
                break
            if all("not found" in e or "doesn't exist" in e for e in errors):
                # Edge ham, Chrome ham o'rnatilmagan: Chromium'ni o'zimiz yuklaymiz
                log.warning("Brauzer topilmadi, Chromium yuklanyapti (150 MB atrofida)...")
                await asyncio.to_thread(subprocess.run, [sys.executable, "-m", "playwright", "install", "chromium"])
            else:                                # brauzer bor, lekin ochilmadi: yordamchini qaytadan ishga tushiramiz
                log.warning("Brauzer ochilmadi, qayta urinaman: %s", errors[0])
                await self._stop()
        raise SiteError("x_browser", "; ".join(errors))

    async def _stop(self) -> None:
        pw, self._pw = self._pw, None
        if pw:
            try:
                await asyncio.wait_for(pw.stop(), 10)
            except Exception:
                pass

    @asynccontextmanager
    async def visit(self):
        """Saytga bitta murojaat: navbat kutadi va brauzer xatolarini SiteError ga aylantiradi."""
        async with self._turn:
            try:
                yield
            except SiteError:
                raise
            except PlaywrightTimeout as e:
                raise SiteError("x_silent") from e
            except json.JSONDecodeError as e:
                raise SiteError("x_unclear") from e
            except Exception as e:
                text = (str(e) or repr(e)).splitlines()[0]
                if "Connection closed" in text or "driver" in text:      # Playwright yordamchisi o'chib qolgan
                    self._browser = None
                    self._pages.clear()
                    await self._stop()
                elif not isinstance(e, PlaywrightError):
                    raise
                elif "crash" in text.lower():                            # sahifa qulagan: keyingi safar yangisi ochiladi
                    for item in list(self._pages.values()):
                        await self._close(item[0])
                    self._pages.clear()
                raise SiteError("x_page", text) from e

    async def rest(self, name: str) -> None:
        """Ish tugadi: sahifa fonda o'zi so'rov yuborib va xotira egallab turmasin."""
        if self.light:
            return await self.reset(name)
        item = self._pages.get(name)
        try:
            if item:
                await item[1].goto("about:blank", timeout=5000)
        except Exception:
            pass

    async def page(self, name: str):
        async with self._lock:
            if self._browser is None or not self._browser.is_connected():
                self._pages.clear()
                self._browser = await self._launch()
            item = self._pages.get(name)
            if item and not item[1].is_closed() and time.monotonic() - item[2] < 6 * 3600:
                return item[1]
            if item:
                await self._close(item[0])
            context = await self._browser.new_context(locale="uz-UZ", timezone_id="Asia/Tashkent")
            page = await context.new_page()
            self._pages[name] = (context, page, time.monotonic())
            return page

    @staticmethod
    async def _close(thing) -> None:
        try:
            await asyncio.wait_for(thing.close(), 10)
        except Exception:
            pass

    async def reset(self, name: str) -> None:
        async with self._lock:
            item = self._pages.pop(name, None)
            if item:
                await self._close(item[0])

    async def close(self) -> None:
        if self._browser:
            await self._close(self._browser)
        self._browser = None
        await self._stop()


def _check(status: int, retry_after: str | None = None) -> None:
    if status in (403, 429):
        raise SiteBlocked("x_denied", retry_after=_seconds(retry_after), n=status)
    if status == 424:
        raise SiteError("x_break")
    if status >= 400:
        raise SiteError("x_http", n=status)


# ---------------------------------------------------------------- avtobus

def parse_bus_trips(data: dict, base: str, frm: str, to: str) -> tuple[list[Trip], list[str]]:
    """Reyslar ro'yxati va javob qaysi kunlarni qamrab olgani.

    Javobdagi birinchi va oxirgi kun faqat sanoq uchun beriladi (reyslari bo'sh), shuning uchun ular hisobga kirmaydi.
    """
    if data.get("errors"):
        err = data["errors"]
        raise SiteError("x_site", x=str(err.get("message") if isinstance(err, dict) else err)[:200])
    days = data.get("data") or []
    trips = []
    for day in days:
        for p in day.get("trips") or []:
            depart = datetime.fromisoformat(p["departure_at"])
            arrive = datetime.fromisoformat(p.get("arrive_at") or p["departure_at"])
            route = p.get("route_name_uz") or p.get("route_name") or "Avtobus"
            redirect = p.get("redirect_url")
            api, date = p.get("api_id") or 0, p.get("trip_date") or depart.date().isoformat()
            trips.append(Trip(
                mode="bus", key=f"{api}-{p['id']}", label=f"{depart:%H:%M} {route}", depart=depart,
                arrive=arrive if arrive > depart else None,       # ba'zi yo'nalishda sayt yetib borish vaqtini bermaydi
                open=max(0, int(p["seats"]) - int(p["sold_seats"])), price=int(p.get("price") or 0) or None,
                info=p.get("bus_model_name") or "",
                names=(route, p.get("route_name_ru") or route, p.get("route_name_en") or route),
                url=redirect or f"{base}/tickets/{frm}/{to}/{date}/{p['id']}/{api}", checkable=not redirect))
    names = [d["name"] for d in days]
    covered = names[1:-1] if len(names) > 2 else names
    return sorted(trips, key=lambda t: (t.depart, t.label)), covered


def parse_bus_seats(data: dict) -> tuple[int, ...]:
    """Joylar xaritasi: tanlab bo'ladigan o'rinlar (sotilgan, band va rezervdagilar chiqarib tashlanadi)."""
    if data.get("errors"):
        err = data["errors"]
        raise SiteError("x_site", x=str(err.get("message") if isinstance(err, dict) else err)[:200])
    d = data.get("data") or {}
    seats = {s["seat_number"] for s in d.get("all_seats") or [] if s.get("seat_number")}
    if not seats:
        raise SiteError("x_map")
    taken = set((d.get("trip_data") or {}).get("sold_seats") or []) | set(d.get("reserved_seats") or [])
    return tuple(sorted(seats - taken))


class Avtoticket:
    title = "avtoticket.uz"

    def __init__(self, browser: Browser, base: str, timeout: float = 30):
        self.browser, self.base, self.timeout = browser, base, timeout * 1000

    async def _visit(self, url: str, needle: str) -> dict:
        """Sahifani ochadi va sahifaning o'zi so'ragan `needle` javobini qaytaradi."""
        async with self.browser.visit():
            page = await self.browser.page("bus")
            try:
                async with page.expect_response(lambda r: needle in r.url, timeout=self.timeout) as waiting:
                    opened = await page.goto(url, wait_until="commit", timeout=self.timeout)
                    if opened:
                        _check(opened.status, opened.headers.get("retry-after"))
                answer = await waiting.value
                _check(answer.status, answer.headers.get("retry-after"))
                return json.loads(await answer.text())
            finally:
                await self.browser.rest("bus")

    async def trips(self, frm: str, to: str, date: str) -> tuple[list[Trip], list[str]]:
        data = await self._visit(f"{self.base}/trips/{frm}/{to}/{date}", "/api/api-trips")
        return parse_bus_trips(data, self.base, frm, to)

    async def seats(self, trip: Trip) -> tuple[int, ...]:
        return parse_bus_seats(await self._visit(trip.url, "/api/bus/"))

    async def reset(self) -> None:
        await self.browser.reset("bus")


# ---------------------------------------------------------------- poyezd

# saytda vagon turi goh o'zbekcha ("Plaskartli", "O'rindiqli"), goh ruscha keladi
CLASS_WORDS = (("plas", "Plaskart"), ("плац", "Plaskart"), ("kup", "Kupe"), ("куп", "Kupe"), ("sv", "SV"), ("св", "SV"),
               ("rindiq", "O'tirish joyi"), ("tir", "O'tirish joyi"), ("сид", "O'tirish joyi"),
               ("umum", "Umumiy"), ("общ", "Umumiy"), ("lyuks", "Lyuks"), ("люкс", "Lyuks"),
               ("yumsh", "Yumshoq"), ("мягк", "Yumshoq"))
BRANDS = {"пассажирский": "Yo'lovchi", "скорый": "Tezyurar"}
BRAND_NAMES = {"Yo'lovchi": ("Yo'lovchi", "Пассажирский", "Passenger"), "Tezyurar": ("Tezyurar", "Скорый", "Express")}


def class_name(kind: str) -> str:
    return next((name for word, name in CLASS_WORDS if word in kind.lower()), kind)


def train_link(base: str, frm: str, to: str, day: str, number: str) -> str:
    """Saytning tashqi havolalar uchun sahifasi: shu poyezdni o'zi topadi va vagon tanlashni ochadi."""
    return f"{base}/uz/pages/controller?" + urlencode({"date": day, "f": frm, "t": to, "number": number})


def parse_trains(trains: list[dict], base: str, frm: str, to: str) -> list[Trip]:
    out = []
    for t in trains:
        classes = []
        for c in t.get("cars") or []:
            prices = [x["tariff"] for x in c.get("tariffs") or [] if x.get("tariff")]
            d = c.get("seatDetail") or {}
            down, up = d.get("down", 0) + d.get("lateralDn", 0), d.get("up", 0) + d.get("lateralUp", 0)
            classes.append(SeatClass(
                name=class_name(str(c.get("type") or "?")), free=int(c.get("freeSeats") or 0),
                price=int(min(prices)) if prices else None, down=down, up=up))
        brand = str(t.get("brand") or "")
        brand, number = BRANDS.get(brand.lower(), brand), str(t["number"])
        arrive = t.get("arrivalDate")
        out.append(Trip(
            mode="train", key=number, label=f"{number} {brand}".strip(),
            names=tuple(f"{number} {x}".strip() for x in BRAND_NAMES.get(brand, (brand,) * 3)),
            depart=datetime.strptime(t["departureDate"], "%d.%m.%Y %H:%M"),
            arrive=datetime.strptime(arrive, "%d.%m.%Y %H:%M") if arrive else None,
            open=sum(c.free for c in classes), price=min((c.price for c in classes if c.price and c.free), default=None),
            info="", url=train_link(base, frm, to, t["departureDate"][:10], number), classes=tuple(classes)))
    return sorted(out, key=lambda t: t.depart)


# Sayt oxirgi qidiruvni sessionStorage'da eslab qoladi va formani shundan to'ldiradi. Biz ham shu yerga yozamiz.
FILL_JS = """(q) => {
  const put = (k, v) => sessionStorage.setItem(k, v);
  put('sf-name', q.from); put('sf-code', q.fromCode); put('st-name', q.to); put('st-code', q.toCode);
  put('foundTrains', JSON.stringify({directions: {forward: {trains: [], date: q.date}}, kutish: true}));
  sessionStorage.removeItem('trainsList'); sessionStorage.removeItem('savedData');
}"""

# Natija ustidagi "Dush 28 dek" kabi kunlar: shu yo'nalishning yonidagi kuni bo'lsa, o'shani bosamiz (sahifa qayta ochilmaydi).
DAY_JS = """(want) => {
  const utc = (t) => { const [d, m, y] = t.split('.').map(Number); return Date.UTC(y, m - 1, d); };
  const tabs = [...document.querySelectorAll('.close-dates__item')];
  const now = tabs.findIndex((t) => t.classList.contains('selected'));
  const shown = (JSON.parse(sessionStorage.getItem('foundTrains') || '{}').directions || {}).forward;
  if (now < 0 || !shown || !shown.date) return false;
  const shift = Math.round((utc(want) - utc(shown.date)) / 864e5);
  if (!shift || !tabs[now + shift]) return false;
  tabs[now + shift].click();
  return true;
}"""

RESULT_JS = """(want) => {
  const f = JSON.parse(sessionStorage.getItem('foundTrains') || '{}');
  const d = (f.directions || {}).forward;
  return d && !f.kutish && d.date === want ? JSON.stringify(d.trains || []) : null;
}"""


class Railway:
    title = "eticket.uzrailpass.uz"
    search_url = "/handbook/trains/list"

    def __init__(self, browser: Browser, base: str, timeout: float = 30):
        self.browser, self.base, self.timeout = browser, base, timeout
        self._route = None       # hozir sahifada qaysi yo'nalish natijasi turibdi
        self._had: set = set()   # poyezdi bor deb ko'rilgan kunlar
        self._searches = 0

    async def trains(self, frm: str, to: str, date: str) -> list[Trip]:
        for attempt in range(2):
            async with self.browser.visit():
                status, reason, trains = await self._search(frm, to, date)
            if status == 403 and not attempt:      # sayt aytganidek: sahifani yangilab, qidiruvni qaytadan boshlaymiz
                log.info("Poyezd sayti sahifani yangilashni so'radi (%s)", reason or status)
                await self.reset()
                continue
            break
        if status == 403:
            raise SiteBlocked("x_denied", reason, n=status)
        _check(status)
        self._searches += 1
        if self.browser.light and self._searches % 40 == 0:    # sahifa xotirada shishib ketmasin
            await self.reset()
        if not trains and (frm, to, date) in self._had:   # avval poyezd bor edi: adashmaslik uchun yana bir marta so'raymiz
            self._had.discard((frm, to, date))
            return await self.trains(frm, to, date)
        if trains:
            self._had.add((frm, to, date))
        return parse_trains(trains, self.base, frm, to)

    async def _search(self, frm: str, to: str, date: str) -> tuple[int, str, list[dict]]:
        page, want = await self.browser.page("train"), "{2}.{1}.{0}".format(*date.split("-"))
        answers: list = []
        on_answer = lambda r: answers.append(r) if self.search_url in r.url else None
        page.on("response", on_answer)
        try:
            same = self._route == (frm, to) and page.url.startswith(self.base)
            if not (same and await page.evaluate(DAY_JS, want)):
                await self._form(page, frm, to, want)
            return await self._wait(page, answers, want)
        finally:
            page.remove_listener("response", on_answer)

    async def _form(self, page, frm: str, to: str, want: str) -> None:
        self._route = None
        if not page.url.startswith(self.base):       # avval sayt oddiy tashrifdagidek to'liq ochilsin
            await self._open(page, "/uz/home", 8000)
        await page.evaluate(FILL_JS, {"from": places.by_rail(frm).name, "fromCode": frm,
                                      "to": places.by_rail(to).name, "toCode": to, "date": want})
        await self._open(page, "/uz/pages/trains-page", 4000)
        await page.locator(".search-trains__form button[type=submit]").click(timeout=self.timeout * 1000)
        self._route = (frm, to)

    async def _open(self, page, path: str, settle: int) -> None:
        opened = await page.goto(self.base + path, wait_until="load", timeout=self.timeout * 1000)
        if opened:
            _check(opened.status, opened.headers.get("retry-after"))
        try:
            await page.wait_for_load_state("networkidle", timeout=settle)
        except PlaywrightTimeout:
            pass

    async def _wait(self, page, answers: list, want: str) -> tuple[int, str, list[dict]]:
        """Sayt javobini kutadi. 403 dan keyin saytning o'zi yana bir marta urinadi, shuning uchun darhol taslim bo'lmaymiz."""
        end, bad_since, status, read = time.monotonic() + self.timeout, 0.0, 0, 0
        while time.monotonic() < end:
            await asyncio.sleep(0.15)
            status = answers[-1].status if answers else 0
            if status >= 400:
                bad_since = bad_since or time.monotonic()
                if time.monotonic() - bad_since > (4 if status == 403 else 0):
                    self._route = None
                    if status == 429 or status == 403 and "block" in (await self._text(answers[-1])).lower():
                        raise SiteBlocked("x_often", retry_after=_seconds(answers[-1].headers.get("retry-after")))
                    return status, _risk(await self._text(answers[-1])), []
                continue
            bad_since = 0.0
            if status:
                try:
                    found = await page.evaluate(RESULT_JS, want)
                except PlaywrightError:      # sayt natijani ko'rsatish uchun sahifani almashtiryapti
                    continue
                if found is not None:
                    try:                     # keyingi kunga shu sahifadan o'tish uchun natija chizilishini kutamiz
                        await page.locator(".close-dates__item.selected").wait_for(timeout=8000)
                    except PlaywrightError:
                        self._route = None
                    return 200, "", json.loads(found)
                if read != len(answers):
                    read = len(answers)
                    if self._empty(await self._text(answers[-1])):   # shu kunga poyezd yo'q
                        self._route = None                           # bunda sayt kunlar qatorini ham yopadi
                        return 200, "", []
        self._route = None
        raise SiteError("x_result" if status else "x_silent", f"{want}, {page.url}")

    def _empty(self, body: str) -> bool:
        """Poyezd topilmagan kunda javob {"data": {"directions": {}}} bo'ladi va sahifada hech narsa saqlanmaydi."""
        try:
            data = json.loads(body).get("data")
        except (ValueError, AttributeError):      # sahifa almashib, javobni o'qib bo'lmadi: natijani sahifadan kutamiz
            return False
        if not isinstance(data, dict):            # sayt 200 qaytardi, lekin natija o'rnida xato
            self._route = None
            raise SiteError("x_unclear", body[:200])
        return not (data.get("directions") or {}).get("forward")

    @staticmethod
    async def _text(answer) -> str:
        try:
            return await asyncio.wait_for(answer.text(), 3)
        except Exception:
            return ""

    async def reset(self) -> None:
        self._route = None
        await self.browser.reset("train")


def _seconds(value: str | None) -> float:
    return float(value) if (value or "").isdigit() else 0


def _risk(text: str) -> str:
    """Sayt rad etish sababini shunday yozadi: {"parameters": {"riskCode": "...", "reason": "..."}}."""
    try:
        p = json.loads(text).get("parameters") or {}
        return " ".join(str(p[k]) for k in ("riskCode", "reason") if p.get(k))
    except (ValueError, AttributeError):
        return ""
