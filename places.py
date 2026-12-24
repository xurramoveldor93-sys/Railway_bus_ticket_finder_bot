"""Shahar va bekatlar: poyezd va avtobus kodlari (saytlardan 2026-12-24 da olingan)."""
from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import get_close_matches

# nomi | poyezd kodi | avtobus kodi | boshqa nomlari
_RAW = """
Toshkent|2900000|1726|Ташкент,Tashkent
Samarqand|2900700|1718|Самарканд,Samarkand
Buxoro|2900800|1706|Бухара,Bukhara
Xiva|2900172|1733226|Хива,Khiva
Urganch|2900790|1733217|Ургенч,Urgench
Nukus|2900970|1735225|Нукус
Navoiy|2900930|1712|Навои,Navoi
Qarshi|2900750|1710224|Карши,Karshi
Jizzax|2900720|1708|Джизак,Jizzakh
Termiz|2900255|1722401|Термез,Termez
Guliston|2900850|1724226822|Гулистан
Angren|2900679|1727407|Ангрен
Shahrisabz|2900796|1710245|Шахрисабз,Shaxrisabz
To'rtko'l|2900103|1735233|Турткуль,Turtkul
Uchquduq|2900105|1712248|Учкудук
Kattaqo'rg'on|2900260|1718215|Каттакурган
Juma|2900806|1718227501|Джума
Ziyovuddin|2900814|1718230551|Зиадин
Qorako'l|2900829|1706230|Каракуль
Shovot|2900844|1733230551|Шават
Hazorasp|2900845|1733220|Хазарасп
Dehqonobod|2900855|1710212|Дехканабад
Jarqo'rg'on|2900862|1722212|Джаркурган
Qumqo'rg'on|2900864|1714212855|Кумкурган
Sho'rchi|2900866|1722226872|Шурчи
Darband|2900871|1733212827|Дербент
Denov|2900780|1722210|Денау,Denau
Sariosiyo|2900868|1710232579|Сариасия
Toshkent Shimoliy|2900001||Ташкент Северный
Toshkent Janubiy|2900002||Ташкент Южный
Andijon|2900680||Андижан,Andijan
Namangan|2900940||Наманган
Qo'qon|2900880||Коканд,Kokand
Marg'ilon|2900920||Маргилан,Farg'ona,Фергана
Pop|2900693||Пап
Asaka|2900697||Асака
Miskin|2900104||Мискин
Qo'ng'irot|2900885||Кунград
Taxiatosh|2900958||Тахиаташ
Boysun|2900872||Байсун
Olot|2900831||Алат
Toshguzar|2900851||Ташгузар
Qoraqalpog'iston|2900879||Каракалпакстан
Maroqand|2900784||Мароканд
Qorao'zak|2902205||Караозек
Berdaq|2900696||Бердах
Sherobod||1722223|Шерабад,Sherabad
Uzun||1722221|Узун
Angor||1722202551|Ангор
G'azli||1706242505|Газли,Gazli
Vobkent||1706212501|Вабкент
G'ijduvon||1706215|Гиждуван
Jondor||1706246551|Жондор
Zomin||1708218|Заамин
Dashtobod||1708218503|Даштабад
G'allaorol||1708209|Галлаарал
G'uzor||1710207501|Гузар
Chim||1710220866|Чим
Yettitom||1710240551|Еттитом
Chiroqchi||1710242501|Чиракчи
Konimex||1712211|Канимех,Kanimex
Qiziltepa||1712216501|Кызылтепа
Xatirchi||1712251|Хатирчи
Zarafshon||1718203816|Зарафшан
Navbahor||1722214586|Навбахор,Navbaxor
Nurota||1712238|Нурата
Chuya||1712238890|Чуя
Dahbed||1718203555|Дахбет
Ishtixon||1718212|Иштыхан
Loyish||1718203551|Лаиш,Loish
Kadan||1712251550|Кадан
Jom||1718235817|Джам
Mirbozor||1718218554|Мирбазар
Qo'shrabot||1718216551|Кушрабад,Qo'shrobod
Bulung'ur||1718206|Булунгур
Tayloq||1718238551|Тайлок,Toyloq
Jomboy||1718209|Джамбай
Zarmitan||1718216814|Зармитан
Chelak||1718224502|Челак
Urgut||1718236|Ургут
Mitan||1718212555|Митан
Payariq||1718224|Пайарык
Jumabozor||1706204820|Джумабазар
Sariko'l||111|Сарыкуль
Jo'sh||1718216810|Джуш
Sirdaryo||1714219811|Сырдарья
Xovos||1708237840|Ховос
Yangiyer||1722214592|Янгиер
Chirchiq||1727419|Чирчик
Gurlan||1733208|Гурлан
Xonqa||1733223|Ханка
Bog'ot||1733204551|Багат
Yangibozor||1733236|Янгибазар
Yangiariq||1712234878|Янгиарык
Beruniy||1735207501|Беруни
Amudaryo||1735236811|Амударья
Moskva||990001003|Москва,Moscow
Sankt-Peterburg||990001012|Санкт-Петербург
Qozon||990001002|Казань
Samara||990001011|Самара
Nijniy Novgorod||990001004|Нижний Новгород
Orenburg||990001007|Оренбург
Novosibirsk||990001005|Новосибирск
Bishkek||990003001|Бишкек
Olmaota||990002002|Алматы,Almaty
Dushanbe||990005014|Душанбе
Ryazan||990005007|Рязань
Penza||990005006|Пенза
Tolyatti||990005005|Тольятти
Ulyanovsk||990005017|Ульяновск
Cheboksari||990005003|Чебоксары
Tyumen||990005011|Тюмень
Surgut||990005010|Сургут
"""

# viloyat nomi (o'zbekcha, ruscha, inglizcha) va uning tuman hamda shaharlari (birinchisi viloyat markazi)
REGIONS = [
    (("Toshkent shahri", "г. Ташкент", "Tashkent city"), "toshkent"),
    (("Toshkent viloyati", "Ташкентская обл.", "Tashkent region"), "angren chirchiq"),
    (("Andijon", "Андижанская", "Andijan"), "andijon asaka"),
    (("Buxoro", "Бухарская", "Bukhara"), "buxoro gijduvon gazli jondor olot qorakol vobkent"),
    (("Farg'ona", "Ферганская", "Fergana"), "margilon qoqon"),
    (("Jizzax", "Джизакская", "Jizzakh"), "jizzax dashtobod gallaorol zomin"),
    (("Namangan", "Наманганская", "Namangan"), "namangan pop"),
    (("Navoiy", "Навоийская", "Navoi"), "navoiy chuya konimex navbahor nurota qiziltepa uchquduq xatirchi zarafshon"),
    (("Qashqadaryo", "Кашкадарьинская", "Kashkadarya"),
     "qarshi chim chiroqchi dehqonobod guzor shahrisabz toshguzar yettitom"),
    (("Samarqand", "Самаркандская", "Samarkand"),
     "samarqand bulungur chelak dahbed ishtixon jom jomboy josh juma jumabozor kadan kattaqorgon loyish maroqand mirbozor "
     "mitan payariq qoshrabot sarikol tayloq urgut zarmitan ziyovuddin"),
    (("Sirdaryo", "Сырдарьинская", "Syrdarya"), "guliston sirdaryo xovos yangiyer"),
    (("Surxondaryo", "Сурхандарьинская", "Surkhandarya"),
     "termiz angor boysun darband denov jarqorgon qumqorgon sariosiyo sherobod shorchi uzun"),
    (("Xorazm", "Хорезмская", "Khorezm"), "urganch bogot gurlan hazorasp shovot xiva xonqa yangiariq yangibozor"),
    (("Qoraqalpog'iston", "Каракалпакстан", "Karakalpakstan"),
     "nukus amudaryo berdaq beruniy miskin qongirot qoraozak qoraqalpogiston taxiatosh tortkol"),
]

# inglizcha nomi o'zbekchasidan farq qiladiganlar
EN = {"toshkent": "Tashkent", "toshkentshimoliy": "Tashkent North", "toshkentjanubiy": "Tashkent South",
      "samarqand": "Samarkand", "buxoro": "Bukhara", "xiva": "Khiva", "urganch": "Urgench", "navoiy": "Navoi",
      "qarshi": "Karshi", "jizzax": "Jizzakh", "termiz": "Termez", "guliston": "Gulistan", "shahrisabz": "Shakhrisabz",
      "tortkol": "Turtkul", "uchquduq": "Uchkuduk", "kattaqorgon": "Kattakurgan", "qorakol": "Karakul",
      "hazorasp": "Khazarasp", "dehqonobod": "Dehkanabad", "jarqorgon": "Jarkurgan", "qumqorgon": "Kumkurgan",
      "shorchi": "Shurchi", "denov": "Denau", "sariosiyo": "Sariasiya", "andijon": "Andijan", "qoqon": "Kokand",
      "margilon": "Margilan", "qongirot": "Kungrad", "boysun": "Baysun", "olot": "Alat", "sherobod": "Sherabad",
      "gijduvon": "Gijduvan", "zomin": "Zaamin", "guzor": "Guzar", "zarafshon": "Zarafshan", "xovos": "Khavast",
      "gazli": "Gazli", "gallaorol": "Gallaaral", "konimex": "Kanimekh", "nurota": "Nurata", "qiziltepa": "Kyzyltepa",
      "xatirchi": "Khatirchi", "chiroqchi": "Chirakchi", "toshguzar": "Tashguzar", "bulungur": "Bulungur",
      "loyish": "Laish", "qoshrabot": "Kushrabad", "sarikol": "Sarykul", "josh": "Jush", "sirdaryo": "Syrdarya",
      "bogot": "Bagat", "xonqa": "Khanka", "yangiariq": "Yangiaryk", "yangibozor": "Yangibazar", "shovot": "Shavat",
      "amudaryo": "Amudarya", "berdaq": "Berdakh", "beruniy": "Beruni", "qoraozak": "Karauzyak",
      "qoraqalpogiston": "Karakalpakstan", "taxiatosh": "Takhiatash", "dashtobod": "Dashtabad",
      "nijniynovgorod": "Nizhny Novgorod", "cheboksari": "Cheboksary",
      "moskva": "Moscow", "sanktpeterburg": "Saint Petersburg", "qozon": "Kazan", "olmaota": "Almaty"}

CYR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ",
                "a b v g d e yo j z i y k l m n o p r s t u f x ts ch sh sh _ i _ e yu ya o q g h".split()))


def norm(text: str) -> str:
    """'Qo‘qon', 'Қўқон', "qo'qon" — hammasi 'qoqon' bo'ladi."""
    text = "".join(CYR.get(c, c) for c in text.lower())
    return re.sub(r"[^a-z0-9]", "", text)


@dataclass(frozen=True)
class Place:
    id: str
    name: str
    rail: str = ""
    bus: str = ""
    names: tuple[str, ...] = ()     # qidirish uchun
    ru: str = ""
    en: str = ""

    def label(self, lang: str = "uz") -> str:
        return {"ru": self.ru, "en": self.en}.get(lang) or self.name

    @property
    def modes(self) -> set[str]:
        return {m for m, code in (("train", self.rail), ("bus", self.bus)) if code}


def _load() -> dict[str, Place]:
    out = {}
    for line in _RAW.strip().splitlines():
        name, rail, bus, other = line.split("|")
        pid = norm(name)
        extra = [x for x in other.split(",") if x]
        en = EN.get(pid, name)
        out[pid] = Place(pid, name, rail, bus, tuple(dict.fromkeys([pid, *map(norm, extra), norm(en)])), extra[0], en)
    return out


PLACES = _load()
_BY_BUS = {p.bus: p for p in PLACES.values() if p.bus}
_BY_RAIL = {p.rail: p for p in PLACES.values() if p.rail}


def get(pid: str) -> Place:
    if pid.startswith("bus:"):  # ro'yxatda yo'q bekat (havoladan qo'shilgan)
        return Place(pid, f"Bekat {pid[4:]}", "", pid[4:])
    return PLACES[pid]


def by_rail(code: str) -> Place:
    return _BY_RAIL.get(code) or Place(f"rail:{code}", code, code)


def by_bus(code: str) -> Place:
    return _BY_BUS.get(code) or get(f"bus:{code}")


def region_name(index: int, lang: str = "uz") -> str:
    names = REGIONS[index][0]
    return {"ru": names[1], "en": names[2]}.get(lang, names[0])


def in_region(index: int, lang: str = "uz") -> list[Place]:
    """Avval viloyat markazi, qolganlari shu tildagi alifbo tartibida."""
    center, *others = (PLACES[i] for i in REGIONS[index][1].split())
    return [center, *sorted(others, key=lambda p: p.label(lang))]


def search(text: str, limit: int = 8) -> list[Place]:
    q = norm(text)
    if len(q) < 2:
        return []
    ranked: dict[str, int] = {}
    for p in PLACES.values():
        for n in p.names:
            rank = 0 if n == q else 1 if n.startswith(q) else 2 if len(q) > 2 and q in n else 9
            ranked[p.id] = min(ranked.get(p.id, 9), rank)
    hits = sorted((r, i) for i, (pid, r) in enumerate(ranked.items()) if r < 9)
    order = list(ranked)
    if hits:
        return [PLACES[order[i]] for _, i in hits][:limit]
    names = {n: p for p in PLACES.values() for n in p.names}
    found = [names[n] for n in get_close_matches(q, names, n=limit, cutoff=0.7)]
    return list(dict.fromkeys(found))
