"""Avtobusda avto-bron: joy chiqqan zahoti uni yo'lovchi nomiga band qilish. Poyezdda avto-bron yo'q (qo'shilish jarayonida).

Bot avtoticket.uz da odam bosadigan tugmalarni bosadi: hisobga kiradi, joyni tanlaydi, yo'lovchi shaklini to'ldiradi va saytning
to'lov sahifasi oldida TO'XTAYDI. Chipta uchun kartani bot so'ramaydi va ko'rmaydi: to'lov sahifasini hisobga kirmagan odam ham
ochadi va kartasini o'sha yerda o'zi kiritadi.

Hisob bitta, uni admin ulaydi (👑 Admin → 🔐 Bron hisobi). Yo'lovchining ma'lumoti har kimning o'z profilidan olinadi.

Qoidalar (sayt ham, boshqa yo'lovchilar ham zarar ko'rmasin):
  * bitta so'rov = bitta yo'lovchi, bitta joy;
  * to'lanmagan bron o'zi qayta ochilmaydi, qidiruvni odam davom ettiradi;
  * bir odam bir kunda UNPAID ta bronni to'lamasa, unga boshqa joy band qilinmaydi: sayt umumiy hisobni bloklab qo'ymasin;
  * sayt odam ekanini tasdiqlashni (rasm, SMS kod) so'rasa, bot to'xtaydi va adminga yozadi, uni chetlab o'tmaydi;
  * saytga oddiy kiriladi: email va parol yoziladi, "odamga o'xshatish" hiylalari ishlatilmaydi.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from collections import defaultdict
from dataclasses import dataclass
from urllib.parse import quote, urlsplit

from playwright.async_api import Error as PlaywrightError
from playwright.async_api import TimeoutError as PlaywrightTimeout

import texts
from config import now
from people import Person
from sites import Browser, SiteBlocked, SiteError, Status, Trip, parse_bus_seats
from storage import DB, Watch

log = logging.getLogger("bron")

MODE = "bus"            # avto-bron faqat shu transportda ishlaydi
HOLD = 600              # sayt bronni taxminan shuncha soniya ushlab turadi
CLOSE_AT = 90           # tugashiga shuncha qolganda to'lash yopiladi: karta va SMS kodga ulgurmay, pul yechilib, chipta chiqmay qolmasin
REMIND_AT = CLOSE_AT + 180      # to'lash yopilishidan 3 daqiqa oldin eslatma
LAST_LOOK = 35          # shuncha qolganda saytdan oxirgi marta so'raymiz: to'lab, botga qaytmagan odamning chiptasi yo'qolmasin
LOOK = 60               # eslatishdan oldin "to'langanmi" deb saytdan so'raymiz, javobini ko'pi bilan shuncha kutamiz
UNPAID = 4              # bir odam bir kunda shuncha bronni to'lamasa, umumiy hisobdan boshqa band qilmaymiz
WARM = 600              # hisobga kirilganini shuncha soniyada bir tekshirib turamiz
TRIES = 8               # bitta qidiruv uchun bir kunda ko'pi bilan shuncha urinish
REST = 3600             # hisobga kirib bo'lmasa, avto-bron shuncha dam oladi
SEAT_TRIES = 3          # bitta joy band chiqsa, yana nechta joyni sinab ko'ramiz
FLAKY = ("x_silent", "x_page", "x_unclear", "x_browser", "be_fail")      # sabab saytning sekinligida: qayta urinsa bo'ladi


class BookError(Exception):
    """Matni i18n_book.py dagi kalit. `site`: xato yo'lovchiga emas, hisob yoki saytning o'ziga tegishli (bron vaqtincha to'xtaydi)."""

    def __init__(self, key: str, detail: str = "", site: bool = False, **values):
        super().__init__(f"{key} {detail}".strip())
        self.key, self.detail, self.site, self.values = key, detail, site, values


def no_entry(why: str = "") -> BookError:
    """Hisobga kirib bo'lmadi. `why`: saytning o'zi aytgan sabab, u egasiga ham ko'rsatiladi."""
    return BookError("be_login", why, site=True, x=f" ({why})" if why else "")


class SignedOut(Exception):
    """Sayt hisobdan chiqarib yuborgan: bir marta qayta kiramiz."""


@dataclass
class Held:
    order: str
    seat: int
    amount: int          # so'm
    until: float
    url: str = ""        # saytning to'lov sahifasi: uni hisobga kirmagan odam ham ochadi
    note: str = ""       # sinovda: qaysi maydon qabul qilinmadi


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
    """avtoticket.uz kassasi: umumiy hisobga kirish, joyni band qilish, to'lov holatini ko'rish."""

    mode = MODE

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

    async def book(self, trip: Trip, who: Person, dry: bool = False, told=nobody) -> Held:
        """Joyni band qiladi. `told(held)`: joy band bo'lgan zahoti chaqiriladi.
        `dry`: hammasini to'ldiradi, lekin oxirgi tugmani bosmaydi (sinov)."""
        return await self._work(lambda page: self._book(page, trip, who, dry, told))

    async def paid(self, order: str, url: str) -> bool | None:
        """To'langanmi (None: bilib bo'lmadi). Saytning o'zi nimani ko'rsatsa, o'sha. To'lov sahifasi hisobga kirmasdan ham ochiladi."""
        try:
            return await self._work(lambda tab: self._paid(tab, order, url), sign=False)
        except BookError as e:
            log.warning("To'lov holati o'qilmadi (%s): %s", self.step, e)
            return None

    async def warm(self) -> None:
        """Hisobga oldindan kirib qo'yadi: joy chiqqanda 5-10 soniya tejaladi."""
        async with self.browser.visit():
            await self._sign_in(await self.browser.page(self.tab))

    async def _token(self, page) -> bool:
        return page.url.startswith(self.base) and bool(await page.evaluate("() => localStorage.getItem('auth_token')"))

    async def _sign_in(self, page) -> None:
        if self._known(page) or await self._token(page):
            return
        await page.goto(self.base + "/login?redirect=" + quote("/faq"), wait_until="domcontentloaded")
        await page.locator("input[type=email]").first.fill(self._login)
        await page.locator("input[type=password]").first.fill(self._password)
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

    async def _book(self, page, trip: Trip, who: Person, dry: bool, told) -> Held:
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
            return Held("SINOV", seat, trip.price or 0, time.time() + HOLD,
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
        held = Held(order, seat, trip.price or 0, time.time() + (left if 0 < left < 3600 else HOLD),
                    url=f"{self.base}/payments/{frm}/{to}/{day}/{order}/{api}")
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

    async def _paid(self, tab, order: str, url: str) -> bool | None:
        _, body = await self._answer(tab, lambda r: "/api/order-data" in r.url and order in r.url,
                                     lambda: tab.goto(url, wait_until="commit"))
        await tab.goto(self.base + "/faq", wait_until="commit")
        paid = (body.get("data") or {}).get("paid")
        return paid if isinstance(paid, bool) else None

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


async def chair_off(page) -> None:
    """Sinovdan keyin tanlangan joyni bo'shatamiz: sahifadan chiqib, qaytadan ochsak, sayt uni o'zi tozalaydi."""
    try:
        async with page.expect_response(lambda r: "clear-on-process" in r.url, timeout=8000):
            await page.reload(wait_until="commit")
    except PlaywrightError:
        pass


# ---------------------------------------------------------------- bronlarni boshqarish

class Booker:
    """Kuzatuvchi topgan avtobus joyini yo'lovchi nomiga band qiladi va to'lov tugaguncha kuzatib turadi."""

    def __init__(self, cfg, db: DB, browser: Browser, tell):
        self.cfg, self.db, self.browser, self.tell = cfg, db, browser, tell
        self.busy: set[int] = set()                       # hozir bron qilinayotgan qidiruvlar
        self.near: set[int] = set()                       # hozir "to'landimi" deb tekshirilayotgan bronlar
        self.rest: tuple[float, BookError | None] = (0, None)    # hisobga kirib bo'lmadi: (qachongacha dam oladi, sababi)
        self.tries: defaultdict[tuple, int] = defaultdict(int)
        self.again: dict[int, tuple] = {}                 # sayt javob bermay o'xshamagan bron: joy tursa, yana bir marta urinamiz
        self.line = asyncio.Lock()                        # bir vaqtda bitta bron
        self._desk: Desk | None = None
        self._tasks: set[asyncio.Task] = set()
        self._warm = 0.0

    # --- umumiy hisob
    def desk(self) -> Desk | None:
        pair = self.db.account(MODE)
        if not pair:
            self._desk = None
        elif self._desk is None or (self._desk._login, self._desk._password) != pair:
            self._desk, self.rest = Desk(self.browser, self.cfg.avto_url, *pair), (0, None)
        return self._desk

    def problem(self) -> BookError | None:
        """Hisobga vaqtincha kirib bo'lmayotganining sababi."""
        until, error = self.rest if self.desk() else (0, None)
        return error if until > time.time() else None

    def can(self, trip: Trip) -> bool:
        """Shu reysda avto-bron ishlaydimi: avtobus, joylar xaritasi ochiladi, hisob ulangan va ishlayapti."""
        return bool(trip.mode == MODE and trip.checkable and self.desk() and not self.problem())

    async def connect(self, login: str, password: str) -> None:
        """Yangi hisobni saqlashdan oldin saytga kirib tekshiradi. O'xshamasa, BookError."""
        desk = Desk(self.browser, self.cfg.avto_url, login, password)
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
        self.db.set_account(MODE, login, password)
        self._desk, self.rest = desk, (0, None)

    async def disconnect(self) -> None:
        self.db.drop_account(MODE)
        if desk := self._desk:
            self._desk = None
            self.browser.forget(desk.tab)
            await self.browser.reset(desk.tab)

    # --- bron
    def wasted(self, uid: int) -> bool:
        """Band qilib, to'lamay tashlab ketaveradigan odam: bir kunga to'xtatamiz, sayt umumiy hisobni bloklab qo'ymasin."""
        return uid != self.db.owner() and self.db.unpaid(uid, time.time() - 86400) >= UNPAID

    def _today(self, w: Watch) -> tuple:
        return w.id, now().date().isoformat()          # kun Toshkent vaqti bilan almashadi, server soati bilan emas

    def offer(self, w: Watch, st: Status) -> bool:
        """Kuzatuvchi yangi joy topdi: qidiruvga yo'lovchi biriktirilgan bo'lsa, darhol bron boshlanadi."""
        if (not self.db.person(w.person, w.user_id) or w.id in self.busy or self.tries[self._today(w)] >= TRIES
                or self.wasted(w.user_id) or not self.can(st.trip)):
            return False
        self.start(w, st.trip, w.person)
        return True

    def retry(self, w: Watch, st: Status) -> bool:
        """Joy hali turibdi: sayt javob bermagani uchun o'xshamagan bronni yana bir marta boshlaydi."""
        if (st.trip.date, st.trip.key) != self.again.get(w.id) or w.id in self.busy:
            return False
        self.again.pop(w.id, None)
        return self.offer(w, st)

    def start(self, w: Watch, trip: Trip, person: int, manual: bool = False) -> None:
        self.busy.add(w.id)
        self.tries[self._today(w)] += 1
        self._go(self._run(w, trip, person, manual))

    async def _run(self, w: Watch, trip: Trip, pid: int, manual: bool) -> None:
        began, desk, made = time.monotonic(), self.desk(), []
        if not desk:                                      # shu lahzada hisob uzib qo'yildi
            self.busy.discard(w.id)
            return await self._failed(w, trip, no_entry())
        try:
            async with self.line:
                now, who = self.db.watch(w.id), self.db.person(pid, w.user_id)
                if not now or not who or (now.paused and not manual):
                    return
                if not self.can(trip):                    # navbat kutguncha hisob ishlamay qoldi
                    why = self.problem() or no_entry()
                    raise BookError(why.key, why.detail, **why.values)
                self.db.log(w.user_id, "book", f"{texts.trip_title(now, trip)} · {who.short}" + (" · tugma bilan" if manual else ""))

                async def told(held: Held) -> None:
                    log.info("BRON %s %s, %.0f soniyada", trip.date, trip.label, time.monotonic() - began)
                    made.append(await self._held(now, trip, pid, who, held))

                await desk.book(trip, who, told=told)
        except BookError as e:
            log.warning("Bron bo'lmadi (%s): %s", desk.step, e)
            key = (w.id, trip.date, trip.key)
            if e.key in FLAKY and not self.tries[key]:
                self.tries[key] += 1
                self.again[w.id] = (trip.date, trip.key)
            if e.site:
                await self._rest(e)
            await self._failed(w, trip, e)
        except Exception:
            log.exception("Bronda kutilmagan xato (%s)", desk.step)
            if not made:                                  # joy band bo'lgan bo'lsa, "bo'lmadi" deb adashtirmaymiz
                await self._failed(w, trip, BookError("be_fail"))
        finally:
            self.busy.discard(w.id)
            await self._tidy(desk)

    async def _held(self, w: Watch, trip: Trip, pid: int, who: Person, held: Held) -> int:
        """Joy band: avval bazaga yozamiz, keyin odamga aytamiz."""
        lang = self.tell.lang(w.user_id)
        bid = self.db.add_booking(w, pid, MODE, trip.date, texts.trip_title(w, trip, lang), texts.seat_name(held.seat, lang),
                                  held.order, held.url, held.amount, held.until)
        self.db.log(w.user_id, "booked", f"{texts.trip_title(w, trip)} · {held.seat}-joy · {who.short} · {texts.money(held.amount)}")
        w.paused = True                                   # joy olindi: qidiruv to'xtaydi, o'zi qayta band qilavermaydi
        self.db.save(w)
        old = [s.msg_id for s in self.db.seen_open(w.id, trip.mode)]
        self.db.forget(w.id)
        try:
            self.db.set_booking(bid, msg_id=await self.tell.booked(self.db.booking(bid), who))
            for msg_id in old:                            # "joy chiqdi" xabari endi kerak emas
                await self.tell.delete(w.user_id, msg_id)
        except Exception as problem:
            log.warning("Bron haqidagi xabar yuborilmadi: %r", problem)
        return bid

    async def _tidy(self, desk: Desk) -> None:
        """Kichik serverda ortiqcha sahifa ochiq turmasin. Hisobga kirilgani eslab qolinadi, qayta kirilmaydi."""
        if self.browser.light:
            await self.browser.reset(desk.tab)

    async def _rest(self, e: BookError) -> None:
        """Hisobga kirib bo'lmadi: adminga aytamiz va bir soat urinmaymiz (sayt hisobni bloklab qo'ymasin)."""
        self.rest = (time.time() + REST, e)
        try:
            await self.tell.desk_closed(e)
        except Exception as problem:
            log.warning("Hisob haqidagi xabar yuborilmadi: %r", problem)

    async def _failed(self, w: Watch, trip: Trip, e: BookError) -> None:
        self.db.log(w.user_id, "book_fail", f"{texts.trip_title(w, trip)} · {self.tell.reason(e, 'uz')}")
        try:
            await self.tell.not_booked(w, trip, e)
        except Exception as problem:
            log.warning("Bron natijasi aytilmadi: %r", problem)

    # --- to'lov
    async def check(self, b) -> bool | None:
        """Saytdan so'raydi: to'langan bo'lsa, shunday deb belgilaydi va odamga chipta havolasini yuboradi. None: bilib bo'lmadi."""
        desk = self.desk()
        if not desk:
            return None
        async with self.line:
            try:
                done = await desk.paid(b["order_id"], b["url"])
            finally:
                await self._tidy(desk)
        if done and self.db.booking(b["id"])["state"] != "paid":       # ikki joydan birdan so'ralgan bo'lishi mumkin: xabar bitta ketsin
            self.db.set_booking(b["id"], state="paid")
            self.db.log(b["user_id"], "paid", f"{b['title']} · {b['seat']}")
            await self.tell.paid(self.db.booking(b["id"]))
        return done

    async def tick(self) -> None:
        for b in self.db.held():
            if b["mode"] != MODE:                         # eski versiyadan qolgan poyezd broni: endi kuzatilmaydi
                self.db.set_booking(b["id"], state="ended")
                continue
            left = b["until"] - time.time()
            # 1 = eslatma, 2 = to'lash yopiladi, 3 = saytdan oxirgi marta so'raymiz, 4 = saytda ham muddat tugadi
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
                done = await asyncio.wait_for(self.check(b), LOOK if stage < 4 else 2 * LOOK)
            except asyncio.TimeoutError:                  # navbat band yoki sayt sekin: eslatma kechikmasin
                done = None
            b = self.db.booking(bid)
            if done or b["state"] != "held":
                return
            if stage == 4:
                self.db.set_booking(bid, state="ended")
                self.db.log(b["user_id"], "unpaid", f"{b['title']} · {b['seat']}")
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
        """Avto-bron kutilayotgan bo'lsa, hisobga oldindan kirib turamiz: joy chiqqanda har soniya hisob."""
        desk = self.desk()
        if (not desk or self.busy or self.problem() or time.time() - self._warm < WARM
                or not any(w.person and MODE in w.modes for w in self.db.watches(active=True))):
            return
        self._warm = time.time()
        if self.browser.light and self.browser.knows(desk.tab):
            return                                        # kichik serverda sahifani bekorga ochmaymiz: kirish eslab qolingan
        try:
            async with self.line:
                await desk.warm()
        except BookError as e:
            log.warning("Hisobga oldindan kirib bo'lmadi: %s", e)
            await self._rest(e)
        except SiteError as e:
            log.info("Hisobga oldindan kirib bo'lmadi: %s", e)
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
