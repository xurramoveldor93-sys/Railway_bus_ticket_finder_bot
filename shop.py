"""Tarif va to'lov: narxlar ko'rsatiladi, foydalanuvchi kartaga o'tkazib chek yuboradi, admin bitta tugma bilan tasdiqlaydi."""
from __future__ import annotations

import logging
import time
from datetime import datetime

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, CopyTextButton, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Kb, Message

import texts
from config import TZ
from i18n import T, t
from settings import SERVICES
from storage import DB, FOREVER, MAX_DAYS, MAX_WATCHES
from texts import escape
from ui import MENU_TEXTS, TARIFF, rows

log = logging.getLogger("tarif")
router = Router()


class Pay(StatesGroup):
    receipt = State()


def period(days: int, lang: str) -> str:
    return t(lang, f"d_{days}") if f"d_{days}" in T else t(lang, "b_days_n", n=days).replace("⭐️ ", "")


def term(until: float, lang: str) -> str:
    """'muddatsiz' yoki '24-yanvar gacha'."""
    return t(lang, "forever") if until == FOREVER else t(lang, "till", d=texts.day(datetime.fromtimestamp(until, TZ).date(), lang=lang))


def plan(db: DB, uid: int, lang: str) -> str:
    return f"Pro, {term(db.pro_until(uid), lang)}" if db.pro(uid) else t(lang, "plan_basic")


def mention(user) -> str:
    """Admin uchun: ismini bossa, suhbati ochiladi."""
    name = f'<a href="tg://user?id={user["id"]}">{escape(user["name"] or str(user["id"]))}</a>'
    return name + (f" @{escape(user['username'])}" if user["username"] else "")


class ShopTell:
    """Tarif va to'lov haqidagi xabarlar (bot.py dagi Tell shundan meros oladi)."""

    async def pro_request(self, uid: int) -> None:
        """Karta hali kiritilmagan: Pro so'rovini admin qo'lda ochadi."""
        owner = self.db.owner()
        lang = self.lang(owner)
        await self._send(owner, t(lang, "pro_req", name=mention(self.db.user(uid))), Kb(inline_keyboard=[
            *grant_keys(uid, lang), [Btn(text=t(lang, "b_deny"), callback_data=f"adm:pro:{uid}:no", style="danger")]]))

    async def receipt(self, pid: int) -> None:
        """Chekni adminga tasdiqlash tugmalari bilan yuboradi."""
        p, owner = self.db.payment(pid), self.db.owner()
        lang, user = self.lang(owner), self.db.user(p["user_id"])
        text = t(lang, "pay_new", name=mention(user), d=period(p["days"], lang), p=texts.money(p["amount"], lang))
        kb = Kb(inline_keyboard=[[Btn(text=t(lang, "b_pay_ok"), callback_data=f"pay:ok:{pid}", style="success"),
                                  Btn(text=t(lang, "b_pay_no"), callback_data=f"pay:no:{pid}", style="danger")],
                                 [Btn(text=t(lang, "b_write_user"), callback_data=f"adm:write:{p['user_id']}")]])
        kind, file = p["file"].split(":", 1)
        send = self.bot.send_photo if kind == "photo" else self.bot.send_document
        await send(owner, file, caption=text, reply_markup=kb)


def grant_keys(uid: int, lang: str) -> list[list[Btn]]:
    keys = [Btn(text=t(lang, "b_days_n", n=n), callback_data=f"adm:pro:{uid}:{n}") for n in (7, 30, 90)]
    return [keys, [Btn(text=t(lang, "b_forever"), callback_data=f"adm:pro:{uid}:ever")]]


async def grant(db: DB, tell, uid: int, days: str) -> None:
    """Pro beradi (kun soni yoki "ever") yoki o'chiradi ("no"). Muddat hozirgisining ustiga qo'shiladi."""
    had, until = db.pro(uid), db.pro_until(uid)
    if days == "no":
        db.set_pro(uid, 0)
        await tell.plain(uid, "pro_ended" if had else "pro_denied")
        return
    start = until if had else time.time()
    db.set_pro(uid, FOREVER if days == "ever" or until == FOREVER else start + int(days) * 86400)
    lang = tell.lang(uid)
    await tell._send(uid, t(lang, "pro_given", x=term(db.pro_until(uid), lang)))


# ---------------------------------------------------------------- tarif oynasi

def plan_view(db: DB, uid: int, lang: str) -> tuple[str, Kb]:
    conf, pro, forever = db.conf, db.pro(uid), db.pro_until(uid) == FOREVER
    free = [t(lang, f"sv_{x}") for x in SERVICES if conf.free(x)] + [t(lang, "sv_limits", n=conf["watches"], d=conf["days"])]
    paid = [t(lang, f"sv_{x}") for x in SERVICES if not conf.free(x)] + [t(lang, "sv_limits", n=MAX_WATCHES, d=MAX_DAYS)]
    dots = lambda items: "\n".join(f"• {x}" for x in items)
    text = "\n\n".join([t(lang, "plan_now", x=plan(db, uid, lang)), f"{t(lang, 'plan_free')}\n{dots(free)}",
                        f"{t(lang, 'plan_pro')}\n{dots(paid)}"])
    if forever:
        return text, Kb(inline_keyboard=[])
    keys = rows([Btn(text=t(lang, "b_plan", d=period(d, lang), p=texts.money(p, lang)), callback_data=f"buy:{d}")
                 for d, p in conf.plans()], 1)
    if not keys:
        keys = [[Btn(text=t(lang, "b_want_pro"), callback_data="buy:0", style="primary")]]
    return f"{text}\n\n{t(lang, 'plan_more' if pro else 'plan_pick')}", Kb(inline_keyboard=keys)


@router.message(Command("pro", "tarif"))
@router.message(F.text.in_(TARIFF))
async def show_plan(m: Message, state: FSMContext, db: DB, lang: str):
    await state.clear()
    text, kb = plan_view(db, m.from_user.id, lang)
    await m.answer(text, reply_markup=kb)


@router.callback_query(F.data == "plan")
async def plan_button(q: CallbackQuery, db: DB, lang: str):
    await q.answer()
    text, kb = plan_view(db, q.from_user.id, lang)
    await q.message.answer(text, reply_markup=kb)


def upsell(lang: str, text: str = "") -> tuple[str, Kb]:
    """'Bu Pro'da ishlaydi' degan xabar va tarif tugmasi."""
    return text or t(lang, "pro_need"), Kb(inline_keyboard=[[Btn(text=t(lang, "menu_tariff"), callback_data="plan", style="primary")]])


# ---------------------------------------------------------------- sotib olish

@router.callback_query(F.data.startswith("buy:"))
async def buy(q: CallbackQuery, state: FSMContext, db: DB, tell, lang: str):
    uid, days = q.from_user.id, int(q.data.split(":")[1])
    price = dict(db.conf.plans()).get(days)
    if not price or not db.conf["card"]:                   # karta yo'q yoki narx o'zgargan: admin o'zi hal qiladi
        if time.time() - (db.user(uid)["pro_ask"] or 0) < 86400:
            return await q.answer(t(lang, "pro_wait"), show_alert=True)
        db.ask_pro(uid, time.time())
        await tell.pro_request(uid)
        await q.answer()
        return await q.message.answer(t(lang, "pro_asked"))
    if any(p["user_id"] == uid for p in db.payments("wait")):
        return await q.answer(t(lang, "pay_wait"), show_alert=True)
    await state.clear()
    await state.set_state(Pay.receipt)
    await state.set_data({"days": days, "amount": price})
    await q.answer()
    card = db.conf["card"]
    await q.message.answer(
        t(lang, "pay", d=period(days, lang), p=texts.money(price, lang), card=card_text(card), holder=escape(db.conf["holder"] or "—")),
        reply_markup=Kb(inline_keyboard=[[Btn(text=t(lang, "b_copy_card"), copy_text=CopyTextButton(text=card))]]))


def card_text(card: str) -> str:
    """'8600123412341234' -> '8600 1234 1234 1234'."""
    return " ".join(card[i:i + 4] for i in range(0, len(card), 4))


async def take(m: Message, uid: int, days: int, amount: int, db: DB, tell, lang: str) -> None:
    """`m`: chek turgan xabar."""
    if any(p["user_id"] == uid for p in db.payments("wait")):       # albom yuborilsa, faqat birinchisi olinadi
        return
    pid = db.add_payment(uid, days, amount, f"photo:{m.photo[-1].file_id}" if m.photo else f"document:{m.document.file_id}")
    log.info("Chek keldi: %s, %s kun, %s so'm", uid, days, amount)
    try:
        await tell.receipt(pid)
    except TelegramAPIError as e:                                  # chek saqlandi: admin panelida baribir ko'rinadi
        log.warning("Chek adminga yuborilmadi: %r", e)
    await m.answer(t(lang, "pay_sent"))


@router.message(Pay.receipt, F.photo | F.document)
async def got_receipt(m: Message, state: FSMContext, db: DB, tell, lang: str):
    d = await state.get_data()
    await state.clear()
    await take(m, m.from_user.id, d["days"], d["amount"], db, tell, lang)


@router.message(StateFilter(None), F.photo | F.document)
async def loose_receipt(m: Message, db: DB, lang: str):
    """Chek kutilmagan paytda keldi (odam avval to'lagan yoki shu orada bot qayta yongan): qaysi muddat uchun ekanini so'raymiz."""
    if m.from_user.id == db.owner() or not db.conf["card"] or not db.conf.plans():
        raise SkipHandler
    if any(p["user_id"] == m.from_user.id for p in db.payments("wait")):
        return await m.answer(t(lang, "pay_wait"))
    await m.reply(t(lang, "pay_which"), reply_markup=Kb(inline_keyboard=[
        *([Btn(text=t(lang, "b_plan", d=period(d, lang), p=texts.money(p, lang)), callback_data=f"rc:{d}")] for d, p in db.conf.plans()),
        [Btn(text=t(lang, "menu_ask"), callback_data="ask")]]))


@router.callback_query(F.data.startswith("rc:"))
async def receipt_for(q: CallbackQuery, db: DB, tell, lang: str):
    days = int(q.data[3:])
    price, source = dict(db.conf.plans()).get(days), q.message.reply_to_message
    if not price or not source or not (source.photo or source.document):
        return await q.answer(t(lang, "stale"), show_alert=True)
    await q.answer()
    await q.message.edit_reply_markup(reply_markup=None)
    await take(source.as_(q.bot), q.from_user.id, days, price, db, tell, lang)


@router.message(Pay.receipt, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def need_receipt(m: Message, lang: str):
    await m.answer(t(lang, "pay_photo"))


@router.callback_query(F.data.startswith("pay:"))
async def settle(q: CallbackQuery, db: DB, tell, lang: str):
    if q.from_user.id != db.owner():
        return await q.answer(t(lang, "adm_only"), show_alert=True)
    _, action, pid = q.data.split(":")
    p = db.payment(int(pid))
    if not p or not db.settle(p["id"], action == "ok"):
        await q.answer(t(lang, "pay_done"), show_alert=True)
        return await q.message.edit_reply_markup(reply_markup=None)
    await q.answer(t(lang, "pay_ok" if action == "ok" else "pay_no"))
    log.info("To'lov %s: %s, %s kun, %s so'm", "tasdiqlandi" if action == "ok" else "rad etildi", p["user_id"], p["days"], p["amount"])
    user = db.user(p["user_id"])
    text = t(lang, "pay_new", name=mention(user), d=period(p["days"], lang), p=texts.money(p["amount"], lang)).split("\n\n")[0]
    await q.message.edit_caption(caption=f"{text}\n\n{t(lang, 'pay_ok' if action == 'ok' else 'pay_no')}")
    if action == "ok":
        await grant(db, tell, p["user_id"], str(p["days"]))
    else:
        await tell.plain(p["user_id"], "pay_bad")
