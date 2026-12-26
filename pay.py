"""Avtobus chiptasi to'lovi: joy band qilingandan keyin chipta odamning qo'liga yetguncha.

  * "💳 To'lash" saytning to'lov sahifasini ochadi. Uni saytga kirmagan odam ham ochadi va kartasini o'sha yerda o'zi kiritadi: bot karta
    raqamini so'ramaydi va ko'rmaydi, admin to'lovga aralashmaydi.
  * To'langach, "✅ To'ladim": bot saytdan tekshiradi va chipta havolasini beradi.
  * Muddat tugashiga CLOSE_AT qolganda to'lash yopiladi: tugma shu bronning hamma xabaridan olib tashlanadi. Eskirgan bronga to'lab
    yuborilsa, pul yechilib, chipta chiqmay qoladi. Odamga aytiladigan soat ham shu payt.
"""
from __future__ import annotations

import logging
import time

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Kb

import texts
from booking import CLOSE_AT, BookError, Booker
from i18n import t
from people import Person
from storage import DB, Watch
from texts import escape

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


def paid_key(b, lang: str) -> list[Btn]:
    return [Btn(text=t(lang, "b_paid"), callback_data=f"hb:paid:{b['id']}")]


def pay_keys(b, lang: str) -> Kb:
    if closed(b):
        return Kb(inline_keyboard=[paid_key(b, lang)])
    return Kb(inline_keyboard=[[Btn(text=t(lang, "b_pay"), url=b["url"], style="success")], paid_key(b, lang)])


# ---------------------------------------------------------------- xabarlar (bot.py dagi Tell shundan meros oladi)

class BookTell:
    """Bron va chipta to'lovi haqidagi xabarlar."""

    def reason(self, e: BookError, lang: str) -> str:
        return t(lang, e.key, **e.values)

    async def not_booked(self, w: Watch, trip, e: BookError) -> None:
        lang = self.lang(w.user_id)
        await self._send(w.user_id, t(lang, "not_booked", x=escape(self.reason(e, lang)), title=escape(texts.trip_title(w, trip, lang))),
                         Kb(inline_keyboard=[[Btn(text=t(lang, "b_seat"), url=texts.link(trip, lang))]]))

    async def desk_closed(self, e: BookError) -> None:
        """Umumiy hisobga kirib bo'lmayapti: buni admin tuzatadi."""
        owner = self.db.owner()
        lang = self.lang(owner)
        await self._send(owner, t(lang, "desk_closed", x=escape(self.reason(e, lang))))

    async def booked(self, b, who: Person) -> int | None:
        """Joy band bo'lgan zahoti: to'lash tugmasi bilan."""
        lang = self.lang(b["user_id"])
        text = t(lang, "booked", title=escape(b["title"]), seat=escape(b["seat"]), who=escape(who.full),
                 sum=texts.money(b["amount"], lang) or "?", n=minutes(b), t=texts.clock(last(b)))
        msg = await self._send(b["user_id"], text, pay_keys(b, lang))
        return msg.message_id if msg else None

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
            paid_key(b, lang), [Btn(text=t(lang, "b_go_on"), callback_data=f"w:pause:{b['watch_id']}")]]))

    async def paid(self, b) -> None:
        """Chipta olindi: uni saytning o'zidan ochadigan havola bilan."""
        lang = self.lang(b["user_id"])
        await self.set_keys(b, None)                           # ikkinchi marta to'lab yubormasin
        await self._send(b["user_id"], t(lang, "paid", title=escape(b["title"]), seat=escape(b["seat"])),
                         Kb(inline_keyboard=[[self.site_key(b, lang)]]))

    @staticmethod
    def site_key(b, lang: str) -> Btn:
        return Btn(text=t(lang, "b_ticket"), url=b["url"].replace("/payments/", "/bought-tickets/"))


# ---------------------------------------------------------------- "To'ladim" tugmasi

@router.callback_query(F.data.startswith("hb:"))
async def ticket_action(q: CallbackQuery, db: DB, booker: Booker, tell, lang: str):
    _, action, bid = q.data.split(":")
    b = db.booking(int(bid)) if bid.isdigit() else None
    if not b or b["user_id"] != q.from_user.id or action != "paid":
        return await q.answer(t(lang, "stale"), show_alert=True)
    if b["state"] == "paid":
        return await q.answer("✅")
    if b["id"] in booker.near:                                 # hozir tekshirilyapti: natijasi o'zi keladi
        return await q.answer(t(lang, "paid_check"))
    await q.answer()
    booker.near.add(b["id"])
    try:
        wait = await q.message.answer(t(lang, "paid_check"))
        try:
            done = await booker.check(b)                       # saytning o'zidan tekshiramiz; to'langan bo'lsa, chipta xabari o'zi ketadi
        finally:
            await tell.delete(q.from_user.id, wait.message_id)
        order = t(lang, "ticket_no", x=escape(b["order_id"]))
        ask = Kb(inline_keyboard=[[Btn(text=t(lang, "menu_ask"), callback_data="ask")]])
        if done is False and closed(b):                        # kech to'lagan bo'lishi mumkin: pul qayerda qolganini admin aniqlaydi
            await q.message.answer(t(lang, "not_paid_late", no=order), reply_markup=ask)
        elif done is False:
            await q.message.answer(t(lang, "not_paid_yet"))
        elif done is None:                                     # tekshira olmadik: "chipta olindi" deb adashtirmaymiz
            await q.message.answer(t(lang, "paid_unsure"), reply_markup=Kb(inline_keyboard=[[tell.site_key(b, lang)]]))
    finally:
        booker.near.discard(b["id"])
