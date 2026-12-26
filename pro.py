"""Yo'lovchi profillari, talabalar bo'limi, bron tugmalari, poyezd uchun nusxalanadigan ma'lumot va bron haqidagi xabarlar."""
from __future__ import annotations

import logging
from dataclasses import asdict
from datetime import date

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Kb, Message

import people
import texts
from booking import BookError, Booker
from config import now
from i18n import t
from people import FieldError, Person, masked
from shop import upsell
from sites import Status, Trip
from storage import DB, Watch
from texts import escape
from ui import LOCKS, MENU_TEXTS, PEOPLE, STUDENT, choice, redraw, rows, tag
from watcher import Watcher, free_for

log = logging.getLogger("pro")
router = Router()

MAX_PEOPLE = 10
COPY_FOR = 600                                          # nusxalash uchun yuborilgan ma'lumot shuncha soniyadan keyin suhbatdan o'chadi
DISCOUNT_END = date(2027, 1, 21)                        # talabalar chegirmasi e'lon qilingan muddatning oxiri
FIELDS = ["last", "first", "mid", "birth", "sex", "kind", "doc", "phone", "student", "pinfl"]
PICKED = ("sex", "kind", "student")                     # yozilmaydi, tugmadan tanlanadi


class Profile(StatesGroup):
    draft = State()


# ---------------------------------------------------------------- xabarlar (bot.py dagi Tell shundan meros oladi)

class ProTell:
    """Bron nega bo'lmagani haqidagi xabarlar (bo'lgani va to'lovi: pay.py)."""

    def reason(self, e: BookError, lang: str) -> str:
        return t(lang, e.key, **e.values)

    async def not_booked(self, w: Watch, trip: Trip, e: BookError) -> None:
        lang = self.lang(w.user_id)
        await self._send(w.user_id, t(lang, "not_booked", x=escape(self.reason(e, lang)), title=escape(texts.trip_title(w, trip, lang))),
                         Kb(inline_keyboard=[[Btn(text=t(lang, "b_seat"), url=texts.link(trip, lang))]]))

    async def desk_closed(self, mode: str, e: BookError) -> None:
        """Umumiy hisobga kirib bo'lmayapti: buni admin tuzatadi."""
        owner = self.db.owner()
        lang = self.lang(owner)
        await self._send(owner, t(lang, "desk_closed", site=t(lang, mode), x=escape(self.reason(e, lang))))


# ---------------------------------------------------------------- yo'lovchilar ro'yxati

async def closed(q: CallbackQuery | Message, uid: int, db: DB, lang: str) -> bool:
    """Avto-bron shu odamga yopiq bo'lsa, tarifni ko'rsatadi."""
    if db.can(uid, "auto"):
        return False
    if isinstance(q, CallbackQuery):
        await q.answer()
        q = q.message
    text, kb = upsell(lang, t(lang, "auto_need"))
    await q.answer(text, reply_markup=kb)
    return True


def people_view(db: DB, uid: int, lang: str) -> tuple[str, Kb]:
    items, active = db.people(uid), db.active(uid)
    keys = [[choice(p.id == active, f"{'🎓' if p.discount else '👤'} {p.full}", f"p:open:{p.id}", "🟢 ")] for p in items]
    inside = next((p for p in items if p.id == active), None)
    keys.append([Btn(text=t(lang, "b_person_new"), callback_data="p:new", style="primary")])
    if inside:
        keys.append([Btn(text=t(lang, "b_leave_x", x=inside.short), callback_data="p:out")])
    return t(lang, "people" if items else "people_none"), Kb(inline_keyboard=keys)


@router.message(Command("people", "yolovchilar"))
@router.message(F.text.in_(PEOPLE))
async def show_people(m: Message, state: FSMContext, db: DB, lang: str):
    await state.clear()
    uid = m.from_user.id
    if await closed(m, uid, db, lang):
        return
    text, kb = people_view(db, uid, lang)
    await m.answer(text, reply_markup=kb)


def card(db: DB, p: Person, uid: int, lang: str, hand: bool = False) -> tuple[str, Kb]:
    """`hand`: poyezdda odam o'zi band qiladi, shuning uchun saytga oldindan qo'shish tugmasi ham kerak."""
    active = db.active(uid) == p.id
    text = t(lang, "card", name=escape(p.full), birth=f"{p.born:%d.%m.%Y}", sex=t(lang, "male" if p.sex == "M" else "female"),
             kind=t(lang, p.kind), doc=masked(p.doc), phone=masked(p.phone),
             student=t(lang, "stud_yes", x=masked(p.pinfl)) if p.discount else t(lang, "stud_no"))
    if active:
        text += f"\n\n{t(lang, 'inside')}"
    key = lambda name, action, style=None: Btn(text=t(lang, name), callback_data=f"p:{action}:{p.id}", style=style)
    return text, Kb(inline_keyboard=[
        [key("b_find_for", "find", "primary")],
        *([[ready_key(p.id, lang)]] if hand else []),
        [Btn(text=t(lang, "b_leave"), callback_data="p:out") if active else key("b_enter", "in", "success")],
        [key("b_edit", "edit"), key("b_delete", "del")],
        [Btn(text=t(lang, "back"), callback_data="p:list")]])


@router.callback_query(F.data.startswith("p:"))
async def person_action(q: CallbackQuery, state: FSMContext, db: DB, tell, lang: str):
    uid = q.from_user.id
    if await closed(q, uid, db, lang):
        return
    _, action, *rest = q.data.split(":")
    if action in ("list", "out", "new", "student"):
        if action == "out":
            db.set_active(uid, 0)
        await q.answer(t(lang, "left") if action == "out" else None)
        if action in ("new", "student"):
            if len(db.people(uid)) >= MAX_PEOPLE:
                return await q.message.answer(t(lang, "p_limit", n=MAX_PEOPLE))
            return await start_draft(tell, uid, state, lang, {"student": True} if action == "student" else {})
        return await redraw(q.message, *people_view(db, uid, lang))
    p, hand = db.person(int(rest[0]), uid), by_hand(tell.booker, uid, "train")
    if not p:
        await q.answer(t(lang, "p_gone"), show_alert=True)
        return await redraw(q.message, *people_view(db, uid, lang))
    if action == "in":
        db.set_active(uid, p.id)
        await q.answer(t(lang, "entered", x=p.short))
        return await redraw(q.message, *card(db, p, uid, lang, hand))
    await q.answer()
    if action == "open":
        await redraw(q.message, *card(db, p, uid, lang, hand))
    elif action == "site":
        page = Btn(text=t(lang, "b_site"), url=f"{tell.cfg.rail_url}/{lang}/cabinet/new-passenger", style="primary")
        sent = await q.message.answer(ready_view(p, lang), reply_markup=Kb(inline_keyboard=[[page]]))
        db.wipe_later(uid, sent.message_id, COPY_FOR)
    elif action == "find":                               # profilga kiradi va shu odam uchun qidiruv ochadi
        db.set_active(uid, p.id)
        await tell.search(uid, state)
    elif action == "edit":
        keys = [Btn(text=t(lang, f"pl_{f}"), callback_data=f"p:set:{p.id}:{f}") for f in FIELDS if f != "pinfl"]
        await redraw(q.message, t(lang, "p_what", name=escape(p.full)), Kb(inline_keyboard=[
            *rows(keys, 3), [Btn(text=t(lang, "back"), callback_data=f"p:open:{p.id}")]]))
    elif action == "set" and rest[1] in FIELDS:
        await start_draft(tell, uid, state, lang, asdict(p), only=rest[1])
    elif action == "del":
        await q.message.edit_reply_markup(reply_markup=Kb(inline_keyboard=[[
            Btn(text=t(lang, "b_sure"), callback_data=f"p:delyes:{p.id}", style="danger"),
            Btn(text=t(lang, "b_keep"), callback_data=f"p:open:{p.id}")]]))
    elif action == "delyes":
        db.delete_person(p.id)
        text, kb = people_view(db, uid, lang)
        await redraw(q.message, f"{t(lang, 'p_deleted')}\n\n{text}", kb)


# ---------------------------------------------------------------- profil to'ldirish (bitta xabar ichida)

def path(d: dict) -> list[str]:
    """So'raladigan maydonlar. Bittasini o'zgartirishda faqat o'sha (talaba bo'lsa, JSHSHIR ham)."""
    student = d["p"].get("student")
    if d["only"]:
        return ["student", "pinfl"] if d["only"] in ("student", "pinfl") and student else [d["only"]]
    skip = set() if not d["fixed"] else {"student"}      # talabalar bo'limidan kelgan: qayta so'ralmaydi
    return [f for f in FIELDS if f not in skip and (f != "pinfl" or student)]


def shown(field: str, value, lang: str) -> str:
    if field == "birth":
        return f"{date.fromisoformat(value):%d.%m.%Y}"
    if field == "sex":
        return t(lang, "male" if value == "M" else "female")
    if field == "kind":
        return t(lang, value)
    if field == "student":
        return t(lang, "b_stud_yes" if value else "b_stud_no")
    return str(value) or "—"


def draft_view(d: dict, lang: str) -> tuple[str, Kb]:
    order, step, p = path(d), d["step"], d["p"]
    done = order if step == "check" else order[:order.index(step)]
    parts = [f"✏️ <b>{escape(p.get('last', ''))} {escape(p.get('first', ''))}</b>" if d["only"] else
             t(lang, "pw_new", i=min(len(done) + 1, len(order)), n=len(order))]
    if done and not d["only"]:
        parts.append("\n".join(f"{t(lang, 'pl_' + f)}: <b>{escape(shown(f, p.get(f, ''), lang))}</b>" for f in done))
    if d["error"]:
        parts.append(f"❌ {d['error']}")
    key = lambda name, value, style=None: Btn(text=t(lang, name), callback_data=f"pw:{value}", style=style)
    keys = {"mid": [[key("b_no_mid", "set:")]],
            "sex": [[key("b_male", "set:M"), key("b_female", "set:F")]],
            "kind": [[key("b_passport", "set:pass"), key("b_idcard", "set:id")]],
            "student": [[key("b_stud_yes", "set:1"), key("b_stud_no", "set:0")]],
            "check": [[key("save", "save", "success")]]}.get(step, [])
    parts.append(t(lang, "p_check" if step == "check" else f"pq_{step}"))
    if step == "last" and not d["only"]:
        parts.append(f"<i>{t(lang, 'p_consent')}</i>")
    foot = [key("back", "back")] if done and not d["only"] else []
    return "\n\n".join(parts), Kb(inline_keyboard=[*keys, [*foot, key("cancel", "x", "danger")]])


async def start_draft(tell, uid: int, state: FSMContext, lang: str, known: dict, only: str = "") -> None:
    await state.clear()
    await state.set_state(Profile.draft)
    d = {"p": known, "step": only or "last", "only": only, "fixed": bool(known.get("student")) and not only, "error": "", "doubt": "",
         "hand": by_hand(tell.booker, uid, "train")}
    text, kb = draft_view(d, lang)
    d["msg"] = (await tell.bot.send_message(uid, text, reply_markup=kb)).message_id
    await state.set_data(d)


async def show_draft(bot, uid: int, d: dict, state: FSMContext, lang: str) -> None:
    await state.set_data(d)
    text, kb = draft_view(d, lang)
    try:
        await bot.edit_message_text(text, chat_id=uid, message_id=d["msg"], reply_markup=kb)
    except TelegramBadRequest as e:
        if "not modified" not in str(e):
            d["msg"] = (await bot.send_message(uid, text, reply_markup=kb)).message_id
            await state.set_data(d)


def put(d: dict, field: str, value) -> bool:
    """Qiymatni yozib, keyingi savolga o'tadi. True: hammasi to'ldi, saqlasa bo'ladi (bitta maydon o'zgartirilayotgan bo'lsa)."""
    d["p"][field], d["error"], d["doubt"] = value, "", ""
    if field == "student" and not value:
        d["p"]["pinfl"] = ""
    order = path(d)
    after = order[order.index(field) + 1:]
    d["step"] = after[0] if after else "check"
    return bool(d["only"]) and not after


async def store(bot, uid: int, d: dict, state: FSMContext, db: DB, lang: str) -> None:
    known = {k: v for k, v in d["p"].items() if k in Person.__dataclass_fields__}
    p = db.save_person(uid, Person(**known))
    await state.clear()
    text, kb = card(db, p, uid, lang, d["hand"])
    tip = t(lang, "ready_tip") if d["hand"] and not d["only"] else ""
    await bot.edit_message_text(f"{t(lang, 'p_saved', x=escape(p.short))}{tip}\n\n{text}", chat_id=uid, message_id=d["msg"], reply_markup=kb)


@router.callback_query(Profile.draft, F.data.startswith("pw:"))
async def draft_click(q: CallbackQuery, state: FSMContext, db: DB, lang: str):
    uid = q.from_user.id
    async with LOCKS[uid]:
        d = await state.get_data()
        if q.message.message_id != d.get("msg"):
            return await q.answer(t(lang, "stale"), show_alert=True)
        await q.answer()
        _, action, *rest = q.data.split(":", 2)
        if action == "x":
            await state.clear()
            return await redraw(q.message, *people_view(db, uid, lang))
        if action == "back":
            order = path(d)
            i = len(order) if d["step"] == "check" else order.index(d["step"])
            d.update(step=order[max(0, i - 1)], error="", doubt="")
        elif action == "save" and d["step"] == "check":
            return await store(q.bot, uid, d, state, db, lang)
        elif action == "set" and (d["step"] in PICKED or d["step"] == "mid"):
            value = rest[0]
            if d["step"] == "student":
                value = value == "1"
            if put(d, d["step"], value):
                return await store(q.bot, uid, d, state, db, lang)
        await show_draft(q.bot, uid, d, state, lang)


@router.message(Profile.draft, F.text, ~F.text.startswith("/"), ~F.text.in_(MENU_TEXTS))
async def draft_typed(m: Message, state: FSMContext, db: DB, tell, lang: str):
    uid = m.from_user.id
    async with LOCKS[uid]:
        d = await state.get_data()
        if not d:
            return
        await tell.delete(uid, m.message_id)             # pasport va JSHSHIR suhbatda ochiq qolib ketmasin
        field, full = d["step"], False
        try:
            if field in PICKED or field == "check":
                d["error"] = t(lang, "e_buttons")
            else:
                value = people.check(field, m.text, now().date())
                if field == "pinfl" and value != d["doubt"] and not people.pinfl_fits(value, Person(**{
                        k: d["p"].get(k, "") for k in ("birth", "sex")})):
                    d["doubt"], d["error"] = value, t(lang, "pe_pinfl_fit")
                else:
                    full = put(d, field, value)
        except FieldError as e:
            d["error"] = t(lang, e.key, **e.values)
        if full:
            return await store(m.bot, uid, d, state, db, lang)
        await show_draft(m.bot, uid, d, state, lang)


# ---------------------------------------------------------------- talabalar bo'limi

@router.message(Command("student", "talaba"))
@router.message(F.text.in_(STUDENT))
async def students(m: Message, state: FSMContext, db: DB, lang: str):
    await state.clear()
    uid, today = m.from_user.id, now().date()
    text = t(lang, "student" if today <= DISCOUNT_END else "student_over")
    if not (db.can(uid, "auto") and db.can(uid, "student")):
        return await m.answer(text + t(lang, "student_how"), reply_markup=upsell(lang)[1])
    keys = [[Btn(text=t(lang, "b_student_ok" if p.discount else "b_student_set", x=p.short),
                 callback_data=f"p:open:{p.id}" if p.discount else f"p:set:{p.id}:student")] for p in db.people(uid)]
    await m.answer(text + t(lang, "student_pro"), reply_markup=Kb(inline_keyboard=[
        *keys, [Btn(text=t(lang, "b_student_new"), callback_data="p:student", style="primary")]]))


# ---------------------------------------------------------------- bron tugmalari

def trip_tag(trip: Trip) -> str:
    return tag(f"{trip.mode}|{trip.date}|{trip.key}")


def bookable(w: Watch, watcher: Watcher, uid: int) -> list[Status]:
    """Hozir band qilsa bo'ladigan reyslar."""
    return [st for st in watcher.known(w) if free_for(w, st) >= 1 and watcher.booker.can(uid, st.trip)]


def who_is(booker: Booker | None, w: Watch) -> str:
    """Avto-bron kimning nomiga ('' = faqat xabar; Pro tugagan yoki bu saytlarda avto-bron yo'q bo'lsa ham)."""
    if not booker or not w.person or not set(w.modes) & set(booker.cfg.desks) or not booker.db.can(w.user_id, "auto"):
        return ""
    p = booker.db.person(w.person, w.user_id)
    return p.short if p else ""


def by_hand(booker: Booker | None, uid: int, mode: str) -> bool:
    """Shu saytda bot band qila olmaydi: odamga nusxalanadigan ma'lumot beramiz."""
    return bool(booker) and mode not in booker.cfg.desks and booker.db.can(uid, "auto")


def copy_key(w: Watch, lang: str) -> list[Btn]:
    return [Btn(text=t(lang, "b_copy"), callback_data=f"cp:{w.id}", style="primary")]


def ready_key(pid: int, lang: str) -> Btn:
    return Btn(text=t(lang, "b_ready"), callback_data=f"p:site:{pid}")


def whose(db: DB, uid: int, w: Watch | None) -> int:
    """Kimning ma'lumoti kerak: kuzatuvda aytilgan, kirib turilgan yoki yagona profil. 0 = aniq emas."""
    folk = db.people(uid)
    return (w.person if w and w.user_id == uid else 0) or db.active(uid) or (folk[0].id if len(folk) == 1 else 0)


def values(*items: tuple[str, str]) -> str:
    """Har biri o'z qatorida; Telegramda qiymat bosilsa, nusxalanadi."""
    return "\n".join(f"{name}: <code>{escape(value)}</code>" for name, value in items if value)


def copy_view(p: Person, lang: str) -> str:
    """Joy chiqqanda: yo'lovchi ma'lumoti poyezd saytidagi shakl tartibida."""
    text = t(lang, "copy", lines=values(
        (t(lang, "pl_last"), p.last), (t(lang, "pl_first"), p.first), (t(lang, "pl_mid"), p.mid), (t(lang, "pl_birth"), f"{p.born:%d/%m/%Y}"),
        (t(lang, p.kind), p.doc), (t(lang, "pl_pinfl"), p.pinfl if p.discount else "")))
    return text + (t(lang, "copy_student") if p.discount else "") + t(lang, "copy_wipe", n=COPY_FOR // 60)


def ready_view(p: Person, lang: str) -> str:
    """Oldindan: odam yo'lovchini saytdagi o'z ro'yxatiga qo'shib qo'yadi. Joy chiqqanda shaklni sayt shu ro'yxatdan to'ldiradi (JSHSHIR dan tashqari)."""
    text = t(lang, "ready", a=values((t(lang, "pl_last"), p.last), (t(lang, "pl_first"), p.first), (t(lang, "pl_mid"), p.mid)),
             sex=t(lang, "male" if p.sex == "M" else "female"), birth=f"{p.born:%d/%m/%Y}", kind=t(lang, f"site_{p.kind}"), doc=escape(p.doc))
    return text + (t(lang, "ready_student") if p.discount else "") + t(lang, "copy_wipe", n=COPY_FOR // 60)


def ready_note(w: Watch, watcher: Watcher, lang: str) -> str:
    """Yangi poyezd qidiruvi ostidagi maslahat (bepul tarifda ham): yo'lovchini saytga oldindan qo'shib qo'yish."""
    if "train" not in w.modes or not watcher.booker or "train" in watcher.booker.cfg.desks:
        return ""
    known = by_hand(watcher.booker, w.user_id, "train") and whose(watcher.db, w.user_id, w)
    return t(lang, "tell_ready" if known else "tell_list")


@router.callback_query(F.data.startswith("cp:"))
async def copy_person(q: CallbackQuery, db: DB, lang: str):
    """"📋 Yo'lovchi ma'lumoti": kimligi aniq bo'lsa, darhol; bo'lmasa, so'raydi."""
    uid = q.from_user.id
    _, wid, *rest = q.data.split(":")
    if await closed(q, uid, db, lang):
        return
    await q.answer()
    folk = db.people(uid)
    if p := db.person(int(rest[0]) if rest else whose(db, uid, db.watch(int(wid))), uid):
        sent = await q.message.answer(copy_view(p, lang))
        return db.wipe_later(uid, sent.message_id, COPY_FOR)
    if not folk:
        text, kb = people_view(db, uid, lang)
        return await q.message.answer(text, reply_markup=kb)
    await q.message.answer(t(lang, "copy_who"), reply_markup=Kb(inline_keyboard=[
        [Btn(text=f"👤 {x.full}", callback_data=f"cp:{wid}:{x.id}")] for x in folk]))


def watch_keys(w: Watch, watcher: Watcher, lang: str) -> list[list[Btn]]:
    """Kuzatuv ostidagi avto-bron tugmalari."""
    db = watcher.db
    if not watcher.booker or not db.can(w.user_id, "auto"):
        return []
    who, keys = who_is(watcher.booker, w), []
    if set(w.modes) & set(watcher.booker.cfg.desks):
        keys = [[Btn(text=t(lang, "b_book"), callback_data=f"bk:list:{w.id}", style="primary")],
                [Btn(text=t(lang, "b_auto_on", x=who) if who else t(lang, "b_auto_off"), callback_data=f"bk:who:{w.id}")]]
    if any(by_hand(watcher.booker, w.user_id, m) for m in w.modes):
        pid = whose(db, w.user_id, w)
        keys += [copy_key(w, lang), *([[ready_key(pid, lang)]] if pid else [])]
    return keys


def who_keys(w: Watch, folk: list[Person], lang: str) -> Kb:
    return Kb(inline_keyboard=[
        *[[choice(p.id == w.person, f"{'🎓' if p.discount else '👤'} {p.full}", f"bk:set:{w.id}:{p.id}")] for p in folk],
        [choice(not w.person, t(lang, "b_only_tell"), f"bk:set:{w.id}:0")],
        [Btn(text=t(lang, "f_done"), callback_data=f"w:open:{w.id}")]])


async def not_ready(q: CallbackQuery, modes: list[str], booker: Booker, uid: int, lang: str) -> bool:
    """Bron uchun hisob ulanmagan yoki vaqtincha ishlamayotgan bo'lsa, nima qilishni aytadi."""
    if any(booker.desk(m) and not booker.problem(m) for m in modes):
        return False
    broken = next((e for m in modes if (e := booker.problem(m))), None)
    if broken:
        await q.answer(t(lang, "book_closed", x=t(lang, broken.key, **broken.values)), show_alert=True)
    else:
        await q.answer(t(lang, "book_desk_own" if uid == booker.db.owner() else "book_desk"), show_alert=True)
    return True


@router.callback_query(F.data.startswith("bk:"))
async def book_action(q: CallbackQuery, db: DB, watcher: Watcher, booker: Booker, lang: str):
    uid = q.from_user.id
    _, action, wid, *rest = q.data.split(":")
    w = db.watch(int(wid))
    if not w or w.user_id != uid:
        return await q.answer(t(lang, "gone_watch"), show_alert=True)
    if await closed(q, uid, db, lang):
        return
    folk = db.people(uid)
    if not folk:
        await q.answer()
        text, kb = people_view(db, uid, lang)
        return await q.message.answer(text, reply_markup=kb)
    if await not_ready(q, w.modes, booker, uid, lang):
        return
    if action == "who":
        await q.answer()
        return await q.message.answer(t(lang, "q_who"), reply_markup=who_keys(w, folk, lang))
    if action == "set":
        p = db.person(int(rest[0]), uid)
        w.person, w.need = (p.id, 1) if p else (0, w.need)
        db.save(w)
        await q.answer(t(lang, "saved"))
        return await q.message.edit_reply_markup(reply_markup=who_keys(w, folk, lang))
    found = bookable(w, watcher, uid)
    if action == "list":
        if not found:
            return await q.answer(t(lang, "book_none"), show_alert=True)
        await q.answer()
        keys = [[Btn(text=f"{texts.ICON[x.trip.mode]} {texts.day(x.trip.depart.date(), lang=lang)} {x.trip.depart:%H:%M} · "
                          f"{texts.name(x.trip, lang)} · {free_for(w, x)}", callback_data=f"bk:go:{w.id}:{trip_tag(x.trip)}")]
                for x in found[:12]]
        return await q.message.answer(t(lang, "book_pick"), reply_markup=Kb(inline_keyboard=keys))
    st = next((x for x in found if trip_tag(x.trip) == rest[0]), None)
    if not st:
        return await q.answer(t(lang, "book_none"), show_alert=True)
    if w.id not in booker.busy and (waits := booker.free_at(st.trip.mode)):
        return await q.answer(t(lang, "book_queue", t=texts.clock(waits)), show_alert=True)
    pid = int(rest[1]) if len(rest) > 1 else w.person or db.active(uid) or (folk[0].id if len(folk) == 1 else 0)
    p, title = db.person(pid, uid), escape(texts.trip_title(w, st.trip, lang))
    if not p:
        await q.answer()
        return await q.message.answer(t(lang, "book_who", x=title), reply_markup=Kb(inline_keyboard=[
            [Btn(text=f"👤 {x.full}", callback_data=f"bk:go:{w.id}:{rest[0]}:{x.id}")] for x in folk]))
    if w.id in booker.busy:
        return await q.answer(t(lang, "book_busy"), show_alert=True)
    if booker.wasted(uid):
        return await q.answer(t(lang, "book_wasted"), show_alert=True)
    booker.start(w, st.trip, p.id, manual=True)
    await q.answer()
    await q.message.answer(t(lang, "book_start", who=escape(p.full), x=title))
