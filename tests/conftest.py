"""Butun bot (haqiqiy brauzeri bilan) soxta Telegram va soxta saytlar ustida ishga tushadi."""
from __future__ import annotations

import asyncio
import logging
import os
import signal
import sys
import time
from datetime import timedelta
from pathlib import Path

import pytest
import pytest_asyncio
from aiohttp import web

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from soxta import Sites, Telegram                         # noqa: E402

ADMIN, ALI, VALI = 100, 200, 300
FAST = {"BOT_TOKEN": "1:" + "A" * 35, "OWNER_ID": str(ADMIN), "MIN_EVERY": "1", "BUS_EVERY": "1", "HOT_EVERY": "1", "RAIL_EVERY": "1",
        "GAP": "0.1", "LIGHT": "", "BACKUP": "1", "PORT": "", "KALIT": "", "BROWSER_NAME": os.environ.get("BROWSER_NAME", "chrome")}


async def serve(app) -> tuple[web.AppRunner, str]:
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    return runner, f"http://127.0.0.1:{site._server.sockets[0].getsockname()[1]}"


class World:
    """Bitta sinov dunyosi: soxta serverlar, ishlab turgan bot va uning bazasi."""

    def __init__(self, folder: Path):
        self.folder, self.tg, self.sites = folder, Telegram(), Sites()
        self.runners, self.task, self.extra, self.db = [], None, {}, None

    async def open(self) -> None:
        for name, app in (("TELEGRAM_API", self.tg.app()), ("SITE", self.sites.app())):
            runner, url = await serve(app)
            self.runners.append(runner)
            os.environ[name] = url
        os.environ["AVTO_URL"] = os.environ["RAIL_URL"] = os.environ["SITE"]

    async def start(self, fresh: bool = False, **env) -> None:
        """Botni yoqadi. `fresh`: serverning diski o'chgan (Render qayta yongandagidek)."""
        import admin
        import bot
        import pay
        import profiles
        import support
        for module in (support, pay, profiles, admin, bot):
            module.router._parent_router = None           # bitta dasturda ikkinchi marta yoqish uchun
        if fresh:
            for f in (self.folder / "data").glob("bot.db*"):
                f.unlink()
        os.environ.update(FAST | {"DATA_DIR": str(self.folder / "data")} | self.extra | env)
        before = len(self.tg.calls)
        self.task = asyncio.create_task(bot.main())
        for _ in range(400):
            await asyncio.sleep(0.05)
            if self.task.done():
                self.task.result()
            if any(m == "setMyCommands" for m, _ in self.tg.calls[before:]):
                break
        await asyncio.sleep(0.3)
        from config import Config
        from people import Vault
        from storage import DB
        cfg = Config.load()
        self.db = DB(self.folder / "data" / "bot.db", Vault(cfg.key, cfg.token))

    async def stop(self) -> None:
        """Server botni to'xtatgandagidek (SIGTERM): oxirgi nusxa saqlanib, hammasi tinch yopilishi kerak."""
        if self.task:
            if self.db:
                self.db.c.close()
            if not self.task.done():
                os.kill(os.getpid(), signal.SIGTERM)
            await asyncio.wait_for(asyncio.gather(self.task, return_exceptions=True), 30)
            self.task = None

    async def close(self) -> None:
        await self.stop()
        for r in self.runners:
            await r.cleanup()

    # --- tez-tez kerak bo'ladigan yo'llar
    async def enter(self, uid: int, lang: str = "O'zbekcha") -> None:
        n = await self.tg.say(uid, "/start")
        await self.tg.see(uid, "Choose your language", after=n)
        await self.tg.press(uid, lang)
        await self.tg.see(uid, "Nimada borasiz?", after=n)

    def member(self, uid: int, lang: str = "uz") -> None:
        """Tilni tanlab bo'lgan foydalanuvchi: suhbatsiz, to'g'ridan-to'g'ri bazada (ko'p odam kerak bo'lgan sinovlar uchun)."""
        self.db.set_lang(uid, f"Odam{uid}", lang)
        self.db.set_user(uid, f"Odam{uid}", "ok")

    async def until(self, check, what: str, timeout: float = 20):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if got := check():
                return got
            await asyncio.sleep(0.05)
        raise AssertionError(f"kutilgan narsa bo'lmadi: {what}")


@pytest_asyncio.fixture
async def world(tmp_path):
    (tmp_path / "data").mkdir()
    w = World(tmp_path)
    await w.open()
    yield w
    await w.close()


@pytest.fixture
def day():
    """Ertaga yoki undan keyingi kun (ISO)."""
    from config import now
    return lambda n=1: (now().date() + timedelta(days=n)).isoformat()


logging.getLogger("aiogram").setLevel(logging.WARNING)
