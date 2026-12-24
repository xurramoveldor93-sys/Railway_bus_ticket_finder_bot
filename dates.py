"""Qo'lda yozilgan sana va oraliqni tushunish: "28.12", "28.12-05.01", "28-dekabrdan 5-yanvargacha", "28, 30 dekabr"."""
from __future__ import annotations

import re
from datetime import date, timedelta

from places import CYR

MONTHS = {"yan": 1, "jan": 1, "fev": 2, "feb": 2, "mar": 3, "apr": 4, "may": 5, "iyun": 6, "jun": 6, "iyul": 7, "jul": 7,
          "avg": 8, "aug": 8, "sen": 9, "sep": 9, "okt": 10, "oct": 10, "noy": 11, "nov": 11, "dek": 12, "dec": 12}
WORDS = {"bugun": 0, "segodnya": 0, "ertaga": 1, "ertanga": 1, "zavtra": 1, "indin": 2, "indinga": 2, "poslezavtra": 2}


class DateError(ValueError):
    """Sababi i18n.py dagi matn kaliti ko'rinishida."""

    def __init__(self, key: str, **values):
        super().__init__(key)
        self.key, self.values = key, values


def parse(text: str, today: date) -> list[date]:
    """Kunlar ro'yxati (tartiblangan). Tushunmasa yoki xato bo'lsa, DateError."""
    s = "".join(CYR.get(c, c) for c in text.lower())
    s = re.sub(r"[‘’ʻʼ`´']", "", s)
    s = re.sub(r"\s*[\u2010-\u2015\u2212\u2026]\s*|\s*\.{2,}\s*", "-", s)   # barcha turdagi chiziqlar
    iso = (r"(?<![\d.])(\d{4})([-./])(\d{1,2})\2(\d{1,2})\b", r"\4.\3.\1")       # 2026-12-28
    usual = (r"\b(\d{1,2})([-/])(\d{1,2})\2(\d{4})\b", r"\1.\3.\4")              # 28-12-2026, 28/12/2026
    for pattern, order in (iso, usual) if re.match(r"\s*\d{4}", s) else (usual, iso):
        s = re.sub(pattern, order, s)
    s = re.sub(r"(?<=\d)/(?=\d)", ".", s)
    if m := re.fullmatch(r"\s*(\d{1,2})-(\d{1,2})\s*", s):                       # 28-12 = 28-dekabr
        if int(m[1]) > int(m[2]) and int(m[2]) <= 12:
            s = f"{m[1]}.{m[2]}"
    is_range = bool(re.search(r"gacha|\bdo\b|\bto\b", s))
    s = re.sub(r"\bertagacha\b", "ertaga", re.sub(r"(?<=\d)(dan|gacha)\b", " ", s))   # 28dan 31gacha
    for word, shift in sorted(WORDS.items(), key=lambda x: -len(x[0])):
        d = today + timedelta(days=shift)
        s = re.sub(rf"\b{word}(dan|gacha)?\b", f" {d.day}.{d.month}.{d.year} ", s)
    names = "|".join(sorted(MONTHS, key=len, reverse=True))
    s = re.sub(rf"\s*-?\s*\b({names})[a-z]*(?:\s+(\d{{4}})\b)?",
               lambda m: f".{MONTHS[m[1]]}" + (f".{m[2]}" if m[2] else "") + " ", s)

    tokens, end, joined = [], 0, []
    for m in re.finditer(r"(\d{1,2})(?:\.(\d{1,2}))?(?:\.(\d{4}|\d{2}))?(?!\d)", s):
        joined.append("-" in s[end:m.start()])
        tokens.append([int(m[1]), int(m[2] or 0), int(m[3] or 0)])
        end = m.end()
    if not tokens:
        raise DateError("date_what")

    # oyi yozilmagan sonlar yonidagi sanadan oy oladi: "28-31.12", "28, 29, 30 dekabr", "28.12-31"
    for i in range(len(tokens) - 2, -1, -1):
        if not tokens[i][1] and tokens[i + 1][1]:
            tokens[i][1:] = tokens[i + 1][1:]
    for i in range(1, len(tokens)):
        if not tokens[i][1] and tokens[i - 1][1]:
            tokens[i][1:] = tokens[i - 1][1:]
    found = [_make(*t, today) for t in tokens]

    out: set[date] = set()
    for i, d in enumerate(found):
        if i and (joined[i] or (is_range and len(found) == 2)):
            start = found[i - 1]
            while d < start and not tokens[i][2]:       # 28.12-05.01: tugashi keyingi yilda
                d = _shift_year(d)
            if d < start:
                raise DateError("date_order")
            if (d - start).days > 366:
                raise DateError("date_long")
            out |= {start + timedelta(days=n) for n in range((d - start).days + 1)}
            found[i] = d
        else:
            out.add(d)
    return sorted(out)


def _shift_year(d: date) -> date:
    return date(d.year + 1, d.month, min(d.day, 28) if d.month == 2 else d.day)


def _make(day: int, month: int, year: int, today: date) -> date:
    year += 2000 if 0 < year < 100 else 0
    try:
        if year:
            return date(year, month, day)
        if month:
            d = date(today.year, month, day)
            return d if d >= today else _shift_year(d)
        d = today.replace(day=1)                        # faqat son: shu oy yoki undan keyingi eng yaqin kun
        for _ in range(12):
            try:
                if d.replace(day=day) >= today:
                    return d.replace(day=day)
            except ValueError:
                pass
            d = (d + timedelta(days=32)).replace(day=1)
        raise ValueError
    except ValueError:
        raise DateError("date_none", x=f"{day}" + (f".{month:02}" if month else "")) from None
