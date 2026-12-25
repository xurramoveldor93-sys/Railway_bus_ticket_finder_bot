"""Chipta to'lovi: joy band qilingandan keyin chipta odamning qo'liga yetguncha.

  * "💳 To'lash" to'lov sahifasini ochadi. Uni saytga kirmagan odam ham ochadi va kartasini o'sha yerda o'zi kiritadi, admin aralashmaydi.
  * Poyezdda sahifa joy band bo'lgandan keyin yarim daqiqacha o'tib tayyor bo'ladi: tugma o'sha xabarning o'ziga qo'shiladi.
  * Bitta bank hamma kartani olmaydi (Hamkorbank: Uzcard va Humo, boshqalari: Visa va Mastercard). Odam oldindan tanlab o'tirmaydi:
    unga darrov Hamkorbank sahifasi beriladi. Kartasi o'tmasa, "🔁 Kartam o'tmadi" ni bosadi va shu yerda boshqasini so'raydi.
  * Fikridan qaytsa, "✖️ Bekor qilish": poyezd saytida hisob bo'shaydi va navbatdagi odamning joyi band qilinadi.
  * To'langach, bot saytdan tekshiradi va chiptani (PDF) shu suhbatga yuboradi.
  * Muddat tugashiga CLOSE_AT qolganda to'lash yopiladi: tugma shu bronning hamma xabaridan olib tashlanadi. Bank sahifasi eskirgan bronga
    ham ochilib turishi mumkin, unga to'lab yuborilsa, pul yechilib, chipta chiqmay qoladi. Odamga aytiladigan soat ham shu payt.
"""
from __future__ import annotations

import logging
import time

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Kb

import texts
from booking import CLOSE_AT, PAGES, Booker, Held
from i18n import t
from people import Person
from storage import DB
from texts import escape
from ui import redraw

log = logging.getLogger("chipta")
router = Router()


def last(b) -> float:
    """To'lash yopiladigan payt."""
    return b["until"] - CLOSE_AT


def closed(b) -> bool:
    return b["state"] != "held" or last(b) <= time.time()


def minutes(b) -> int:
    """To'lashga to'liq necha daqiqa bor."""
    return max(1, int((last(b) - time.time()) // 60))


def soon(b) -> int:
    """Eslatma uchun: eng yaqin butun daqiqa."""
    return max(1, round((last(b) - time.time()) / 60))


def takes(b) -> str:
    """Hozirgi to'lov sahifasi qaysi kartalarni oladi: local (Uzcard, Humo) | foreign (Visa, Mastercard) | "" (sahifa yo'q)."""
    return PAGES.get(b["page"].split(",")[-1], "")


def key(b, lang: str, name: str, action: str, style: str | None = None) -> list[Btn]:
    return [Btn(text=t(lang, name), callback_data=f"hb:{action}:{b['id']}", style=style)]


def pay_key(b, lang: str) -> list[Btn]:
    """To'lov sahifasi; u hali yo'q bo'lsa, uni so'rash."""
    return [Btn(text=t(lang, "b_pay"), url=b["url"], style="success")] if b["url"] else key(b, lang, "b_page", "any", "success")


def pay_keys(b, lang: str) -> Kb:
    if closed(b):
        return Kb(inline_keyboard=[key(b, lang, "b_paid", "paid")])
    other = [*(key(b, lang, "b_fail", "fail") if takes(b) else []), *(key(b, lang, "b_drop", "drop") if b["mode"] == "train" else [])]
    return Kb(inline_keyboard=[pay_key(b, lang), key(b, lang, "b_paid", "paid"), *([other] if other else [])])


def fail_view(b, lang: str) -> tuple[str, Kb]:
    """Karta o'tmadi: nimani tekshirish va boshqa kartalar uchun sahifani qayerdan olish."""
    now = takes(b)
    keys = [key(b, lang, "b_foreign", "foreign")] if now == "local" else [key(b, lang, "b_again", "foreign"), key(b, lang, "b_local", "local")]
    return t(lang, f"fail_{now}", t=texts.clock(last(b))), Kb(inline_keyboard=[pay_key(b, lang), *keys, [Btn(text=t(lang, "menu_ask"), callback_data="ask")]])


def drop_view(b, lang: str) -> tuple[str, Kb]:
    """Adashib bosilgan bo'lsa, joy ketib qolmasin: avval so'raymiz."""
    return t(lang, "drop_ask", title=escape(b["title"]), seat=escape(b["seat"])), Kb(inline_keyboard=[
        key(b, lang, "b_drop_yes", "free", "danger"), key(b, lang, "b_drop_no", "keep")])


# ---------------------------------------------------------------- xabarlar (bot.py dagi Tell shundan meros oladi)

class PayTell:
    """Chipta to'lovi haqidagi xabarlar."""

    def _seat(self, b, who: Person, held: Held, lang: str) -> str:
        text = t(lang, "booked", title=escape(b["title"]), seat=escape(b["seat"]), who=escape(who.full),
                 sum=texts.money(b["amount"], lang) or "?", n=minutes(b), t=texts.clock(last(b)))
        if held.student:
            text += t(lang, "with_discount")
        elif held.note:
            text += t(lang, "no_discount", x=escape(held.note))
        return text

    async def booked(self, b, who: Person, held: Held) -> int | None:
        """Joy band bo'lgan zahoti. Poyezdda to'lov sahifasi hali tayyor emas: tugmasi keyin qo'shiladi (`pay_ready`)."""
        lang, bus = self.lang(b["user_id"]), b["mode"] == "bus"
        msg = await self._send(b["user_id"], self._seat(b, who, held, lang) + t(lang, "pay_bus" if bus else "pay_soon"),
                               pay_keys(b, lang) if bus else None)
        return msg.message_id if msg else None

    async def pay_ready(self, b, who: Person, held: Held) -> None:
        lang, uid = self.lang(b["user_id"]), b["user_id"]
        how = {"local": "pay_how", "foreign": "pay_foreign"}.get(takes(b), "pay_none")
        text = self._seat(b, who, held, lang) + t(lang, how, u=f"{self.cfg.rail_url}/{lang}/pages/public-policy")
        try:
            await self.bot.edit_message_text(text, chat_id=uid, message_id=b["msg_id"], reply_markup=pay_keys(b, lang))
        except TelegramAPIError:                               # xabar o'chirilgan yoki yuborilmay qolgan
            await self._tracked(b, text, pay_keys(b, lang))

    async def _tracked(self, b, text: str, kb: Kb) -> None:
        """Tugmasi keyin olib tashlanadigan xabar."""
        msg = await self._send(b["user_id"], text, kb)
        self.db.keep_message(b["id"], msg.message_id if msg else None)

    async def set_keys(self, b, kb: Kb | None) -> None:
        """Shu bronning hamma xabarlari ostidagi tugmalarni almashtiradi (None: olib tashlaydi). Eski to'lov havolasi suhbatda qolib ketmaydi."""
        b = self.db.booking(b["id"])
        for msg_id in {b["msg_id"], *(int(x) for x in b["msgs"].split(",") if x)} - {None}:
            try:
                await self.bot.edit_message_reply_markup(chat_id=b["user_id"], message_id=msg_id, reply_markup=kb)
            except TelegramAPIError:                           # o'chirilgan yoki allaqachon shunday
                pass

    async def hold_soon(self, b) -> None:
        lang = self.lang(b["user_id"])
        await self._tracked(b, t(lang, "hold_soon", n=soon(b), title=escape(b["title"]), seat=escape(b["seat"])), pay_keys(b, lang))

    async def pay_closed(self, b) -> None:
        """To'lash vaqti tugadi: havola hamma xabardan olib tashlanadi, "To'ladim" qoladi."""
        await self.set_keys(b, pay_keys(b, self.lang(b["user_id"])))

    async def hold_ended(self, b) -> None:
        lang = self.lang(b["user_id"])
        await self.set_keys(b, None)
        await self._tracked(b, t(lang, "hold_ended", title=escape(b["title"]), seat=escape(b["seat"])), Kb(inline_keyboard=[
            key(b, lang, "b_paid", "paid"), [Btn(text=t(lang, "b_go_on"), callback_data=f"w:pause:{b['watch_id']}")]]))

    async def paid(self, b, file: bytes = b"") -> None:
        """Chipta olindi. Fayli bo'lsa, o'zini yuboramiz; bo'lmasa, qayerdan olishni aytamiz."""
        lang, uid, bus = self.lang(b["user_id"]), b["user_id"], b["mode"] == "bus"
        await self.set_keys(b, None)                           # ikkinchi marta to'lab yubormasin
        text = t(lang, "paid", title=escape(b["title"]), seat=escape(b["seat"]), no="" if bus else t(lang, "ticket_no", x=escape(b["order_id"])))
        if file:
            try:
                await self.bot.send_document(uid, BufferedInputFile(file, f"chipta_{b['order_id']}.pdf"), caption=text)
                return
            except TelegramAPIError as e:
                log.warning("Chipta fayli yuborilmadi: %s", e)
        await self._send(uid, text + ("" if bus else t(lang, "ticket_self")), Kb(inline_keyboard=[[self.site_key(b, lang)]]))

    def site_key(self, b, lang: str) -> Btn:
        """Chiptani saytning o'zidan olish."""
        if b["mode"] == "bus":
            return Btn(text=t(lang, "b_ticket"), url=b["url"].replace("/payments/", "/bought-tickets/"))
        return Btn(text=t(lang, "b_order_check"), url=f"{self.cfg.rail_url}/{lang}/home")


# ---------------------------------------------------------------- tugmalar

@router.callback_query(F.data.startswith("hb:"))
async def ticket_action(q: CallbackQuery, db: DB, booker: Booker, tell, lang: str):
    _, action, bid = q.data.split(":")
    b = db.booking(int(bid))
    if not b or b["user_id"] != q.from_user.id:
        return await q.answer(t(lang, "gone_watch"), show_alert=True)
    if b["state"] == "paid":
        return await q.answer("✅")
    if action != "paid" and (closed(b) if action in ("fail", "local", "foreign", "any") else b["state"] == "ended"):
        return await q.answer(t(lang, "hold_over"), show_alert=True)
    if b["id"] in booker.near and action not in ("fail", "drop", "keep"):      # hozir tekshirilyapti: natijasi o'zi keladi
        return await q.answer(t(lang, "paid_check"))
    await q.answer()
    if action == "keep":
        return await tell.delete(q.from_user.id, q.message.message_id)
    if action in ("fail", "drop"):
        text, kb = fail_view(b, lang) if action == "fail" else drop_view(b, lang)
        sent = await q.message.answer(text, reply_markup=kb)
        return db.keep_message(b["id"], sent.message_id if action == "fail" else None)
    booker.near.add(b["id"])
    try:
        if action == "paid":
            await said_paid(q, b, booker, tell, lang)
        elif action == "free":
            await free_seat(q, b, booker, tell, lang)
        else:
            await other_page(q, b, action, db, booker, tell, lang)
    finally:
        booker.near.discard(b["id"])


async def said_paid(q: CallbackQuery, b, booker: Booker, tell, lang: str) -> None:
    """"To'ladim": saytning o'zidan tekshiramiz va chiptani yuboramiz."""
    wait = await q.message.answer(t(lang, "paid_check"))
    try:
        done = await booker.check(b)
    finally:
        await tell.delete(q.from_user.id, wait.message_id)
    order = t(lang, "ticket_no", x=escape(b["order_id"]))
    if done is False and closed(b):                            # kech to'lagan bo'lishi mumkin: pul qayerda qolganini admin aniqlaydi
        await q.message.answer(t(lang, "not_paid_late", no=order), reply_markup=Kb(inline_keyboard=[[Btn(text=t(lang, "menu_ask"), callback_data="ask")]]))
    elif done is False:
        await q.message.answer(t(lang, "not_paid_yet"))
    elif done is None:                                         # tekshira olmadik: "chipta olindi" deb adashtirmaymiz
        await q.message.answer(t(lang, "paid_unsure", no="" if b["mode"] == "bus" else order),
                               reply_markup=Kb(inline_keyboard=[[tell.site_key(b, lang)]]))


async def other_page(q: CallbackQuery, b, want: str, db: DB, booker: Booker, tell, lang: str) -> None:
    """Boshqa to'lov sahifasini so'raydi. `want`: local (Uzcard, Humo) | foreign (Visa, Mastercard) | any (hali hech qanday sahifa yo'q).
    Oldin tekshiramiz: balki to'lov o'tib bo'lgandir, ikki marta to'lab yubormasin."""
    wait = await q.message.answer(t(lang, "page_open"))
    if b["url"] and await booker.check(b):
        return await tell.delete(q.from_user.id, wait.message_id)
    if not await booker.other_page(b, want):
        return await redraw(wait, t(lang, "page_none", t=texts.clock(last(b))), Kb(inline_keyboard=[
            key(b, lang, "b_page", want, "success"), [Btn(text=t(lang, "menu_ask"), callback_data="ask")]]))
    b = db.booking(b["id"])
    got = takes(b)
    await tell.set_keys(b, pay_keys(b, lang))                  # oldingi xabarlardagi "To'lash" ham yangi sahifani ochsin
    db.keep_message(b["id"], wait.message_id)
    await redraw(wait, t(lang, f"page_{got}" if want in (got, "any") else f"page_only_{got}", t=texts.clock(last(b))), pay_keys(b, lang))


async def free_seat(q: CallbackQuery, b, booker: Booker, tell, lang: str) -> None:
    """"Ha, bekor qilinsin". To'lab bo'lgan odamning joyini bo'shatib yubormaymiz: `drop` avval bankdan so'raydi."""
    await redraw(q.message, t(lang, "drop_wait"), None)
    gone = await booker.drop(b)
    if gone is None:                                           # to'lagan ekan: chiptasi yuborildi
        return await tell.delete(q.from_user.id, q.message.message_id)
    if not gone:
        return await redraw(q.message, t(lang, "drop_none", t=texts.clock(b["until"])), Kb(inline_keyboard=[key(b, lang, "b_drop", "free")]))
    await tell.set_keys(b, None)
    await redraw(q.message, t(lang, "dropped", title=escape(b["title"]), seat=escape(b["seat"])),
                 Kb(inline_keyboard=[[Btn(text=t(lang, "b_go_on"), callback_data=f"w:pause:{b['watch_id']}")]]))
