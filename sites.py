"""Saytlardan bo'sh joylarni o'qish.

Ikkala sayt ham fonda ochilgan oddiy brauzer (Edge/Chrome) orqali o'qiladi. Sayt bir marta ochiladi, keyin bot odam kabi
sayt ichida sahifadan sahifaga o'tadi va sahifaning o'zi so'ragan javobni o'qiydi:
  * avtoticket.uz  — reyslar sahifasi va reysning joylar xaritasi.
    (Sayt API'si begona dasturlarga yopiq: "origin is not allowed", shuning uchun uni chetlab o'tmaymiz.)
  * eticket.uzrailpass.uz — saytning tashqi havolalar uchun sahifasi (/pages/controller): qidiruvni saytning o'zi bajaradi.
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

# kichik serverda (512 MB) brauzer kamroq xotira olsin; to'lov va hisoblagich skriptlari botga kerak emas
LIGHT_ARGS = ["--disable-gpu", "--in-process-gpu", "--renderer-process-limit=1", "--disable-site-isolation-trials",
              "--disable-remote-fonts", "--js-flags=--max-old-space-size=160,--max-semi-space-size=2",
              "--host-resolver-rules=MAP js.stripe.com ~NOTFOUND,MAP *.google-analytics.com ~NOTFOUND,"
              "MAP www.googletagmanager.com ~NOTFOUND"]


# Brauzer uzoq ishlasa, xotirasi asta-sekin shishadi (Playwright har bir so'rovni sahifa yopilguncha saqlaydi).
REUSE = 100               # shuncha murojaatdan keyin sahifa yangisiga almashadi
FRESH = 6 * 3600          # va shuncha soniyada bir marta brauzerning o'zi qaytadan ochiladi


@dataclass
class Tab:
    context: object
    page: object
    uses: int = 1


class Browser:
    """Bitta ko'rinmas brauzer, har bir sayt uchun alohida sahifa."""

    def __init__(self, choice: str = "auto", light: bool = False):
        self.choice, self.light = choice, light
        self.patience = 90 if light else 30                   # kuchsiz protsessorda sahifa sekin ochiladi
        self._turn = asyncio.Semaphore(1 if light else 2)     # va bir vaqtda faqat bitta sahifa ishlaydi
        self._pw = None
        self._browser = None
        self._pages: dict[str, Tab] = {}
        self._opened = 0.0        # brauzer qachon ochilgan
        self._active = 0          # hozir nechta murojaat ketyapti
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
            self._active += 1
            try:
                if self._active == 1 and self._browser and time.monotonic() - self._opened > FRESH:
                    await self.close()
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
                    for tab in list(self._pages.values()):
                        await self._close(tab.context)
                    self._pages.clear()
                raise SiteError("x_page", text) from e
            finally:
                self._active -= 1

    async def page(self, name: str):
        async with self._lock:
            if self._browser is None or not self._browser.is_connected():
                self._pages.clear()
                self._browser, self._opened = await self._launch(), time.monotonic()
            tab = self._pages.get(name)
            if tab and not tab.page.is_closed() and tab.uses < REUSE:
                tab.uses += 1
                return tab.page
            if tab:
                await self._close(tab.context)
            context = await self._browser.new_context(locale="uz-UZ", timezone_id="Asia/Tashkent")
            page = await context.new_page()
            page.set_default_timeout(self.patience * 1000)
            self._pages[name] = Tab(context, page)
            return page

    @staticmethod
    async def _close(thing) -> None:
        try:
            await asyncio.wait_for(thing.close(), 10)
        except Exception:
            pass

    async def reset(self, name: str) -> None:
        async with self._lock:
            tab = self._pages.pop(name, None)
            if tab:
                await self._close(tab.context)

    async def close(self) -> None:
        async with self._lock:
            if self._browser:
                await self._close(self._browser)
            self._browser = None
            self._pages.clear()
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


# Sayt Vue'da yozilgan: ichkarida sahifadan sahifaga uning o'z yo'riqchisi (router) bilan o'tamiz, sahifa qayta yuklanmaydi.
BUS_GO_JS = """async (path) => {
  const app = (document.querySelector('#app') || {}).__vue_app__;
  const router = app && app.config.globalProperties.$router;
  if (!router) return false;
  if (location.pathname !== '/faq') await router.push('/faq');      // bir sahifani qayta ochish uchun avval undan chiqamiz
  if (path !== '/faq') await router.push(path);
  return true;
}"""


class Avtoticket:
    title = "avtoticket.uz"

    def __init__(self, browser: Browser, base: str, timeout: float = 0):
        self.browser, self.base, self.timeout = browser, base, (timeout or browser.patience) * 1000

    async def _visit(self, path: str, needle: str, **asked) -> dict:
        """Sayt ichida `path` sahifasiga o'tadi va sahifaning o'zi so'ragan javobni qaytaradi (`asked`: so'rovdagi qiymatlar)."""
        try:
            return await self._ask(path, lambda r: needle in r.url and _asked(r, asked))
        except SiteError:
            await self.reset()        # kechikib kelgan javob keyingi so'rovga aralashib ketmasin
            raise

    async def _ask(self, path: str, ours) -> dict:
        async with self.browser.visit():
            page = await self.browser.page("bus")
            async with page.expect_response(ours, timeout=self.timeout) as waiting:
                if not await self._inside(page, path):
                    opened = await page.goto(self.base + path, wait_until="commit", timeout=self.timeout)
                    if opened:
                        _check(opened.status, opened.headers.get("retry-after"))
            answer = await waiting.value
            _check(answer.status, answer.headers.get("retry-after"))
            data = json.loads(await answer.text())
            await self._inside(page, "/faq")            # kutish paytida sahifa o'zi so'rov yuborib turmasin
            return data

    async def _inside(self, page, path: str) -> bool:
        if not page.url.startswith(self.base):          # sayt hali ochilmagan
            return False
        try:
            return await page.evaluate(BUS_GO_JS, path)
        except PlaywrightError:
            return False

    async def trips(self, frm: str, to: str, date: str) -> tuple[list[Trip], list[str]]:
        data = await self._visit(f"/trips/{frm}/{to}/{date}", "/api/api-trips", date=date, to=to, **{"from": frm})
        return parse_bus_trips(data, self.base, frm, to)

    async def seats(self, trip: Trip) -> tuple[int, ...]:
        return parse_bus_seats(await self._visit(trip.url.removeprefix(self.base), "/api/bus/"))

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


# Sayt Angular'da yozilgan: ichki havolaga o'tishni brauzer tarixi orqali bildiramiz, sahifa qayta yuklanmaydi.
RAIL_GO_JS = """async (path) => {
  const go = (p) => { history.pushState(null, '', p); dispatchEvent(new PopStateEvent('popstate', {state: null})); };
  go('/uz/pages/how-to-buy');                          // bir sahifani qayta ochish uchun avval undan chiqamiz
  await new Promise((done) => setTimeout(done, 200));
  go(path);
}"""


class Railway:
    title = "eticket.uzrailpass.uz"
    search_url = "/handbook/trains/list"

    def __init__(self, browser: Browser, base: str, timeout: float = 0):
        self.browser, self.base, self.timeout = browser, base, timeout or browser.patience
        self._had: set = set()   # poyezdi bor deb ko'rilgan kunlar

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
        if not trains and (frm, to, date) in self._had:   # avval poyezd bor edi: adashmaslik uchun yana bir marta so'raymiz
            self._had.discard((frm, to, date))
            return await self.trains(frm, to, date)
        if trains:
            self._had.add((frm, to, date))
        return parse_trains(trains, self.base, frm, to)

    async def _search(self, frm: str, to: str, date: str) -> tuple[int, str, list[dict]]:
        page = await self.browser.page("train")
        path = "/uz/pages/controller?" + urlencode({"date": "{2}.{1}.{0}".format(*date.split("-")), "f": frm, "t": to})
        answers: list = []
        ours = dict(date=date, depStationCode=frm, arvStationCode=to)
        on_answer = lambda r: answers.append(r) if self.search_url in r.url and _asked(r, ours) else None
        page.on("response", on_answer)
        try:
            if not page.url.startswith(self.base):       # avval sayt oddiy tashrifdagidek to'liq ochilsin
                await self._open(page, "/uz/home")
            await page.evaluate(RAIL_GO_JS, path)
            found = await self._wait(answers, self.timeout / 2)
            if not found:                                # ichki o'tish ishlamadi: havolani to'liq ochamiz
                await self._open(page, path, settle=0)
                found = await self._wait(answers, self.timeout)
            if not found:
                await self.reset()
                raise SiteError("x_silent", f"{path}, {page.url}")
            return found
        finally:
            page.remove_listener("response", on_answer)

    async def _open(self, page, path: str, settle: int = 10000) -> None:
        opened = await page.goto(self.base + path, wait_until="load" if settle else "commit", timeout=self.timeout * 1000)
        if opened:
            _check(opened.status, opened.headers.get("retry-after"))
        if settle:
            try:
                await page.wait_for_load_state("networkidle", timeout=settle)
            except PlaywrightTimeout:
                pass

    async def _wait(self, answers: list, timeout: float) -> tuple[int, str, list[dict]] | None:
        """Sayt javobini kutadi. 403 dan keyin saytning o'zi yana bir marta urinadi, shuning uchun darhol taslim bo'lmaymiz."""
        end, bad_since = time.monotonic() + timeout, 0.0
        while time.monotonic() < end or bad_since:
            await asyncio.sleep(0.1)
            if not answers:
                continue
            answer = answers[-1]
            if answer.status < 400:
                return 200, "", self._read(await asyncio.wait_for(answer.text(), 15))
            bad_since = bad_since or time.monotonic()
            if time.monotonic() - bad_since > (self.timeout / 6 if answer.status == 403 else 0):
                body = await self._text(answer)
                if answer.status == 429 or answer.status == 403 and "block" in body.lower():
                    raise SiteBlocked("x_often", retry_after=_seconds(answer.headers.get("retry-after")))
                return answer.status, _risk(body), []
        return None

    @staticmethod
    def _read(body: str) -> list[dict]:
        """Poyezdlar ro'yxati. Poyezd yo'q kunda javob {"data": {"directions": {}}} bo'ladi."""
        data = json.loads(body).get("data")
        if not isinstance(data, dict):            # sayt 200 qaytardi, lekin natija o'rnida xato
            raise SiteError("x_unclear", body[:200])
        return ((data.get("directions") or {}).get("forward") or {}).get("trains") or []

    @staticmethod
    async def _text(answer) -> str:
        try:
            return await asyncio.wait_for(answer.text(), 5)
        except Exception:
            return ""

    async def reset(self) -> None:
        await self.browser.reset("train")


def _asked(answer, values: dict) -> bool:
    """Javob aynan shu so'rovniki ekanini tekshiradi (oldingisi kechikib kelgan bo'lishi mumkin)."""
    try:
        body = answer.request.post_data_json or {}
        body = (body.get("directions") or {}).get("forward") or body
        return all(str(body[k]) == str(v) for k, v in values.items() if k in body)
    except Exception:
        return True


def _risk(text: str) -> str:
    """Sayt rad etish sababini shunday yozadi: {"parameters": {"riskCode": "...", "reason": "..."}}."""
    try:
        p = json.loads(text).get("parameters") or {}
        return " ".join(str(p[k]) for k in ("riskCode", "reason") if p.get(k))
    except (ValueError, AttributeError):
        return ""


def _seconds(value: str | None) -> float:
    return float(value) if (value or "").isdigit() else 0
