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
import zlib
from collections import defaultdict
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
from aiogram.fsm.storage.base import StorageKey
from aiogram.types import (BotCommand, BotCommandScopeChat, CallbackQuery, ErrorEvent, InlineKeyboardButton as Btn,
                           InlineKeyboardMarkup as Kb, KeyboardButton, Message, ReplyKeyboardMarkup)

from aiohttp import web

import backup
import dates
import places
import texts
from config import TZ, Config, now, save_env
from i18n import CHOOSE, GUIDE, LANGS, MONTH_TITLES, WEEK_SHORT, every, guess, t
from sites import Avtoticket, Browser, Railway, SiteError, Status
from storage import DB, Seen, Watch
from texts import escape
from watcher import Watcher

log = logging.getLogger("bot")
router = Router()

MAX_WATCHES, MAX_DAYS, MAX_DESTS, HORIZON = 15, 31, 5, 120
TRIES, LOCK = 5, 3600       # parolni shuncha marta xato yozsa, bir soat kutadi
ASKS = 3                    # administratorga bir kunda ko'pi bilan shuncha so'rov
MENU_VERSION = "3"          # menyu tugmalari o'zgarsa, shu raqam oshiriladi: hammaga yangi menyu yuboriladi
EASY = {"1234", "12345", "123456", "1234567", "12345678", "qwerty", "parol", "password", "admin"}
CLASSES = ["Plaskart", "Kupe", "SV", "O'tirish joyi", "Umumiy"]
LOCKS: defaultdict[int, asyncio.Lock] = defaultdict(asyncio.Lock)   # tez bosilgan tugmalar navbat bilan ishlanadi
LINK = re.compile(r"avtoticket\.uz/(trips|tickets)/(\d+)/(\d+)/(\d{4}-\d{2}-\d{2})(?:/(\d+))?(?:/(\d+))?")

# menyu tugmalari uchala tilda (oxirgilari oldingi versiyadagi yozuvlar: Telegramda eski menyu qolgan bo'lishi mumkin)
NEW = every("menu_new") | {"➕ Yangi kuzatuv"}
LIST = every("menu_list") | {"📋 Kuzatuvlarim"}
CHECK = every("menu_check") | {"🔍 Hozir tekshirish"}
STATUS = every("cmd_status") | {"⚙️ Holat"}
LANG, ADMIN = every("menu_lang"), every("menu_admin")
HELP_BTN = every("menu_help") | {"ℹ️ Yordam", "ℹ️ Помощь", "ℹ️ Help"}
MENU_TEXTS = NEW | LIST | CHECK | STATUS | LANG | HELP_BTN | ADMIN


class New(StatesGroup):
    draft = State()


class Admin(StatesGroup):
    password = State()


class Ask(StatesGroup):
    text = State()          # begona odam administratorga so'rov yozyapti


def rows(buttons: list[Btn], width: int) -> list[list[Btn]]:
    return [buttons[i:i + width] for i in range(0, len(buttons), width)]


def choice(on: bool, text: str, data: str, mark: str = "✅ ") -> Btn:
    """Tanlansa belgisi chiqadi va yashil bo'ladi (eski Telegram ilovasida faqat belgisi ko'rinadi)."""
    return Btn(text=(mark if on else "") + text, callback_data=data, style="success" if on else None)


def menu(lang: str, admin: bool = False) -> ReplyKeyboardMarkup:
    b = lambda key, style=None: KeyboardButton(text=t(lang, key), style=style)
    return ReplyKeyboardMarkup(resize_keyboard=True, is_persistent=True, keyboard=[
        [b("menu_new", "primary")], [b("menu_list"), b("menu_check")], [b("menu_help"), b("menu_lang")],
        *([[b("menu_admin")]] if admin else [])])


def commands(lang: str, admin: bool = False) -> list[BotCommand]:
    """Yozish maydoni yonidagi "Menu" ro'yxati."""
    keys = {"new": "menu_new", "list": "menu_list", "check": "menu_check", "help": "menu_help", "lang": "menu_lang"}
    if admin:
        keys |= {"admin": "menu_admin", "status": "cmd_status"}
    return [BotCommand(command=c, description=t(lang, key)) for c, key in keys.items()]


def new_password() -> str:
    return f"{secrets.randbelow(10 ** 6):06}"


# ---------------------------------------------------------------- xabar yuborish

class Tell:
    """Kuzatuvchi topgan narsani har kimga o'z tilida Telegramga yetkazadi."""

    def __init__(self, bot: Bot, db: DB, cfg: Config):
        self.bot, self.db, self.cfg = bot, db, cfg

    def lang(self, uid: int) -> str:
        return self.db.lang(uid) or "uz"

    async def _send(self, uid: int, text: str, kb=None, silent: bool = False) -> Message | None:
        for attempt in range(4):
            try:
                return await self.bot.send_message(uid, text, reply_markup=kb, disable_notification=silent)
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after + 1)
            except TelegramForbiddenError:      # foydalanuvchi botni to'xtatgan
                for w in self.db.watches(uid):
                    w.paused = True
                    self.db.save(w)
                return None
            except (TelegramNetworkError, TelegramServerError):
                if attempt == 3:
                    raise
                await asyncio.sleep(2 * (attempt + 1))
        return None

    async def alert(self, w: Watch, st: Status, n: int) -> tuple[int | None, str]:
        trip, lang = st.trip, self.lang(w.user_id)
        log.info("SIGNAL %s: %s %s, %s ta joy", texts.route(w), trip.date, trip.label, st.free)
        kb = Kb(inline_keyboard=[
            [Btn(text=t(lang, "b_seat"), url=texts.link(trip, lang), style="success")],
            [Btn(text=t(lang, "b_seen"), callback_data=f"ack:{w.id}:{trip.mode}:{trip.date}:{trip.key}"),
             Btn(text=t(lang, "b_got"), callback_data=f"done:{w.id}")]])
        msg = await self._send(w.user_id, texts.alert(w, st, n, lang), kb)
        return (msg.message_id if msg else None), texts.alert_body(w, st, lang)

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

    async def admin(self, uid: int, note: str = "") -> None:
        lang = self.lang(uid)
        await self._send(uid, admin_text(self.db, lang, note), admin_kb(self.db, lang))

    async def door(self, uid: int, key: str = "", **values) -> None:
        """Hali kirmagan odamga: parol so'raladi yoki administratorga yozish tugmasi chiqadi."""
        lang, waiting = self.lang(uid), self.db.asking(uid)
        text = t(lang, key or ("ask_wait" if waiting else "ask_pass"), **values)
        await self._send(uid, text, None if waiting else write_kb(lang))

    async def request(self, uid: int) -> None:
        """Kirish so'rovini adminga yuboradi (javob tugmalari bilan)."""
        owner, ask = self.db.owner(), self.db.ask(uid)
        lang = self.lang(owner)
        msg = await self._send(owner, request_text(ask, lang), Kb(inline_keyboard=[[
            Btn(text=t(lang, "b_yes"), callback_data=f"adm:yes:{uid}", style="success"),
            Btn(text=t(lang, "b_deny"), callback_data=f"adm:deny:{uid}", style="danger")]]))
        self.db.set_ask_msg(uid, msg.message_id if msg else None)

    async def joined(self, uid: int, name: str) -> None:
        owner = self.db.owner()
        lang = self.lang(owner)
        await self._send(owner, t(lang, "joined", name=escape(name)),
                         Kb(inline_keyboard=[[Btn(text=t(lang, "b_kick"), callback_data=f"adm:no:{uid}")]]), silent=True)


def write_kb(lang: str) -> Kb:
    return Kb(inline_keyboard=[[Btn(text=t(lang, "b_write"), callback_data="ask:write", style="primary")]])


def request_text(ask, lang: str) -> str:
    return t(lang, "req", name=f'<a href="tg://user?id={ask["user_id"]}">{escape(ask["name"])}</a>', text=escape(ask["text"]))


def admin_text(db: DB, lang: str, note: str = "") -> str:
    text = t(lang, "adm", p=escape(db.meta("password")), n=len(db.users("ok")), w=len(db.watches(active=True)),
             r=len(db.asks()))
    return f"{note}\n\n{text}" if note else text


def admin_kb(db: DB, lang: str) -> Kb:
    waiting = len(db.asks())
    asks = [[Btn(text=t(lang, "b_asks", n=waiting), callback_data="adm:asks", style="success")]] if waiting else []
    return Kb(inline_keyboard=[*asks, [Btn(text=t(lang, "b_pass"), callback_data="adm:pass")],
                               [Btn(text=t(lang, "b_users"), callback_data="adm:users")],
                               [Btn(text=t(lang, "cmd_status"), callback_data="adm:status")]])


# ---------------------------------------------------------------- til va ruxsat

class Access(BaseMiddleware):
    """Avval til, keyin (bir marta) parol so'raladi. Shundan keyingina bot ochiladi."""

    async def __call__(self, handler, event, data):
        db, tell, state, user = data["db"], data["tell"], data["state"], event.from_user
        click = isinstance(event, CallbackQuery)
        if not click and event.chat.type != "private":
            return None                                    # guruhlarda ishlamaydi
        lang = data["lang"] = db.lang(user.id) or guess(user.language_code)
        if click and (event.data or "").startswith("lang:"):
            return await handler(event, data)              # til tanlash hammaga ochiq
        if not click and not db.owner():
            code = db.meta("code")
            if user.id != data["cfg"].owner_id and not (code and event.text == f"/start {code}"):
                return await event.answer(t(lang, "not_ready"))
            db.set_user(user.id, user.full_name, "owner")
            log.info("Bot egasi: %s (%s)", user.full_name, user.id)
        status = db.status(user.id)
        if status not in ("owner", "ok"):
            if click and status != "no" and (event.data or "").startswith("ask:"):
                return await handler(event, data)          # administratorga yozish
            if click:
                return await event.answer(t(lang, "kicked" if status == "no" else "no_access"), show_alert=True)
            if status == "no":                             # admin ruxsatini yopgan
                return None
            async with LOCKS[user.id]:
                return await gate(event, state, db, tell, lang)
        if not click:
            if not db.lang(user.id):
                return await tell.ask_lang(user.id)
            text = event.text or ""
            if (text.startswith("/") or text in MENU_TEXTS) and await state.get_state() == Admin.password.state:
                await state.clear()                        # boshqa tugma bosildi: keyingi yozuv parol deb olinmasin
        data["kb"] = menu(lang, status == "owner")
        return await handler(event, data)


async def gate(m: Message, state: FSMContext, db: DB, tell: Tell, lang: str):
    """Hali kirmagan odam: til, keyin parol yoki administratorga so'rov."""
    uid, text = m.from_user.id, (m.text or "").strip()
    if db.status(uid) == "ok":              # hozirgina kiritildi, bu esa navbatda turgan xabar
        return
    if not db.lang(uid) or text.split(" ")[0] in ("/start", "/lang", "/til") or text in LANG:
        await state.clear()
        return await tell.ask_lang(uid)
    until, writing = db.locked(uid), await state.get_state() == Ask.text.state
    if text and not until and secrets.compare_digest(text.casefold().encode(), db.meta("password").casefold().encode()):
        return await enter(m, state, db, tell, lang)
    if text.startswith("/") or text in MENU_TEXTS or not (text or writing):
        await state.clear()
        return await tell.door(uid)
    if writing:
        return await send_request(m, state, db, tell, lang)
    if not until:
        left = db.wrong(uid, TRIES, LOCK)
        if left:
            return await tell.door(uid, "bad_wait" if db.asking(uid) else "bad_pass", n=left)
        log.warning("Parol %s marta xato yozildi: %s (%s)", TRIES, m.from_user.full_name, uid)
        until = db.locked(uid)
    await tell.door(uid, "lock_pass", k=TRIES, t=f"{datetime.fromtimestamp(until, TZ):%H:%M}")


def full_name(user) -> str:
    return user.full_name + (f" (@{user.username})" if user.username else "")


async def enter(m: Message, state: FSMContext, db: DB, tell: Tell, lang: str):
    """Parol to'g'ri: bot unga butunlay ochiladi va qidiruv boshlanadi."""
    uid, name = m.from_user.id, full_name(m.from_user)
    db.let_in(uid, name)
    log.info("Parol bilan kirdi: %s (%s)", name, uid)
    await tell.delete(uid, m.message_id)    # parol suhbatda ochiq qolib ketmasin
    await m.answer(t(lang, "good_pass"))
    await tell.menu(uid, "hello")
    await begin(m.bot, uid, state, lang)
    ask = db.close_ask(uid)
    if ask and ask["msg_id"]:               # so'rovi ham bor edi: admindagi xabarni yopamiz
        owner = db.owner()
        await answered(m.bot, owner, ask, "req_pass", tell.lang(owner))
    await tell.joined(uid, name)


async def send_request(m: Message, state: FSMContext, db: DB, tell: Tell, lang: str):
    text = (m.text or m.caption or "").strip()
    if not text:
        return await m.answer(t(lang, "ask_only"))
    await state.clear()
    uid = m.from_user.id
    db.add_ask(uid, full_name(m.from_user), text[:1000], now().date().isoformat())
    log.info("Kirish so'rovi: %s (%s)", full_name(m.from_user), uid)
    try:
        await tell.request(uid)
    except TelegramAPIError as e:           # so'rov saqlandi: admin bo'limida baribir ko'rinadi
        log.warning("So'rov adminga yuborilmadi: %r", e)
    await m.answer(t(lang, "ask_sent"))


async def answered(bot: Bot, owner: int, ask, key: str, lang: str):
    """Admindagi so'rov xabariga natijani yozadi va tugmalarini olib tashlaydi."""
    try:
        await bot.edit_message_text(f"{request_text(ask, lang)}\n\n{t(lang, key)}", chat_id=owner, message_id=ask["msg_id"])
    except TelegramAPIError as e:
        log.info("So'rov xabari yangilanmadi: %s", e)


@router.callback_query(F.data.startswith("ask:"))
async def ask_admin(q: CallbackQuery, state: FSMContext, db: DB, lang: str):
    uid = q.from_user.id
    if db.status(uid) in ("owner", "ok"):                  # allaqachon kirgan
        await q.answer()
        return await q.message.edit_reply_markup(reply_markup=None)
    if q.data == "ask:back":
        await state.clear()
        await q.answer()
        return await q.message.edit_text(t(lang, "ask_pass"), reply_markup=write_kb(lang))
    if db.asking(uid):
        return await q.answer(t(lang, "ask_wait"), show_alert=True)
    if db.asked(uid, now().date().isoformat()) >= ASKS:
        return await q.answer(t(lang, "ask_limit"), show_alert=True)
    await state.set_state(Ask.text)
    await q.answer()
    await q.message.edit_text(t(lang, "ask_text"), reply_markup=Kb(inline_keyboard=[[
        Btn(text=t(lang, "b_to_pass"), callback_data="ask:back")]]))


@router.callback_query(F.data.startswith("lang:"))
async def picked_lang(q: CallbackQuery, state: FSMContext, db: DB, tell: Tell):
    lang, uid = q.data[5:], q.from_user.id
    if lang not in LANGS or db.status(uid) == "no":
        return await q.answer()
    first = not db.lang(uid)
    db.set_lang(uid, q.from_user.full_name, lang)
    await q.answer()
    await q.message.edit_text(f"✅ {LANGS[lang]}")
    if db.status(uid) not in ("owner", "ok"):
        return await tell.door(uid)
    await tell.menu(uid, "hello" if first else "ready")
    async with LOCKS[uid]:
        d = await state.get_data()
        if d.get("step"):                      # qidiruv yarmida til almashtirildi: o'sha joydan davom etadi
            await draw(q.bot, uid, d, state, lang, fresh=True)
        elif not db.watches(uid):              # tildan keyin darhol birinchi savol: poyezdmi, avtobusmi
            await begin(q.bot, uid, state, lang)


@router.message(CommandStart())
async def start(m: Message, state: FSMContext, tell: Tell):
    await state.clear()
    await tell.ask_lang(m.from_user.id)


@router.message(Command("lang", "til"))
@router.message(F.text.in_(LANG))
async def change_lang(m: Message, tell: Tell):
    await tell.ask_lang(m.from_user.id)


# ---------------------------------------------------------------- admin

@router.message(Command("admin", "people", "odamlar", "parol"))
@router.message(F.text.in_(ADMIN))
async def admin_panel(m: Message, state: FSMContext, db: DB, tell: Tell, lang: str):
    if db.status(m.from_user.id) != "owner":
        return await m.answer(t(lang, "adm_only"))
    await state.clear()
    await tell.admin(m.from_user.id)


@router.callback_query(F.data.startswith("adm:"))
async def admin_action(q: CallbackQuery, state: FSMContext, db: DB, tell: Tell, watcher: Watcher, cfg: Config, lang: str):
    if db.status(q.from_user.id) != "owner":
        return await q.answer(t(lang, "adm_only"), show_alert=True)
    _, action, *rest = q.data.split(":")
    uid = int(rest[0]) if rest else 0
    if action in ("yes", "deny"):
        return await answer_request(q, uid, action == "yes", state, db, tell, lang)
    await q.answer()
    if action == "asks":
        for ask in db.asks()[:10]:
            await tell.request(ask["user_id"])
    elif action == "pass":
        await state.set_state(Admin.password)
        await state.set_data({"ask": q.message.message_id})
        await q.message.edit_text(t(lang, "pass_ask"), reply_markup=Kb(inline_keyboard=[
            [Btn(text=t(lang, "b_random"), callback_data="adm:random")],
            [Btn(text=t(lang, "back"), callback_data="adm:panel")]]))
    elif action in ("random", "panel"):
        await state.clear()
        if action == "random":
            db.set_meta("password", new_password())
        note = t(lang, "pass_new") if action == "random" else ""
        await q.message.edit_text(admin_text(db, lang, note), reply_markup=admin_kb(db, lang))
    elif action == "status":
        await q.message.answer(status_text(db, watcher, cfg, lang))
    elif action == "users":
        await show_users(q.message, db, lang)
    elif action in ("user", "no", "ok") and uid != q.from_user.id and db.user(uid):
        if action != "user" and db.status(uid) != action:
            db.set_status(uid, action)
            await (tell.plain(uid, "kicked") if action == "no" else tell.menu(uid, "back_in"))
        await show_user(q.message, db, uid, lang)


async def answer_request(q: CallbackQuery, uid: int, yes: bool, state: FSMContext, db: DB, tell: Tell, lang: str):
    ask = db.close_ask(uid)
    if not ask or db.status(uid) in ("ok", "no"):          # boshqa xabardagi tugma bosilgan yoki parol bilan kirgan
        await q.answer(t(lang, "req_done"), show_alert=True)
        return await q.message.edit_reply_markup(reply_markup=None)
    await q.answer()
    await q.message.edit_text(f"{request_text(ask, lang)}\n\n{t(lang, 'req_yes' if yes else 'req_deny')}")
    log.info("Kirish so'rovi %s: %s (%s)", "qabul qilindi" if yes else "rad etildi", ask["name"], uid)
    if not yes:
        return await tell.plain(uid, "ask_no")
    db.let_in(uid, ask["name"])
    theirs = FSMContext(state.storage, StorageKey(bot_id=q.bot.id, chat_id=uid, user_id=uid))
    await theirs.clear()
    try:
        await tell.plain(uid, "ask_ok")
        await tell.menu(uid, "hello")
        await begin(q.bot, uid, theirs, tell.lang(uid))    # darhol qidiruvning birinchi savoli
    except TelegramAPIError as e:
        log.info("Ruxsat xabari yetib bormadi (%s): %s", uid, e)


async def show_users(m: Message, db: DB, lang: str):
    people = db.users("ok", "no")[:50]
    keys = [[Btn(text=("🚫 " if u["status"] == "no" else "👤 ") + u["name"], callback_data=f"adm:user:{u['id']}")]
            for u in people]
    await m.edit_text(t(lang, "users" if people else "users_none"), reply_markup=Kb(inline_keyboard=[
        *keys, [Btn(text=t(lang, "back"), callback_data="adm:panel")]]))


async def show_user(m: Message, db: DB, uid: int, lang: str):
    u = db.user(uid)
    on = u["status"] == "ok"
    came = datetime.fromtimestamp(u["created"], TZ)
    button = (Btn(text=t(lang, "b_kick"), callback_data=f"adm:no:{uid}", style="danger") if on
              else Btn(text=t(lang, "b_let"), callback_data=f"adm:ok:{uid}", style="success"))
    await m.edit_text(
        t(lang, "user", name=escape(u["name"]), d=f"{texts.day(came.date(), lang=lang)}, {came:%H:%M}", n=len(db.watches(uid)),
          s=t(lang, "user_on" if on else "user_off")),
        reply_markup=Kb(inline_keyboard=[[button], [Btn(text=t(lang, "b_users"), callback_data="adm:users")]]))


@router.message(Admin.password, F.text, ~F.text.startswith("/"), ~F.text.in_(MENU_TEXTS))
async def typed_password(m: Message, state: FSMContext, db: DB, tell: Tell, lang: str):
    word = m.text.strip()
    if not 4 <= len(word) <= 32 or re.search(r"\s", word):
        return await m.answer(t(lang, "pass_bad"))
    if word.casefold() in EASY or len(set(word)) == 1:
        return await m.answer(t(lang, "pass_easy"))
    asked = (await state.get_data()).get("ask")
    await state.clear()
    db.set_meta("password", word)
    for old in (m.message_id, asked):
        await tell.delete(m.chat.id, old)
    await tell.admin(m.from_user.id, t(lang, "pass_new"))


# ---------------------------------------------------------------- menyu

@router.message(Command("help", "yordam"))
@router.message(F.text.in_(HELP_BTN))
async def show_guide(m: Message, lang: str, kb: ReplyKeyboardMarkup):
    await m.answer(GUIDE[lang], reply_markup=kb)


@router.message(Command("status", "holat"))
@router.message(F.text.in_(STATUS))
async def status(m: Message, db: DB, watcher: Watcher, cfg: Config, lang: str, kb: ReplyKeyboardMarkup):
    await m.answer(status_text(db, watcher, cfg, lang), reply_markup=kb)


def status_text(db: DB, watcher: Watcher, cfg: Config, lang: str) -> str:
    active = db.watches(active=True)
    lines = [f"<b>{t(lang, 'cmd_status')}</b>", ""]
    for mode in ("train", "bus"):
        s = watcher.sites[mode]
        if not any(mode in w.modes for w in active):
            mark = t(lang, "st_idle")
        elif s.error:
            mark = f"⚠️ {escape(s.error.text(lang))}"
        elif s.last_ok:
            mark = t(lang, "st_ok", t=f"{s.last_ok:%H:%M:%S}", x=texts.pace(watcher.cycle(mode), lang))
        else:
            mark = t(lang, "st_first")
        lines.append(f"<b>{t(lang, mode)}</b>: {mark}")
    return "\n".join([*lines, "", t(lang, "st_count", n=len(active)), t(lang, "st_hot", n=f"{cfg.hot_every:.0f}")])


# ---------------------------------------------------------------- chipta qidirish (bitta xabar ichida bosqichma-bosqich)

def draft(**known) -> dict:
    return {"step": "modes", "frm": "", "dests": [], "modes": [], "classes": [], "dates": [], "view": "regions", "found": [],
            "month": f"{now():%Y-%m}", "range": None, "edit": 0, "msg": 0, **known}


def shared(d: dict, dest: str) -> list[str]:
    """Tanlangan transportlardan qaysilari shu yo'nalishda bor."""
    return [m for m in d["modes"] if m in places.get(d["frm"]).modes & places.get(dest).modes]


def steps(d: dict) -> list[str]:
    """Transport -> qayerdan -> qayerga -> (poyezd bo'lsa) vagon -> kunlar -> nechta joy."""
    if d.get("edit"):
        return ["dates"]
    train = any("train" in shared(d, x) for x in d["dests"])
    return ["modes", "frm", "dest", *(["classes"] if train else []), "dates", "need"]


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
    if d["classes"] or "classes" in steps(d)[:steps(d).index(d["step"])]:
        lines.append(t(lang, "w_cars", x=escape(", ".join(texts.car(c, lang) for c in d["classes"]) or t(lang, "w_any"))))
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
        extra = [[Btn(text=t(lang, "next" if d["classes"] else "any_cars"), callback_data="n:ok", style="success")]]
    elif step == "dates":
        ask = (t(lang, "q_dates", n=MAX_DAYS) if not d["range"] else t(lang, "range_first") if d["range"] == "start"
               else t(lang, "range_last", x=texts.day(d["range"], lang=lang)))
        keys = month_kb(d, lang)
        if d["dates"] and not d["range"]:
            extra = [[Btn(text=t(lang, "save" if d.get("edit") else "next"), callback_data="n:ok", style="success")]]
    else:
        ask = t(lang, "q_need")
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
async def new(m: Message, state: FSMContext, db: DB, lang: str):
    if len(db.watches(m.from_user.id)) >= MAX_WATCHES:
        return await m.answer(t(lang, "e_watches", n=MAX_WATCHES))
    await begin(m.bot, m.from_user.id, state, lang)


async def begin(bot: Bot, uid: int, state: FSMContext, lang: str):
    await state.set_state(New.draft)
    await draw(bot, uid, draft(), state, lang)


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


def set_dates(d: dict, items: list[date], lang: str) -> str:
    today, last = now().date(), now().date() + timedelta(days=HORIZON)
    good = [x.isoformat() for x in items if today <= x <= last]
    if not good:
        return t(lang, "e_past") if items[-1] < today else t(lang, "e_far", n=HORIZON)
    if len(good) > MAX_DAYS:
        return t(lang, "e_days", n=MAX_DAYS)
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
        d.update(modes=["train", "bus"] if value == "both" else [value], frm="", dests=[], classes=[], view="regions")
        forward(d)
    elif action == "c":
        c = CLASSES[int(value)]
        d["classes"] = [x for x in CLASSES if (x in d["classes"]) != (x == c)]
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
        elif len(d["dates"]) >= MAX_DAYS:
            error = t(lang, "e_days", n=MAX_DAYS)
        else:
            d["dates"] = sorted([*d["dates"], value])
    elif action == "back":
        order = steps(d)
        d.update(step=order[order.index(d["step"]) - 1], range=None, view="regions")
    elif action == "ok":
        if d["step"] == "dest" and "classes" not in steps(d):
            d["classes"] = []
        if d.get("edit"):
            await state.clear()
            return partial(save_dates, q, d, db, lang)
        forward(d)
    elif action == "n":
        await state.clear()
        await q.answer()
        return partial(create, q.message, uid, d, int(value), db, lang)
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
        return partial(create, m, m.from_user.id, d, int(m.text), db, lang)
    else:
        error = t(lang, "e_buttons")
    if error:
        await m.answer(error)
    else:
        await draw(m.bot, m.from_user.id, d, state, lang, fresh=True)


async def create(m: Message, uid: int, d: dict, need: int, db: DB, lang: str, watcher: Watcher):
    mine = db.watches(uid)
    room, made, lines = MAX_WATCHES - len(mine), [], []
    for dest in d["dests"]:
        name, modes = escape(f"{texts.place(d['frm'], lang)} → {texts.place(dest, lang)}"), shared(d, dest)
        classes = d["classes"] if "train" in modes else []
        if any((w.frm, w.dest, w.modes, w.dates, w.need, w.classes) == (d["frm"], dest, modes, d["dates"], need, classes)
               and not w.paused and not w.only for w in mine):
            lines.append(t(lang, "twin", x=name))
        elif len(made) >= room:
            lines.append(t(lang, "full", x=name, n=MAX_WATCHES))
        else:
            made.append(db.add_watch(uid, d["frm"], dest, modes, d["dates"], need, classes))
            lines.append(f"✅ {escape(texts.title(made[-1], lang))}")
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
    if len(db.watches(m.from_user.id)) >= MAX_WATCHES:
        return await m.answer(t(lang, "e_watches", n=MAX_WATCHES))
    w = db.add_watch(m.from_user.id, places.by_bus(frm).id, places.by_bus(dest).id, ["bus"], [day])
    with watcher.first(w):
        await m.answer(f"<b>{t(lang, 'opened')}</b>\n✅ {escape(texts.title(w, lang))}", reply_markup=kb)
        await show_check(m, w, watcher, lang, only_key=f"{api or 0}-{trip}" if kind == "tickets" and trip else "")


# ---------------------------------------------------------------- kuzatuvlar

def watch_kb(w: Watch, lang: str) -> Kb:
    btn = lambda key, action: Btn(text=t(lang, key), callback_data=f"w:{action}:{w.id}")
    return Kb(inline_keyboard=[
        [btn("b_check", "check")],
        [btn("b_filter" if "train" in w.modes else "b_filter_bus", "filter"), btn("b_days", "dates")],
        [btn("b_resume" if w.paused else "b_pause", "pause"), btn("b_delete", "del")]])


async def show_check(m: Message, w: Watch, watcher: Watcher, lang: str, only_key: str = "") -> None:
    new_one, shown = w.id in watcher.checking, time.monotonic()
    wait = await m.answer(f"{texts.head(w, lang)}\n\n{texts.searching({x: (0, 1) for x in w.modes}, lang)}")

    async def progress(done: dict, found: list[Status]) -> None:
        nonlocal shown
        if time.monotonic() - shown < 2:
            return
        shown = time.monotonic()
        body = texts.report(w, found, {}, lang, final=False)
        try:
            await wait.edit_text(f"{texts.head(w, lang)}\n\n{texts.searching(done, lang)}\n\n{body}")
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
        foot = "\n\n" + t(lang, "tell")
        slow = max(watcher.cycle(mode) for mode in w.modes)
        if slow >= 75:
            foot += t(lang, "tell_slow", x=texts.pace(slow, lang))
    await wait.edit_text(f"{texts.head(w, lang)}\n\n{texts.report(w, found, problems, lang)}{foot}",
                         reply_markup=watch_kb(w, lang))


@router.message(Command("list", "kuzatuvlar"))
@router.message(F.text.in_(LIST))
async def list_watches(m: Message, state: FSMContext, db: DB, lang: str, kb: ReplyKeyboardMarkup):
    await state.clear()
    items = db.watches(m.from_user.id)
    if not items:
        return await m.answer(t(lang, "empty"), reply_markup=kb)
    await m.answer(f"<b>{t(lang, 'mine')}</b>", reply_markup=Kb(inline_keyboard=[
        [Btn(text=("⏸ " if w.paused else "") + texts.title(w, lang), callback_data=f"w:open:{w.id}")] for w in items]))


@router.message(Command("check", "tekshir"))
@router.message(F.text.in_(CHECK))
async def check_all(m: Message, state: FSMContext, db: DB, watcher: Watcher, lang: str, kb: ReplyKeyboardMarkup):
    await state.clear()
    items = [w for w in db.watches(m.from_user.id) if not w.paused]
    if not items:
        return await m.answer(t(lang, "empty"), reply_markup=kb)
    for w in items:
        await show_check(m, w, watcher, lang)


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
        await q.message.answer(f"{texts.head(w, lang)}\n\n{mark}\n\n{body}", reply_markup=watch_kb(w, lang))
    elif action == "check":
        await q.answer()
        await show_check(q.message, w, watcher, lang)
    elif action == "pause":
        w.paused = not w.paused
        db.save(w)
        db.forget(w.id)
        if w.paused:
            await q.answer(t(lang, "paused"))
            return await q.message.edit_reply_markup(reply_markup=watch_kb(w, lang))
        with watcher.first(w):
            await q.answer(t(lang, "resumed"))
            await q.message.edit_reply_markup(reply_markup=None)
            await show_check(q.message, w, watcher, lang)
    elif action == "dates":
        await q.answer()
        await state.set_state(New.draft)
        await draw(q.bot, q.from_user.id, draft(step="dates", frm=w.frm, dests=[w.dest], modes=w.modes, dates=w.dates,
                                                month=w.dates[0][:7], edit=w.id), state, lang)
    elif action == "del":
        await q.answer()
        await q.message.edit_reply_markup(reply_markup=Kb(inline_keyboard=[[
            Btn(text=t(lang, "b_sure"), callback_data=f"w:delyes:{w.id}", style="danger"),
            Btn(text=t(lang, "b_keep"), callback_data=f"w:back:{w.id}")]]))
    elif action == "delyes":
        db.delete(w.id)
        await q.answer()
        await q.message.edit_text(t(lang, "deleted", x=escape(texts.title(w, lang))))
    elif action == "back":
        await q.answer()
        await q.message.edit_reply_markup(reply_markup=watch_kb(w, lang))
    elif action == "filter":
        await q.answer()
        await show_filter(q.message, w, watcher, lang)
    elif action in ("only", "cls", "need"):
        async with LOCKS[q.from_user.id]:
            await change_filter(q, db.watch(w.id) or w, action, rest[0], db, watcher, lang)


# --- filtr

def tag(label: str) -> str:
    return f"{zlib.crc32(label.encode()):08x}"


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
    keys += rows([choice(w.need == n, t(lang, "f_need", n=n), f"w:need:{w.id}:{n}") for n in range(1, 5)], 2)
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
    else:
        attr, items = ("only", list(trips)) if action == "only" else ("classes", classes)
        chosen = [] if value == "all" else list(getattr(w, attr))
        if value != "all":
            item = next((x for x in items if tag(x) == value), None)
            if item is None:
                return await q.answer(t(lang, "f_changed"), show_alert=True)
            chosen.remove(item) if item in chosen else chosen.append(item)
        setattr(w, attr, chosen)
    db.save(w)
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
    await q.answer(t(lang, "seen_ok"))


@router.callback_query(F.data.startswith("done:"))
async def done(q: CallbackQuery, db: DB, lang: str):
    w = db.watch(int(q.data[5:]))
    if not w or w.user_id != q.from_user.id:
        return await q.answer(t(lang, "gone_watch"))
    w.paused = True
    db.save(w)
    db.forget(w.id)
    await q.answer(t(lang, "got_ok"))
    await q.message.edit_reply_markup(reply_markup=None)
    await q.message.answer(t(lang, "got", x=escape(texts.title(w, lang))), reply_markup=Kb(inline_keyboard=[[
        Btn(text=t(lang, "b_again"), callback_data=f"w:pause:{w.id}"),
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


async def greet(db: DB, tell: Tell, fresh: bool) -> None:
    """Qayta ishga tushganda: adminga xabar; menyu o'zgargan bo'lsa, hammaga yangisi."""
    owner, active = db.owner(), len(db.watches(active=True))
    if active:
        await tell.plain(owner, "restarted", silent=True, n=active)
    for u in db.users("owner", "ok"):
        try:
            if not u["lang"]:                     # til hali tanlanmagan (eski versiyadan o'tganlar)
                await tell.ask_lang(u["id"])
            elif db.meta("menu") != MENU_VERSION:
                await tell.menu(u["id"], "ready")
        except TelegramAPIError as e:
            log.info("Menyu yuborilmadi (%s): %s", u["id"], e)
    db.set_meta("menu", MENU_VERSION)
    if fresh:                                     # parol hozir yaratildi: adminga ko'rsatamiz
        await tell.admin(owner)


async def main() -> None:
    cfg = Config.load()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s", datefmt="%d.%m %H:%M:%S",
                        handlers=[logging.StreamHandler(),
                                  RotatingFileHandler(cfg.data_dir / "bot.log", maxBytes=1_000_000, backupCount=2,
                                                      encoding="utf-8")])
    logging.getLogger("aiogram.event").setLevel(logging.WARNING)
    if cfg.port:
        await answer_port(cfg.port)           # server dastur yonganini darhol bilsin
    bot = await login(cfg)
    me = await bot.me()
    path, copy, keep = cfg.data_dir / "bot.db", 0, cfg.backup and cfg.owner_id
    if keep:
        await backup.wait_alone(bot)
        copy = await backup.restore(bot, cfg.owner_id, path)
    db = DB(path)
    fresh = not db.meta("password")
    if fresh:
        db.set_meta("password", new_password())
    browser = Browser(cfg.browser, cfg.light)
    tell = Tell(bot, db, cfg)
    watcher = Watcher(cfg, db, Avtoticket(browser, cfg.avto_url), Railway(browser, cfg.rail_url), tell)

    dp = Dispatcher(db=db, cfg=cfg, watcher=watcher, tell=tell)
    router.message.outer_middleware(Access())
    router.callback_query.outer_middleware(Access())
    dp.include_router(router)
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
    else:
        await greet(db, tell, fresh)
    keep_awake()
    work = [asyncio.create_task(watcher.run())]
    keeper = backup.Keeper(bot, db, cfg.owner_id, copy) if keep else None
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
