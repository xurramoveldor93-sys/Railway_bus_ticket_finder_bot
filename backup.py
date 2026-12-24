"""Baza nusxasi admin bilan suhbatda, qadab qo'yilgan xabarda turadi.

Bepul serverda (masalan, Render) disk yo'q: server qayta yonsa, hamma fayl o'chadi. Shuning uchun bot bazani har
o'zgarganda shu xabarga yuklaydi va yonganda undan tiklaydi. Boshqa xizmat yoki qo'shimcha hisob kerak emas.
"""
from __future__ import annotations

import asyncio
import hashlib
import logging
import sqlite3
from itertools import count
from pathlib import Path

from aiohttp import ClientError
from aiogram import Bot
from aiogram.exceptions import (TelegramAPIError, TelegramBadRequest, TelegramConflictError, TelegramForbiddenError,
                                TelegramNetworkError, TelegramRetryAfter, TelegramServerError)
from aiogram.types import BufferedInputFile, InputMediaDocument, Message

import config
from i18n import t
from storage import DB

log = logging.getLogger("nusxa")
FILE = "chipta_bot_baza.db"
WATCHED = ("SELECT id,name,status,lang FROM users", "SELECT * FROM watches", "SELECT * FROM meta",
           "SELECT user_id,text,open,n FROM asks")       # shular o'zgarsa, yangi nusxa olinadi
BUSY = (TelegramNetworkError, TelegramServerError, TelegramRetryAfter, ClientError, asyncio.TimeoutError)


async def wait_alone(bot: Bot) -> None:
    """Botning boshqa nusxasi to'xtaguncha kutadi.

    Server yangilanganda eskisi yana bir-ikki daqiqa ishlab turadi. U oxirgi o'zgarishlarni saqlab ulgurmasa, yangi nusxa
    eski bazadan boshlar edi, ikkalasi birga ishlasa, signallar ikki martadan borardi.
    """
    told, first = False, 0
    while True:
        try:
            got = await bot.get_updates(limit=1, timeout=8, request_timeout=30)
        except TelegramConflictError:
            if not told:
                log.warning("Bot boshqa joyda ham ishlayapti (serverdagi eski nusxa yoki kompyuterdagi qora oyna). "
                            "U to'xtashi bilan ishni boshlayman.")
            told, first = True, 0
            await asyncio.sleep(5)
        except BUSY as e:
            log.warning("Telegram javob bermadi: %s", e)
            await asyncio.sleep(5)
        else:
            if not got or got[0].update_id == first:     # 8 soniya jimlik yoki xabarni hech kim olib ketmadi
                return
            first = got[0].update_id
            await asyncio.sleep(6)


async def pinned(bot: Bot, owner: int) -> Message | None:
    """Admin bilan suhbatdagi qadalgan nusxa (bo'lmasa, None)."""
    try:
        message = (await bot.get_chat(owner)).pinned_message
    except (TelegramBadRequest, TelegramForbiddenError) as e:      # admin botga hali /start bosmagan
        log.warning("Admin bilan suhbat topilmadi: %s", e)
        return None
    return message if message and getattr(message, "document", None) and message.document.file_name == FILE else None


async def restore(bot: Bot, owner: int, path: Path) -> int:
    """Baza yo'q bo'lsa, qadalgan xabardan tiklaydi. O'sha xabar raqamini qaytaradi (0 = nusxa yo'q)."""
    part = path.with_suffix(".part")
    while True:                     # nusxani ololmay turib bo'sh baza bilan boshlab yubormaymiz
        try:
            message = await pinned(bot, owner)
            if not message or path.exists():
                return message.message_id if message else 0
            await bot.download(message.document, destination=part)
            break
        except BUSY as e:
            log.warning("Baza nusxasini olib bo'lmadi, qayta urinaman: %s", e)
            await asyncio.sleep(10)
    try:
        c = sqlite3.connect(part)
        try:
            users = c.execute("SELECT COUNT(*) FROM users WHERE status IN('owner','ok')").fetchone()[0]
            active = c.execute("SELECT COUNT(*) FROM watches WHERE paused=0").fetchone()[0]
        finally:
            c.close()
    except sqlite3.Error as e:
        log.error("Baza nusxasi buzuq, yangidan boshlayman: %s", e)
        part.unlink(missing_ok=True)
        return 0
    part.replace(path)
    log.info("Baza nusxadan tiklandi: %s ta foydalanuvchi, %s ta faol qidiruv", users, active)
    return message.message_id


class Keeper:
    """Baza o'zgarsa, qadalgan nusxani yangilaydi."""

    def __init__(self, bot: Bot, db: DB, owner: int, message_id: int):
        self.bot, self.db, self.owner, self.message_id = bot, db, owner, message_id
        self.saved = self._mark() if message_id else ""

    def _mark(self) -> str:
        rows = [tuple(r) for sql in WATCHED for r in self.db.c.execute(sql)]
        return hashlib.sha1(repr(rows).encode()).hexdigest()

    async def run(self) -> None:
        for n in count(1):
            await asyncio.sleep(10)
            await self.save(check=n % 60 == 0)

    async def save(self, check: bool = False) -> bool:
        """Nusxani yangilaydi (`check`: baza o'zgarmagan bo'lsa ham, xabar joyida turganini tekshiradi)."""
        mark = self._mark()
        if self.db.owner() != self.owner:
            return False
        copy = Path(self.db.path).with_name("nusxa.db")
        try:
            if mark == self.saved and not (check and not await self._in_place()):
                return True
            copy.unlink(missing_ok=True)
            self.db.c.execute("VACUUM INTO ?", (str(copy),))
            caption = t(self.db.lang(self.owner) or "uz", "backup", when=f"{config.now():%d.%m %H:%M}")
            await self._upload(BufferedInputFile(copy.read_bytes(), FILE), caption)
            self.saved = mark
            return True
        except (TelegramAPIError, sqlite3.Error, OSError) as e:    # keyingi aylanishda yana urinadi
            log.warning("Baza nusxasi saqlanmadi: %s", e)
            return False
        finally:
            copy.unlink(missing_ok=True)

    async def _in_place(self) -> bool:
        message = await pinned(self.bot, self.owner) if self.message_id else None
        return bool(message and message.message_id == self.message_id)

    async def _upload(self, file: BufferedInputFile, caption: str) -> None:
        if await self._in_place():
            try:
                await self.bot.edit_message_media(InputMediaDocument(media=file, caption=caption), chat_id=self.owner,
                                                  message_id=self.message_id)
                return
            except TelegramBadRequest as e:
                log.info("Nusxa xabari yangilanmadi, yangisi yuboriladi: %s", e)
        old = self.message_id
        message = await self.bot.send_document(self.owner, file, caption=caption, disable_notification=True)
        self.message_id = message.message_id
        await self.bot.pin_chat_message(self.owner, message.message_id, disable_notification=True)
        if await self._in_place():
            log.info("Baza nusxasi admin bilan suhbatga qadaldi")
        else:
            log.warning("Nusxa yuborildi, lekin Telegram uni qadalgan deb ko'rsatmayapti")
        if old:
            try:
                await self.bot.delete_message(self.owner, old)
            except TelegramAPIError:
                pass


async def move(bot: Bot, path: Path) -> str:
    """Kompyuterdagi bazani serverga ko'chirish: nusxa hali bo'lmasa, admin bilan suhbatga qadaydi."""
    if not path.exists():
        return "Kompyuterda baza yo'q, ko'chiradigan narsa ham yo'q."
    db = DB(path)
    owner = db.owner()
    if not owner:
        return "Bazada admin yo'q, ko'chirilmadi."
    try:
        if await pinned(bot, owner):
            return "Baza nusxasi Telegramda allaqachon bor, server o'shandan davom etadi."
        done = await Keeper(bot, db, owner, 0).save()
    except (TelegramAPIError, OSError) as e:
        return f"Baza ko'chirilmadi: {e}"
    if not done:
        return "Baza ko'chirilmadi (sababi yuqorida)."
    return (f"Baza ko'chirildi: {len(db.users('owner', 'ok'))} ta foydalanuvchi, {len(db.watches())} ta qidiruv va parol. "
            "Server yangilanganda o'shandan davom etadi.")
