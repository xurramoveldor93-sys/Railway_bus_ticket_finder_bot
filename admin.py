"""👑 Admin bo'limi: foydalanuvchilar, jurnal (kim nima qilgani), statistika, kunlik cheklov, avtobus bron hisobi, baza, bot holati."""
from __future__ import annotations

import logging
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
from i18n import LANGS, T, t
from sites import memory
from storage import DB, GROUPS, KEEP_DAYS
from support import show_questions, start_reply
from texts import escape, mention
from ui import ADMIN, MENU_TEXTS, STATUS, redraw
from watcher import Watcher

log = logging.getLogger("admin")
router = Router()

PAGE = 20               # ro'yxatning bitta sahifasida nechta odam
LOG_PAGE = 15           # jurnalning bitta sahifasida nechta yozuv
FOUND = 30              # qidiruvda ko'pi bilan shuncha odam chiqadi


class Edit(StatesGroup):
    restore = State()
    find = State()
    login = State()
    password = State()


def midnight(days_ago: int = 0) -> float:
    """Toshkent vaqti bilan bugungi (yoki necha kun oldingi) yarim tun."""
    day = now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days_ago)
    return day.replace(tzinfo=TZ).timestamp()


def day_ago(days: int = 0) -> str:
    """Kunlik sanoq uchun: bugun yoki necha kun oldingi sana."""
    return (now().date() - timedelta(days=days)).isoformat()


def moment(ts: float, lang: str) -> str:
    if not ts:
        return "—"
    d = datetime.fromtimestamp(ts, TZ)
    return f"{texts.day(d.date(), lang=lang)}, {d:%H:%M}"


# ---------------------------------------------------------------- bosh oyna

def panel(db: DB, lang: str) -> tuple[str, Kb]:
    today = db.tally(day_ago())
    text = t(lang, "adm", n=db.count(), new=db.count("created>=?", midnight()), act=db.count("last>=?", midnight()),
             w=len(db.watches(active=True)), sig=today.get("signal", 0), b=today.get("booked", 0))
    if not db.account("bus"):
        text += t(lang, "adm_desk")
    key = lambda name, action, **v: Btn(text=t(lang, name, **v), callback_data=f"adm:{action}")
    todo = [[Btn(text=t(lang, "b_questions", n=n), callback_data="adm:asks", style="success")]] if (n := len(db.questions())) else []
    return text, Kb(inline_keyboard=[
        *todo,
        [key("b_users", "users:0"), key("b_stats", "stats")],
        [key("b_log", "log:all:0"), key("b_limits", "limits")],
        [key("b_desk", "desk"), key("b_base", "base")],
        [key("cmd_status", "status")]])


@router.message(Command("admin"))
@router.message(F.text.in_(ADMIN))
async def show_panel(m: Message, state: FSMContext, db: DB, lang: str):
    if m.from_user.id != db.owner():
        return await m.answer(t(lang, "adm_only"))
    await state.clear()
    text, kb = panel(db, lang)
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
        await show(panel(db, lang))
    elif name == "asks":
        await show_questions(db, tell, lang)
    elif name == "stats":
        await show((stats(db, lang), back(lang)))
    elif name == "status":
        await show((status_text(db, watcher, cfg, lang), back(lang)))
    elif name == "users":
        await state.clear()
        await show(users_view(db, int(rest[0]), lang))
    elif name == "find":
        await state.set_state(Edit.find)
        await q.message.answer(t(lang, "find_ask"))
    elif name in ("user", "block", "free", "write", "ulimit", "ureset") and db.user(uid := int(rest[0])):
        if name == "write":
            return await start_reply(q.message, uid, state, db, lang)
        if name == "ulimit" and uid != db.owner():                # shu odamning kunlik cheklovi: hamma qatori → 10 → 20 → 50 → cheksiz
            value = db.step_limit(uid)
            db.log(uid, "limit", "hamma qatori" if value < 0 else "cheksiz" if value == 0 else f"kuniga {value} ta")
        elif name == "ureset":                                    # bugungi hisob nolga: odam bugun yana ocha oladi
            db.reset_opened(uid)
            db.log(uid, "limit", "bugungi hisob nolga tushirildi")
        if name in ("block", "free") and uid != db.owner():
            db.set_status(uid, "no" if name == "block" else "ok")
            db.log(uid, "block" if name == "block" else "unblock")
            await tell.plain(uid, "kicked") if name == "block" else await tell.menu(uid, "ready")
        if name == "user" and not (q.message.text or "").startswith(("👥", "📜")):      # savol ostidagi 👤: xabarning o'zi tursin
            text, kb = user_view(db, uid, lang)
            return await q.message.answer(text, reply_markup=kb)
        await show(user_view(db, uid, lang))
    elif name == "log" and rest[0] in GROUPS:
        await show(log_view(db, lang, rest[0], int(rest[1])))
    elif name == "ulog" and rest[1] in GROUPS and db.user(uid := int(rest[0])):
        await show(log_view(db, lang, rest[1], int(rest[2]), uid))
    elif name == "logx":
        await q.message.answer_document(BufferedInputFile(backup.journal(db), f"chipta_bot_jurnal_{now():%Y-%m-%d}.xlsx"),
                                        caption=t(lang, "log_excel", when=f"{now():%d.%m.%Y %H:%M}", n=KEEP_DAYS))
    elif name == "limits":
        await show(limits_view(db, watcher, lang))
    elif name == "step" and rest[0] in ("daily", "days"):
        db.conf.step(rest[0])
        await show(limits_view(db, watcher, lang))
    elif name == "advise":
        db.conf.advise()
        await show(limits_view(db, watcher, lang))
    elif name == "desk":
        await state.clear()
        await show(desk_view(db, lang))
    elif name == "acc":
        await state.set_state(Edit.login)
        await q.message.answer(t(lang, "acc_login", hint=t(lang, "acc_hint", u=f"{cfg.avto_url}/forgot-password")))
    elif name == "accoff":
        await q.message.edit_reply_markup(reply_markup=Kb(inline_keyboard=[[
            Btn(text=t(lang, "b_sure"), callback_data="adm:accno", style="danger"), Btn(text=t(lang, "b_keep"), callback_data="adm:desk")]]))
    elif name == "accno":
        await booker.disconnect()
        db.log(q.from_user.id, "desk", "hisob uzildi")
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

def user_keys(db: DB, people: list) -> list[list[Btn]]:
    today = midnight()
    mark = lambda u: "🚫" if u["status"] == "no" else "🟢" if (u["last"] or 0) >= today else "👤"      # 🟢 bugun botga kirgan
    return [[Btn(text=f"{mark(u)} {u['name'] or u['id']}", callback_data=f"adm:user:{u['id']}")] for u in people]


def users_view(db: DB, page: int, lang: str) -> tuple[str, Kb]:
    everyone = db.users("ok", "no")
    page = max(0, min(page, (len(everyone) - 1) // PAGE)) if everyone else 0
    nav = ([Btn(text="◀️", callback_data=f"adm:users:{page - 1}")] if page else []) + (
        [Btn(text="▶️", callback_data=f"adm:users:{page + 1}")] if (page + 1) * PAGE < len(everyone) else [])
    find = [[Btn(text=t(lang, "b_find"), callback_data="adm:find")]] if len(everyone) > 5 else []
    return (t(lang, "users", n=len(everyone)) if everyone else t(lang, "users_none"),
            Kb(inline_keyboard=[*user_keys(db, everyone[page * PAGE:(page + 1) * PAGE]), *([nav] if nav else []), *find,
                                *back(lang).inline_keyboard]))


@router.message(Edit.find, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed_name(m: Message, state: FSMContext, db: DB, lang: str):
    """Ism, @username yoki ID bo'yicha qidirish."""
    await state.clear()
    word = m.text.strip().lstrip("@").lower()
    found = [u for u in db.users("ok", "no", "owner")
             if word and (word in (u["name"] or "").lower() or word in (u["username"] or "").lower() or word == str(u["id"]))]
    again = Btn(text=t(lang, "b_find"), callback_data="adm:find")
    if not found:
        return await m.answer(t(lang, "find_none"), reply_markup=Kb(inline_keyboard=[[again], *back(lang, "users:0").inline_keyboard]))
    await m.answer(t(lang, "users", n=len(found)),
                   reply_markup=Kb(inline_keyboard=[*user_keys(db, found[:FOUND]), [again], *back(lang, "users:0").inline_keyboard]))


def limit_name(value: int, lang: str) -> str:
    return t(lang, "lim_none") if value == 0 else t(lang, "lim_n", n=value)


def user_view(db: DB, uid: int, lang: str) -> tuple[str, Kb]:
    u, did, mine, booked = db.user(uid), db.tally(uid=uid), db.watches(uid), db.bookings_count(uid)
    on, own = u["status"] != "no", db.personal_limit(uid)
    limit = limit_name(db.daily_limit(uid), lang) + ("" if own < 0 or uid == db.owner() else t(lang, "lim_own"))
    text = t(lang, "user", name=mention(u), id=uid, d=moment(u["created"], lang), last=moment(u["last"], lang),
             tl=LANGS.get(u["lang"], "—"), n=len(mine), on=sum(not w.paused for w in mine), lim=limit, today=db.opened_today(uid),
             sig=did.get("signal", 0), got=did.get("got", 0), add=did.get("watch_add", 0), check=did.get("check", 0),
             copy=did.get("copy", 0), ask=did.get("ask", 0), days=KEEP_DAYS, b=sum(booked.values()), paid=booked.get("paid", 0),
             s=t(lang, "user_on" if on else "user_off"))
    if folk := db.people(uid):                                   # admin odam bilan bog'lana olsin: ism va telefon (hujjat raqami ko'rsatilmaydi)
        text += "\n\n" + t(lang, "user_people") + "\n" + "\n".join(f"👤 {escape(p.full)} · <code>{escape(p.phone)}</code>" for p in folk)
    if mine:
        text += "\n\n" + "\n".join(f"{'⏸' if w.paused else '🔔'} {escape(texts.title(w, lang))}" for w in mine[:10])
    keys = [[Btn(text=t(lang, "b_user_log"), callback_data=f"adm:ulog:{uid}:all:0")]]
    if uid != db.owner():
        keys += [[Btn(text=t(lang, "b_user_limit", x=t(lang, "lim_all") if own < 0 else limit_name(own, lang)), callback_data=f"adm:ulimit:{uid}")],
                 [Btn(text=t(lang, "b_user_reset", n=db.opened_today(uid)), callback_data=f"adm:ureset:{uid}")],
                 [Btn(text=t(lang, "b_write_user"), callback_data=f"adm:write:{uid}"),
                  Btn(text=t(lang, "b_kick"), callback_data=f"adm:block:{uid}", style="danger") if on else
                  Btn(text=t(lang, "b_let"), callback_data=f"adm:free:{uid}", style="success")]]
    return text, Kb(inline_keyboard=[*keys, [Btn(text=t(lang, "b_users"), callback_data="adm:users:0")]])


# ---------------------------------------------------------------- jurnal: kim, qachon, nima qildi

def what(event, lang: str) -> str:
    """Harakat nomi va tafsiloti. Menyu tugmasi va til kalit bo'lib saqlanadi: admin o'z tilida o'qiydi."""
    kind, detail = event["kind"], event["detail"] or ""
    name = t(lang, f"ev_{kind}") if f"ev_{kind}" in T else kind
    if kind == "menu" and detail in T:
        detail = t(lang, detail)
    elif kind in ("lang", "join"):
        detail = LANGS.get(detail, detail)
    return name + (f": {escape(detail[:120])}" if detail else "")


def log_view(db: DB, lang: str, group: str, page: int, uid: int | None = None) -> tuple[str, Kb]:
    kinds, total = GROUPS[group], db.events_total(uid, GROUPS[group])
    pages = max(1, -(-total // LOG_PAGE))
    page = max(0, min(page, pages - 1))
    names, lines = {}, []
    for e in db.events(uid, kinds, LOG_PAGE, page * LOG_PAGE):
        when = datetime.fromtimestamp(e["at"], TZ)
        who = ""
        if uid is None:
            if e["user_id"] not in names:
                u = db.user(e["user_id"])
                names[e["user_id"]] = f'<a href="tg://user?id={e["user_id"]}">{escape(((u["name"] if u else "") or str(e["user_id"]))[:24])}</a>'
            who = names[e["user_id"]] + " · "
        lines.append(f"<code>{when:%d.%m %H:%M}</code> {who}{what(e, lang)}")
    head = t(lang, "log_user", name=mention(db.user(uid))) if uid is not None else t(lang, "log")
    text = f"{head}\n{t(lang, 'log_page', a=page + 1, b=pages, n=total)}\n\n" + ("\n".join(lines) or t(lang, "log_none"))
    go = (lambda g, p: f"adm:ulog:{uid}:{g}:{p}") if uid is not None else (lambda g, p: f"adm:log:{g}:{p}")
    tabs = [Btn(text=("● " if g == group else "") + t(lang, f"lg_{g}"), callback_data=go(g, 0)) for g in GROUPS]
    nav = ([Btn(text="◀️", callback_data=go(group, page - 1))] if page else []) + (
        [Btn(text="▶️", callback_data=go(group, page + 1))] if page + 1 < pages else [])
    foot = [Btn(text=t(lang, "back"), callback_data=f"adm:user:{uid}" if uid is not None else "adm:panel")]
    if uid is None:
        foot.append(Btn(text=t(lang, "b_log_excel"), callback_data="adm:logx"))
    return text, Kb(inline_keyboard=[tabs[:3], tabs[3:5], tabs[5:], *([nav] if nav else []), foot])


# ---------------------------------------------------------------- statistika va holat

def stats(db: DB, lang: str) -> str:
    day, week, month = midnight(), midnight(6), midnight(29)
    d1, d7, d30 = db.tally(day_ago()), db.tally(day_ago(6)), db.tally(day_ago(29))
    everything, active, booked = db.watches(), db.watches(active=True), db.bookings_count()
    routes = Counter(texts.route(w, lang) for w in everything).most_common(5)
    langs = Counter(u["lang"] for u in db.users("owner", "ok"))
    busy = [(db.user(uid), n) for uid, n in db.busiest(week)]
    three = lambda kind: {f"{kind}1": d1.get(kind, 0), f"{kind}7": d7.get(kind, 0), f"{kind}30": d30.get(kind, 0)}
    return t(lang, "stats", n=db.count(), new1=db.count("created>=?", day), new7=db.count("created>=?", week),
             new30=db.count("created>=?", month), act1=db.count("last>=?", day), act7=db.count("last>=?", week),
             act30=db.count("last>=?", month), uz=langs["uz"], ru=langs["ru"], en=langs["en"], off=len(db.users("no")),
             w=len(active), train=sum("train" in w.modes for w in active), bus=sum("bus" in w.modes for w in active),
             paused=len(everything) - len(active), **three("watch_add"), **three("signal"), **three("got"), **three("check"),
             **three("copy"), **three("ask"), **three("booked"), **three("paid"), **three("watch_full"), people=db.people_count(),
             auto=db.reached("menu", "menu_auto"), ball=sum(booked.values()), bpaid=booked.get("paid", 0),
             busy="\n".join(f"{i}. {mention(u)} ({n})" for i, (u, n) in enumerate(busy, 1) if u) or "—",
             top="\n".join(f"{i}. {escape(r)} ({n})" for i, (r, n) in enumerate(routes, 1)) or "—")


def limits_view(db: DB, watcher: Watcher, lang: str) -> tuple[str, Kb]:
    conf = db.conf
    text = t(lang, "limits", a=watcher.calls("train"), b=watcher.calls("bus"), ta=texts.pace(watcher.cycle("train"), lang),
             tb=texts.pace(watcher.cycle("bus"), lang))
    return text, Kb(inline_keyboard=[
        [Btn(text=t(lang, "b_max_daily", x=limit_name(conf["daily"], lang)), callback_data="adm:step:daily")],
        [Btn(text=t(lang, "b_max_days", n=conf["days"]), callback_data="adm:step:days")],
        [Btn(text=t(lang, "b_advise"), callback_data="adm:advise")], *back(lang).inline_keyboard])


# ---------------------------------------------------------------- avtobus bron hisobi

def hidden(login: str) -> str:
    """'aziz.karimov@gmail.com' -> 'az•••@gmail.com'."""
    head, at, tail = login.partition("@")
    return f"{head[:2]}•••@{tail}" if at else f"{login[:2]}•••{login[-4:]}"


def desk_view(db: DB, lang: str) -> tuple[str, Kb]:
    pair = db.account("bus")
    keys = [[Btn(text=t(lang, "b_acc_set"), callback_data="adm:acc", style=None if pair else "primary"),
             *([Btn(text=t(lang, "b_acc_off"), callback_data="adm:accoff")] if pair else [])]]
    return (t(lang, "desk", bus=f"<b>{escape(hidden(pair[0]))}</b> ✅" if pair else t(lang, "desk_none")),
            Kb(inline_keyboard=[*keys, *back(lang).inline_keyboard]))


@router.message(Edit.login, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed_login(m: Message, state: FSMContext, tell, lang: str):
    login = m.text.strip()
    await tell.delete(m.chat.id, m.message_id)
    if "@" not in login or " " in login:
        return await m.answer(t(lang, "acc_email"))
    await state.update_data(login=login)
    await state.set_state(Edit.password)
    await m.answer(t(lang, "acc_password"))


@router.message(Edit.password, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def typed_password(m: Message, state: FSMContext, db: DB, booker: Booker, tell, lang: str):
    d = await state.get_data()
    await state.clear()
    await tell.delete(m.chat.id, m.message_id)                  # parol suhbatda ochiq qolib ketmasin
    wait = await m.answer(t(lang, "acc_try"))
    try:
        await booker.connect(d["login"], m.text.strip())
    except BookError as e:
        log.warning("Hisob ulanmadi: %s", e)
        return await redraw(wait, t(lang, "acc_fail", x=escape(t(lang, e.key, **e.values))), Kb(inline_keyboard=[
            [Btn(text=t(lang, "b_acc_set"), callback_data="adm:acc")], *back(lang, "desk").inline_keyboard]))
    log.info("Bron hisobi ulandi")
    db.log(m.from_user.id, "desk", f"hisob ulandi: {hidden(d['login'])}")
    await redraw(wait, t(lang, "acc_saved"), back(lang, "desk"))


@router.message(Command("status", "holat"))
@router.message(F.text.in_(STATUS))
async def show_status(m: Message, db: DB, watcher: Watcher, cfg: Config, lang: str):
    if m.from_user.id != db.owner():
        return await m.answer(t(lang, "adm_only"))
    await m.answer(status_text(db, watcher, cfg, lang))


def booker_problem(watcher: Watcher, lang: str) -> str:
    """Avtobus avto-broni holati: hisob ulanmagan, vaqtincha to'xtagan yoki ishlayapti."""
    booker = watcher.booker
    if not booker or not booker.desk():
        return t(lang, "st_book_off")
    broken = booker.problem()
    return t(lang, "st_book_bad", x=escape(t(lang, broken.key, **broken.values))) if broken else t(lang, "st_book_ok")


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
    if error := booker_problem(watcher, lang):
        lines.append(error)
    lines += ["", t(lang, "st_count", n=len(active)), t(lang, "st_calls", a=watcher.calls("train"), b=watcher.calls("bus")),
              t(lang, "st_hot", n=f"{cfg.hot_every:.0f}"), t(lang, "st_log", n=db.events_total())]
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
    await m.answer(t(lang, "restore_sure", n=info["users"], w=info["watches"], when=moment(info["last"], lang), keys=keys),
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
