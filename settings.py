"""Admin bot ichidan o'zi belgilaydigan cheklovlar: bir odam bir kunda nechta qidiruv ochadi va har birida necha kun.

Bot hammaga bepul. Cheklov faqat tezlik uchun: har bir yo'nalish va kun saytga alohida so'rov, ular ko'paysa, navbat uzayadi.
Kunlik hisob har kuni yarim tunda (Toshkent vaqti) noldan boshlanadi. 0 = cheklov yo'q.
"""
from __future__ import annotations

import json

ADVICE = {"daily": 5, "days": 7}
STEPS = {"daily": (3, 5, 10, 20, 50, 0), "days": (1, 3, 7, 14, 31)}      # tugma bosilganda navbatdagisi (0 = cheksiz)
PERSONAL = (-1, 10, 20, 50, 0)                                           # bitta odamga alohida: -1 = hamma qatori


def after(steps: tuple, value: int) -> int:
    """Ro'yxatdagi navbatdagi qiymat (oxirgisidan keyin yana birinchisi)."""
    return steps[(steps.index(value) + 1) % len(steps)] if value in steps else steps[0]


class Settings:
    def __init__(self, db):
        self.db = db
        self.load()

    def load(self) -> None:
        self.data = dict(ADVICE)
        try:
            saved = json.loads(self.db.meta("settings") or "{}")
        except ValueError:
            saved = {}
        for key in ADVICE:                       # eski versiyadagi narx, karta va pullik xizmatlar endi o'qilmaydi
            if isinstance(saved.get(key), int) and saved[key] in STEPS[key]:
                self.data[key] = saved[key]

    def save(self) -> None:
        self.db.set_meta("settings", json.dumps(self.data, ensure_ascii=False))

    def __getitem__(self, key: str):
        return self.data[key]

    def step(self, key: str) -> None:
        self.data[key] = after(STEPS[key], self.data[key])
        self.save()

    def advise(self) -> None:
        self.data = dict(ADVICE)
        self.save()
