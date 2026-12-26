"""Sozlamalar. Hammasi .env faylidan (yoki muhit o'zgaruvchilaridan) o'qiladi."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV_FILE = HERE / ".env"
TZ = timezone(timedelta(hours=5), "Toshkent")  # O'zbekistonda yozgi vaqt yo'q


def now() -> datetime:
    """Toshkent vaqti (saytlar ham shu vaqtni ko'rsatadi)."""
    return datetime.now(TZ).replace(tzinfo=None)


def read_env() -> None:
    if not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text("utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def save_env(key: str, value: str) -> None:
    lines = ENV_FILE.read_text("utf-8-sig").splitlines() if ENV_FILE.exists() else []
    lines = [x for x in lines if not x.strip().startswith(f"{key}=")]
    ENV_FILE.write_text("\n".join([*lines, f"{key}={value}"]) + "\n", "utf-8")
    os.environ[key] = value


def _yes(key: str) -> bool:
    return os.environ.get(key, "").strip().lower() in ("1", "true", "yes", "ha")


def _login(prefix: str) -> tuple[str, str] | None:
    """Avto-bron hisobi: AVTO_LOGIN/AVTO_PAROL yoki ikkala sayt uchun umumiy BRON_LOGIN/BRON_PAROL."""
    env = os.environ.get
    login = env(f"{prefix}_LOGIN") or env("BRON_LOGIN") or ""
    password = env(f"{prefix}_PAROL") or env("BRON_PAROL") or ""
    return (login.strip(), password) if login.strip() and password else None


def _num(key: str, default: float) -> float:
    try:
        return float(os.environ.get(key) or default)
    except ValueError:
        return default


@dataclass
class Config:
    token: str = field(repr=False)      # maxfiy qiymatlar jurnalga tushmasin
    owner_id: int
    data_dir: Path
    browser: str        # auto | msedge | chrome | chromium
    bus_every: float    # avtobus ro'yxati necha soniyada bir tekshiriladi
    hot_every: float    # kimdir to'lov qilayotgan reysning joylar xaritasi
    rail_every: float   # poyezdlar necha soniyada bir tekshiriladi
    gap: float          # bitta saytga ketma-ket ikki so'rov orasi
    remind: float       # javob bermasangiz, eslatma necha soniyadan keyin
    warn_after: float   # sayt necha soniya ishlamasa, ogohlantirish yuboriladi
    avto_url: str
    rail_url: str
    telegram_api: str
    light: bool         # kichik server: brauzer kamroq xotira oladi, sahifalar bittadan ochiladi
    port: int           # server port kutsa (0 = kerak emas)
    backup: bool        # baza nusxasi admin bilan suhbatda saqlansinmi (diski yo'q server uchun)
    memory: int         # serverdagi xotira chegarasi, MB (tizim o'zi aytmasa, shu olinadi)
    window: bool        # brauzer oynasi ko'rinib tursin (faqat kompyuterda sinash uchun)
    key: str = field(repr=False)                               # yo'lovchi ma'lumoti kaliti (bo'sh bo'lsa, token ishlatiladi)
    logins: dict[str, tuple[str, str]] = field(repr=False)     # avto-bron hisoblari: {"bus"|"train": (login, parol)}
    # Poyezd saytiga bot hisob bilan kirsinmi. Sayt kirishda botni robot deb topib, rad etgan (25.12.2026): temir yo'lning ruxsatisiz yoqilmaydi
    rail_desk: bool = True
    # Google OAuth sozlamalari
    google_client_id: str = ""
    google_client_secret: str = ""
    oauth_callback_url: str = ""

    @property
    def desks(self) -> tuple[str, ...]:
        """Avto-bron qaysi saytlarda bo'lishi mumkin."""
        return ("train", "bus") if self.rail_desk else ("bus",)

    @classmethod
    def load(cls) -> "Config":
        read_env()
        env = os.environ.get
        data = Path(env("DATA_DIR") or HERE / "data")
        data.mkdir(parents=True, exist_ok=True)
        return cls(
            token=env("BOT_TOKEN", "").strip(),
            owner_id=int(_num("OWNER_ID", 0)),
            data_dir=data,
            browser=(env("BROWSER_NAME") or "auto").lower(),
            # Pastki chegaralar ataylab qo'yilgan: juda tez so'rasangiz, sayt IP'ingizni bloklaydi.
            bus_every=max(_num("BUS_EVERY", 45), _num("MIN_EVERY", 30)),
            hot_every=max(_num("HOT_EVERY", 20), _num("MIN_EVERY", 15)),
            rail_every=max(_num("RAIL_EVERY", 60), _num("MIN_EVERY", 45)),
            gap=_num("GAP", 4),
            remind=_num("REMIND", 60),
            warn_after=_num("WARN_AFTER", 600),
            avto_url=(env("AVTO_URL") or "https://avtoticket.uz").rstrip("/"),
            rail_url=(env("RAIL_URL") or "https://eticket.uzrailpass.uz").rstrip("/"),
            telegram_api=env("TELEGRAM_API", ""),
            light=_yes("LIGHT"),
            port=int(_num("PORT", 0)),
            backup=_yes("BACKUP"),
            memory=int(_num("MEMORY_MB", 512)),
            window=_yes("OYNA"),
            key=env("KALIT", "").strip(),
            logins={mode: pair for mode, prefix in (("bus", "AVTO"), ("train", "POYEZD")) if (pair := _login(prefix))},
            rail_desk=_yes("POYEZD_BRON"),
            google_client_id=env("GOOGLE_CLIENT_ID", "").strip(),
            google_client_secret=env("GOOGLE_CLIENT_SECRET", "").strip(),
            oauth_callback_url=env("OAUTH_CALLBACK_URL", "").strip(),
        )
