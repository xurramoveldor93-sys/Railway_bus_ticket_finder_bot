"""Yo'lovchi profillari: kiritilgan ma'lumotni tekshirish va shifrlash.

Pasport, JSHSHIR va temir yo'l hisobining paroli bazada ochiq turmaydi: hammasi shifrlanadi, kalit esa faqat server
sozlamasida bo'ladi. Shuning uchun baza nusxasi begona qo'lga tushsa ham, ma'lumot o'qilmaydi.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
from dataclasses import asdict, dataclass, fields
from datetime import date

from cryptography.fernet import Fernet, InvalidToken, MultiFernet

ADULT = 10              # shundan kichik bolaning chiptasi saytda boshqacha olinadi
APOSTROPHES = str.maketrans({c: "'" for c in "‘’ʻʼ`´′"})


class FieldError(ValueError):
    """Sababi i18n_pro.py dagi matn kaliti ko'rinishida."""

    def __init__(self, key: str, **values):
        super().__init__(key)
        self.key, self.values = key, values


@dataclass
class Person:
    last: str = ""
    first: str = ""
    mid: str = ""           # sharifi (bo'lmasligi mumkin)
    birth: str = ""         # 1999-06-15
    sex: str = ""           # M | F
    kind: str = "pass"      # pass (biometrik pasport) | id (ID-karta)
    doc: str = ""           # AB1234567
    phone: str = ""         # +998901234567
    student: bool = False
    pinfl: str = ""         # JSHSHIR, faqat talaba chegirmasi uchun
    id: int = 0

    @property
    def full(self) -> str:
        return " ".join(x for x in (self.last, self.first, self.mid) if x)

    @property
    def short(self) -> str:
        """Tugma va ro'yxat uchun: 'KARIMOV A.'"""
        return f"{self.last} {self.first[:1]}.".strip()

    @property
    def born(self) -> date:
        return date.fromisoformat(self.birth)

    @property
    def discount(self) -> bool:
        return self.student and bool(self.pinfl)


def masked(value: str, tail: int = 4) -> str:
    """'AB1234567' -> 'AB•••4567': ekranda to'liq ko'rinib turmaydi."""
    head = value[:2] if value[:2].isalpha() else ""
    return f"{head}•••{value[-tail:]}" if value else ""


# ---------------------------------------------------------------- shifrlash

class Vault:
    """Kalit sifatida KALIT, u bo'lmasa bot tokeni ishlatiladi. Bir nechta berilsa, yangi yozuv birinchisi bilan shifrlanadi,
    eskilari esa qolganlari bilan ham ochiladi: KALIT keyinroq qo'yilsa ham, oldingi profillar yo'qolmaydi."""

    def __init__(self, *secrets: str):
        boxes = [Fernet(self._key(x)) for x in dict.fromkeys(secrets) if x]
        self.main, self.box = boxes[0], MultiFernet(boxes)

    @staticmethod
    def _key(secret: str) -> bytes:
        key = hashlib.scrypt(secret.encode(), salt=b"chipta-kuzatuvchi-bot", n=2 ** 14, r=8, p=1, dklen=32)
        return base64.urlsafe_b64encode(key)

    def seal(self, data: dict) -> str:
        return self.box.encrypt(json.dumps(data, ensure_ascii=False).encode()).decode()

    def unseal(self, text: str) -> dict | None:
        """None: kalit almashgan yoki yozuv buzilgan."""
        try:
            return json.loads(self.box.decrypt(text.encode()))
        except (InvalidToken, ValueError):
            return None

    def renew(self, text: str) -> str:
        """Eski kalit bilan yozilgan bo'lsa, asosiysi bilan qayta shifrlaydi. Ochib bo'lmaydigan yozuvga tegmaydi."""
        try:
            self.main.decrypt(text.encode())
            return text
        except InvalidToken:
            pass
        try:
            return self.box.rotate(text.encode()).decode()
        except InvalidToken:
            return text

    def lock(self, person: Person) -> str:
        return self.seal({k: v for k, v in asdict(person).items() if k != "id"})

    def open(self, text: str, pid: int = 0) -> Person | None:
        data = self.unseal(text)
        if data is None:
            return None
        known = {f.name for f in fields(Person)}
        return Person(**{k: v for k, v in data.items() if k in known and k != "id"}, id=pid)


# ---------------------------------------------------------------- tekshirish: to'g'ri qiymat yoki FieldError

def name(text: str) -> str:
    value = re.sub(r"\s+", " ", text.translate(APOSTROPHES)).strip().upper()
    if re.search(r"[А-ЯЁЎҚҒҲ]", value):
        raise FieldError("pe_latin")
    if not re.fullmatch(r"[A-Z][A-Z' \-]{1,39}", value):
        raise FieldError("pe_name")
    return value


def birth(text: str, today: date) -> str:
    m = re.fullmatch(r"\s*(\d{1,2})[.\-/ ](\d{1,2})[.\-/ ](\d{4})\s*", text) or re.fullmatch(r"\s*(\d{2})(\d{2})(\d{4})\s*", text)
    try:
        d = date(int(m[3]), int(m[2]), int(m[1])) if m else None
    except ValueError:
        d = None
    if d is None or d >= today or d.year < 1910:
        raise FieldError("pe_birth")
    if age(d, today) < ADULT:
        raise FieldError("pe_child", n=ADULT)
    return d.isoformat()


def age(born: date, today: date) -> int:
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


def doc(text: str) -> str:
    value = re.sub(r"[\s\-№]", "", text).upper()
    if re.search(r"[А-ЯЁ]", value):
        raise FieldError("pe_latin")
    if not re.fullmatch(r"[A-Z]{2}\d{7}", value):
        raise FieldError("pe_doc")
    return value


def phone(text: str) -> str:
    digits = re.sub(r"\D", "", text)
    if len(digits) == 9:
        digits = "998" + digits
    if not 11 <= len(digits) <= 15 or (digits.startswith("998") and len(digits) != 12):
        raise FieldError("pe_phone")
    return "+" + digits


def pinfl(text: str) -> str:
    digits = re.sub(r"[\s\-]", "", text)
    if not re.fullmatch(r"\d{14}", digits):
        raise FieldError("pe_pinfl")
    return digits


def pinfl_fits(value: str, person: Person) -> bool:
    """JSHSHIR ichida tug'ilgan sana va jins bor: 1-raqam asr va jins, keyingi oltitasi KKOOYY. Bitta raqam xato yozilsa, bilinadi."""
    if not (person.birth and person.sex):
        return True
    return value[1:7] == f"{person.born:%d%m%y}" and (int(value[0]) % 2 == 1) == (person.sex == "M")


CHECKS = {"last": name, "first": name, "mid": name, "doc": doc, "phone": phone, "pinfl": pinfl}


def check(field: str, text: str, today: date) -> str:
    return birth(text, today) if field == "birth" else CHECKS[field](text)
