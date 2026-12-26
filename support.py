"""Yo'riqnoma (bo'limlarga ajratilgan) va administratorga savol: javob ham shu botning ichida yoziladi."""
from __future__ import annotations

import logging
import time

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Kb, Message

from i18n import t
from i18n_guide import GUIDE, PAGES
from storage import DB
from texts import escape, mention
from ui import ASK, HELP_BTN, MENU_TEXTS, redraw, rows

log = logging.getLogger("savol")
router = Router()

ASKS = 15               # bir odam bir kunda ko'pi bilan shuncha xabar yozadi


class Talk(StatesGroup):
    ask = State()           # foydalanuvchi savol yozyapti
    reply = State()         # admin javob yozyapti


# ---------------------------------------------------------------- yo'riqnoma

def guide_view(page: str, lang: str) -> tuple[str, Kb]:
    if page:
        return GUIDE[lang][page][1], Kb(inline_keyboard=[[Btn(text=t(lang, "back"), callback_data="g:"),
                                                          Btn(text=t(lang, "menu_ask"), callback_data="ask")]])
    keys = [Btn(text=GUIDE[lang][x][0], callback_data=f"g:{x}") for x in PAGES]
    return GUIDE[lang][""][1], Kb(inline_keyboard=rows(keys, 2))


@router.message(Command("help", "yordam"))
@router.message(F.text.in_(HELP_BTN))
async def show_guide(m: Message, state: FSMContext, lang: str):
    await state.clear()
    text, kb = guide_view("", lang)
    await m.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("g:"))
async def guide_page(q: CallbackQuery, lang: str):
    page = q.data[2:]
    await q.answer()
    await redraw(q.message, *guide_view(page if page in PAGES else "", lang))


# ---------------------------------------------------------------- savol

async def start_ask(m: Message, state: FSMContext, lang: str):
    await state.clear()
    await state.set_state(Talk.ask)
    await m.answer(t(lang, "ask"))


@router.message(Command("ask", "savol"))
@router.message(F.text.in_(ASK))
async def ask(m: Message, state: FSMContext, lang: str):
    await start_ask(m, state, lang)


@router.callback_query(F.data == "ask")
async def ask_button(q: CallbackQuery, state: FSMContext, lang: str):
    await q.answer()
    await start_ask(q.message, state, lang)


def answer_keys(uid: int, lang: str) -> Kb:
    return Kb(inline_keyboard=[[Btn(text=t(lang, "b_reply"), callback_data=f"adm:write:{uid}", style="primary"),
                                Btn(text="👤", callback_data=f"adm:user:{uid}")]])


@router.message(Talk.ask, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def asked(m: Message, state: FSMContext, db: DB, tell, lang: str):
    uid, owner = m.from_user.id, db.owner()
    await state.clear()
    if db.questions_since(uid, time.time() - 86400) >= ASKS:
        return await m.answer(t(lang, "ask_limit"))
    theirs = tell.lang(owner)
    await tell._send(owner, t(theirs, "ask_new", name=mention(db.user(uid))))
    copy = await m.copy_to(owner, reply_markup=answer_keys(uid, theirs))      # matn, rasm, ovozli xabar: qanday bo'lsa, shunday boradi
    db.add_question(uid, copy.message_id)
    db.log(uid, "ask")                                         # savol matni jurnalga yozilmaydi: u adminning suhbatida turibdi
    log.info("Savol: %s (%s)", m.from_user.full_name, uid)
    await m.answer(t(lang, "ask_sent"))


async def show_questions(db: DB, tell, lang: str) -> None:
    """Admin paneli: javob berilmagan savollarni suhbat oxiriga qaytadan chiqaradi."""
    owner = db.owner()
    for q in db.questions()[:10]:
        try:
            copy = await tell.bot.copy_message(owner, owner, q["admin_msg"], reply_markup=answer_keys(q["user_id"], lang))
            db.move_question(q["id"], copy.message_id)
        except TelegramAPIError as e:                          # admin savolni suhbatdan o'chirib yuborgan
            log.info("Savol topilmadi: %s", e)
            db.answered(q["user_id"])


async def send_answer(m: Message, uid: int, db: DB, tell, lang: str) -> None:
    theirs = tell.lang(uid)
    try:
        await tell.bot.send_message(uid, t(theirs, "reply_head"))
        await m.copy_to(uid, reply_markup=Kb(inline_keyboard=[[Btn(text=t(theirs, "b_ask_more"), callback_data="ask")]]))
    except TelegramAPIError as e:
        log.info("Javob yetib bormadi (%s): %s", uid, e)
        return await m.answer(t(lang, "reply_fail"))
    db.answered(uid)
    db.log(uid, "answer")
    await m.answer(t(lang, "reply_ok"))


async def start_reply(m: Message, uid: int, state: FSMContext, db: DB, lang: str) -> None:
    """Admin "Javob berish" yoki foydalanuvchi kartasidagi "Yozish" ni bosdi."""
    await state.clear()
    await state.set_state(Talk.reply)
    await state.set_data({"to": uid})
    await m.answer(t(lang, "reply_write", name=escape(db.user(uid)["name"])))


@router.message(Talk.reply, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def replied(m: Message, state: FSMContext, db: DB, tell, lang: str):
    uid = (await state.get_data()).get("to")
    await state.clear()
    if m.from_user.id == db.owner() and uid:
        await send_answer(m, uid, db, tell, lang)


@router.message(F.reply_to_message, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def swiped(m: Message, state: FSMContext, db: DB, tell, lang: str):
    """Admin savolning o'ziga javob (reply) yozsa ham, foydalanuvchiga boradi."""
    question = db.question(admin_msg=m.reply_to_message.message_id) if m.from_user.id == db.owner() else None
    if not question:
        raise SkipHandler                                      # oddiy xabar: boshqa bo'limlar ko'radi
    await state.clear()
    await send_answer(m, question["user_id"], db, tell, lang)
