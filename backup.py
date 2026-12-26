"""Bazani yo'qotmaslik: qadalgan nusxa, har kungi to'liq nusxa, Excel jadval va fayldan tiklash.

Bepul serverda (masalan, Render) disk yo'q: server qayta yonsa, hamma fayl o'chadi. Shuning uchun bot bazani har
o'zgarganda admin bilan suhbatdagi qadalgan xabarga yuklaydi va yonganda undan tiklaydi. Bundan tashqari har kuni soat 9 da
alohida to'liq nusxa keladi: boshqa serverga o'tganda yoki xato bo'lganda shundan tiklanadi.
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import logging
import sqlite3
import time
from datetime import datetime
from itertools import count
from pathlib import Path

from aiohttp import ClientError
from aiogram import Bot
from aiogram.exceptions import (TelegramAPIError, TelegramBadRequest, TelegramConflictError, TelegramForbiddenError,
                                TelegramNetworkError, TelegramRetryAfter, TelegramServerError)
from aiogram.types import BufferedInputFile, InputMediaDocument, Message

import config
from i18n import LANGS, T, t
from storage import DB

log = logging.getLogger("nusxa")
FILE = "chipta_bot_baza.db"
# Shular o'zgarsa, yangi nusxa olinadi. Signal holati (seen) tez-tez almashadi, shuning uchun u kamroq yuklanadi.
WATCHED = ("SELECT id,name,status,lang,day_limit FROM users", "SELECT * FROM watches", "SELECT * FROM people", "SELECT * FROM meta",
           "SELECT * FROM accounts", "SELECT * FROM bookings", "SELECT * FROM opened")
# Jurnal har yozuvda emas, har 100 ta yangi yozuvda saqlanadi: server qayta yonsa, ko'pi bilan shuncha harakat yo'qoladi.
CALM = ("SELECT watch_id,mode,key,date,state,acked FROM seen", "SELECT id,answered FROM questions",
        "SELECT id,username,last FROM users", "SELECT COALESCE(MAX(id),0)/100 FROM events")
CALM_EVERY = 12         # har 10 soniyalik aylanishning nechtasida bir (2 daqiqa)
DAILY = 9               # to'liq nusxa har kuni shu soatda (Toshkent vaqti)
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
        self.saved = (self._mark(WATCHED), self._mark(CALM)) if message_id else ("", "")

    def _mark(self, queries: tuple[str, ...]) -> str:
        rows = [tuple(r) for sql in queries for r in self.db.c.execute(sql)]
        return hashlib.sha1(repr(rows).encode()).hexdigest()

    async def run(self) -> None:
        for n in count(1):
            await asyncio.sleep(10)
            await self.save(check=n % 60 == 0, everything=n % CALM_EVERY == 0)

    async def save(self, check: bool = False, everything: bool = True) -> bool:
        """Nusxani yangilaydi (`check`: baza o'zgarmagan bo'lsa ham, xabar joyida turganini tekshiradi)."""
        if self.db.owner() != self.owner:
            return False
        marks = (self._mark(WATCHED), self._mark(CALM))
        same = marks == self.saved if everything else marks[0] == self.saved[0]
        try:
            if same and not (check and not await self._in_place()):
                return True
            caption = t(self.db.lang(self.owner) or "uz", "backup", when=f"{config.now():%d.%m %H:%M}")
            await self._upload(BufferedInputFile(snapshot(self.db), FILE), caption)
            self.saved = marks
            return True
        except (TelegramAPIError, sqlite3.Error, OSError) as e:    # keyingi aylanishda yana urinadi
            log.warning("Baza nusxasi saqlanmadi: %s", e)
            return False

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
    return (f"Baza ko'chirildi: {len(db.users('owner', 'ok'))} ta foydalanuvchi, {len(db.watches())} ta qidiruv. "
            "Server yangilanganda o'shandan davom etadi.")


# ---------------------------------------------------------------- to'liq nusxa, Excel, fayldan tiklash

def snapshot(db: DB) -> bytes:
    """Bazaning butun nusxasi (bot ishlab turganda ham xavfsiz olinadi)."""
    copy = Path(db.path).with_name("nusxa.db")
    copy.unlink(missing_ok=True)
    try:
        db.c.execute("VACUUM INTO ?", (str(copy),))
        return copy.read_bytes()
    finally:
        copy.unlink(missing_ok=True)


async def send_dump(bot: Bot, db: DB, lang: str) -> None:
    when, day_ago = config.now(), time.time() - 86400
    text = t(lang, "dump", when=f"{when:%d.%m.%Y %H:%M}", n=db.count(), new=db.count("created>=?", day_ago),
             w=len(db.watches(active=True)), p=db.people_count(), e=db.events_total(), b=sum(db.bookings_count().values()))
    await bot.send_document(db.owner(), BufferedInputFile(snapshot(db), f"chipta_bot_baza_{when:%Y-%m-%d_%H-%M}.db"), caption=text)


async def daily(bot: Bot, db: DB) -> None:
    """Har kuni soat 9:00 da adminga to'liq nusxa va Excel jadval yuboradi."""
    when = config.now()
    if not db.meta("daily") and when.hour >= DAILY:              # birinchi marta: ertaga ertalabdan boshlanadi
        db.set_meta("daily", when.date().isoformat())
    while True:
        try:
            when = config.now()
            today, owner = when.date().isoformat(), db.owner()
            if owner and when.hour >= DAILY and db.meta("daily") != today:
                lang = db.lang(owner) or "uz"
                await send_dump(bot, db, lang)
                db.set_meta("daily", today)
                await bot.send_document(owner, BufferedInputFile(excel(db), f"chipta_bot_{today}.xlsx"),
                                        caption=t(lang, "excel", when=f"{when:%d.%m.%Y %H:%M}"), disable_notification=True)
                log.info("Kunlik nusxa yuborildi")
        except Exception as e:                                   # internet uzilgan bo'lsa, keyingi daqiqada yana urinadi
            log.warning("Kunlik nusxa yuborilmadi: %r", e)
        await asyncio.sleep(30)


STATES = {"owner": "admin", "ok": "faol", "no": "bloklangan", "": "kirmagan"}
BOOKED = {"held": "to'lov kutilmoqda", "paid": "to'langan", "ended": "to'lanmagan"}
# Excel ustunlari o'zbekcha: fayl admin uchun. Jurnaldagi harakat nomlari ham shu yerda.
EVENTS = {"join": "botga qo'shildi", "lang": "tilni tanladi", "menu": "menyu", "tap": "tugmani bosdi", "text": "yozdi",
          "watch_full": "kunlik cheklovga yetdi", "book": "bron boshlandi", "booked": "joy band qilindi", "book_fail": "bron bo'lmadi",
          "paid": "chipta to'landi", "unpaid": "bron to'lanmadi", "limit": "cheklovi o'zgartirildi", "desk": "bron hisobi",
          "watch_add": "qidiruv ochdi", "watch_del": "qidiruvni o'chirdi",
          "watch_pause": "qidiruvni to'xtatdi", "watch_resume": "qidiruvni davom ettirdi", "watch_days": "kunlarni o'zgartirdi",
          "watch_filter": "filtrni o'zgartirdi", "watch_end": "qidiruv muddati tugadi", "check": "hozir tekshirdi", "signal": "signal oldi",
          "remind": "eslatma oldi", "seen": "«Ko'rdim» ni bosdi", "got": "«Chipta oldim» ni bosdi", "person_add": "yo'lovchi qo'shdi",
          "person_edit": "yo'lovchini o'zgartirdi", "person_del": "yo'lovchini o'chirdi", "copy": "yo'lovchi ma'lumotini nusxaladi",
          "ask": "adminga yozdi", "answer": "admin javob berdi", "block": "bloklandi", "unblock": "blokdan chiqarildi",
          "left": "botni to'xtatdi"}


def _moment(ts):
    return datetime.fromtimestamp(ts, config.TZ).replace(tzinfo=None, microsecond=0) if ts and ts > 0 else None


def _safe(line: list) -> list:
    """ "=" bilan boshlangan ism formulaga aylanib ketmasin."""
    return [f"'{x}" if isinstance(x, str) and x.startswith(("=", "+", "-", "@")) and not x[1:2].isdigit() else x for x in line]


def _daily(db: DB) -> tuple[list[str], list[list]]:
    """Kunlik statistika: har bir kun bitta qator, har bir harakat bitta ustun."""
    kinds = [k for k in EVENTS if k not in ("menu", "tap", "text")]
    table: dict[str, dict[str, int]] = {}
    for r in db.days(400):
        table.setdefault(r["day"], {})[r["kind"]] = r["n"]
    return ["Kun", *(EVENTS[k][:1].upper() + EVENTS[k][1:] for k in kinds)], [[day, *(row.get(k, 0) for k in kinds)] for day, row in table.items()]


def excel(db: DB) -> bytes:
    """Foydalanuvchilar, yo'lovchilar (ism va telefon), qidiruvlar, bronlar va kunlik statistika. Hujjat raqami va JSHSHIR bu yerga CHIQMAYDI."""
    from openpyxl import Workbook                                # faqat kerak bo'lganda yuklanadi: xotira tejaladi
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    import texts

    people = {u["id"]: u for u in db.c.execute("SELECT * FROM users").fetchall()}
    name = lambda uid: (people[uid]["name"] or "") if uid in people else ""
    transport = {"train": "poyezd", "bus": "avtobus"}
    profiles = dict(db.c.execute("SELECT user_id, COUNT(*) FROM people GROUP BY user_id").fetchall())
    did: dict[int, dict[str, int]] = {}
    for uid, kind, n in db.c.execute("SELECT user_id, kind, COUNT(*) FROM events GROUP BY user_id, kind"):
        did.setdefault(uid, {})[kind] = n
    watches = db.watches()
    created = {r["id"]: r["created"] for r in db.c.execute("SELECT id, created FROM watches").fetchall()}
    count = lambda uid, kind: did.get(uid, {}).get(kind, 0)

    sheets = {
        "Foydalanuvchilar": (["ID", "Ism", "Username", "Til", "Holati", "Qo'shilgan", "Oxirgi faollik", "Qidiruvlar", "Profillar",
                              "Ochgan qidiruvlari", "Olgan signallari", "«Chipta oldim»", "Tekshiruvlar", "Savollar", "Telefon (profildan)"],
                             [[u["id"], u["name"], u["username"] and "@" + u["username"], u["lang"], STATES.get(u["status"], u["status"]),
                               _moment(u["created"]), _moment(u["last"]), sum(w.user_id == u["id"] for w in watches), profiles.get(u["id"], 0),
                               count(u["id"], "watch_add"), count(u["id"], "signal"), count(u["id"], "got"), count(u["id"], "check"),
                               count(u["id"], "ask"), ", ".join(dict.fromkeys(p.phone for p in db.people(u["id"])))] for u in people.values()]),
        "Qidiruvlar": (["№", "Foydalanuvchi ID", "Ism", "Yo'nalish", "Transport", "Kunlar", "Vagon", "Joy", "Nechta joy", "Holati", "Ochilgan"],
                       [[w.id, w.user_id, name(w.user_id), texts.route(w), ", ".join(transport[m] for m in w.modes), texts.days(w.dates),
                         ", ".join(w.classes) or "farqi yo'q", ", ".join(texts.berth(b, "uz") for b in w.berths) or "farqi yo'q", w.need,
                         "to'xtatilgan" if w.paused else "faol", _moment(created.get(w.id))] for w in watches]),
        "Yo'lovchilar": (["Foydalanuvchi ID", "Kim kiritgan", "Yo'lovchi", "Telefon", "Tug'ilgan yili", "Talaba"],
                         [[u, name(u), p.full, p.phone, p.born.year, "ha" if p.discount else "yo'q"] for u in people for p in db.people(u)]),
        "Bronlar": (["№", "Foydalanuvchi ID", "Ism", "Reys", "Joy", "Narxi, so'm", "Holati", "Band qilingan"],
                    [[b["id"], b["user_id"], name(b["user_id"]), b["title"], b["seat"], b["amount"], BOOKED.get(b["state"], b["state"]),
                      _moment(b["created"])] for b in db.c.execute("SELECT * FROM bookings ORDER BY id").fetchall()]),
        "Kunlik statistika": _daily(db),
    }
    book = Workbook()
    book.remove(book.active)
    for title, (head, lines) in sheets.items():
        sheet = book.create_sheet(title)
        sheet.append(head)
        for line in lines:
            sheet.append(_safe(line))
        for i, title_cell in enumerate(sheet[1], 1):
            title_cell.font, title_cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F6FB2")
            title_cell.alignment = Alignment(vertical="center", wrap_text=True)
            widest = max([len(str(head[i - 1]))] + [16 if isinstance(line[i - 1], datetime) else len(str(line[i - 1] or "")) for line in lines[:300]])
            sheet.column_dimensions[get_column_letter(i)].width = min(48, max(9, widest + 2))
        for row in sheet.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, datetime):
                    cell.number_format = "dd.mm.yyyy hh:mm"
        sheet.freeze_panes, sheet.auto_filter.ref = "A2", sheet.dimensions
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


JOURNAL_ROWS = 20_000


def journal(db: DB) -> bytes:
    """Jurnal Excel faylida: kim (ismi, username, telefoni), qachon, nima qildi (oxirgi 20 000 yozuv) va kunlik statistika.
    Yozuvlar ko'p bo'lishi mumkin, shuning uchun fayl qatorma-qator yoziladi: server xotirasi to'lib qolmaydi."""
    from openpyxl import Workbook
    from openpyxl.cell import WriteOnlyCell
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter

    names = {u["id"]: (u["name"] or "", u["username"] or "") for u in db.c.execute("SELECT id, name, username FROM users")}
    phones: dict[int, str] = {}

    def phone(uid: int) -> str:
        """Shu odam yo'lovchi profillarida kiritgan telefon(lar). Telegram odamning o'z raqamini botga bermaydi."""
        if uid not in phones:
            phones[uid] = ", ".join(dict.fromkeys(p.phone for p in db.people(uid) if p.phone))
        return phones[uid]

    book = Workbook(write_only=True)

    def sheet(title: str, head: list[str], widths: list[int]):
        s = book.create_sheet(title)
        for i, width in enumerate(widths):
            s.column_dimensions[get_column_letter(i + 1)].width = width
        s.freeze_panes = "A2"
        cells = []
        for x in head:
            cell = WriteOnlyCell(s, value=x)
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F6FB2")
            cells.append(cell)
        s.append(cells)
        return s

    log_sheet = sheet("Jurnal", ["Vaqt", "Foydalanuvchi ID", "Ism", "Username", "Telefon (profildan)", "Harakat", "Tafsilot"], [18, 16, 26, 18, 22, 30, 70])
    for e in db.c.execute("SELECT * FROM events ORDER BY id DESC LIMIT ?", (JOURNAL_ROWS,)):
        who, username = names.get(e["user_id"], ("", ""))
        detail = e["detail"] or ""
        if e["kind"] == "menu":
            detail = t("uz", detail) if detail in T else detail
        elif e["kind"] in ("lang", "join"):
            detail = LANGS.get(detail, detail)
        cell = WriteOnlyCell(log_sheet, value=_moment(e["at"]))
        cell.number_format = "dd.mm.yyyy hh:mm:ss"
        log_sheet.append([cell, *_safe([e["user_id"], who, username and "@" + username, phone(e["user_id"]), EVENTS.get(e["kind"], e["kind"]), detail])])
    head, lines = _daily(db)
    day_sheet = sheet("Kunlik statistika", head, [12] + [16] * (len(head) - 1))
    for line in lines:
        day_sheet.append(line)
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def inbox(db: DB) -> Path:
    """Admin yuborgan baza fayli tasdiqlanguncha shu yerda turadi."""
    return Path(db.path).with_name("yuklangan.db")


def look(path: Path, vault) -> dict | None:
    """Fayl chindan shu botning bazasimi va ichida nima bor. None: yaramaydi."""
    if not path.exists():
        return None
    try:
        c = sqlite3.connect(path)
        try:
            if c.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                return None
            tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"users", "watches", "meta"} <= tables:
                return None
            number = lambda sql: c.execute(sql).fetchone()[0] or 0
            columns = {r[1] for r in c.execute("PRAGMA table_info(users)")}
            secrets = [r[0] for r in c.execute("SELECT data FROM people")] if "people" in tables else []
            return {"users": number("SELECT COUNT(*) FROM users WHERE status IN('owner','ok')"),
                    "watches": number("SELECT COUNT(*) FROM watches"),
                    "last": number(f"SELECT MAX({'MAX(created, last)' if 'last' in columns else 'created'}) FROM users"),
                    "people": len(secrets), "open": sum(vault.unseal(x) is not None for x in secrets)}
        finally:
            c.close()
    except sqlite3.Error as e:
        log.warning("Yuborilgan baza o'qilmadi: %s", e)
        return None


def replace(db: DB, path: Path, admin) -> None:
    """Ishlab turgan bazaning ichini fayldagisi bilan almashtiradi. Admin o'zgarmaydi: tiklayotgan odam admin bo'lib qoladi."""
    source = sqlite3.connect(path)
    try:
        source.backup(db.c)
    finally:
        source.close()
    db.prepare()
    db.c.execute("UPDATE users SET status='ok' WHERE status='owner' AND id<>?", (admin.id,))
    db.set_user(admin.id, admin.full_name, "owner")
