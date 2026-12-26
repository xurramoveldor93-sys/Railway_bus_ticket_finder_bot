"""Chipta kuzatuvchi: poyezd va avtobusda joy paydo bo'lishi bilan Telegramga xabar beradi."""
from __future__ import annotations

import asyncio
import calendar
import logging
import os
import re
import secrets
import socket
import sys
import time
import webbrowser
from datetime import date, datetime, timedelta
from functools import partial
from logging.handlers import RotatingFileHandler

from aiogram import BaseMiddleware, Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.exceptions import (TelegramAPIError, TelegramBadRequest, TelegramForbiddenError, TelegramNetworkError,
                                TelegramRetryAfter, TelegramServerError, TelegramUnauthorizedError)
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (BotCommandScopeChat, CallbackQuery, ErrorEvent, InlineKeyboardButton as Btn,
                           InlineKeyboardMarkup as Kb, Message, ReplyKeyboardMarkup)

from aiohttp import web

import admin
import backup
import dates
import pay
import places
import profiles
import support
import texts
from booking import MODE, Booker
from config import TZ, Config, now, save_env
from i18n import CHOOSE, LANGS, MONTH_TITLES, WEEK_SHORT, guess, t
from pay import BookTell
from people import Vault
from profiles import Profile, copy_key, ready_note, trip_tag, watch_keys, who_is
from sites import BERTHS, Avtoticket, Browser, Railway, SiteError, Status
from storage import DB, Seen, Watch
from support import Talk
from texts import escape, mention
from ui import AUTO, CHECK, LANG, LIST, LOCKS, MENU_TEXTS, NEW, choice, commands, menu, rows, section, tag
from watcher import Watcher, free_for

log = logging.getLogger("bot")
router = Router()

MAX_DESTS, HORIZON = 5, 120
SEND_GAP = 0.04             # bot o'zi yuboradigan xabarlar orasi: Telegram bir soniyada 30 tadan ortig'ini qabul qilmaydi
MENU_VERSION = "7"          # menyu tugmalari o'zgarsa, shu raqam oshiriladi: hammaga yangi menyu yuboriladi
CLASSES = ["Plaskart", "Kupe", "SV", "O'tirish joyi", "Umumiy"]
LINK = re.compile(r"avtoticket\.uz/(trips|tickets)/(\d+)/(\d+)/(\d{4}-\d{2}-\d{2})(?:/(\d+))?(?:/(\d+))?")


class New(StatesGroup):
    draft = State()


# ---------------------------------------------------------------- xabar yuborish

class Tell(BookTell):
    """Kuzatuvchi topgan narsani har kimga o'z tilida Telegramga yetkazadi."""

    def __init__(self, bot: Bot, db: DB, cfg: Config):
        self.bot, self.db, self.cfg = bot, db, cfg
        self.booker: Booker | None = None
        self._gate, self._next = asyncio.Lock(), 0.0

    def lang(self, uid: int) -> str:
        return self.db.lang(uid) or "uz"

    @staticmethod
    def title(w: Watch) -> str:
        return texts.title(w)

    async def _slot(self) -> None:
        """Bir reys haqida yuzlab odamga birdan xabar ketsa ham, Telegram chegarasidan oshmaydi."""
        async with self._gate:
            wait = self._next - time.monotonic()
            if wait > 0:
                await asyncio.sleep(wait)
            self._next = max(time.monotonic(), self._next) + SEND_GAP

    async def _send(self, uid: int, text: str, kb=None, silent: bool = False) -> Message | None:
        for attempt in range(4):
            await self._slot()
            try:
                return await self.bot.send_message(uid, text, reply_markup=kb, disable_notification=silent)
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after + 1)
            except TelegramForbiddenError:      # foydalanuvchi botni to'xtatgan
                stopped = [w for w in self.db.watches(uid) if not w.paused]
                for w in stopped:
                    w.paused = True
                    self.db.save(w)
                if stopped:
                    self.db.log(uid, "left")
                return None
            except (TelegramNetworkError, TelegramServerError):
                if attempt == 3:
                    raise
                await asyncio.sleep(2 * (attempt + 1))
        return None

    async def alert(self, w: Watch, st: Status, n: int, booking: bool = False) -> tuple[int | None, str]:
        """Signal: aynan shu reys sahifasi va tayyor yo'lovchi ma'lumoti bilan. `booking`: bot shu joyni hozir o'zi band qilyapti
        (avtobus); bo'lmasa va avto-bron ishlab turgan bo'lsa, «⚡️ Bron qilish» tugmasi chiqadi."""
        trip, lang = st.trip, self.lang(w.user_id)
        log.info("SIGNAL %s: %s %s, %s ta joy", texts.route(w), trip.date, trip.label, st.free)
        keys = [[Btn(text=t(lang, "b_seat"), url=texts.link(trip, lang), style="success")],
                copy_key(w, lang, "t" if trip.mode == "train" else "b"),
                [Btn(text=t(lang, "b_seen"), callback_data=f"ack:{w.id}:{trip.mode}:{trip.date}:{trip.key}"),
                 Btn(text=t(lang, "b_got"), callback_data=f"done:{w.id}")]]
        if not booking and self.booker and self.booker.can(trip):
            keys.insert(1, [Btn(text=t(lang, "b_book"), callback_data=f"bk:go:{w.id}:{trip_tag(trip)}", style="primary")])
        note = t(lang, "a_booking", x=escape(who_is(self.db, w))) if booking else ""
        msg = await self._send(w.user_id, texts.alert(w, st, n, lang, note), Kb(inline_keyboard=keys))
        if msg:
            self.db.log(w.user_id, "signal" if n == 1 else "remind", texts.logged(w, st))
        return (msg.message_id if msg else None), texts.brief(w, st, lang)

    async def held(self, w: Watch, st: Status) -> None:
        lang = self.lang(w.user_id)
        await self._send(w.user_id, texts.held(w, st, self.cfg.hot_every, lang),
                         Kb(inline_keyboard=[[Btn(text=t(lang, "b_wait"), url=st.trip.url)]]), silent=True)

    async def gone(self, w: Watch, s: Seen) -> None:
        try:
            await self.bot.edit_message_text(texts.gone(s, self.lang(w.user_id)), chat_id=w.user_id, message_id=s.msg_id)
        except TelegramAPIError as e:
            log.info("Eski xabar o'zgartirilmadi: %s", e)

    async def delete(self, uid: int, msg_id: int | None) -> None:
        try:
            if msg_id:
                await self.bot.delete_message(uid, msg_id)
        except TelegramAPIError:
            pass

    async def plain(self, uid: int, key: str, silent: bool = False, **values) -> None:
        try:
            await self._send(uid, escape(t(self.lang(uid), key, **values)), silent=silent)
        except TelegramAPIError:
            log.exception("Xabar yuborilmadi")

    async def down(self, uid: int, site: str, error: SiteError, again: datetime) -> None:
        await self.plain(uid, "down", site=site, x=error.text(self.lang(uid)), t=f"{again:%H:%M}")

    async def up(self, uid: int, site: str) -> None:
        await self.plain(uid, "up", site=site)

    async def expired(self, w: Watch) -> None:
        await self.plain(w.user_id, "expired", x=texts.title(w, self.lang(w.user_id)))

    async def wipe(self) -> None:
        """Yo'lovchi ma'lumoti ko'rsatilgan xabarlarni muddati kelganda suhbatdan o'chiradi."""
        for uid, msg_id in self.db.wipe_due():
            await self.delete(uid, msg_id)

    async def menu(self, uid: int, key: str) -> None:
        """Pastdagi menyu va yozish maydoni yonidagi "Menu" ro'yxatini shu odamning tiliga o'tkazadi."""
        lang, admin = self.lang(uid), uid == self.db.owner()
        await self._send(uid, t(lang, key), menu(lang, admin))
        try:
            await self.bot.set_my_commands(commands(lang, admin), scope=BotCommandScopeChat(chat_id=uid))
        except TelegramAPIError as e:
            log.info("Buyruqlar ro'yxati yangilanmadi: %s", e)

    async def ask_lang(self, uid: int) -> None:
        await self._send(uid, CHOOSE, Kb(inline_keyboard=[[Btn(text=x, callback_data=f"lang:{code}")]
                                                          for code, x in LANGS.items()]))

    async def search(self, uid: int, state: FSMContext) -> None:
        """Qidiruvning birinchi savolini ochadi (yoki nega ochib bo'lmasligini aytadi)."""
        lang = self.lang(uid)
        if self.db.left_today(uid) == 0:
            self.db.log(uid, "watch_full", f"kunlik cheklov: {self.db.daily_limit(uid)}")
            await self._send(uid, t(lang, "limit_day", n=self.db.daily_limit(uid)), more_kb(lang))
        else:
            await begin(self, uid, state, lang)

    async def newcomer(self, uid: int) -> None:
        owner = self.db.owner()
        if uid != owner:
            await self._send(owner, t(self.lang(owner), "new_user", name=mention(self.db.user(uid)), n=self.db.count()), Kb(
                inline_keyboard=[[Btn(text="👤", callback_data=f"adm:user:{uid}")]]), silent=True)


def more_kb(lang: str) -> Kb:
    """Kunlik cheklov tugadi: ko'proq kerak bo'lsa, adminga yozadi (admin uni uzaytira oladi)."""
    return Kb(inline_keyboard=[[Btn(text=t(lang, "menu_ask"), callback_data="ask")]])


# ---------------------------------------------------------------- til va ruxsat

async def leave(tell: Tell, uid: int, state: FSMContext) -> None:
    """Boshqa bo'lim ochildi: yarmida qolgan savol suhbatda osilib turmasin, keyingi yozuv esa karta yoki parol deb olinmasin."""
    if await state.get_state() in (New.draft.state, Profile.draft.state):
        await tell.delete(uid, (await state.get_data()).get("msg"))
    await state.clear()


SPOKEN = (None, New.draft.state, Talk.ask.state)        # shu holatlarda yozilgan matn jurnalga tushadi


async def note(db: DB, state: FSMContext, event, click: bool, owner: bool) -> None:
    """Jurnal: odam nimani bosdi va nima yozdi. Profil to'ldirilayotganda (hujjat raqami, JSHSHIR) va admin sayt parolini kiritayotganda
    yozilgan matn jurnalga TUSHMAYDI; adminning o'z panelidagi bosishlari ham yozilmaydi."""
    uid = event.from_user.id
    if click:
        data = event.data or ""
        if data == "none" or data.startswith("adm:") or not event.message:
            return
        rows_ = getattr(event.message.reply_markup, "inline_keyboard", None) or []
        label = next((b.text for row in rows_ for b in row if b.callback_data == data), "")
        db.log(uid, "tap", label or data)
        return
    text = event.text or ""
    if part := section(text):                              # menyu tugmasi yoki buyruq: qaysi bo'lim ochilgani
        db.log(uid, "menu", part)
    elif await state.get_state() in SPOKEN and not owner:
        db.log(uid, "text", text or ("[rasm]" if event.photo else "[fayl]" if event.document else "[xabar]"))


class Access(BaseMiddleware):
    """Bot hammaga ochiq: yangi odam faqat tilni tanlaydi. Admin bloklagan odamga bot javob bermaydi."""

    async def __call__(self, handler, event, data):
        db, tell, state, user = data["db"], data["tell"], data["state"], event.from_user
        click = isinstance(event, CallbackQuery)
        chat = event.message.chat if click and event.message else None if click else event.chat
        if not chat or chat.type != "private":
            return None                                    # guruhlarda ishlamaydi
        lang = data["lang"] = db.lang(user.id) or guess(user.language_code)
        if not click and not db.owner():
            code = db.meta("code")
            if user.id != data["cfg"].owner_id and not (code and event.text == f"/start {code}"):
                return await event.answer(t(lang, "not_ready"))
            db.set_user(user.id, user.full_name, "owner")
            log.info("Bot egasi: %s (%s)", user.full_name, user.id)
        if db.status(user.id) == "no":                     # admin bloklagan
            return await event.answer(t(lang, "kicked"), show_alert=True) if click else None
        db.touch(user.id, user.full_name, user.username or "")
        await note(db, state, event, click, user.id == db.owner())
        if click and (event.data or "").startswith("lang:"):
            return await handler(event, data)
        if not db.lang(user.id) or db.status(user.id) not in ("owner", "ok"):
            if click:
                await event.answer()
            return await tell.ask_lang(user.id)
        if not click and ((text := event.text or "").startswith("/") or text in MENU_TEXTS):
            if not (text in LANG | {"/lang", "/til"} and await state.get_state() == New.draft.state):     # til almashsa, qidiruv davom etadi
                await leave(tell, user.id, state)
        data["kb"] = menu(lang, user.id == db.owner())
        return await handler(event, data)


@router.callback_query(F.data.startswith("lang:"))
async def picked_lang(q: CallbackQuery, state: FSMContext, db: DB, tell: Tell):
    lang, uid = q.data[5:], q.from_user.id
    if lang not in LANGS:
        return await q.answer()
    new = db.status(uid) not in ("owner", "ok")
    first, old = new or not db.lang(uid), db.lang(uid)
    db.set_lang(uid, q.from_user.full_name, lang)
    if new:
        db.set_user(uid, q.from_user.full_name, "ok")
        db.touch(uid, q.from_user.full_name, q.from_user.username or "")
        db.log(uid, "join", lang)
        log.info("Yangi foydalanuvchi: %s (%s)", q.from_user.full_name, uid)
    elif old != lang:
        db.log(uid, "lang", lang)
    await q.answer()
    await q.message.edit_text(f"✅ {LANGS[lang]}")
    await tell.menu(uid, "hello" if first else "ready")
    if new:
        await tell.newcomer(uid)
    async with LOCKS[uid]:
        d = await state.get_data() if await state.get_state() == New.draft.state else {}
        if d.get("step"):                      # qidiruv yarmida til almashtirildi: o'sha joydan davom etadi
            await draw(q.bot, uid, d, state, lang, fresh=True)
        elif not db.watches(uid):              # tildan keyin darhol birinchi savol: poyezdmi, avtobusmi
            await tell.search(uid, state)


@router.message(CommandStart())
async def start(m: Message, state: FSMContext, tell: Tell):
    await state.clear()
    await tell.ask_lang(m.from_user.id)


@router.message(Command("lang", "til"))
@router.message(F.text.in_(LANG))
async def change_lang(m: Message, tell: Tell):
    await tell.ask_lang(m.from_user.id)


# ---------------------------------------------------------------- avto-bron: hozircha yo'q, qo'shilish jarayonida

@router.message(Command("auto", "avto", "pro"))
@router.message(F.text.in_(AUTO))
async def auto_soon(m: Message, state: FSMContext, lang: str, kb: ReplyKeyboardMarkup):
    await state.clear()
    await m.answer(t(lang, "auto_soon"), reply_markup=kb)


# ---------------------------------------------------------------- chipta qidirish (bitta xabar ichida bosqichma-bosqich)

BERTH_ICON = {"down": "⬇️ ", "up": "⬆️ ", "side_down": "↙️ ", "side_up": "↖️ "}


def sleeping(classes: list[str]) -> bool:
    """Tanlangan vagonlarda pastki-yuqori joy bormi (o'tirish joyi va umumiyda yo'q)."""
    return not classes or bool({"Plaskart", "Kupe"} & set(classes))


def draft(**known) -> dict:
    """Qidiruv qoralamasi. max: bitta qidiruvda ko'pi bilan necha kun. Avtobusda avto-bron uchun: folk: [(profil, ismi)],
    who: bron kimlarga, book: bron hisobi ulanganmi."""
    return {"step": "modes", "frm": "", "dests": [], "modes": [], "classes": [], "berths": [], "dates": [], "view": "regions", "found": [],
            "month": f"{now():%Y-%m}", "range": None, "edit": 0, "msg": 0, "max": 31, "folk": [], "who": [], "book": False, **known}


def shared(d: dict, dest: str) -> list[str]:
    """Tanlangan transportlardan qaysilari shu yo'nalishda bor."""
    return [m for m in d["modes"] if m in places.get(d["frm"]).modes & places.get(dest).modes]


def steps(d: dict) -> list[str]:
    """Transport -> qayerdan -> qayerga -> (poyezd bo'lsa) vagon va joy -> kunlar -> (avtobus va profil bo'lsa) kimga bron -> nechta joy."""
    if d.get("edit"):
        return ["dates"]
    modes = {m for x in d["dests"] for m in shared(d, x)}
    who = ["who"] if d["folk"] and d["book"] and MODE in modes else []
    return ["modes", "frm", "dest", *(["classes"] if "train" in modes else []), "dates", *who, "need"]


def summary(d: dict, lang: str) -> str:
    """Shu paytgacha tanlanganlar, har biri o'z qatorida."""
    lines = [f"<b>{t(lang, 'w_edit' if d.get('edit') else 'w_title')}</b>"]
    if d["modes"]:
        lines.append(t(lang, "and").join(t(lang, m) for m in d["modes"]))
    if d["frm"]:
        lines.append(t(lang, "w_from", x=escape(texts.place(d["frm"], lang))))
    if d["dests"]:
        names = []
        for x in d["dests"]:
            only = shared(d, x)
            names.append(texts.place(x, lang) + (f" ({t(lang, 'only_' + only[0])})" if len(only) < len(d["modes"]) else ""))
        lines.append(t(lang, "w_to", x=escape(", ".join(names))))
    if d["classes"] or d["berths"] or "classes" in steps(d)[:steps(d).index(d["step"])]:
        lines.append(t(lang, "w_cars", x=escape(", ".join(texts.car(c, lang) for c in d["classes"]) or t(lang, "w_any"))))
        if d["berths"]:
            lines.append(t(lang, "w_berths", x=", ".join(texts.berth(b, lang) for b in d["berths"])))
    if d["dates"]:
        lines.append(t(lang, "w_days", x=texts.days(d["dates"], lang), n=len(d["dates"])))
    return "\n".join(lines)


def fitting(d: dict, items: list[places.Place]) -> list[places.Place]:
    """Faqat tanlangan transport bor joylar, "qayerga" da esa jo'nash joyidan borib bo'ladiganlari."""
    if d["step"] == "frm":
        return [p for p in items if p.modes & set(d["modes"])]
    return [p for p in items if p.id != d["frm"] and shared(d, p.id)]


def place_kb(d: dict, lang: str) -> list[list[Btn]]:
    """Avval viloyatlar, keyin shu viloyatning tuman va shaharlari."""
    if d["view"] == "regions":
        keys = []
        for i in range(len(places.REGIONS)):
            items, title = fitting(d, places.in_region(i)), places.region_name(i, lang)
            if items:
                keys.append(choice(any(p.id in d["dests"] for p in items), title, f"n:v:{i}"))
        return rows(keys, 2)
    items = [places.get(x) for x in d["found"]] if d["view"] == "found" else places.in_region(int(d["view"]), lang)
    icons = lambda p: " " + "".join(texts.ICON[m] for m in d["modes"] if m in p.modes) if len(d["modes"]) > 1 else ""
    keys = [choice(p.id in d["dests"], p.label(lang) + icons(p), f"n:p:{p.id}") for p in fitting(d, items)]
    return rows(keys, 2)


def month_kb(d: dict, lang: str) -> list[list[Btn]]:
    today, (year, month), chosen = now().date(), map(int, d["month"].split("-")), set(d["dates"])
    blank = Btn(text=" ", callback_data="none")
    grid = [[Btn(text=x, callback_data="none") for x in WEEK_SHORT[lang]]]
    for week in calendar.monthcalendar(year, month):
        line = []
        for x in week:
            iso = f"{d['month']}-{x:02}"
            if not x or date(year, month, x) < today:
                line.append(blank)
            else:
                begin = iso == d["range"]           # katak tor, shuning uchun belgisi ingichka
                line.append(choice(begin or iso in chosen, f"{x}→" if begin else str(x), f"n:d:{iso}",
                                   "" if begin else "✓"))
        if any(b is not blank for b in line):
            grid.append(line)
    prev, nxt = date(year, month, 1) - timedelta(days=1), date(year, month, 28) + timedelta(days=7)
    nav = [Btn(text="◀️", callback_data=f"n:g:{prev:%Y-%m}") if prev >= today else blank,
           Btn(text=MONTH_TITLES[lang][month - 1], callback_data="none"),
           Btn(text="▶️", callback_data=f"n:g:{nxt:%Y-%m}") if nxt <= today + timedelta(days=HORIZON) else blank]
    tools = [Btn(text=t(lang, "range_off" if d["range"] else "range"), callback_data="n:r")]
    if chosen:
        tools.append(Btn(text=t(lang, "clear"), callback_data="n:z"))
    return [nav, *grid, tools]


def screen(d: dict, lang: str) -> tuple[str, Kb]:
    step, extra, foot = d["step"], [], []
    if step in ("frm", "dest"):
        ask = f"<b>{t(lang, 'q_from' if step == 'frm' else 'q_to')}</b>\n"
        if d["view"] == "regions":
            ask += t(lang, "pick_region")
        else:
            where = (f"{t(lang, 'found')}:" if d["view"] == "found"
                     else t(lang, "in_region", x=escape(places.region_name(int(d["view"]), lang))))
            ask += f"{where}\n{t(lang, 'pick_district')}" + (t(lang, "several") if step == "dest" else "")
            ask += f"\n<i>{t(lang, 'icons')}</i>" if len(d["modes"]) > 1 else ""
            foot.append(Btn(text=t(lang, "regions"), callback_data="n:v:regions"))
        keys = place_kb(d, lang)
        if step == "dest" and d["dests"]:
            extra = [[Btn(text=t(lang, "next"), callback_data="n:ok", style="success")]]
    elif step == "modes":
        ask = t(lang, "q_mode")
        keys = [[Btn(text=t(lang, "train"), callback_data="n:m:train"), Btn(text=t(lang, "bus"), callback_data="n:m:bus")],
                [Btn(text=t(lang, "both"), callback_data="n:m:both")]]
    elif step == "classes":
        ask = t(lang, "q_cars")
        keys = rows([choice(c in d["classes"], texts.car(c, lang), f"n:c:{i}") for i, c in enumerate(CLASSES)], 2)
        if sleeping(d["classes"]):
            keys.append([Btn(text=t(lang, "berth_row"), callback_data="none")])
            keys += rows([choice(b in d["berths"], BERTH_ICON[b] + texts.berth(b, lang), f"n:b:{b}") for b in BERTHS], 2)
        extra = [[Btn(text=t(lang, "next" if d["classes"] or d["berths"] else "any_cars"), callback_data="n:ok", style="success")]]
    elif step == "dates":
        ask = (t(lang, "q_dates", n=d["max"]) if not d["range"] else t(lang, "range_first") if d["range"] == "start"
               else t(lang, "range_last", x=texts.day(d["range"], lang=lang)))
        keys = month_kb(d, lang)
        if d["dates"] and not d["range"]:
            extra = [[Btn(text=t(lang, "save" if d.get("edit") else "next"), callback_data="n:ok", style="success")]]
    elif step == "who":
        ask = t(lang, "q_who")
        keys = [[choice(pid in d["who"], f"👤 {name}", f"n:w:{pid}")] for pid, name in d["folk"]]
        extra = [[Btn(text=t(lang, "next"), callback_data="n:book", style="success") if d["who"] else
                  Btn(text=t(lang, "b_only_tell"), callback_data="n:ok")]]
    else:
        ask = t(lang, "q_need")
        if MODE in d["modes"] and d["folk"] and not d["book"]:      # profil bor, lekin admin bron hisobini ulamagan
            ask += t(lang, "no_desk")
        if "train" in d["modes"]:
            ask += t(lang, "no_rail")
        keys = [[Btn(text=str(n), callback_data=f"n:n:{n}") for n in range(1, 5)]]
    if steps(d).index(step) and not foot:
        foot.append(Btn(text=t(lang, "back"), callback_data="n:back"))
    foot.append(Btn(text=t(lang, "cancel"), callback_data="n:x", style="danger"))
    return f"{summary(d, lang)}\n\n{ask}", Kb(inline_keyboard=[*keys, *extra, foot])


async def draw(bot: Bot, uid: int, d: dict, state: FSMContext, lang: str, fresh: bool = False) -> None:
    """Shu xabarning o'zini yangilaydi; foydalanuvchi matn yozgan bo'lsa, yangi xabar qilib pastga tushiradi."""
    text, kb = screen(d, lang)
    if d.get("msg") and not fresh:
        await state.set_data(d)
        await bot.edit_message_text(text, chat_id=uid, message_id=d["msg"], reply_markup=kb)
        return
    old = d.get("msg")
    d["msg"] = (await bot.send_message(uid, text, reply_markup=kb)).message_id
    await state.set_data(d)
    if old:
        try:
            await bot.delete_message(uid, old)
        except TelegramAPIError:
            pass


@router.message(Command("new", "yangi"))
@router.message(F.text.in_(NEW))
async def new(m: Message, state: FSMContext, tell: Tell):
    await tell.search(m.from_user.id, state)


async def begin(tell: Tell, uid: int, state: FSMContext, lang: str):
    db = tell.db
    known = {"max": db.days_limit(uid), "folk": [(p.id, p.short) for p in db.people(uid)], "book": bool(tell.booker and tell.booker.desk())}
    await leave(tell, uid, state)
    await state.set_state(New.draft)
    await draw(tell.bot, uid, draft(**known), state, lang)


def pick_place(d: dict, pid: str, lang: str) -> str:
    """Manzilni tanlaydi. Xato bo'lsa, sababini qaytaradi."""
    if d["step"] == "frm":
        d.update(frm=pid, dests=[], step="dest", view="regions")
    elif pid in d["dests"]:
        d["dests"].remove(pid)
    elif pid == d["frm"]:
        return t(lang, "e_same")
    elif not shared(d, pid):
        return t(lang, "e_route", a=texts.place(d["frm"], lang), b=texts.place(pid, lang))
    elif len(d["dests"]) >= MAX_DESTS:
        return t(lang, "e_dests", n=MAX_DESTS)
    else:
        d["dests"].append(pid)
    return ""


def too_many_days(d: dict, lang: str) -> str:
    return t(lang, "e_days", n=d["max"])


def set_dates(d: dict, items: list[date], lang: str) -> str:
    today, last = now().date(), now().date() + timedelta(days=HORIZON)
    good = [x.isoformat() for x in items if today <= x <= last]
    if not good:
        return t(lang, "e_past") if items[-1] < today else t(lang, "e_far", n=HORIZON)
    if len(good) > d["max"]:
        return too_many_days(d, lang)
    d.update(dates=good, range=None, month=good[0][:7])
    return ""


def forward(d: dict) -> None:
    order = steps(d)
    d["step"] = order[order.index(d["step"]) + 1]


@router.callback_query(New.draft, F.data.startswith("n:"))
async def wizard(q: CallbackQuery, state: FSMContext, db: DB, watcher: Watcher, lang: str):
    async with LOCKS[q.from_user.id]:
        finish = await click(q, state, db, lang)
    if finish:                          # uzoq davom etadigan tekshiruv qulfdan tashqarida
        await finish(watcher)


async def click(q: CallbackQuery, state: FSMContext, db: DB, lang: str):
    d, (_, action, *rest) = await state.get_data(), q.data.split(":", 2)
    value, uid, error = rest[0] if rest else "", q.from_user.id, ""
    if q.message.message_id != d.get("msg"):
        await q.answer(t(lang, "stale"), show_alert=True)
        return None
    if action == "x":
        await state.clear()
        await q.answer(t(lang, "cancelled"))
        await q.message.delete()
        return None
    if action == "p":
        error = pick_place(d, value, lang)
    elif action == "v":
        d["view"] = value
        only = [] if value == "regions" else fitting(d, places.in_region(int(value)))
        if len(only) == 1:                       # viloyatda bitta joy bo'lsa (Toshkent shahri), darhol tanlaymiz
            error = pick_place(d, only[0].id, lang)
            if d["step"] == "dest":
                d["view"] = "regions"
    elif action == "m":
        d.update(modes=["train", "bus"] if value == "both" else [value], frm="", dests=[], classes=[], berths=[], view="regions")
        forward(d)
    elif action == "c":
        c = CLASSES[int(value)]
        d["classes"] = [x for x in CLASSES if (x in d["classes"]) != (x == c)]
        d["berths"] = d["berths"] if sleeping(d["classes"]) else []
    elif action == "b" and value in BERTHS:
        d["berths"] = [x for x in BERTHS if (x in d["berths"]) != (x == value)]
    elif action == "w" and value.isdigit():
        d["who"] = [pid for pid, _ in d["folk"] if (pid in d["who"]) != (pid == int(value))]
    elif action == "g":
        d["month"] = value
    elif action == "z":
        d.update(dates=[], range=None)
    elif action == "r":
        d["range"] = None if d["range"] else "start"
    elif action == "d":
        if d["range"] == "start":
            d["range"] = value
        elif d["range"]:
            a, b = sorted((date.fromisoformat(d["range"]), date.fromisoformat(value)))
            shown, error = d["month"], set_dates(d, [a + timedelta(days=n) for n in range((b - a).days + 1)], lang)
            d["month"] = shown
        elif value in d["dates"]:
            d["dates"].remove(value)
        elif len(d["dates"]) >= d["max"]:
            error = too_many_days(d, lang)
        else:
            d["dates"] = sorted([*d["dates"], value])
    elif action == "back":
        order = steps(d)
        d.update(step=order[order.index(d["step"]) - 1], range=None, view="regions")
    elif action == "ok":
        if d["step"] == "dest" and "classes" not in steps(d):
            d.update(classes=[], berths=[])
        if d.get("edit"):
            await state.clear()
            return partial(save_dates, q, d, db, lang)
        forward(d)
    elif (action == "n" and value in ("1", "2", "3", "4")) or (action == "book" and d["who"]):
        await state.clear()
        await q.answer()
        return partial(create, q.message, uid, d | {"who": [] if action == "n" else d["who"]}, int(value or 1), db, lang)
    await q.answer(error or None, show_alert=bool(error))
    if not error:
        await draw(q.bot, uid, d, state, lang)
    return None


@router.message(New.draft, F.text, ~F.text.func(LINK.search), ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed(m: Message, state: FSMContext, db: DB, watcher: Watcher, lang: str, kb: ReplyKeyboardMarkup):
    async with LOCKS[m.from_user.id]:
        finish = await understand(m, state, db, lang, kb)
    if finish:
        await finish(watcher)


async def understand(m: Message, state: FSMContext, db: DB, lang: str, kb: ReplyKeyboardMarkup):
    d, error = await state.get_data(), ""
    if not d:
        return await other(m, lang, kb)
    if d["step"] in ("frm", "dest"):
        found = fitting(d, places.search(m.text))
        if not found:
            error = t(lang, "e_place")
        elif len(found) == 1:
            if found[0].id not in d["dests"]:
                error = pick_place(d, found[0].id, lang)
        else:
            d.update(view="found", found=[p.id for p in found])
    elif d["step"] == "dates":
        try:
            error = set_dates(d, dates.parse(m.text, now().date()), lang)
        except dates.DateError as e:
            error = f"{t(lang, e.key, **e.values)}. {t(lang, 'date_hint')}"
    elif d["step"] == "need" and m.text.strip() in ("1", "2", "3", "4"):
        await state.clear()
        return partial(create, m, m.from_user.id, d | {"who": []}, int(m.text.strip()), db, lang)
    else:
        error = t(lang, "e_buttons")
    if error:
        await m.answer(error)
    else:
        await draw(m.bot, m.from_user.id, d, state, lang, fresh=True)


async def create(m: Message, uid: int, d: dict, need: int, db: DB, lang: str, watcher: Watcher):
    """Har bir manzilga (avtobusda avto-bron tanlangan bo'lsa, har bir yo'lovchiga ham) alohida kuzatuv ochadi. Har biri kunlik
    cheklovdan bittadan oladi."""
    mine, left, limit = db.watches(uid), db.left_today(uid), db.daily_limit(uid)
    made, lines = [], []
    for dest in d["dests"]:
        modes = shared(d, dest)
        classes, berths = (d["classes"], d["berths"]) if "train" in modes else ([], [])
        for pid in (d["who"] if MODE in modes else []) or [0]:
            who = next((name for x, name in d["folk"] if x == pid), "")
            name = escape(f"{texts.place(d['frm'], lang)} → {texts.place(dest, lang)}" + (f" · {who}" if who else ""))
            if any((w.frm, w.dest, w.modes, w.dates, w.need, w.classes, w.berths, w.person)
                   == (d["frm"], dest, modes, d["dates"], need, classes, berths, pid) and not w.paused and not w.only for w in mine):
                lines.append(t(lang, "twin", x=name))
            elif left is not None and len(made) >= left:
                lines.append(t(lang, "full", x=name, n=limit))
            else:
                made.append(db.add_watch(uid, d["frm"], dest, modes, d["dates"], need, classes, berths, pid))
                db.count_opened(uid)
                db.log(uid, "watch_add", f"{texts.title(made[-1])}; {texts.filters(made[-1])}" + (f"; avto-bron: {who}" if who else ""))
                lines.append(f"✅ {escape(texts.title(made[-1], lang))}" + (f" · {escape(who)}" if who else ""))
    if left is not None and (rest := left - len(made)) <= 2:          # cheklov yaqinlashganda aytib qo'yamiz
        lines.append(t(lang, "left_day", n=max(rest, 0), k=limit))
    with watcher.first(*made):
        try:
            await m.bot.edit_message_text(f"<b>{t(lang, 'opened')}</b>\n" + "\n".join(lines), chat_id=uid, message_id=d["msg"])
        except TelegramAPIError:
            await m.answer("\n".join(lines))
        for w in made:
            await show_check(m, w, watcher, lang)


async def save_dates(q: CallbackQuery, d: dict, db: DB, lang: str, watcher: Watcher):
    w = db.watch(d["edit"])
    if not w or w.user_id != q.from_user.id:
        return await q.answer(t(lang, "gone_watch"), show_alert=True)
    w.dates = d["dates"]
    db.save(w)
    db.forget(w.id)
    db.log(w.user_id, "watch_days", texts.title(w))
    with watcher.first(w):
        await q.answer(t(lang, "saved"))
        await q.message.edit_text(t(lang, "new_days", x=escape(texts.title(w, lang))))
        await show_check(q.message, w, watcher, lang)


@router.message(F.text.func(LINK.search))
async def from_link(m: Message, state: FSMContext, db: DB, watcher: Watcher, lang: str, kb: ReplyKeyboardMarkup):
    await state.clear()
    kind, frm, dest, day, trip, api = LINK.search(m.text).groups()
    if day < now().date().isoformat():
        return await m.answer(t(lang, "e_past"))
    uid = m.from_user.id
    if date.fromisoformat(day) > now().date() + timedelta(days=HORIZON):
        return await m.answer(t(lang, "e_far", n=HORIZON))
    if db.left_today(uid) == 0:
        db.log(uid, "watch_full", f"kunlik cheklov: {db.daily_limit(uid)}")
        return await m.answer(t(lang, "limit_day", n=db.daily_limit(uid)), reply_markup=more_kb(lang))
    w = db.add_watch(m.from_user.id, places.by_bus(frm).id, places.by_bus(dest).id, ["bus"], [day])
    db.count_opened(uid)
    db.log(uid, "watch_add", f"{texts.title(w)}; havola")
    with watcher.first(w):
        await m.answer(f"<b>{t(lang, 'opened')}</b>\n✅ {escape(texts.title(w, lang))}", reply_markup=kb)
        await show_check(m, w, watcher, lang, only_key=f"{api or 0}-{trip}" if kind == "tickets" and trip else "")


# ---------------------------------------------------------------- kuzatuvlar

def watch_kb(w: Watch, watcher: Watcher, lang: str) -> Kb:
    btn = lambda key, action: Btn(text=t(lang, key), callback_data=f"w:{action}:{w.id}")
    return Kb(inline_keyboard=[
        *watch_keys(w, watcher, lang),
        [btn("b_check", "check")],
        [btn("b_filter" if "train" in w.modes else "b_filter_bus", "filter"), btn("b_days", "dates")],
        [btn("b_resume" if w.paused else "b_pause", "pause"), btn("b_delete", "del")]])


async def show_check(m: Message, w: Watch, watcher: Watcher, lang: str, only_key: str = "") -> None:
    new_one, shown, who = w.id in watcher.checking, time.monotonic(), who_is(watcher.db, w)
    head = texts.head(w, lang, who)
    wait = await m.answer(f"{head}\n\n{texts.searching({x: (0, 1) for x in w.modes}, lang)}")

    async def progress(done: dict, found: list[Status]) -> None:
        nonlocal shown
        if time.monotonic() - shown < 2:
            return
        shown = time.monotonic()
        body = texts.report(w, found, {}, lang, final=False)
        try:
            await wait.edit_text(f"{head}\n\n{texts.searching(done, lang)}\n\n{body}")
        except TelegramAPIError:
            pass

    found, problems = await watcher.check(w, progress)
    if only_key:                       # havolada aniq bitta reys ko'rsatilgan
        label = next((st.trip.label for st in found if st.trip.key == only_key), "")
        if label:
            w.only = [label]
            watcher.db.save(w)
    watcher.checking.discard(w.id)      # natija ko'rsatildi, endi fonda signal bera boshlaydi
    foot = ""
    if new_one:
        foot = "\n\n" + (t(lang, "tell_auto", x=escape(who)) if who else t(lang, "tell"))
        if (slow := watcher.pace(w)) >= 75:
            foot += t(lang, "tell_slow", x=texts.pace(slow, lang))
        if who and any(st.trip.mode == MODE and free_for(w, st) >= w.need for st in found):
            foot += t(lang, "tell_now")
        foot += ready_note(w, watcher.db, lang)
    await wait.edit_text(f"{head}\n\n{texts.report(w, found, problems, lang)}{foot}",
                         reply_markup=watch_kb(w, watcher, lang))


CHECKING: set[int] = set()      # "Hozir tekshirish" i ketayotganlar: ketma-ket bosib, saytga navbatni to'ldirib yubormasin


async def check_now(m: Message, uid: int, items: list[Watch], watcher: Watcher, lang: str) -> None:
    if uid in CHECKING:
        await m.answer(t(lang, "check_busy"))
        return
    CHECKING.add(uid)
    watcher.db.log(uid, "check", texts.title(items[0]) if len(items) == 1 else f"{len(items)} ta qidiruv")
    try:
        for w in items:
            await show_check(m, w, watcher, lang)
    finally:
        CHECKING.discard(uid)


@router.message(Command("list", "kuzatuvlar"))
@router.message(F.text.in_(LIST))
async def list_watches(m: Message, state: FSMContext, db: DB, lang: str, kb: ReplyKeyboardMarkup):
    await state.clear()
    items = db.watches(m.from_user.id)
    if not items:
        return await m.answer(t(lang, "empty"), reply_markup=kb)
    await m.answer(f"<b>{t(lang, 'mine')}</b>", reply_markup=Kb(inline_keyboard=[
        [Btn(text=("⏸ " if w.paused else "") + texts.title(w, lang) + (f" · {who}" if (who := who_is(db, w)) else ""),
             callback_data=f"w:open:{w.id}")] for w in items]))


@router.message(Command("check", "tekshir"))
@router.message(F.text.in_(CHECK))
async def check_all(m: Message, state: FSMContext, db: DB, watcher: Watcher, lang: str, kb: ReplyKeyboardMarkup):
    await state.clear()
    items = [w for w in db.watches(m.from_user.id) if not w.paused]
    if not items:
        return await m.answer(t(lang, "empty"), reply_markup=kb)
    await check_now(m, m.from_user.id, items, watcher, lang)


@router.callback_query(F.data.startswith("w:"))
async def watch_action(q: CallbackQuery, state: FSMContext, db: DB, watcher: Watcher, lang: str):
    _, action, wid, *rest = q.data.split(":")
    w = db.watch(int(wid))
    if not w or w.user_id != q.from_user.id:
        return await q.answer(t(lang, "gone_watch"), show_alert=True)
    if action == "open":
        await q.answer()
        mark = t(lang, "is_paused" if w.paused else "is_active")
        body = "" if w.paused else texts.report(w, watcher.known(w), {}, lang, final=False)
        await q.message.answer(f"{texts.head(w, lang, who_is(db, w))}\n\n{mark}\n\n{body}", reply_markup=watch_kb(w, watcher, lang))
    elif action == "check":
        await q.answer()
        await check_now(q.message, w.user_id, [w], watcher, lang)
    elif action == "pause":
        w.paused = not w.paused
        db.save(w)
        db.forget(w.id)
        db.log(w.user_id, "watch_pause" if w.paused else "watch_resume", texts.title(w))
        if w.paused:
            await q.answer(t(lang, "paused"))
            return await q.message.edit_reply_markup(reply_markup=watch_kb(w, watcher, lang))
        with watcher.first(w):
            await q.answer(t(lang, "resumed"))
            await q.message.edit_reply_markup(reply_markup=None)
            await show_check(q.message, w, watcher, lang)
    elif action == "dates":
        await q.answer()
        await state.set_state(New.draft)
        await draw(q.bot, q.from_user.id, draft(step="dates", frm=w.frm, dests=[w.dest], modes=w.modes, dates=w.dates,
                                                month=w.dates[0][:7], edit=w.id, max=db.days_limit(w.user_id)), state, lang)
    elif action == "del":
        await q.answer()
        await q.message.edit_reply_markup(reply_markup=Kb(inline_keyboard=[[
            Btn(text=t(lang, "b_sure"), callback_data=f"w:delyes:{w.id}", style="danger"),
            Btn(text=t(lang, "b_keep"), callback_data=f"w:back:{w.id}")]]))
    elif action == "delyes":
        db.delete(w.id)
        db.log(w.user_id, "watch_del", texts.title(w))
        await q.answer()
        await q.message.edit_text(t(lang, "deleted", x=escape(texts.title(w, lang))))
    elif action == "back":
        await q.answer()
        await q.message.edit_reply_markup(reply_markup=watch_kb(w, watcher, lang))
    elif action == "filter":
        await q.answer()
        await show_filter(q.message, w, watcher, lang)
    elif action in ("only", "cls", "need", "ber"):
        async with LOCKS[q.from_user.id]:
            await change_filter(q, db.watch(w.id) or w, action, rest[0], db, watcher, lang)


# --- filtr

def options(w: Watch, watcher: Watcher, lang: str) -> tuple[dict[str, str], list[str]]:
    """Oxirgi tekshiruvda ko'ringan reyslar ({nomi: tugmadagi yozuv}) va vagon turlari."""
    seen = watcher.known(w)
    order = sorted(seen, key=lambda st: (st.trip.mode == "bus", f"{st.trip.depart:%H:%M}", st.trip.label))
    trips = {st.trip.label: f"{texts.ICON[st.trip.mode]} {st.trip.depart:%H:%M} {texts.name(st.trip, lang)}" for st in order}
    trips.update({x: x for x in w.only if x not in trips})
    kinds = [c.name for st in seen for c in st.trip.classes]
    return (dict(list(trips.items())[:40]),
            [*dict.fromkeys([*(CLASSES if "train" in w.modes else []), *kinds, *w.classes])])


def filter_kb(w: Watch, watcher: Watcher, lang: str) -> Kb:
    trips, classes = options(w, watcher, lang)
    radio = lambda on, key, data: Btn(text=("🔘 " if on else "⚪️ ") + t(lang, key), callback_data=f"w:{data}:{w.id}:all")
    keys = [[radio(not w.only, "f_all", "only")]]
    keys += rows([choice(x in w.only, shown, f"w:only:{w.id}:{tag(x)}") for x, shown in trips.items()], 1)
    if classes:
        keys.append([radio(not w.classes, "f_cars", "cls")])
        keys += rows([choice(x in w.classes, texts.car(x, lang), f"w:cls:{w.id}:{tag(x)}") for x in classes], 2)
        if sleeping(w.classes):
            keys.append([radio(not w.berths, "f_berths", "ber")])
            keys += rows([choice(x in w.berths, BERTH_ICON[x] + texts.berth(x, lang), f"w:ber:{w.id}:{x}") for x in BERTHS], 2)
    keys += [] if who_is(watcher.db, w) else rows([choice(w.need == n, t(lang, "f_need", n=n), f"w:need:{w.id}:{n}") for n in range(1, 5)], 2)
    keys.append([Btn(text=t(lang, "f_done"), callback_data=f"w:open:{w.id}")])
    return Kb(inline_keyboard=keys)


async def show_filter(m: Message, w: Watch, watcher: Watcher, lang: str):
    if not options(w, watcher, lang)[0]:
        await watcher.check(w)
    await m.answer(f"<b>{escape(texts.title(w, lang))}</b>\n{t(lang, 'f_ask')}", reply_markup=filter_kb(w, watcher, lang))


async def change_filter(q: CallbackQuery, w: Watch, action: str, value: str, db: DB, watcher: Watcher, lang: str):
    trips, classes = options(w, watcher, lang)
    if action == "need":
        w.need = int(value)
    elif action == "ber":
        w.berths = [] if value == "all" else [x for x in BERTHS if (x in w.berths) != (x == value)]
    else:
        attr, items = ("only", list(trips)) if action == "only" else ("classes", classes)
        chosen = [] if value == "all" else list(getattr(w, attr))
        if value != "all":
            item = next((x for x in items if tag(x) == value), None)
            if item is None:
                return await q.answer(t(lang, "f_changed"), show_alert=True)
            chosen.remove(item) if item in chosen else chosen.append(item)
        setattr(w, attr, chosen)
        if not sleeping(w.classes):
            w.berths = []
    db.save(w)
    db.log(w.user_id, "watch_filter", f"{texts.title(w)}; {texts.filters(w)}")
    await watcher.settle(w)
    await q.answer(t(lang, "saved"))
    await q.message.edit_reply_markup(reply_markup=filter_kb(w, watcher, lang))


# ---------------------------------------------------------------- signal tugmalari

@router.callback_query(F.data.startswith("ack:"))
async def ack(q: CallbackQuery, db: DB, lang: str):
    _, wid, mode, day, key = q.data.split(":", 4)
    w = db.watch(int(wid))
    if w and w.user_id == q.from_user.id:
        db.ack(w.id, mode, key, day)
        db.log(w.user_id, "seen", f"{texts.route(w)} · {texts.day(day)}")
    await q.answer(t(lang, "seen_ok"))


@router.callback_query(F.data.startswith("done:"))
async def done(q: CallbackQuery, db: DB, lang: str):
    w = db.watch(int(q.data[5:]))
    if not w or w.user_id != q.from_user.id:
        return await q.answer(t(lang, "gone_watch"))
    w.paused = True
    db.save(w)
    db.forget(w.id)
    db.log(w.user_id, "got", texts.title(w))
    await q.answer(t(lang, "got_ok"))
    await q.message.edit_reply_markup(reply_markup=None)
    await q.message.answer(t(lang, "got", x=escape(texts.title(w, lang))), reply_markup=Kb(inline_keyboard=[[
        Btn(text=t(lang, "b_go_on"), callback_data=f"w:pause:{w.id}"),
        Btn(text=t(lang, "b_delete"), callback_data=f"w:delyes:{w.id}")]]))


@router.callback_query(F.data == "none")
async def nothing(q: CallbackQuery):
    await q.answer()


@router.message()
async def other(m: Message, lang: str, kb: ReplyKeyboardMarkup):
    await m.answer(t(lang, "use_menu"), reply_markup=kb)


@router.callback_query()
async def stale(q: CallbackQuery, lang: str):
    await q.answer(t(lang, "stale"), show_alert=True)


@router.errors()
async def on_error(event: ErrorEvent):
    if isinstance(event.exception, TelegramBadRequest) and re.search("not modified|too old", str(event.exception)):
        return True   # bir tugma ikki marta bosilgan: zarari yo'q
    log.exception("Xabarni qayta ishlashda xato", exc_info=event.exception)
    return True


# ---------------------------------------------------------------- ishga tushirish

def only_one() -> socket.socket:
    """Bot ikki marta ochilib qolmasin (Telegram ikkita nusxani qabul qilmaydi)."""
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", 47326))
    except OSError:
        print("\nBot allaqachon ishlab turibdi (boshqa oynada). Bu oynani yopishingiz mumkin.\n")
        raise SystemExit(3)
    return s


def keep_awake() -> None:
    """Bot ishlab turganda Windows o'zi uyquga ketmasin (qopqoq yopilsa, baribir uxlaydi)."""
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)


def make_bot(cfg: Config) -> Bot:
    session = AiohttpSession(api=TelegramAPIServer.from_base(cfg.telegram_api)) if cfg.telegram_api else None
    return Bot(cfg.token, session=session, default=DefaultBotProperties(parse_mode="HTML", link_preview_is_disabled=True))


async def login(cfg: Config) -> Bot:
    """Tokenni tekshiradi, yo'q bo'lsa so'raydi va .env ga yozadi."""
    while True:
        if not re.fullmatch(r"\d+:[\w-]{30,}", cfg.token):
            if not sys.stdin or not sys.stdin.isatty():
                print("BOT_TOKEN topilmadi. Uni .env fayliga yozing: BOT_TOKEN=...")
                raise SystemExit(3)
            print("\nTelegramda @BotFather ga /newbot yozing, u bergan tokenni shu yerga qo'ying va Enter bosing.")
            cfg.token = input("Token: ").strip()
            continue
        bot = make_bot(cfg)
        try:
            await bot.get_me()
            if os.environ.get("BOT_TOKEN") != cfg.token:
                save_env("BOT_TOKEN", cfg.token)
            return bot
        except TelegramUnauthorizedError:
            print("Telegram bu tokenni qabul qilmadi.")
            await bot.session.close()
            cfg.token = ""
        except TelegramNetworkError as e:
            print(f"Telegramga ulanib bo'lmadi ({e}). 15 soniyadan keyin qayta urinaman...")
            await bot.session.close()
            await asyncio.sleep(15)


async def answer_port(port: int) -> None:
    """Ayrim serverlar dastur port ochishini kutadi. Bu sahifa faqat bot ishlayotganini bildiradi."""
    app = web.Application()
    app.router.add_get("/{path:.*}", lambda _: web.Response(text="Bot ishlayapti"))
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", port).start()


async def greet(db: DB, tell: Tell) -> None:
    """Qayta yonganda hech kimga yozmaymiz. Faqat menyu o'zgargan bo'lsa, hammaga yangisi boradi."""
    if db.meta("menu") == MENU_VERSION:
        return
    for u in db.users("owner", "ok"):
        try:
            await (tell.menu(u["id"], "news") if u["lang"] else tell.ask_lang(u["id"]))
        except TelegramAPIError as e:
            log.info("Menyu yuborilmadi (%s): %s", u["id"], e)
        await asyncio.sleep(0.05)                 # Telegram bir soniyada 30 tadan ortiq xabarni qabul qilmaydi
    db.set_meta("menu", MENU_VERSION)


async def main() -> None:
    cfg = Config.load()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s", datefmt="%d.%m %H:%M:%S",
                        handlers=[logging.StreamHandler(),
                                  RotatingFileHandler(cfg.data_dir / "bot.log", maxBytes=1_000_000, backupCount=2,
                                                      encoding="utf-8")])
    logging.Formatter.converter = lambda _, ts: datetime.fromtimestamp(ts, TZ).timetuple()     # jurnalda ham Toshkent vaqti
    logging.getLogger("aiogram.event").setLevel(logging.WARNING)
    if cfg.port:
        await answer_port(cfg.port)           # server dastur yonganini darhol bilsin
    bot = await login(cfg)
    me = await bot.me()
    path, copy, keep = cfg.data_dir / "bot.db", 0, cfg.backup and cfg.owner_id
    if keep:
        await backup.wait_alone(bot)
        copy = await backup.restore(bot, cfg.owner_id, path)
    db = DB(path, Vault(cfg.key, cfg.token))
    log.info("Ishga tushish: so'nggi 24 soatda %s-marta", db.starts(new=True))
    browser = Browser(cfg.browser, cfg.light, cfg.memory, cfg.window)
    tell = Tell(bot, db, cfg)
    booker = tell.booker = Booker(cfg, db, browser, tell)
    watcher = Watcher(cfg, db, Avtoticket(browser, cfg.avto_url), Railway(browser, cfg.rail_url), tell, booker)

    dp = Dispatcher(db=db, cfg=cfg, watcher=watcher, tell=tell, booker=booker)
    dp.message.outer_middleware(Access())
    dp.callback_query.outer_middleware(Access())
    dp.include_routers(support.router, pay.router, profiles.router, admin.router, router)     # oxirgisi: tushunilmagan xabarlar ham
    for code in LANGS:
        await bot.set_my_commands(commands(code), language_code=None if code == "uz" else code)
    print(f"\n✅ @{me.username} ishga tushdi. Bu oynani yopmang.\n")
    if not db.owner():
        if not db.meta("code"):
            db.set_meta("code", secrets.token_hex(6))
        link = f"https://t.me/{me.username}?start={db.meta('code')}"
        print(f"Bot egasi bo'lish uchun shu havolani oching va START bosing:\n{link}\n")
        if sys.platform == "win32":
            webbrowser.open(link)
    keep_awake()
    keeper = backup.Keeper(bot, db, cfg.owner_id, copy) if keep else None
    work = [asyncio.create_task(x) for x in (greet(db, tell), watcher.run(), booker.run(), backup.daily(bot, db))]
    if keeper:
        work.append(asyncio.create_task(keeper.run()))
    try:
        await dp.start_polling(bot, close_bot_session=False)
    finally:
        for task in work:
            task.cancel()
        await asyncio.gather(*work, return_exceptions=True)
        if keeper:
            await keeper.save()               # server o'chyapti: oxirgi o'zgarishlar ham saqlansin
        await browser.close()
        await bot.session.close()


async def move() -> None:
    """github.bat shuni chaqiradi: serverga birinchi marta o'tishda kompyuterdagi baza ham birga ko'chsin."""
    cfg = Config.load()
    if not re.fullmatch(r"\d+:[\w-]{30,}", cfg.token):
        return
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    bot = make_bot(cfg)
    try:
        print(await backup.move(bot, cfg.data_dir / "bot.db"))
    finally:
        await bot.session.close()


if __name__ == "__main__":
    if "--nusxa" in sys.argv:
        asyncio.run(move())
        raise SystemExit
    lock = only_one()
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
