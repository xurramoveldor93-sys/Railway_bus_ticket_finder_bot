"""Tugmalar va menyu: hamma bo'limlar birga ishlatadi."""
from __future__ import annotations

import asyncio
import zlib
from collections import defaultdict

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (BotCommand, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Kb, KeyboardButton, Message,
                           ReplyKeyboardMarkup)

from i18n import every, t

LOCKS: defaultdict[int, asyncio.Lock] = defaultdict(asyncio.Lock)   # tez bosilgan tugmalar navbat bilan ishlanadi

# menyu tugmalari uchala tilda (oxirgilari oldingi versiyadagi yozuvlar: Telegramda eski menyu qolgan bo'lishi mumkin)
NEW = every("menu_new") | {"➕ Yangi kuzatuv"}
LIST = every("menu_list") | {"📋 Kuzatuvlarim"}
CHECK = every("menu_check") | {"🔍 Hozir tekshirish"}
STATUS = every("cmd_status") | {"⚙️ Holat"}
LANG, ADMIN = every("menu_lang"), every("menu_admin")
HELP_BTN = every("menu_help") | {"ℹ️ Yordam", "ℹ️ Помощь", "ℹ️ Help"}
PEOPLE, STUDENT, ASK = every("menu_people"), every("menu_student"), every("menu_ask")
AUTO = every("menu_auto") | {"⭐️ Tarif", "⭐️ Тариф", "⭐️ Plan"}        # eski menyudagi «Tarif» tugmasi ham shu bo'limni ochadi
MENU_TEXTS = NEW | LIST | CHECK | STATUS | LANG | HELP_BTN | ADMIN | PEOPLE | STUDENT | AUTO | ASK

# Jurnal uchun: bosilgan menyu tugmasi yoki buyruq qaysi bo'lim ekani (i18n dagi kalit bilan saqlanadi)
SECTIONS = ((NEW, "menu_new"), (LIST, "menu_list"), (CHECK, "menu_check"), (PEOPLE, "menu_people"), (STUDENT, "menu_student"),
            (AUTO, "menu_auto"), (HELP_BTN, "menu_help"), (ASK, "menu_ask"), (LANG, "menu_lang"), (ADMIN, "menu_admin"), (STATUS, "cmd_status"))
COMMANDS = {"new": "menu_new", "yangi": "menu_new", "list": "menu_list", "kuzatuvlar": "menu_list", "check": "menu_check",
            "tekshir": "menu_check", "people": "menu_people", "yolovchilar": "menu_people", "student": "menu_student",
            "talaba": "menu_student", "auto": "menu_auto", "avto": "menu_auto", "pro": "menu_auto", "help": "menu_help",
            "yordam": "menu_help", "ask": "menu_ask", "savol": "menu_ask", "lang": "menu_lang", "til": "menu_lang",
            "admin": "menu_admin", "status": "cmd_status", "holat": "cmd_status"}


def section(text: str) -> str:
    """Menyu tugmasi yoki buyruq bo'lsa, bo'limning kaliti; aks holda ''."""
    if text.startswith("/"):
        return COMMANDS.get(text[1:].split()[0].split("@")[0].lower(), "")
    return next((key for texts, key in SECTIONS if text in texts), "")


def rows(buttons: list[Btn], width: int) -> list[list[Btn]]:
    return [buttons[i:i + width] for i in range(0, len(buttons), width)]


def choice(on: bool, text: str, data: str, mark: str = "✅ ") -> Btn:
    """Tanlansa belgisi chiqadi va yashil bo'ladi (eski Telegram ilovasida faqat belgisi ko'rinadi)."""
    return Btn(text=(mark if on else "") + text, callback_data=data, style="success" if on else None)


async def redraw(m: Message, text: str, kb: Kb | None = None) -> None:
    """Xabarni o'zgartiradi; buning iloji bo'lmasa (eskirgan yoki rasmli xabar), yangisini yuboradi."""
    try:
        await m.edit_text(text, reply_markup=kb)
    except TelegramBadRequest as e:
        if "not modified" not in str(e):
            await m.answer(text, reply_markup=kb)


def tag(label: str) -> str:
    """Tugma ma'lumotiga sig'adigan qisqa belgi."""
    return f"{zlib.crc32(label.encode()):08x}"


def menu(lang: str, admin: bool = False) -> ReplyKeyboardMarkup:
    b = lambda key, style=None: KeyboardButton(text=t(lang, key), style=style)
    return ReplyKeyboardMarkup(resize_keyboard=True, is_persistent=True, keyboard=[
        [b("menu_new", "primary")], [b("menu_list"), b("menu_check")], [b("menu_people"), b("menu_student")],
        [b("menu_auto"), b("menu_help")], [b("menu_admin" if admin else "menu_ask"), b("menu_lang")]])


def commands(lang: str, admin: bool = False) -> list[BotCommand]:
    """Yozish maydoni yonidagi "Menu" ro'yxati."""
    keys = {"new": "menu_new", "list": "menu_list", "check": "menu_check", "people": "menu_people", "student": "menu_student",
            "auto": "menu_auto", "help": "menu_help", "ask": "menu_ask", "lang": "menu_lang"}
    if admin:
        del keys["ask"]
        keys |= {"admin": "menu_admin", "status": "cmd_status"}
    return [BotCommand(command=c, description=t(lang, key)) for c, key in keys.items()]
