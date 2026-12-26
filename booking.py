"""Pro: joy chiqqan zahoti uni yo'lovchi nomiga band qilish.

Bot saytda odam bosadigan tugmalarni bosadi: hisobga kiradi, joyni tanlaydi, yo'lovchi shaklini to'ldiradi, to'lov usulini tanlaydi
va bankning sahifasi oldida TO'XTAYDI. Chipta uchun kartani bot so'ramaydi va ko'rmaydi.

Poyezdda avto-bron yoqilgan (config.py: rail_desk = True). Temir yo'l sayti kirishda reCAPTCHA v3 tekshiradi, bot
buni kutadi va o'tadi. Login/parolni sekin, odamdek kiritadi.

Hisob bitta, uni admin ulaydi. Yo'lovchining ma'lumoti har kimning o'z profilidan olinadi, kartani ham har kim o'zi kiritadi:
  * avtobus: saytning to'lov sahifasini hisobga kirmagan odam ham ocha oladi;
  * poyezd: sayt odamni bankning alohida sahifasiga yuboradi (PAGES), uni ham hisobga kirmasdan ochsa bo'ladi.

Qoidalar (sayt ham, boshqa yo'lovchilar ham zarar ko'rmasin):
  * bitta so'rov = bitta yo'lovchi, bitta joy;
  * poyezd sayti bitta hisobda bir vaqtda faqat bitta to'lanmagan bronga ruxsat beradi (RISK_ACTIVE_LIMIT, 25.12.2026 da ko'rilgan).
    Bot buni aylanib o'tmaydi: qolganlar navbat kutadi, ularga joy havolasi darhol boradi, xohlasa, o'zi oladi. Fikridan qaytgan odam
    bronni bekor qilsa, hisob muddatni kutmasdan bo'shaydi;
  * to'lanmagan bron o'zi qayta ochilmaydi, qidiruvni odam davom ettiradi;
  * sayt odam ekanini tasdiqlashni (rasm, SMS kod) so'rasa, bot to'xtaydi va adminga yozadi, uni chetlab o'tmaydi;
  * poyezd saytining kirish sahifasida ko'rinmas tekshiruv (reCAPTCHA v3) ham bor. Bot unga aralashmaydi: tugashini kutadi, sayt rad etsa,
    o'zi yozganidek ("qaytadan urinib ko'ring") yana bir marta bosadi va shundan keyin to'xtaydi.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import re
import secrets
import time
from collections import defaultdict
from dataclasses import dataclass, replace
from urllib.parse import quote, urlencode, urlsplit

from playwright.async_api import Error as PlaywrightError
from playwright.async_api import TimeoutError as PlaywrightTimeout

import texts
from people import Person
from sites import SPARE, Browser, SiteBlocked, SiteError, Status, Trip, class_name, parse_bus_seats
from storage import DB, Watch

log = logging.getLogger("bron")

HOLD = 600              # saytlar bronni taxminan shuncha soniya ushlab turadi
RAIL_HOLD = 750         # poyezd sayti: joy band bo'lganidan to'lov muddati tugaguncha
RAIL_SPARE = 10         # muddat tugagach, sayt joyni bo'shatib ulgursin
FULL_WAIT = 120         # hisobda bot bilmaydigan to'lanmagan bron turgan bo'lsa (admin saytda o'zi band qilgan), shuncha soniyadan keyin yana urinamiz
FULL_TRIES = 8          # bitta reys uchun ko'pi bilan shuncha marta: bunday bronning o'zi ham 13 daqiqadan oshmaydi
CLOSE_AT = 90           # tugashiga shuncha qolganda to'lash yopiladi: karta va SMS kodga ulgurmay, pul yechilib, chipta chiqmay qolmasin
REMIND_AT = CLOSE_AT + 180      # to'lash yopilishidan 3 daqiqa oldin eslatma
LAST_LOOK = 35          # shuncha qolganda bankdan oxirgi marta so'raymiz: to'lab, botga qaytmagan odamning chiptasi yo'qolmasin
LOOK = 60               # eslatishdan oldin "to'langanmi" deb saytdan so'raymiz, javobini ko'pi bilan shuncha kutamiz
PAY_WAIT = 75           # bitta to'lov sahifasini ochishga ko'pi bilan shuncha soniya: navbatda boshqa bronlar ham bor
UNPAID = 4              # bir odam bir kunda shuncha bronni to'lamasa, umumiy hisobdan boshqa band qilmaymiz: sayt hisobni bloklamasin
WARM = 600              # hisobga kirilganini shuncha soniyada bir tekshirib turamiz
TRIES = 8               # bitta qidiruv uchun bir kunda ko'pi bilan shuncha urinish
REST = 3600             # hisobga kirib bo'lmasa, shu sayt uchun avto-bron shuncha dam oladi
SEAT_TRIES = 3          # avtobusda bitta joy band chiqsa, yana nechta joyni sinab ko'ramiz
FLAKY = ("x_silent", "x_page", "x_unclear", "x_browser", "be_fail")      # sabab saytning sekinligida: qayta urinsa bo'ladi


class BookError(Exception):
    """Matni i18n_pro.py dagi kalit. `site`: xato yo'lovchiga emas, hisob yoki saytning o'ziga tegishli (bir oz to'xtaymiz)."""

    def __init__(self, key: str, detail: str = "", site: bool = False, **values):
        super().__init__(f"{key} {detail}".strip())
        self.key, self.detail, self.site, self.values = key, detail, site, values


def no_entry(why: str = "") -> BookError:
    """Hisobga kirib bo'lmadi. `why`: saytning o'zi aytgan sabab, u egasiga ham ko'rsatiladi."""
    return BookError("be_login", why, site=True, x=f" ({why})" if why else "")


class SignedOut(Exception):
    """Sayt hisobdan chiqarib yuborgan: bir marta qayta kiramiz."""


@dataclass(frozen=True)
class Place:
    seat: int
    car: str = ""        # vagon raqami (avtobusda yo'q)
    kind: str = ""       # Plaskart, Kupe, ...
    berth: str = ""      # down | up | side_down | side_up
    price: int = 0


@dataclass(frozen=True)
class Page:
    """To'lov sahifasi. Uni hisobga kirmagan odam ham ochadi va kartasini o'sha yerda o'zi kiritadi."""
    url: str = ""
    name: str = ""       # poyezd: saytning to'lov oynasidagi nomi (PAGES)
    bank: str = ""       # poyezd: bankdagi to'lov raqami, sayt "to'landimi" deb shu raqam bilan so'raydi


@dataclass
class Held:
    order: str
    place: Place
    amount: int          # so'm
    until: float
    student: bool = False     # talaba chegirmasi tasdiqlandi
    note: str = ""            # chegirma tasdiqlanmagan bo'lsa, sababi (saytning gapi)
    pay_id: str = ""          # poyezd: saytdagi to'lov raqami, boshqa sahifa so'rash uchun kerak
    page: Page = Page()       # poyezdda joy band bo'lgandan keyin, bir oz kechroq tayyor bo'ladi


async def nobody(held: Held) -> None:
    """Sinovda band qilingani hech kimga aytilmaydi."""


def clean(text: str, limit: int = 160) -> str:
    """Sayt xabari jurnal va suhbat uchun: ichidagi hujjat raqami yashiriladi."""
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(text or ""))).strip()
    return re.sub(r"\b([A-Za-z]{2})?\d{6,}\b", "•••", text)[:limit]


def said(body) -> str:
    """Sayt javobidagi xato matni: {"errors": {"message": ...}}, {"errors": [{"messageUz": ...}]}, {"error": [{"message": {"uz": ...}}]}."""
    if isinstance(body, str):
        return clean(body)
    if isinstance(body, list):
        return next((x for x in map(said, body) if x), "")
    if isinstance(body, dict):
        for key in ("uz", "messageUz"):
            if isinstance(body.get(key), str) and body[key]:
                return clean(body[key])
        for key in ("errors", "error", "message", "parameters"):
            if text := said(body.get(key)):
                return text
        fields = body.get("fields")
        if isinstance(fields, dict):
            return said([v for v in fields.values()])
    return ""


async def body_of(answer) -> dict:
    try:
        body = json.loads(await asyncio.wait_for(answer.text(), 20))
    except (ValueError, asyncio.TimeoutError, PlaywrightError):
        body = {}
    return body if isinstance(body, dict) else {"response": body}


async def answer_of(answer) -> tuple[int, dict]:
    if answer.status == 401:
        raise SignedOut
    if answer.status == 429:
        raise SiteBlocked("x_often")
    return answer.status, await body_of(answer)


class Desk:
    """Bitta saytning kassasi: umumiy qism (kirish, xatolar, navbat)."""

    mode = ""
    private = True          # to'lov holatini ko'rish uchun hisobga kirish shart

    def __init__(self, browser: Browser, base: str, login: str, password: str):
        self.browser, self.base, self._login, self._password = browser, base, login, password
        self.step = ""                       # qaysi qadamda turibdi: xato chiqsa, jurnalda shu ko'rinadi
        self.tab = f"{self.mode}+bron"       # kuzatuv sahifasidan alohida

    async def _answer(self, page, ours, act) -> tuple[int, dict]:
        """`act` ni bajaradi va saytning shu so'rovga javobini kutadi. Sayt kirish sahifasiga qaytarsa, SignedOut."""
        got: list = []
        on_answer = lambda r: got.append(r) if ours(r) else None
        page.on("response", on_answer)
        try:
            await act()
            end = time.monotonic() + self.browser.patience
            while time.monotonic() < end:
                if got:
                    return await answer_of(got[0])
                if urlsplit(page.url).path.rstrip("/").endswith("/login"):
                    raise SignedOut
                await asyncio.sleep(0.05)
            raise SiteError("x_silent", self.step)
        finally:
            page.remove_listener("response", on_answer)

    async def _work(self, act, sign: bool = True):
        """Hisobga kirilgan sahifada `act(page)` ni bajaradi. Sayt hisobdan chiqarib yuborgan bo'lsa, bir marta qayta kiradi."""
        for attempt in range(2):
            try:
                async with self.browser.visit():
                    page = await self.browser.page(self.tab)
                    self.step = "kirish"
                    if sign:
                        await self._sign_in(page)
                    return await act(page)
            except SignedOut:
                self.browser.forget(self.tab)
                await self.browser.reset(self.tab)
                if attempt:
                    raise no_entry("sayt hisobdan chiqarib yuboryapti") from None
                log.info("%s: hisobga qayta kiraman", self.mode)
            except BookError:
                raise
            except SiteError as e:           # brauzer yoki sayt javob bermadi (sites.py matnlari)
                await self.browser.reset(self.tab)
                raise BookError(e.key, f"{self.step}: {e}", site=isinstance(e, SiteBlocked), **e.values) from e
        raise BookError("be_fail")

    async def book(self, trip: Trip, who: Person, classes: list[str] = (), berths: list[str] = (), dry: bool = False, told=nobody) -> Held:
        """Joyni band qiladi. `told(held)`: joy band bo'lgan zahoti chaqiriladi (poyezdda to'lov havolasi undan keyin tayyor bo'ladi).
        `dry`: hammasini to'ldiradi, lekin oxirgi tugmani bosmaydi (sinov)."""
        return await self._work(lambda page: self._book(page, trip, who, list(classes), list(berths), dry, told))

    async def paid(self, order: str, page: Page, ask: bool) -> tuple[bool | None, bytes]:
        """To'langanmi (None: bilib bo'lmadi) va chipta fayli (PDF; bo'lmasa, bo'sh). Saytning o'zi nimani ko'rsatsa, o'sha.
        `ask`: sayt to'lovni hali bilmasa, bankdan so'rattiramiz."""
        try:
            return await self._work(lambda tab: self._paid(tab, order, page, ask), sign=self.private)
        except BookError as e:
            log.warning("To'lov holati o'qilmadi (%s, %s): %s", self.mode, self.step, e)
            return None, b""

    async def warm(self) -> None:
        """Hisobga oldindan kirib qo'yadi: joy chiqqanda 5-10 soniya tejaladi."""
        async with self.browser.visit():
            await self._sign_in(await self.browser.page(self.tab))

    async def _sign_in(self, page) -> None:
        raise NotImplementedError

    async def _book(self, page, trip: Trip, who: Person, classes: list[str], berths: list[str], dry: bool, told) -> Held:
        raise NotImplementedError

    async def _paid(self, tab, order: str, page: Page, ask: bool) -> tuple[bool | None, bytes]:
        raise NotImplementedError

    def _known(self, page) -> bool:
        """Sahifa hali ochilmagan, lekin oldingi kirish eslab qolingan: qayta kirmaymiz (eskirgan bo'lsa, SignedOut chiqadi)."""
        return page.url == "about:blank" and self.browser.knows(self.tab)

    async def _challenge(self, page) -> bool:
        """Sayt odam ekanini tasdiqlashni so'rayaptimi (rasmli tekshiruv)."""
        frames = page.locator("iframe[src*='bframe'], iframe[src*='challenge'], img.at-auth__captcha_img")
        for i in range(await frames.count()):
            box = await frames.nth(i).bounding_box()
            if box and box["width"] > 60 and box["height"] > 25 and await frames.nth(i).is_visible():
                return True
        return False


# ---------------------------------------------------------------- avtobus

class BusDesk(Desk):
    mode = "bus"
    private = False

    async def _token(self, page) -> bool:
        return page.url.startswith(self.base) and bool(await page.evaluate("() => localStorage.getItem('auth_token')"))

    async def _random_mouse_move(self, page) -> None:
        """Sahifada random mouse harakati qiladi - odamdek ko'rinadi."""
        try:
            viewport = page.viewport_size
            if viewport:
                x = secrets.randbelow(viewport["width"])
                y = secrets.randbelow(viewport["height"])
                await page.mouse.move(x, y)
                await asyncio.sleep(0.1 + secrets.randbelow(20) / 100)
        except:
            pass

    async def _sign_in(self, page) -> None:
        if self._known(page) or await self._token(page):
            return
        await page.goto(self.base + "/login?redirect=" + quote("/faq"), wait_until="domcontentloaded")
        await asyncio.sleep(1 + secrets.randbelow(100) / 100)

        # Sahifani ozgina scroll qilamiz
        try:
            await page.evaluate("window.scrollBy(0, 30)")
            await asyncio.sleep(0.2)
            await page.evaluate("window.scrollBy(0, -30)")
        except:
            pass

        # Emailni sekin, odamdek kiritamiz
        email_input = page.locator("input[type=email]").first
        await self._random_mouse_move(page)
        await asyncio.sleep(0.3)
        await email_input.click()
        await asyncio.sleep(0.2)
        for char in self._login:
            await email_input.type(char, delay=80 + secrets.randbelow(70))
            if secrets.randbelow(10) == 0:
                await asyncio.sleep(0.1)

        # Parolni sekin, odamdek kiritamiz
        password_input = page.locator("input[type=password]").first
        await self._random_mouse_move(page)
        await asyncio.sleep(0.3)
        await password_input.click()
        await asyncio.sleep(0.2)
        for char in self._password:
            await password_input.type(char, delay=80 + secrets.randbelow(70))
            if secrets.randbelow(10) == 0:
                await asyncio.sleep(0.1)

        await asyncio.sleep(0.5 + secrets.randbelow(50) / 100)
        async with page.expect_response(lambda r: "/api/v2/web/login" in r.url and r.request.method == "POST") as waiting:
            await page.locator("button.at-btn--primary.at-btn--block").first.click()
        answer = await waiting.value
        for _ in range(20):
            if await self._token(page):
                log.info("avtoticket.uz: hisobga kirildi")
                await self.browser.remember(self.tab, self.base)
                return
            await asyncio.sleep(0.25)
        if await self._challenge(page):
            raise BookError("be_human", site=True)
        raise no_entry(said(await body_of(answer)) or f"HTTP {answer.status}")

    async def _book(self, page, trip: Trip, who: Person, classes, berths, dry: bool, told) -> Held:
        path = urlsplit(trip.url).path                              # /tickets/{qayerdan}/{qayerga}/{kun}/{reys}/{tashuvchi}
        _, _, frm, to, day, _, api = path.split("/")
        self.step = "joylar xaritasi"
        _, data = await self._answer(page, lambda r: "/api/bus/" in r.url,
                                     lambda: page.goto(self.base + path, wait_until="commit"))
        free = parse_bus_seats(data)
        if not free:
            raise BookError("be_taken")
        agree = page.locator("button.swal2-confirm")                # "Diqqat!" oynasi
        try:
            await agree.wait_for(state="visible", timeout=8000)
            await agree.click()
            await agree.wait_for(state="hidden", timeout=5000)
        except PlaywrightTimeout:
            pass

        self.step = "joy tanlash"
        seat = None
        for n in free[:SEAT_TRIES]:
            chair = page.locator(".seat_chair.empty").filter(
                has=page.locator(".seat_chair_number", has_text=re.compile(rf"^\s*{n}\s*$"))).first
            status, body = await self._answer(page, lambda r: "choose-api-seat" in r.url, chair.click)
            got = body.get("data") or {}
            if status < 400 and not body.get("errors") and got.get("status") and not got.get("on_process"):
                seat = n
                break
        if seat is None:
            raise BookError("be_taken")
        await page.locator("button.at-btn--primary.at-btn--lg:not([disabled])").first.click()

        self.step = "yo'lovchi shakli"
        await page.locator("#nd-name0").wait_for(state="visible")
        sex = page.locator("input[name='nd-gender0'][value='%d']" % (1 if who.sex == "M" else 2))
        await page.locator("label.at-radio").filter(has=sex).first.click()
        await page.locator("#nd-name0").fill(who.full.replace("-", " ")[:40])
        await page.locator("#nd-passport-number0").fill(who.doc)
        await page.locator("#nd-birth-date0").fill(f"{who.born:%d-%m-%Y}")
        await page.locator("#nd-tel0").fill(who.phone)
        if dry:
            wrong = await self._wrong(page)
            await chair_off(page)
            return Held("SINOV", Place(seat), trip.price or 0, time.time() + HOLD,
                        note=f"xato maydonlar: {wrong}" if wrong else "hamma maydon qabul qilindi")

        self.step = "buyurtma"
        timer: list = []                                            # qancha vaqt borligini saytning o'zi aytadi
        page.on("response", on_timer := lambda r: timer.append(r) if "/api/order-data" in r.url else None)
        try:
            status, body = await self._answer(
                page, lambda r: urlsplit(r.url).path.endswith("/api/order") and r.request.method == "POST", lambda: self._submit(page))
            order = str((body.get("data") or {}).get("order_id") or "")
            if status >= 400 or not order:
                raise BookError("be_form" if status == 422 else "be_site", x=said(body) or f"HTTP {status}")
            for _ in range(60):
                if timer:
                    break
                await asyncio.sleep(0.1)
            left = 0
            if timer:
                _, info = await answer_of(timer[0])
                left = int((info.get("data") or {}).get("expiry_seconds") or 0)
        finally:
            page.remove_listener("response", on_timer)
        held = Held(order, Place(seat), trip.price or 0, time.time() + (left if 0 < left < 3600 else HOLD),
                    page=Page(f"{self.base}/payments/{frm}/{to}/{day}/{order}/{api}"))
        await told(held)
        return held

    async def _submit(self, page) -> None:
        """"To'lov" tugmasi. Biror maydon noto'g'ri bo'lsa, sayt so'rov yubormaydi: bekorga kutmay, qaysi maydonligini aytamiz."""
        await page.locator("button.at-btn--primary.at-btn--lg:not([disabled])").last.click()
        await asyncio.sleep(1)
        if wrong := await self._wrong(page):
            raise BookError("be_form", x=wrong)

    @staticmethod
    async def _wrong(page) -> str:
        names = {"nd-name0": "ism", "nd-passport-number0": "hujjat raqami", "nd-birth-date0": "tug'ilgan sana", "nd-tel0": "telefon"}
        ids = await page.locator(".at-field__control.invalid").evaluate_all("(items) => items.map((e) => e.id)")
        return ", ".join(names.get(x, x) for x in ids)

    async def _paid(self, tab, order: str, page: Page, ask: bool) -> tuple[bool | None, bytes]:
        _, body = await self._answer(tab, lambda r: "/api/order-data" in r.url and order in r.url,
                                     lambda: tab.goto(page.url, wait_until="commit"))
        await tab.goto(self.base + "/faq", wait_until="commit")
        paid = (body.get("data") or {}).get("paid")
        return (paid if isinstance(paid, bool) else None), b""


async def chair_off(page) -> None:
    """Sinovdan keyin tanlangan joyni bo'shatamiz: sahifadan chiqib, qaytadan ochsak, sayt uni o'zi tozalaydi."""
    try:
        async with page.expect_response(lambda r: "clear-on-process" in r.url, timeout=8000):
            await page.reload(wait_until="commit")
    except PlaywrightError:
        pass


# ---------------------------------------------------------------- poyezd

SIDE_FROM = 37          # plaskartda 37-54 yon joylar


def berth_of(kind: str, seat: int) -> str:
    """Joy raqamidan turi: toq pastki, juft yuqori (saytning o'z sanog'i bilan solishtirib tekshirilgan)."""
    if kind == "Plaskart":
        side = "side_" if seat >= SIDE_FROM else ""
        return side + ("down" if seat % 2 else "up")
    if kind == "Kupe":
        return "down" if seat % 2 else "up"
    return "down" if kind in ("SV", "Lyuks") else ""


def pick_place(train: dict, classes: list[str], berths: list[str]) -> Place | None:
    """Eng ma'qul bo'sh joy: avval arzonroq vagon, keyin pastki joy, hojatxona yonidagilar (33-38) oxirida."""
    order = {"down": 0, "side_down": 1, "up": 2, "side_up": 3, "": 0}
    options = []
    for group in train.get("carGroup") or []:
        kind = class_name(str(group.get("typeShow") or group.get("type") or "?"))
        if classes and kind not in classes:
            continue
        for car in group.get("cars") or []:
            for n in car.get("places") or []:
                seat = int(re.sub(r"\D", "", str(n)) or 0)
                berth = berth_of(kind, seat)
                if not seat or (berths and berth and berth not in berths):
                    continue
                near_wc = kind == "Plaskart" and 33 <= seat <= 38
                price = int(group.get("tariff") or 0)
                options.append(((price, near_wc, order[berth], str(car["number"]), seat),
                                Place(seat, str(car["number"]), kind, berth, price)))
    return min(options, key=lambda x: x[0])[1] if options else None


CARD_JS = """(car) => [...document.querySelectorAll('.cars__card')]
  .findIndex((e) => ((e.querySelector('strong') || {}).textContent || '').trim().replace(/^0+/, '') === car.replace(/^0+/, ''))"""
# ba'zi vagonlarda "Ro'yxat" ko'rinishi bo'lmasligi mumkin: u holda sxemadagi raqamni bosamiz
SCHEMA_JS = """(seat) => {
  const all = [...document.querySelectorAll('.free')].filter((e) => e.textContent.trim() === seat);
  if (!all.length) return false;
  all[all.length - 1].dispatchEvent(new MouseEvent('click', {bubbles: true}));
  return true;
}"""
TOAST = "#toast-container .toast-message, .toast-message, .ngx-toastr"
# To'lov oynasidagi usullar: bankning alohida sahifasiga olib boradiganlari, ma'qulidan boshlab -> qaysi kartalar o'tadi.
# "Shaxsiy" ni tanlasak, sayt gohida Payme'ni (kartani saytning ichida, faqat hisobga kirgan odamdan so'raydi), gohida Hamkorbank sahifasini
# beradi. "Korporativ" esa doim o'sha Hamkorbank sahifasini ochadi: saytga ketadigan so'rov ikkalasida bir xil (25.12.2026 da haqiqiy
# buyurtmada ko'rilgan). Qolgan ikkitasi Visa va Mastercard uchun.
PAGES = {"Korporativ": "local", "Xalqaro": "foreign", "Trainhub": "foreign"}
DONE = "ORDER_COMPLETED_SUCCESSFULLY"                                 # "Faol chiptalar" da: to'langan va chiptasi tayyor


class RailDesk(Desk):
    mode = "train"

    async def _until(self, page) -> float:
        """Kirish qachongacha amal qiladi (unix soniya). -1 = kirilmagan, 0 = muddati ko'rsatilmagan."""
        return await page.evaluate("""() => {
          const token = sessionStorage.getItem('token');
          if (!token) return -1;
          try {
            return JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).exp || 0;
          } catch (e) { return 0; }
        }""") if page.url.startswith(self.base) else -1

    async def _token(self, page) -> bool:
        until = await self._until(page)
        return until == 0 or until > time.time() + SPARE

    async def _random_mouse_move(self, page) -> None:
        """Sahifada random mouse harakati qiladi - odamdek ko'rinadi."""
        try:
            viewport = page.viewport_size
            if viewport:
                x = secrets.randbelow(viewport["width"])
                y = secrets.randbelow(viewport["height"])
                await page.mouse.move(x, y)
                await asyncio.sleep(0.1 + secrets.randbelow(20) / 100)  # 100-300ms
        except:
            pass

    async def _sign_in(self, page) -> None:
        if self._known(page) or await self._token(page):
            return
        await page.goto(self.base + "/uz/auth/login", wait_until="domcontentloaded")
        await asyncio.sleep(1 + secrets.randbelow(100) / 100)  # 1-2 sahifa yuklanishini kutamiz

        # Sahifani ozgina scroll qilamiz
        try:
            await page.evaluate("window.scrollBy(0, 50)")
            await asyncio.sleep(0.2)
            await page.evaluate("window.scrollBy(0, -50)")
        except:
            pass

        email = page.locator("input[formcontrolname=email]")
        if "@" in self._login:                                       # odatda telefon bo'limi ochiq turadi
            tab = page.get_by_text(re.compile(r"^\s*pochta\s*$", re.I)).first
            await tab.wait_for(state="visible")
            # Tugma bosishdan oldin mouse harakati
            await self._random_mouse_move(page)
            await asyncio.sleep(0.3)
            await tab.click()
            await asyncio.sleep(0.2)
            # Emailni sekin, odamdek kiritamiz
            await email.click()
            await asyncio.sleep(0.1)
            for char in self._login:
                await email.type(char, delay=80 + secrets.randbelow(70))  # 80-150ms har bir harf
                if secrets.randbelow(10) == 0:  # 10% ehtimollik bilan ozgina to'xtatamiz
                    await asyncio.sleep(0.1)
        else:
            phone_input = page.locator("input[formcontrolname=phone]")
            await self._random_mouse_move(page)
            await asyncio.sleep(0.3)
            await phone_input.click()
            await asyncio.sleep(0.2)
            for char in self._login:
                await phone_input.type(char, delay=80 + secrets.randbelow(70))
                if secrets.randbelow(10) == 0:
                    await asyncio.sleep(0.1)

        # Parolni sekin, odamdek kiritamiz
        password_input = page.locator("input[formcontrolname=password]").first
        await self._random_mouse_move(page)
        await asyncio.sleep(0.3)
        await password_input.click()
        await asyncio.sleep(0.2)
        for char in self._password:
            await password_input.type(char, delay=80 + secrets.randbelow(70))  # 80-150ms har bir harf
            if secrets.randbelow(10) == 0:
                await asyncio.sleep(0.1)

        # Login tugmasini bosishdan oldin
        await asyncio.sleep(0.5 + secrets.randbelow(50) / 100)  # 0.5-1s kutamiz
        await self._press_login(page)
        for _ in range(int(self.browser.patience / 0.3)):            # kirilganini sayt varaqqa o'zi yozadi
            if await self._token(page):
                log.info("eticket.uzrailpass.uz: hisobga kirildi")
                await asyncio.sleep(1)                               # sayt hisob ma'lumotini ham olib ulgursin
                await self.browser.remember(self.tab, self.base, ("token", "userId", "username", "user"), await self._until(page))
                return
            await asyncio.sleep(0.3)
        raise no_entry("sayt javob bermadi")

    async def _press_login(self, page) -> None:
        """"KIRISH" ni bosadi va saytning javobini o'qiydi. Rad etilsa, BookError."""
        check = ""
        for again in (True, False):
            check = await self._checked(page, check)
            try:
                async with page.expect_response(lambda r: urlsplit(r.url).path.endswith("/api/v1/auth/login") and r.request.method == "POST") as waiting:
                    await page.locator("form button[type=submit]").first.click()
                answer = await waiting.value
            except PlaywrightTimeout:
                if await self._challenge(page):
                    raise BookError("be_human", site=True) from None
                raise
            if answer.status < 400:
                return
            if answer.status == 429:
                raise SiteBlocked("x_often")
            body = await body_of(answer)
            if not any(isinstance(x, dict) and x.get("field") == "recaptcha" for x in body.get("errors") or ()):
                raise no_entry(said(body) or f"HTTP {answer.status}")
            log.info("eticket.uzrailpass.uz: ko'rinmas tekshiruv o'tmadi%s", ", sayt so'raganidek yana bir marta urinaman" if again else "")
        raise BookError("be_robot", site=True)

    async def _checked(self, page, old: str) -> str:
        """Sayt kirishdan oldin ko'rinmas tekshiruvini o'tkazadi va natijasini varaqqa `captcha` nomi bilan yozadi. Kuchsiz serverda bu
        ancha vaqt oladi: undan oldin bosilsa, sayt "robot emasligingizni tasdiqlab bo'lmadi" deydi. `old`: ishlatib bo'lingan natija."""
        began = time.monotonic()
        # ReCAPTCHA v3 uchun ko'proq vaqt beramiz - 20-30 soniya
        max_wait = max(self.browser.patience, 20)
        while time.monotonic() - began < max_wait:
            if (now := await self._stored(page, "captcha")) and now != old:
                log.info("eticket.uzrailpass.uz: ko'rinmas tekshiruv %.0f soniyada tugadi", time.monotonic() - began)
                return now
            await asyncio.sleep(0.3)
        log.warning("eticket.uzrailpass.uz: ko'rinmas tekshiruv tugamadi")
        return old

    @staticmethod
    async def _toast(page, which: str = TOAST) -> str:
        items = page.locator(which)
        return clean(await items.first.inner_text()) if await items.count() else ""

    async def _book(self, page, trip: Trip, who: Person, classes, berths, dry: bool, told) -> Held:
        self.step = "vagonlar"
        ours = lambda end: lambda r: urlsplit(r.url).path.endswith(end) and r.request.method == "POST"
        status, body = await self._answer(page, ours("/api/v1/handbook/trains"),
                                          lambda: page.goto(trip.url, wait_until="commit"))
        if status in (403, 429) or "blocked" in json.dumps(body).lower():
            raise SiteBlocked("x_often")
        place = pick_place((body.get("data") or {}).get("train") or {}, classes, berths)
        if place is None:
            raise BookError("be_taken" if status < 400 else "be_site", x=said(body) or f"HTTP {status}")

        self.step = "vagon va joy tanlash"
        await page.locator(".cars__card").first.wait_for(state="visible")
        index = await page.evaluate(CARD_JS, place.car)
        if index < 0:
            raise BookError("be_fail", f"{place.car}-vagon sahifada topilmadi")
        await page.locator(".cars__card").nth(index).click()
        await self._choose_seat(page, place.seat)
        go_on = page.locator("button.btn-primary:not([disabled])", has_text=re.compile("Davom etish")).first
        await go_on.click()

        self.step = "yo'lovchi shakli"
        form = page.locator("form.passenger__form").first
        await form.wait_for(state="visible")
        await self._fill(page, form, who)
        note, student = "", False
        if who.discount:
            self.step = "talaba chegirmasi"
            student, note = await self._student(page, who.pinfl, ours("/privileged-users/check"))

        self.step = "band qilish"
        button = page.locator("button.btn-primary", has_text=re.compile("band qilish", re.I)).first
        for _ in range(30):                                          # shakl tekshirilib, tugma ochilguncha
            if ready := await button.is_enabled():
                break
            await asyncio.sleep(0.1)
        if dry:
            return Held("SINOV", place, place.price, time.time() + HOLD, student,
                        f"band qilish tugmasi {'faol' if ready else 'FAOL EMAS: ' + await self._form_errors(page)}")
        if not ready:
            raise BookError("be_form", x=await self._form_errors(page))
        status, body = await self._answer(page, ours("/universal-orders/reserve"), button.click)
        if (body.get("parameters") or {}).get("riskCode") == "RISK_ACTIVE_LIMIT":
            raise BookError("be_limit", said(body))
        order = body.get("response")
        if status >= 400 or not isinstance(order, str) or not order:
            raise BookError("be_site", x=said(body) or f"HTTP {status}")

        self.step = "tasdiqlash"
        try:
            await page.wait_for_url("**/pages/confirm-page**", timeout=max(90, self.browser.patience) * 1000)
        except PlaywrightTimeout:
            raise BookError("be_site", x=await self._toast(page) or "HTTP 200") from None
        left, amount = await self._summary(page)
        held = Held(order, place, amount or place.price, time.time() + left, student, note, await self._stored(page, "paymentId"))
        await told(held)                                             # odam darhol bilsin: to'lash tugmasi keyin qo'shiladi
        try:
            held.page = await self._page(page, order, PAGES)
        except SignedOut:                                            # qayta kirib, boshidan boshlasak, ikkinchi joy band bo'lib qolardi
            log.warning("To'lov sahifasi ochilmadi: sayt hisobdan chiqarib yubordi")
        held.pay_id = await self._stored(page, "paymentId") or held.pay_id
        return held

    # --- to'lov. Joy allaqachon band: bu yerdagi xato bronni buzmaydi, faqat jurnalga yoziladi.
    @staticmethod
    async def _stored(page, key: str) -> str:
        """Sayt shu varaqda eslab qolgan qiymat."""
        try:
            return await page.evaluate("(key) => sessionStorage.getItem(key) || ''", key)
        except PlaywrightError:
            return ""

    async def page(self, order: str, pay_id: str, names) -> Page:
        """Band qilib qo'yilgan buyurtma uchun to'lov sahifasi: `names` dagi usullardan birinchi ochilgani (bo'lmasa, bo'sh)."""
        await self.browser.reset(self.tab)                           # oldingi buyurtmaning izi qolmagan toza varaq
        try:
            return await self._work(lambda tab: self._page(tab, order, names, pay_id))
        except BookError as e:
            log.warning("To'lov sahifasi ochilmadi (%s): %s", self.step, e)
            return Page()
        finally:
            await self.browser.reset(self.tab)

    async def _page(self, tab, order: str, names, pay_id: str = "") -> Page:
        """`names` dagi usullarni navbat bilan tanlab, sayt odamni qaysi bank sahifasiga yuborishini aytadi. Bank sahifasini botning o'zi
        ochmaydi. `pay_id` berilsa, buyurtma qaytadan ochiladi; bo'sh bo'lsa, varaq hozir uning tasdiqlash bosqichida turibdi."""
        self.step = "to'lov sahifasi"
        away: list[str] = []

        async def outside(route) -> None:
            request = route.request
            try:
                leaving = request.is_navigation_request() and request.frame == tab.main_frame
            except PlaywrightError:
                leaving = False
            if leaving:
                away.append(request.url)
                return await route.abort("aborted")
            await route.continue_()

        foreign, link = lambda url: not url.startswith(self.base), ""
        try:
            await tab.route(foreign, outside)                        # varaq ochilishidan OLDIN: ochilayotganda qo'yilsa, brauzer uni sezmay qoladi
            for n, name in enumerate(names):
                if not link and (n or pay_id):
                    link = await self._again(tab, order, pay_id)
                if url := await asyncio.wait_for(self._choose(tab, name, link, away), PAY_WAIT):
                    log.info("To'lov sahifasi tayyor: %s, %s", name, urlsplit(url).netloc)
                    return Page(url, name, await self._stored(tab, "hamkorBankWebViewActive") if PAGES[name] == "local" else "")
        except asyncio.TimeoutError:                                 # sayt sekin: boshqa usulni ham bermaydi, odam tugma bilan qayta so'raydi
            log.warning("To'lov sahifasi ochilmadi: sayt javob bermadi")
        except PlaywrightError as e:
            log.warning("To'lov sahifasi ochilmadi: %s", str(e).splitlines()[0])
        finally:
            try:
                await tab.unroute(foreign, outside)
            except PlaywrightError:
                pass
        return Page()

    async def _again(self, tab, order: str, pay_id: str) -> str:
        """Buyurtmani qaytadan ochadigan manzil: sayt tashqi to'lov sahifasidan qaytganda shuni ochadi, to'lov oynasi o'zi chiqadi.
        To'lov raqamini sayt faqat joyni band qilgan varaqqa aytadi, shuning uchun uni yangi ochilgan varaqqa o'zimiz yozamiz."""
        items = {"paymentId": pay_id or await self._stored(tab, "paymentId"), "paymentTypesSnapshot": json.dumps({"orderId": order, "confirmData": None})}
        await tab.add_init_script(f"if (location.origin === {json.dumps(self.base)}) for (const [k, v] of Object.entries({json.dumps(items)})) "
                                  "if (sessionStorage.getItem(k) === null) sessionStorage.setItem(k, v);")
        return f"{self.base}/uz/pages/confirm-page?" + urlencode({"from": "stripe-web-payment", "orderId": order})

    async def _choose(self, tab, name: str, link: str, away: list[str]) -> str:
        """To'lov oynasida `name` usulini tanlaydi va sayt ochmoqchi bo'lgan bank sahifasini qaytaradi ("" = sayt rad etdi)."""
        away.clear()
        box, start = tab.locator(".card-type-modal").first, time.monotonic()
        press = tab.locator("button.btn-primary:visible", has_text=re.compile("Tasdiqlash")).first
        await (tab.goto(link, wait_until="commit") if link else press.click())
        waiting = bool(link)                                         # shu manzildan ochilganda oyna o'zi chiqadi
        while not await box.is_visible():
            if link and urlsplit(tab.url).path.rstrip("/").endswith("/login"):
                raise SignedOut
            if waiting and time.monotonic() - start > 15 and await press.count():
                waiting = False
                await press.click()
            await asyncio.sleep(0.1)
        card = box.locator(".card-type-card").filter(has=tab.locator(".card-type-card__title", has_text=name))
        if not await card.count():
            log.info("Sayt bu to'lov usulini taklif qilmadi: %s", name)
            return ""
        await card.first.click()
        await box.locator("label[for=cardTypeConfirm]").click()      # "Ommaviy ofertani qabul qilaman"
        await box.locator(".card-type-modal__submit").click()
        while not away:
            if text := await self._toast(tab, ".toast-error"):
                log.warning("To'lov sahifasi ochilmadi (%s): %s", name, text)
                return ""
            if tab.url.startswith("http") and not tab.url.startswith(self.base):
                away.append(tab.url)                                 # to'xtatib ulgurmadik: bank sahifasi ochilib ketdi
            await asyncio.sleep(0.1)
        return away[0]

    async def cancel(self, order: str) -> bool:
        """To'lanmagan bronni bekor qiladi. Bank sahifasidagi "Закрыть" ham odamni saytning shu sahifasiga olib boradi: u ochilishi bilan
        sayt joyni bo'shatadi."""
        async def act(tab) -> bool:
            self.step = "bekor qilish"
            status, body = await self._answer(tab, lambda r: "/universal-orders/cancel" in r.url and r.request.method == "POST",
                                              lambda: tab.goto(f"{self.base}/uz/pages/cancel-order/{order}", wait_until="commit"))
            log.info("Bron bekor qilindi: HTTP %s %s", status, said(body))
            return status < 400
        try:
            return await self._work(act)
        except BookError as e:
            log.warning("Bron bekor qilinmadi (%s): %s", self.step, e)
            return False

    async def _paid(self, tab, order: str, page: Page, ask: bool) -> tuple[bool | None, bytes]:
        done, file = await self._ticket(tab, order)
        if done is False and ask and page.bank:
            done, file = await self._ticket(tab, order, 3 if await self._ask_bank(tab, order, page.bank) else 1)
        return done, file

    async def _ask_bank(self, tab, order: str, bank: str) -> bool:
        """To'lovchi bankdan qaytganda sayt uni "To'lov amalga oshirilmoqda" sahifasida kutib oladi va to'lovni bankdan o'sha yerda so'raydi.
        Bizning to'lovchi hisobga kirmagan, unga bu sahifa ochilmaydi: uning o'rniga hisobga kirgan bot ochadi. True: sayt to'lovni ko'rdi."""
        self.step = "bankdan so'rash"
        await tab.evaluate("(items) => Object.entries(items).forEach(([k, v]) => sessionStorage.setItem(k, v))",
                           {"orderId": order, "hamkorBankWebViewActive": bank})
        status, body = await self._answer(tab, lambda r: urlsplit(r.url).path.endswith("/hamkorbank-web-view/callback-status"),
                                          lambda: tab.goto(self.base + "/uz/pages/status-check", wait_until="commit"))
        log.info("To'lov bankdan so'raldi: HTTP %s %s", status, clean(json.dumps(body, ensure_ascii=False)))
        for _ in range(16 if status < 400 else 0):                   # to'langan bo'lsa, sayt o'zi tayyor chipta sahifasiga o'tadi
            if "/current-order/" in tab.url:
                return True
            await asyncio.sleep(0.5)
        return False

    async def _ticket(self, page, order: str, looks: int = 1) -> tuple[bool | None, bytes]:
        """Hisobning "Faol chiptalar" sahifasidan: chiptasi tayyor bo'lsa, uni ham shu yerdan yuklaymiz. To'lanmagan bron ham, to'langanidan
        keyin chiptasi hali tayyor bo'lmagani ham bu yerda bir xil, "shakllanmoqda" bo'lib turadi: `looks` marta qaraymiz."""
        self.step = "chiptalar ro'yxati"
        ours = lambda r: urlsplit(r.url).path.endswith("/api/v3/query/orders/list") and r.request.method == "POST"
        for look in range(looks):
            if look:
                await asyncio.sleep(5)
            status, body = await self._answer(page, ours, lambda: page.goto(self.base + "/uz/cabinet/orders", wait_until="commit"))
            if status >= 400 or not isinstance(body.get("data"), list):
                return None, b""
            find = lambda: next((x for x in body.get("data") or [] if x.get("orderId") == order), None)
            row = find()
            if not row and int(body.get("totalElements") or 0) > len(body["data"]):                  # sahifada faqat 3 tasi ko'rinadi
                _, body = await self._answer(page, ours, lambda: page.locator("select:visible").last.select_option("50"))
                row = find()
            if row and row.get("finalStatus") == DONE:
                return True, await self._pdf(page, order)
        return False, b""

    async def _pdf(self, page, order: str) -> bytes:
        """Chipta fayli. Olinmasa ham to'langani aniq: odam uni buyurtma raqami bilan o'zi yuklab oladi."""
        try:
            async with page.expect_response(lambda r: urlsplit(r.url).path.endswith(f"/document/{order}/pdf")) as waiting:
                await page.locator(".order", has_text=order).locator("button", has_text=re.compile("Yuklash")).first.click()
            data = await (await waiting.value).body()
            if not data.startswith(b"%PDF"):                         # sayt faylni matn qilib beradi: "JVBERi0..." yoki {"pdf": "..."}
                text = json.loads(data)
                text = text.get("pdf") if isinstance(text, dict) else text
                data = base64.b64decode(re.sub(r"^data:[^,]*,|\s", "", text or ""))
        except (PlaywrightError, ValueError, TypeError) as e:
            log.warning("Chipta fayli olinmadi: %s", (str(e) or repr(e)).splitlines()[0])
            return b""
        return data if data.startswith(b"%PDF") else b""

    async def _choose_seat(self, page, seat: int) -> None:
        toggle = page.locator(".view-toggle__item")
        if await toggle.count() > 1:
            await toggle.nth(1).click()                              # "Ro'yxat": bo'sh joylar raqami bilan
            item = page.locator(".seat-list__item").filter(
                has=page.locator(".seat-list__number", has_text=re.compile(rf"^\s*{seat}\s*$"))).first
            await item.click()
        elif not await page.evaluate(SCHEMA_JS, str(seat)):
            raise BookError("be_fail", f"{seat}-joy sxemada topilmadi")

    async def _fill(self, page, form, who: Person) -> None:
        field = lambda name: form.locator(f"[formcontrolname={name}]")
        await field("lastname").fill(who.last)
        await field("firstname").fill(who.first)
        if who.mid:
            await field("midname").fill(who.mid)
        elif await (no_mid := form.get_by_text(re.compile("Sharifi yo.q"))).count():
            await no_mid.first.click()
        await field("birthDay").fill(f"{who.born:%d/%m/%Y}")
        await form.locator(".gender__man" if who.sex == "M" else ".gender__woman").click()
        if who.kind == "id":                                         # boshida "O'zbekiston passporti" tanlangan turadi
            await field("docType").click()
            await page.locator(".ng-option", has_text=re.compile(r"Shaxsni tasdiqlovchi")).first.click()
        await field("doc").fill(who.doc)
        await page.keyboard.press("Tab")
        value = re.sub(r"[^A-Z0-9]", "", (await field("doc").input_value()).upper())
        if value != who.doc:                                         # niqob boshqacha bo'lsa, harfma-harf yozamiz
            await field("doc").fill("")
            await field("doc").press_sequentially(who.doc, delay=40)

    async def _student(self, page, pinfl: str, ours) -> tuple[bool, str]:
        """Talaba chegirmasi. Tasdiqlanmasa, joy baribir to'liq narxda band qilinadi va bu odamga aytiladi."""
        mark = page.locator(".student__text", has_text=re.compile("talaba", re.I)).first
        if not await mark.count():
            return False, "bu poyezdda talaba chegirmasi ko'rsatilmagan"
        box = page.locator(".modal-layer")
        # belgining ichidagi radio saytda doim "disabled" turadi: oddiy bosish u yoqilishini kutib qolardi
        for press in (lambda: mark.click(force=True), lambda: mark.dispatch_event("click")):
            await press()
            try:
                await box.first.wait_for(state="visible", timeout=5000)
                break
            except PlaywrightTimeout:
                pass
        else:
            return False, "sayt JSHSHIR oynasini ochmadi"
        await box.locator("input.modal-input").fill(pinfl)
        status, body = await self._answer(page, ours, box.locator("button.modal-send").click)
        close = box.locator("button").last                           # natija oynasi: "Davom etish"
        try:
            await close.wait_for(state="visible", timeout=8000)
            await close.click()
            await box.first.wait_for(state="hidden", timeout=8000)
        except PlaywrightTimeout:
            pass
        return (True, "") if status < 400 else (False, said(body) or f"HTTP {status}")

    @staticmethod
    async def _form_errors(page) -> str:
        items = await page.locator("form.passenger__form .text-danger, form.passenger__form .invalid-feedback").all_inner_texts()
        return clean("; ".join(x.strip() for x in items if x.strip())) or "shakl to'liq emas"

    @staticmethod
    async def _summary(page) -> tuple[float, int]:
        """Tasdiqlash sahifasidan: qancha vaqt qoldi va jami narx."""
        for _ in range(40):
            text = await page.locator("body").inner_text()
            clock = re.search(r"bekor bo.lgunicha\s*(\d{1,2}):(\d{2})", text)
            prices = [int(re.sub(r"\D", "", x)) for x in re.findall(r"(\d[\d\s]{3,12})\s*so.m", text)]
            if clock and prices and max(prices):
                return int(clock[1]) * 60 + int(clock[2]), max(prices)
            await asyncio.sleep(0.25)
        return HOLD, 0


# ---------------------------------------------------------------- navbat va xabarlar

class Booker:
    """Kuzatuvchi topgan joyni yo'lovchi nomiga band qiladi va to'lov tugaguncha kuzatib turadi."""

    def __init__(self, cfg, db: DB, browser: Browser, tell):
        self.cfg, self.db, self.browser, self.tell = cfg, db, browser, tell
        self.busy: dict[int, str] = {}                    # hozir bron qilinayotgan qidiruvlar -> qaysi sayt
        self.near: set[int] = set()                       # hozir "to'landimi" deb tekshirilayotgan bronlar
        self.rest: dict[str, tuple[float, BookError]] = {}   # sayt -> (qachongacha dam oladi, sababi)
        self.tries: defaultdict[tuple, int] = defaultdict(int)
        self.again: dict[int, tuple] = {}                 # sayt javob bermay o'xshamagan bron: joy tursa, yana bir marta urinamiz
        self.queue: dict[int, tuple] = {}                 # hisob bo'shashini kutayotgan qidiruvlar -> (kun, reys)
        self.full = 0.0                                   # hisobda bot bilmaydigan to'lanmagan bron bor: shu vaqtgacha urinmaymiz
        self.line = asyncio.Lock()                        # bir vaqtda bitta bron
        self._desks: dict[str, Desk] = {}
        self._tasks: set[asyncio.Task] = set()
        self._warm: dict[str, float] = {}

    # --- umumiy hisob
    def desk(self, mode: str) -> Desk | None:
        pair = (self.db.account(mode) or self.cfg.logins.get(mode)) if mode in self.cfg.desks else None
        if not pair:
            return None
        desk = self._desks.get(mode)
        if desk is None or (desk._login, desk._password) != pair:
            desk = self._desks[mode] = self._new(mode, *pair)
            self.rest.pop(mode, None)
        return desk

    def _new(self, mode: str, login: str, password: str) -> Desk:
        kind, base = (BusDesk, self.cfg.avto_url) if mode == "bus" else (RailDesk, self.cfg.rail_url)
        return kind(self.browser, base, login, password)

    def problem(self, mode: str) -> BookError | None:
        """Hisobga vaqtincha kirib bo'lmayotganining sababi."""
        until, error = self.rest.get(mode, (0, None)) if self.desk(mode) else (0, None)
        return error if until > time.time() else None

    def can(self, uid: int, trip: Trip) -> bool:
        """Shu odam uchun shu reysda avto-bron ishlaydimi."""
        return bool(trip.checkable and self.db.can(uid, "auto") and self.desk(trip.mode) and not self.problem(trip.mode))

    async def connect(self, mode: str, login: str, password: str) -> None:
        """Yangi hisobni saqlashdan oldin saytga kirib tekshiradi. O'xshamasa, BookError."""
        desk = self._new(mode, login, password)
        async with self.line:
            self.browser.forget(desk.tab)
            await self.browser.reset(desk.tab)
            try:
                await desk.warm()
            except SiteError as e:
                raise BookError(e.key, str(e), **e.values) from e
            finally:
                if self.browser.light:
                    await self.browser.reset(desk.tab)
        self.db.set_account(mode, login, password)
        self._desks[mode] = desk
        self.rest.pop(mode, None)

    async def disconnect(self, mode: str) -> None:
        self.db.drop_account(mode)
        if desk := self._desks.pop(mode, None):
            self.browser.forget(desk.tab)
            await self.browser.reset(desk.tab)

    # --- bron
    def wasted(self, uid: int) -> bool:
        """Band qilib, to'lamay tashlab ketaveradigan odam: bir kunga to'xtatamiz, sayt umumiy hisobni bloklab qo'ymasin."""
        return uid != self.db.owner() and self.db.unpaid(uid, time.time() - 86400) >= UNPAID

    def _today(self, w: Watch) -> tuple:
        return w.id, time.strftime("%Y-%m-%d")

    def free_at(self, mode: str) -> float:
        """Umumiy hisob qachon bo'shaydi (0 = hozir bo'sh). Poyezdda to'lanmagan bron turganda sayt ikkinchisiga ruxsat bermaydi."""
        if mode != "train":
            return 0
        ends = [b["until"] + RAIL_SPARE for b in self.db.held() if b["mode"] == "train"]
        if not ends and "train" in self.busy.values():    # hozir band qilinyapti, aniq muddatini sayt hali aytmagan
            ends = [time.time() + RAIL_HOLD]
        end = max([self.full, *ends])
        return end if end > time.time() else 0

    def holds(self, uid: int, mode: str) -> bool:
        """Umumiy hisobni shu odamning o'z broni band qilib turibdimi (to'lanmagan yoki hozir ochilayotgani)."""
        mine = {w.id for w in self.db.watches(uid)}
        return any(b["mode"] == mode for b in self.db.held(uid)) or any(m == mode and wid in mine for wid, m in self.busy.items())

    def offer(self, w: Watch, st: Status) -> bool:
        """Kuzatuvchi yangi joy topdi: yo'lovchi biriktirilgan bo'lsa, darhol bron boshlanadi (hisob band bo'lsa, navbatga turadi)."""
        if (not self.db.person(w.person, w.user_id) or w.id in self.busy or self.tries[self._today(w)] >= TRIES
                or self.wasted(w.user_id) or not self.can(w.user_id, st.trip)):
            return False
        if self.free_at(st.trip.mode):
            self.queue[w.id] = (st.trip.date, st.trip.key)
            return False
        self.queue.pop(w.id, None)
        self.start(w, st.trip, w.person)
        return True

    def retry(self, w: Watch, st: Status) -> bool:
        """Joy hali turibdi: oldin o'xshamagan yoki navbat kutgan bronni boshlaydi."""
        if (st.trip.date, st.trip.key) not in (self.again.get(w.id), self.queue.get(w.id)) or w.id in self.busy or self.free_at(st.trip.mode):
            return False
        self.again.pop(w.id, None)
        return self.offer(w, st)

    def start(self, w: Watch, trip: Trip, person: int, manual: bool = False) -> None:
        self.busy[w.id] = trip.mode
        self.tries[self._today(w)] += 1
        self._go(self._run(w, trip, person, manual))

    async def _run(self, w: Watch, trip: Trip, pid: int, manual: bool) -> None:
        began, desk = time.monotonic(), self.desk(trip.mode)
        made: list[tuple[int, Held]] = []                 # band bo'lgan joy: (bron raqami, tafsiloti)
        if not desk:                                      # shu lahzada hisob uzib qo'yildi
            self.busy.pop(w.id, None)
            return await self._tell_failed(w, trip, no_entry())
        try:
            async with self.line:
                now, who = self.db.watch(w.id), self.db.person(pid, w.user_id)
                if not now or not who or (now.paused and not manual):
                    return
                if not self.can(w.user_id, trip):         # navbat kutguncha hisob ishlamay qoldi
                    why = self.problem(trip.mode) or no_entry()
                    raise BookError(why.key, why.detail, **why.values)
                if not self.db.can(w.user_id, "student"):
                    who = replace(who, student=False)

                async def told(held: Held) -> None:
                    log.info("BRON %s: %s %s, %.0f soniyada", trip.mode, trip.date, trip.label, time.monotonic() - began)
                    made.append((await self._held(now, trip, pid, who, held), held))

                try:
                    await desk.book(trip, who, now.classes, now.berths, told=told)
                except Exception:
                    if not made:
                        raise
                    log.exception("Joy band, lekin to'lov sahifasi olinmadi")      # odam uni tugma bilan qayta so'raydi
                if trip.mode == "train":
                    bid, held = made[0]
                    self.db.set_booking(bid, pay_id=held.pay_id, url=held.page.url, page=held.page.name, bank=held.page.bank)
                    await self.tell.pay_ready(self.db.booking(bid), who, held)
        except BookError as e:
            log.warning("Bron bo'lmadi (%s, %s): %s", trip.mode, desk.step, e)
            key = (w.id, trip.date, trip.key)
            if e.key in FLAKY and not self.tries[key]:
                self.tries[key] += 1
                self.again[w.id] = (trip.date, trip.key)
            if e.site:
                await self._rest(desk, e)
            if e.key == "be_limit":                       # joy tursa, hisob bo'shashi bilan yana urinamiz
                self.full = time.time() + FULL_WAIT
                self.tries[self._today(w)] -= 1
                self.tries["be_limit", *key] += 1
                if self.tries["be_limit", *key] < FULL_TRIES:
                    self.queue[w.id] = (trip.date, trip.key)
                if self.tries["be_limit", *key] > 1:      # bir reys haqida har safar yozavermaymiz
                    return
            await self._tell_failed(w, trip, e)
        except Exception:
            log.exception("Bronda kutilmagan xato (%s, %s)", trip.mode, desk.step)
            if not made:                                  # joy band bo'lgan bo'lsa, "bo'lmadi" deb adashtirmaymiz
                await self._tell_failed(w, trip, BookError("be_fail"))
        finally:
            self.busy.pop(w.id, None)
            await self._tidy(desk)

    async def _held(self, w: Watch, trip: Trip, pid: int, who: Person, held: Held) -> int:
        """Joy band: avval bazaga yozamiz, keyin odamga aytamiz."""
        lang = self.tell.lang(w.user_id)
        bid = self.db.add_booking(w, pid, trip.mode, trip.date, texts.trip_title(w, trip, lang), texts.seat_name(held.place, lang),
                                  held.order, held.page.url, held.amount, held.until)
        self.db.set_booking(bid, pay_id=held.pay_id)      # shu orada server qayta yonsa ham, to'lash yo'li yo'qolmaydi
        w.paused = True                                   # joy olindi: qidiruv to'xtaydi, o'zi qayta band qilavermaydi
        self.db.save(w)
        old = [s.msg_id for s in self.db.seen_open(w.id, trip.mode)]
        self.db.forget(w.id)
        try:
            self.db.set_booking(bid, msg_id=await self.tell.booked(self.db.booking(bid), who, held))
            for msg_id in old:                            # "joy chiqdi" xabari endi kerak emas
                await self.tell.delete(w.user_id, msg_id)
        except Exception as problem:
            log.warning("Bron haqidagi xabar yuborilmadi: %r", problem)
        return bid

    async def _tidy(self, desk: Desk) -> None:
        """Poyezd saytida oldingi buyurtmaning izi keyingi bronga aralashmasin; kichik serverda esa ortiqcha sahifa ochiq turmasin.
        Hisobga kirilgani eslab qolinadi, qayta kirilmaydi."""
        if self.browser.light or desk.mode == "train":
            await self.browser.reset(desk.tab)

    async def _rest(self, desk: Desk, e: BookError) -> None:
        """Hisobga kirib bo'lmadi: adminga aytamiz va bir soat urinmaymiz (sayt hisobni bloklab qo'ymasin)."""
        self.rest[desk.mode] = (time.time() + REST, e)
        try:
            await self.tell.desk_closed(desk.mode, e)
        except Exception as problem:
            log.warning("Hisob haqidagi xabar yuborilmadi: %r", problem)

    async def _tell_failed(self, w: Watch, trip: Trip, e: BookError) -> None:
        try:
            await self.tell.not_booked(w, trip, e)
        except Exception as problem:
            log.warning("Bron natijasi aytilmadi: %r", problem)

    # --- to'lov
    async def other_page(self, b, want: str) -> bool:
        """Shu bronga boshqa to'lov sahifasini oladi va bazaga yozadi. `want`: local | foreign | any (PAGES). Berilmaganlaridan boshlaydi;
        so'ralgani ochilmasa, qolganini oladi: usul almashtirilgandan keyin eski havola o'tmasligi mumkin. False: sayt hech birini bermadi."""
        desk, given = self.desk(b["mode"]), [x for x in b["page"].split(",") if x]
        if not isinstance(desk, RailDesk) or not b["pay_id"]:
            return False
        names = sorted(PAGES, key=lambda x: (want not in (PAGES[x], "any"), given.index(x) if x in given else -1))
        async with self.line:
            page = await desk.page(b["order_id"], b["pay_id"], names)
        if page.url:
            self.db.set_booking(b["id"], url=page.url, page=",".join([x for x in given if x != page.name] + [page.name]), bank=page.bank)
        return bool(page.url)

    async def check(self, b, ask: bool = True) -> bool | None:
        """Saytdan so'raydi: to'langan bo'lsa, shunday deb belgilaydi va chiptasini egasiga yuboradi. None: bilib bo'lmadi.
        `ask`: sayt hali bilmasa, bankdan ham so'rattiradi (odam to'ladim degan yoki muddat tugayotgan bo'lsa)."""
        desk = self.desk(b["mode"])
        if not desk:
            return None
        async with self.line:
            try:
                done, file = await desk.paid(b["order_id"], Page(b["url"], bank=b["bank"]), ask)
            finally:
                await self._tidy(desk)
        if done and self.db.booking(b["id"])["state"] != "paid":       # ikki joydan birdan so'ralgan bo'lishi mumkin: xabar bitta ketsin
            self.db.set_booking(b["id"], state="paid")
            await self.tell.paid(self.db.booking(b["id"]), file)
        return done

    async def drop(self, b) -> bool | None:
        """Odam fikridan qaytdi: bronni saytda bekor qiladi, hisob navbatdagi odamga darrov bo'shaydi. None: to'lab bo'lingan ekan (chiptasi
        yuborildi). False: to'langan-to'lanmaganini bilib bo'lmadi yoki sayt bekor qilmadi, bron o'z muddatigacha turadi."""
        done, desk = await self.check(b), self.desk(b["mode"])
        if done:
            return None
        if done is None or not isinstance(desk, RailDesk):
            return False
        async with self.line:
            try:
                gone = await desk.cancel(b["order_id"])
            finally:
                await self._tidy(desk)
        if gone:
            self.db.set_booking(b["id"], state="ended")
        return gone

    async def tick(self) -> None:
        for uid in self.db.pro_ended():
            await self.tell.plain(uid, "pro_ended")
        for uid, msg_id in self.db.wipe_due():
            await self.tell.delete(uid, msg_id)
        for b in self.db.held():
            left = b["until"] - time.time()
            # 1 = eslatma, 2 = to'lash yopiladi, 3 = bankdan oxirgi marta so'raymiz, 4 = saytda ham muddat tugadi
            stage = 4 if left <= -5 else 3 if left <= LAST_LOOK else 2 if left <= CLOSE_AT else 1 if left <= REMIND_AT else 0
            if (stage == 4 or stage > b["reminded"]) and b["id"] not in self.near:
                self.near.add(b["id"])
                self._go(self._due(b, stage))

    async def _due(self, b, stage: int) -> None:
        """To'lash vaqti tugayapti yoki tugadi. Avval saytdan so'raymiz: to'lab bo'lgan odamni shoshirmaylik."""
        bid, closing = b["id"], stage > 1 and b["reminded"] < 2
        try:
            self.db.set_booking(bid, reminded=stage)
            if closing:                                   # eski havola bilan to'lab yubormasin: saytning javobini kutmasdan yopamiz
                await self.tell.pay_closed(b)
            try:
                done = await asyncio.wait_for(self.check(b, ask=stage > 1), LOOK if stage < 4 else 2 * LOOK)
            except asyncio.TimeoutError:                  # navbat band yoki sayt sekin: eslatma kechikmasin
                done = None
            b = self.db.booking(bid)
            if done or b["state"] != "held":
                return
            if stage == 4:
                self.db.set_booking(bid, state="ended")
            if closing:
                await self.tell.hold_ended(b)
            elif stage == 1:
                await self.tell.hold_soon(b)
        except Exception:
            log.exception("Bron muddatini kuzatishda xato")
        finally:
            self.near.discard(bid)

    def _go(self, work) -> None:
        task = asyncio.create_task(work)
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _keep_warm(self) -> None:
        """Avto-bron kutilayotgan hisoblarga oldindan kirib turamiz: joy chiqqanda har soniya hisob."""
        for w in self.db.watches(active=True) if not self.busy else ():
            for mode in w.modes if w.person and self.db.can(w.user_id, "auto") else ():
                desk = self.desk(mode)
                if not desk or self.problem(mode) or time.time() - self._warm.get(mode, 0) < WARM:
                    continue
                self._warm[mode] = time.time()
                if self.browser.light and self.browser.knows(desk.tab):
                    continue                              # kichik serverda sahifani bekorga ochmaymiz: kirish eslab qolingan
                try:
                    async with self.line:
                        await desk.warm()
                except BookError as e:
                    log.warning("Hisobga oldindan kirib bo'lmadi (%s): %s", mode, e)
                    await self._rest(desk, e)
                except SiteError as e:
                    log.info("Hisobga oldindan kirib bo'lmadi (%s): %s", mode, e)
                if self.browser.light:
                    await self.browser.reset(desk.tab)

    async def run(self) -> None:
        while True:
            try:
                await self.tick()
                await self._keep_warm()
            except Exception:
                log.exception("Bronlarni kuzatishda xato")
            await asyncio.sleep(10)
