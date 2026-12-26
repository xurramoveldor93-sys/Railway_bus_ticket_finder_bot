"""👑 Admin bo'limi: foydalanuvchilar, to'lovlar, narxlar, bepul va pullik xizmatlar, statistika, baza."""
from __future__ import annotations

import logging
import re
import time
from collections import Counter
from datetime import datetime, timedelta

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Kb, Message

import backup
import texts
from booking import BookError, Booker
from config import TZ, Config, now
from i18n import t
from people import FieldError, phone
from settings import SERVICES
from shop import card_text, grant, grant_keys, mention, period, plan
from sites import memory
from storage import DB
from support import show_questions, start_reply
from texts import escape
from ui import ADMIN, MENU_TEXTS, STATUS, redraw
from watcher import Watcher

log = logging.getLogger("admin")
router = Router()

PAGE = 20               # ro'yxatning bitta sahifasida nechta odam


class Edit(StatesGroup):
    price = State()
    card = State()
    holder = State()
    login = State()
    password = State()
    restore = State()


def midnight(days_ago: int = 0) -> float:
    """Toshkent vaqti bilan bugungi (yoki necha kun oldingi) yarim tun."""
    day = now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days_ago)
    return day.replace(tzinfo=TZ).timestamp()


def month_start() -> float:
    return now().replace(day=1, hour=0, minute=0, second=0, microsecond=0, tzinfo=TZ).timestamp()


def moment(ts: float, lang: str) -> str:
    if not ts:
        return "—"
    d = datetime.fromtimestamp(ts, TZ)
    return f"{texts.day(d.date(), lang=lang)}, {d:%H:%M}"


def sums(n: int, lang: str) -> str:
    return texts.money(n, lang) or f"0 {t(lang, 'sum')}"


PRO_NOW = "(status='owner' OR pro_until<0 OR pro_until>?)"


# ---------------------------------------------------------------- bosh oyna

def panel(db: DB, cfg: Config, lang: str) -> tuple[str, Kb]:
    waiting, questions = len(db.payments("wait")), len(db.questions())
    text = t(lang, "adm", n=db.count(), new=db.count("created>=?", midnight()), pro=db.count(PRO_NOW, time.time()),
             w=len(db.watches(active=True)), sum=sums(db.income(month_start()), lang))
    if not db.conf["card"]:
        text += t(lang, "adm_card")
    if missing := [t(lang, m) for m in cfg.desks if not (db.account(m) or cfg.logins.get(m))]:
        text += t(lang, "adm_desk", x=", ".join(missing))
    key = lambda name, action, **v: Btn(text=t(lang, name, **v), callback_data=f"adm:{action}")
    todo = [[Btn(text=t(lang, name, n=n), callback_data=f"adm:{act}", style="success")]
            for name, act, n in (("b_payments", "pays", waiting), ("b_questions", "asks", questions)) if n]
    return text, Kb(inline_keyboard=[
        *todo,
        [key("b_users", "users:0"), key("b_stats", "stats")],
        [key("b_prices", "prices"), key("b_services", "services")],
        [key("b_desk", "desk"), key("b_base", "base")],
        [key("cmd_status", "status")]])


@router.message(Command("admin"))
@router.message(F.text.in_(ADMIN))
async def show_panel(m: Message, state: FSMContext, db: DB, cfg: Config, lang: str):
    if m.from_user.id != db.owner():
        return await m.answer(t(lang, "adm_only"))
    await state.clear()
    text, kb = panel(db, cfg, lang)
    await m.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("adm:"))
async def action(q: CallbackQuery, state: FSMContext, db: DB, tell, watcher: Watcher, booker: Booker, cfg: Config, lang: str):
    if q.from_user.id != db.owner():
        return await q.answer(t(lang, "adm_only"), show_alert=True)
    _, name, *rest = q.data.split(":")
    await q.answer()
    show = lambda view: redraw(q.message, *view)
    if name == "panel":
        await state.clear()
        await show(panel(db, cfg, lang))
    elif name == "pays":
        for p in db.payments("wait")[:10]:
            await tell.receipt(p["id"])
    elif name == "asks":
        await show_questions(db, tell, lang)
    elif name == "stats":
        await show((stats(db, lang), back(lang)))
    elif name == "status":
        await show((status_text(db, watcher, cfg, lang), back(lang)))
    elif name == "users":
        await show(users_view(db, int(rest[0]), lang))
    elif name in ("user", "block", "free", "pro", "write") and db.user(uid := int(rest[0])):
        if name == "write":
            return await start_reply(q.message, uid, state, db, lang)
        if name == "pro":
            await grant(db, tell, uid, rest[1])
        elif name in ("block", "free") and uid != db.owner():
            db.set_status(uid, "no" if name == "block" else "ok")
            await tell.plain(uid, "kicked") if name == "block" else await tell.menu(uid, "ready")
        if name == "user" and not (q.message.text or "").startswith("👥"):      # savol ostidagi 👤: xabarning o'zi tursin
            text, kb = user_view(db, uid, lang)
            return await q.message.answer(text, reply_markup=kb)
        await show(user_view(db, uid, lang))
    elif name == "prices":
        await state.clear()
        await show(prices_view(db, lang))
    elif name == "price":
        await state.set_state(Edit.price)
        await state.set_data({"days": int(rest[0])})
        await q.message.answer(t(lang, "price_ask", d=period(int(rest[0]), lang)))
    elif name == "card":
        await state.set_state(Edit.card)
        await q.message.answer(t(lang, "card_ask"))
    elif name == "services":
        await show(services_view(db, lang))
    elif name == "sv" and rest[0] in SERVICES:
        db.conf.switch(rest[0])
        await show(services_view(db, lang))
    elif name == "step" and rest[0] in ("watches", "days"):
        db.conf.step(rest[0])
        await show(services_view(db, lang))
    elif name == "advise":
        db.conf.advise()
        await show(services_view(db, lang))
    elif name == "desk":
        await state.clear()
        await show(desk_view(db, cfg, lang))
    elif name == "acc" and rest[0] in cfg.desks:
        await state.set_state(Edit.login)
        await state.set_data({"mode": rest[0]})
        forgot = f"{cfg.rail_url}/{lang}/auth/forgot" if rest[0] == "train" else f"{cfg.avto_url}/forgot-password"
        await q.message.answer(t(lang, f"acc_login_{rest[0]}", hint=t(lang, "acc_hint", u=forgot)))
    elif name == "accoff" and rest[0] in ("train", "bus"):
        await q.message.edit_reply_markup(reply_markup=Kb(inline_keyboard=[[
            Btn(text=t(lang, "b_sure"), callback_data=f"adm:accno:{rest[0]}", style="danger"), Btn(text=t(lang, "b_keep"), callback_data="adm:desk")]]))
    elif name == "accno" and rest[0] in ("train", "bus"):
        await booker.disconnect(rest[0])
        await show((t(lang, "acc_removed"), back(lang, "desk")))
    elif name == "base":
        await state.clear()
        await show((t(lang, "base", note=t(lang, "base_key" if cfg.key else "base_token")), base_keys(lang)))
    elif name == "dump":
        await backup.send_dump(tell.bot, db, lang)
    elif name == "excel":
        await q.message.answer_document(BufferedInputFile(backup.excel(db), f"chipta_bot_{now():%Y-%m-%d}.xlsx"),
                                        caption=t(lang, "excel", when=f"{now():%d.%m.%Y %H:%M}"))
    elif name == "restore":
        await state.set_state(Edit.restore)
        await q.message.answer(t(lang, "restore_ask"))
    elif name == "replace":
        await replace(q, state, db, tell, lang)


def back(lang: str, to: str = "panel") -> Kb:
    return Kb(inline_keyboard=[[Btn(text=t(lang, "back"), callback_data=f"adm:{to}")]])


# ---------------------------------------------------------------- foydalanuvchilar

def users_view(db: DB, page: int, lang: str) -> tuple[str, Kb]:
    everyone = db.users("ok", "no")
    page = max(0, min(page, (len(everyone) - 1) // PAGE)) if everyone else 0
    mark = lambda u: "🚫" if u["status"] == "no" else "⭐️" if db.pro(u["id"]) else "👤"
    keys = [[Btn(text=f"{mark(u)} {u['name'] or u['id']}", callback_data=f"adm:user:{u['id']}")]
            for u in everyone[page * PAGE:(page + 1) * PAGE]]
    nav = ([Btn(text="◀️", callback_data=f"adm:users:{page - 1}")] if page else []) + (
        [Btn(text="▶️", callback_data=f"adm:users:{page + 1}")] if (page + 1) * PAGE < len(everyone) else [])
    return (t(lang, "users", n=len(everyone)) if everyone else t(lang, "users_none"),
            Kb(inline_keyboard=[*keys, *([nav] if nav else []), *back(lang).inline_keyboard]))


def user_view(db: DB, uid: int, lang: str) -> tuple[str, Kb]:
    u = db.user(uid)
    on = u["status"] != "no"
    text = t(lang, "user", name=mention(u), id=uid, d=moment(u["created"], lang), last=moment(u["last"], lang), n=len(db.watches(uid)),
             plan=plan(db, uid, lang), sum=sums(db.income(uid=uid), lang), s=t(lang, "user_on" if on else "user_off"))
    keys = [] if uid == db.owner() else [
        *grant_keys(uid, lang),
        *([[Btn(text=t(lang, "b_pro_off"), callback_data=f"adm:pro:{uid}:no")]] if db.pro(uid) else []),
        [Btn(text=t(lang, "b_write_user"), callback_data=f"adm:write:{uid}"),
         Btn(text=t(lang, "b_kick"), callback_data=f"adm:block:{uid}", style="danger") if on else
         Btn(text=t(lang, "b_let"), callback_data=f"adm:free:{uid}", style="success")]]
    return text, Kb(inline_keyboard=[*keys, [Btn(text=t(lang, "b_users"), callback_data="adm:users:0")]])


# ---------------------------------------------------------------- narxlar va xizmatlar

def prices_view(db: DB, lang: str) -> tuple[str, Kb]:
    conf = db.conf
    card = f"<code>{card_text(conf['card'])}</code>, {escape(conf['holder'] or '—')}" if conf["card"] else t(lang, "no_card")
    keys = [[Btn(text=t(lang, "b_plan", d=period(int(d), lang), p=texts.money(p, lang) or t(lang, "price_off")), callback_data=f"adm:price:{d}")]
            for d, p in sorted(conf["prices"].items(), key=lambda x: int(x[0]))]
    return t(lang, "prices", card=card), Kb(inline_keyboard=[
        *keys, [Btn(text=t(lang, "b_card"), callback_data="adm:card", style=None if conf["card"] else "primary")], *back(lang).inline_keyboard])


def services_view(db: DB, lang: str) -> tuple[str, Kb]:
    conf = db.conf
    short = lambda x: t(lang, "sv_" + x).split(":")[0]           # tugmaga sig'sin: to'liq matni foydalanuvchining tarifida ko'rinadi
    keys = [[Btn(text=f"{'🆓' if conf.free(x) else '⭐️'} {short(x)}", callback_data=f"adm:sv:{x}")] for x in SERVICES]
    return t(lang, "services"), Kb(inline_keyboard=[
        *keys, [Btn(text=t(lang, "b_free_watches", n=conf["watches"]), callback_data="adm:step:watches")],
        [Btn(text=t(lang, "b_free_days", n=conf["days"]), callback_data="adm:step:days")],
        [Btn(text=t(lang, "b_advise"), callback_data="adm:advise")], *back(lang).inline_keyboard])


@router.message(Edit.price, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed_price(m: Message, state: FSMContext, db: DB, lang: str):
    digits = re.sub(r"[\s.,']|so.?m|сум|uzs", "", m.text, flags=re.I)
    if not re.fullmatch(r"\d{1,9}", digits):
        return await m.answer(t(lang, "price_bad"))
    days = (await state.get_data())["days"]
    await state.clear()
    db.conf.set_price(days, int(digits))
    text, kb = prices_view(db, lang)
    await m.answer(text, reply_markup=kb)


@router.message(Edit.card, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed_card(m: Message, state: FSMContext, lang: str):
    card = re.sub(r"[\s\-]", "", m.text)
    if not re.fullmatch(r"\d{16}", card):
        return await m.answer(t(lang, "card_bad"))
    await state.set_state(Edit.holder)
    await state.set_data({"card": card})
    await m.answer(t(lang, "holder_ask"))


@router.message(Edit.holder, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed_holder(m: Message, state: FSMContext, db: DB, lang: str):
    card = (await state.get_data())["card"]
    await state.clear()
    db.conf.data.update(card=card, holder=re.sub(r"\s+", " ", m.text).strip()[:60])
    db.conf.save()
    text, kb = prices_view(db, lang)
    await m.answer(text, reply_markup=kb)


# ---------------------------------------------------------------- bron hisoblari

def hidden(login: str) -> str:
    """'aziz.karimov@gmail.com' -> 'az•••@gmail.com', '+998901234567' -> '+9•••4567'."""
    head, at, tail = login.partition("@")
    return f"{head[:2]}•••@{tail}" if at else f"{login[:2]}•••{login[-4:]}"


def desk_view(db: DB, cfg: Config, lang: str) -> tuple[str, Kb]:
    lines, keys = {}, []
    for mode in cfg.desks:
        pair = db.account(mode) or cfg.logins.get(mode)
        lines[mode] = f"<b>{escape(hidden(pair[0]))}</b> ✅" if pair else t(lang, "desk_none")
        keys.append([Btn(text=t(lang, f"b_desk_{mode}"), callback_data=f"adm:acc:{mode}", style=None if pair else "primary"),
                     *([Btn(text=t(lang, "b_acc_off"), callback_data=f"adm:accoff:{mode}")] if db.account(mode) else [])])
    return t(lang, "desk" if cfg.rail_desk else "desk_bus", **lines), Kb(inline_keyboard=[*keys, *back(lang).inline_keyboard])


@router.message(Edit.login, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed_login(m: Message, state: FSMContext, tell, lang: str):
    login = m.text.strip()
    await tell.delete(m.chat.id, m.message_id)
    if "@" not in login:                                        # telefon: saytdagi maydon +998 bilan to'ladi
        try:
            login = phone(login)
        except FieldError as e:
            return await m.answer(t(lang, e.key))
    await state.update_data(login=login)
    await state.set_state(Edit.password)
    await m.answer(t(lang, "acc_password"))


@router.message(Edit.password, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed_password(m: Message, state: FSMContext, booker: Booker, tell, lang: str):
    d = await state.get_data()
    await state.clear()
    await tell.delete(m.chat.id, m.message_id)                  # parol suhbatda ochiq qolib ketmasin
    wait = await m.answer(t(lang, "acc_try"))
    try:
        await booker.connect(d["mode"], d["login"], m.text.strip())
    except BookError as e:
        log.warning("Hisob ulanmadi (%s): %s", d["mode"], e)
        text = t(lang, "acc_robot") if e.key == "be_robot" else t(lang, "acc_fail", x=escape(t(lang, e.key, **e.values)))
        return await redraw(wait, text, Kb(inline_keyboard=[
            [Btn(text=t(lang, "b_acc_set"), callback_data=f"adm:acc:{d['mode']}")], *back(lang, "desk").inline_keyboard]))
    log.info("Hisob ulandi: %s", d["mode"])
    await redraw(wait, t(lang, "acc_saved"), back(lang, "desk"))


# ---------------------------------------------------------------- statistika va holat

def stats(db: DB, lang: str) -> str:
    day, week = midnight(), midnight(6)
    active = db.watches(active=True)
    routes = Counter(texts.route(w, lang) for w in db.watches()).most_common(5)
    states = Counter(r["state"] for r in db.c.execute("SELECT state FROM bookings"))
    langs = Counter(u["lang"] for u in db.users("owner", "ok"))
    return t(lang, "stats", n=db.count(), new1=db.count("created>=?", day), new7=db.count("created>=?", week),
             act1=db.count("last>=?", day), act7=db.count("last>=?", week), uz=langs["uz"], ru=langs["ru"], en=langs["en"],
             off=len(db.users("no")), pro=db.count(PRO_NOW, time.time()), sum1=sums(db.income(month_start()), lang), sum=sums(db.income(), lang),
             w=len(active), train=sum("train" in w.modes for w in active), bus=sum("bus" in w.modes for w in active),
             sig=db.tally("signal"), b=sum(states.values()), paid=states["paid"],
             top="\n".join(f"{i}. {escape(r)} ({n})" for i, (r, n) in enumerate(routes, 1)) or "—")


@router.message(Command("status", "holat"))
@router.message(F.text.in_(STATUS))
async def show_status(m: Message, db: DB, watcher: Watcher, cfg: Config, lang: str):
    if m.from_user.id != db.owner():
        return await m.answer(t(lang, "adm_only"))
    await m.answer(status_text(db, watcher, cfg, lang))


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
    lines += ["", t(lang, "st_count", n=len(active)), t(lang, "st_hot", n=f"{cfg.hot_every:.0f}")]
    used, limit = memory(cfg.memory if cfg.light else 0)
    if cfg.light and used:
        lines.append(t(lang, "st_memory", a=used, b=limit))
    if (n := db.starts()) > 1:
        lines.append(t(lang, "st_starts", n=n - 1))
    return "\n".join(lines)


# ---------------------------------------------------------------- baza

def base_keys(lang: str) -> Kb:
    return Kb(inline_keyboard=[[Btn(text=t(lang, "b_dump"), callback_data="adm:dump", style="primary")],
                               [Btn(text=t(lang, "b_excel"), callback_data="adm:excel"), Btn(text=t(lang, "b_restore"), callback_data="adm:restore")],
                               *back(lang).inline_keyboard])


@router.message(Edit.restore, F.document)
async def got_file(m: Message, state: FSMContext, db: DB, tell, lang: str):
    """Yuborilgan bazani tekshiradi va almashtirishdan oldin ichida nima borligini ko'rsatadi."""
    path = backup.inbox(db)
    path.unlink(missing_ok=True)
    info = None
    if (m.document.file_size or 0) <= 20_000_000:
        await tell.bot.download(m.document, destination=path)
        info = backup.look(path, db.vault)
    if not info:
        path.unlink(missing_ok=True)
        return await m.answer(t(lang, "restore_bad"), reply_markup=back(lang, "base"))
    await state.clear()
    keys = "" if info["people"] == 0 else t(lang, "restore_keys_ok" if info["open"] == info["people"] else "restore_keys_bad")
    await m.answer(t(lang, "restore_sure", n=info["users"], w=info["watches"], pay=info["payments"], when=moment(info["last"], lang), keys=keys),
                   reply_markup=Kb(inline_keyboard=[[Btn(text=t(lang, "b_restore_ok"), callback_data="adm:replace", style="danger")],
                                                    [Btn(text=t(lang, "cancel"), callback_data="adm:base")]]))


@router.message(Edit.restore, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def need_file(m: Message, lang: str):
    await m.answer(t(lang, "restore_ask"))


async def replace(q: CallbackQuery, state: FSMContext, db: DB, tell, lang: str) -> None:
    path = backup.inbox(db)
    if not backup.look(path, db.vault):
        return await redraw(q.message, t(lang, "restore_bad"), back(lang, "base"))
    try:
        await backup.send_dump(tell.bot, db, lang)              # ehtiyot nusxa: xato fayl tanlangan bo'lsa, shundan qaytiladi
    except TelegramAPIError as e:
        log.warning("Ehtiyot nusxa yuborilmadi: %s", e)
    backup.replace(db, path, q.from_user)
    path.unlink(missing_ok=True)
    log.info("Baza fayldan tiklandi: %s foydalanuvchi", db.count())
    await redraw(q.message, t(lang, "restored", n=db.count(), w=len(db.watches(active=True))), back(lang))
