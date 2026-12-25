"""Admin bot ichidan o'zi belgilaydigan sozlamalar: narxlar, karta, qaysi xizmat bepul, qaysi biri pullik.

Boshlang'ich qiymatlar tavsiya: xabar berish bepul (odam botni sinab ko'radi), vaqtni tejaydigan avto-bron esa pullik.
"""
from __future__ import annotations

import copy
import json

SERVICES = ("tell", "berths", "held", "fast", "auto", "student")     # nomlari i18n_pro.py da: sv_tell, sv_berths, ...
ADVICE = {
    "free": {"tell": True, "berths": True, "held": True, "fast": False, "auto": False, "student": False},
    "watches": 3,                                            # bepul foydalanuvchi bir vaqtda nechta qidiruv ochadi
    "days": 7,                                               # va har birida ko'pi bilan necha kun
    "prices": {"7": 15000, "30": 39000, "90": 89000, "365": 249000},      # Pro muddati (kun) -> so'm, 0 = sotilmaydi
    "card": "",
    "holder": "",
}
STEPS = {"watches": (1, 2, 3, 5, 10, 15), "days": (1, 3, 7, 14, 31)}      # tugma bosilganda navbatdagisi


class Settings:
    def __init__(self, db):
        self.db = db
        self.load()

    def load(self) -> None:
        self.data = copy.deepcopy(ADVICE)
        try:
            saved = json.loads(self.db.meta("settings") or "{}")
        except ValueError:
            saved = {}
        for key, value in saved.items():
            if isinstance(value, dict) and isinstance(self.data.get(key), dict):
                self.data[key].update(value)
            elif key in self.data:
                self.data[key] = value

    def save(self) -> None:
        self.db.set_meta("settings", json.dumps(self.data, ensure_ascii=False))

    def set(self, key: str, value) -> None:
        self.data[key] = value
        self.save()

    def __getitem__(self, key: str):
        return self.data[key]

    # --- xizmatlar
    def free(self, service: str) -> bool:
        return bool(self.data["free"].get(service))

    def switch(self, service: str) -> None:
        self.data["free"][service] = not self.free(service)
        self.save()

    def step(self, key: str) -> None:
        """Bepul cheklovni navbatdagi qiymatga o'tkazadi: 1 → 2 → 3 → ... → 1."""
        steps = STEPS[key]
        self.set(key, next((x for x in steps if x > self.data[key]), steps[0]))

    def advise(self) -> None:
        """Xizmatlar va cheklovlarni tavsiya holatiga qaytaradi (narx va kartaga tegmaydi)."""
        for key in ("free", "watches", "days"):
            self.data[key] = copy.deepcopy(ADVICE[key])
        self.save()

    # --- narxlar
    def plans(self) -> list[tuple[int, int]]:
        """Sotuvdagi tariflar: [(kun, so'm)]."""
        return sorted((int(d), int(p)) for d, p in self.data["prices"].items() if p)

    def set_price(self, days: int, price: int) -> None:
        self.data["prices"][str(days)] = price
        self.save()
