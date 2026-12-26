"""Brauzersiz tez sinovlar: navbat, joy tanlash, shifrlash, yo'lovchi ma'lumotini tekshirish, matnlar."""
from __future__ import annotations

import re
import time
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from string import Formatter

import pytest

import i18n
import people
import texts
from booking import berth_of, clean, pick_place, said
from config import Config, now
from i18n_guide import GUIDE, PAGES
from people import FieldError, Person, Vault
from sites import Browser, SeatClass, Status, Trip
from storage import DB, FOREVER, Watch
from watcher import Watcher, free_for


@pytest.fixture
def db(tmp_path):
    db = DB(tmp_path / "bot.db", Vault("", "1:token"))
    db.set_user(1, "Admin", "owner")
    return db


class Client:
    title = "soxta"

    def __init__(self):
        self.asked = []

    async def trains(self, frm, to, day):
        self.asked.append((to, day))
        return []


async def test_pro_qidiruvlar_navbatsiz(db, tmp_path, monkeypatch, day):
    """Botda qidiruv ko'paysa ham, Pro odamniki tez-tez tekshiriladi, bepullari esa to'xtab qolmaydi."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setattr(Watcher, "rail_break", staticmethod(lambda: False))
    for uid in range(2, 12):
        db.set_user(uid, f"Odam{uid}", "ok")
        for n in range(1, 4):
            db.add_watch(uid, "toshkent", "termiz", ["train"], [day(uid * 3 + n)])
    db.set_pro(2, FOREVER)
    client = Client()
    w = Watcher(Config.load(), db, client, client, None)
    site = w.sites["train"]
    site.gap = 0
    site.every = 0.0001
    for _ in range(90):
        await w.step("train")
    count = Counter(d for _, d in client.asked)
    pro, free = [day(2 * 3 + n) for n in range(1, 4)], [day(u * 3 + n) for u in range(3, 12) for n in range(1, 4)]
    assert min(count[d] for d in pro) >= 15, count
    assert min(count[d] for d in free) >= 1, "bepul qidiruvlar navbat ololmadi"
    site.gap, site.took, site.every = 4, 4, 60
    assert w.cycle("train", fast=True) < w.cycle("train") / 2


def rail(price: int = 200000, **cars) -> dict:
    return {"typeShow": cars.pop("kind"), "tariff": price, "cars": [{"number": k[1:], "places": v} for k, v in cars.items()]}


async def test_band_qilinayotgan_joy_ketdi_deyilmaydi(db, tmp_path, monkeypatch, day):
    """Bot joyni band qilib turganda keyingi tekshiruv uni bo'sh ko'rmaydi: "joy chiqdi" xabari kuzatuvdan chiqib, suhbatda qolib ketmasin."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))

    class Tell:
        lost = 0

        async def alert(self, w, st, n, booking=False):
            return 77, "x"

        async def gone(self, w, s):
            self.lost += 1

    class Booker:
        busy = {}
        offer = retry = lambda self, w, st: False

    w = db.add_watch(1, "toshkent", "termiz", ["train"], [day(2)])
    watcher = Watcher(Config.load(), db, Client(), Client(), Tell(), Booker())
    leave = now() + timedelta(days=2)
    st = lambda free: Status(Trip("train", "129Ф", "129Ф", leave, None, free, 1, "", "u", (SeatClass("Kupe", free, 1),) if free else ()), free)
    await watcher.deliver(w, st(1))
    Booker.busy = {w.id: "train"}
    await watcher.deliver(w, st(0))
    await watcher._close_missing("train", next(iter(watcher.jobs("train"))), w.dates, set())
    assert [s.msg_id for s in db.seen_open(w.id, "train")] == [77] and not watcher.tell.lost
    Booker.busy = {}                                        # bron o'xshamadi: endi rostdan ham ketgan
    await watcher.deliver(w, st(0))
    assert not db.seen_open(w.id, "train") and watcher.tell.lost == 1


def test_joy_tanlash():
    train = {"carGroup": [rail(kind="Kupe", v01=[1, 2], price=310000), rail(kind="Plaskartli", v07=[35, 52, 6, 21], v08=[4]),
                          rail(kind="O'rindiqli", v03=[60], price=150000)]}
    choose = lambda classes=(), berths=(): (p := pick_place(train, list(classes), list(berths))) and (p.car, p.seat, p.berth)
    assert choose() == ("03", 60, "")                                    # eng arzoni
    assert choose(["Plaskart"]) == ("07", 21, "down")                    # hojatxona yonidagi 35 emas
    assert choose(["Plaskart"], ["up"]) == ("07", 6, "up")
    assert choose(["Plaskart"], ["side_up"]) == ("07", 52, "side_up")
    assert choose(["Plaskart"], ["side_down"]) is None
    assert choose(["Kupe"], ["down"]) == ("01", 1, "down")
    assert choose(["SV"]) is None
    assert [berth_of("Plaskart", n) for n in (1, 36, 37, 54)] == ["down", "up", "side_down", "side_up"]


def test_filtr_boyicha_joy_soni():
    trip = Trip("train", "1", "129Ф", now() + timedelta(days=1), None, 30, 1, "", "", (
        SeatClass("Plaskart", 20, 1, 5, 9, 2, 4), SeatClass("O'tirish joyi", 10, 1)))
    st = Status(trip, 30)
    w = lambda **k: Watch(1, 1, "toshkent", "termiz", ["train"], [], **k)
    assert free_for(w(), st) == 30
    assert free_for(w(classes=["Plaskart"], berths=["down"]), st) == 5
    assert free_for(w(classes=["Plaskart"], berths=["down", "side_down"]), st) == 7
    assert free_for(w(berths=["up"]), st) == 19                          # o'tirish joyida pastki-yuqori yo'q, hammasi hisob


def test_yolovchi_malumoti():
    today = date(2026, 12, 25)
    check = lambda field, text: people.check(field, text, today)
    assert check("last", "karimov") == "KARIMOV" and check("mid", "anvar o`g`li") == "ANVAR O'G'LI"
    assert check("birth", "5.6.1999") == "1999-06-05" and check("doc", "ab 123 45 67") == "AB1234567"
    assert check("phone", "90 123-45-67") == check("phone", "+998901234567") == "+998901234567"
    assert check("pinfl", "3150699 5550012") == "31506995550012"
    for field, text in (("last", "Каримов"), ("last", "A"), ("birth", "31.02.1999"), ("birth", "2030-01-01"), ("doc", "1234567"),
                        ("phone", "12345"), ("pinfl", "123")):
        with pytest.raises(FieldError):
            check(field, text)
    boy = Person(birth="1999-06-15", sex="M")
    assert people.pinfl_fits("31506995550012", boy) and not people.pinfl_fits("41506995550012", boy)


def test_shifr_va_kalit_almashishi(tmp_path):
    path = tmp_path / "a.db"
    db = DB(path, Vault("", "1:token"))
    db.set_user(5, "Ali", "ok")
    db.save_person(5, Person(last="KARIMOV", first="AZIZ", birth="1999-06-15", sex="M", kind="pass", doc="AB1234567", phone="+998901234567"))
    db.set_account("train", "a@b.uz", "parol")
    db.c.close()
    assert b"KARIMOV" not in path.read_bytes() and b"parol" not in path.read_bytes()
    db = DB(path, Vault("yangi-kalit", "1:token"))                       # KALIT keyin qo'shildi: eski yozuvlar ham ochiladi
    assert db.people(5)[0].doc == "AB1234567" and db.account("train") == ("a@b.uz", "parol")
    db.c.close()
    assert DB(path, Vault("yangi-kalit", "2:boshqa")).people(5)          # endi token almashsa ham bo'ladi
    assert DB(path, Vault("", "2:boshqa")).people(5) == []


def test_sayt_xabaridan_hujjat_raqami_yashiriladi():
    assert said({"error": [{"message": {"uz": "Hujjat AB1234567 noto'g'ri"}}]}) == "Hujjat ••• noto'g'ri"
    assert clean("<b>PINFL</b> 31506995550012") == "PINFL •••"


def test_xotira_oshsa_brauzer_yangilanadi(monkeypatch):
    b = Browser("chrome", light=True, limit=512)
    at = lambda lived, used: (setattr(b, "_opened", time.monotonic() - lived), monkeypatch.setattr("sites.memory", lambda _=0: (used, 512)), b._stale())[2]
    assert not at(600, 300) and at(600, 420) and not at(60, 420)         # yangi ochilganini darhol yopib yubormaydi
    assert at(21 * 60, 200) and at(11 * 60, 0) and not at(9 * 60, 0)     # xotira ko'rinmasa, vaqtga qarab


def test_matnlar_uch_tilda():
    names = lambda text: sorted(x for _, x, _, _ in Formatter().parse(text) if x)
    for key, versions in i18n.T.items():
        assert len(versions) == 3 and all(versions), key
        assert names(versions[0]) == names(versions[1]) == names(versions[2]), key
        assert not {"key", "lang"} & set(names(versions[0])), f"{key}: t() o'zining nomlari bilan to'qnashadi"
    for lang in i18n.LANGS:
        assert set(GUIDE[lang]) == {"", *PAGES}
        for title, text in GUIDE[lang].values():
            assert len(text) < 4000
            for tag in ("b", "i", "code"):
                assert text.count(f"<{tag}>") == text.count(f"</{tag}>"), (lang, title)


def test_kodda_ishlatilgan_kalitlar_bor():
    from pathlib import Path
    used = set()
    for f in Path(i18n.__file__).parent.glob("*.py"):
        if not f.name.startswith("i18n"):
            used |= set(re.findall(r"""\bt\(\s*[\w.]+(?:\([^)]*\))?\s*,\s*["']([\w']+)["']""", f.read_text("utf-8")))
    missing = {k for k in used if k not in i18n.T and not k.endswith("_")}
    assert len(used) > 150 and not missing, missing


class FakeBot:
    """Yuborilgan hamma narsani yig'adi."""

    def __init__(self):
        self.sent = []

    def __getattr__(self, name):
        async def call(*args, **values):
            self.sent.append((name, args, values))
            return type("M", (), {"message_id": 1})()
        return call


@pytest.mark.parametrize("lang", list(i18n.LANGS))
async def test_hamma_oyna_va_xabarlar_uch_tilda(db, tmp_path, monkeypatch, day, lang):
    """Har bir oyna va xabar har bir tilda xatosiz yig'iladi, to'ldirilmagan {joy} qolmaydi."""
    import admin
    import bot
    import pay
    import pro
    import shop
    import support
    from booking import BookError, Booker, Held, Place, no_entry
    from storage import Seen

    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    cfg = replace(Config.load(), rail_desk=True)
    for uid in (1, 2):
        db.set_lang(uid, f"<b>Odam{uid}", lang)
    db.set_user(2, "<b>Odam2", "ok")
    db.set_pro(2, time.time() + 1e6)
    p = db.save_person(2, Person(last="KARIMOVA", first="MALIKA", birth="2005-03-31", sex="F", kind="id", doc="AD7654321",
                                 phone="+998907654321", student=True, pinfl="43103055550017"))
    w = db.add_watch(2, "toshkent", "termiz", ["train", "bus"], [day(2), day(3)], classes=["Kupe"], berths=["down", "side_up"], person=p.id)
    fake = FakeBot()
    tell = bot.Tell(fake, db, cfg)
    booker = tell.booker = Booker(cfg, db, None, tell)
    db.set_account("bus", "a@b.uz", "x")
    watcher = Watcher(cfg, db, Client(), Client(), tell, booker)
    leave = now() + timedelta(days=2)
    train = Status(Trip("train", "129Ф", "129Ф Yo'lovchi", leave, leave + timedelta(hours=11), 5, 310000, "", "https://s/uz/pages/controller?a=1",
                        (SeatClass("Kupe", 5, 310000, 3, 2),), names=("129Ф Yo'lovchi", "129Ф Пассажирский", "129Ф Passenger")), 5)
    bus = Status(Trip("bus", "0-1", "20:00 Toshkent - Termiz", leave, None, 4, 205000, "YUTONG", "https://s/tickets/1/2/3/4/0",
                      names=("Toshkent - Termiz", "Ташкент - Термез", "Tashkent - Termez")), 2, (3, 4), held=2)

    views = [admin.desk_view(db, replace(cfg, rail_desk=False), lang), (pro.copy_view(p, lang), None), (pro.ready_view(p, lang), None),
             pro.card(db, p, 2, lang, True), admin.panel(db, cfg, lang), admin.users_view(db, 0, lang), admin.user_view(db, 2, lang), admin.user_view(db, 1, lang),
             admin.prices_view(db, lang), admin.services_view(db, lang), admin.desk_view(db, cfg, lang), shop.plan_view(db, 1, lang),
             shop.plan_view(db, 2, lang), shop.upsell(lang), pro.people_view(db, 2, lang), pro.people_view(db, 1, lang), pro.card(db, p, 2, lang),
             *(support.guide_view(x, lang) for x in ("", *PAGES)),
             (admin.stats(db, lang), None), (admin.status_text(db, watcher, cfg, lang), None),
             (texts.report(w, [train, bus], {}, lang), bot.watch_kb(w, watcher, lang)), (texts.gone(Seen(1, "train", "k", day(2), text="x", since=time.time() - 90), lang), None)]
    for step in ("modes", "frm", "dest", "classes", "dates", "who", "need"):
        views.append(bot.screen(bot.draft(step=step, modes=["train", "bus"], frm="toshkent", dests=["termiz"], classes=["Kupe"], berths=["up"],
                                          dates=[day(2)], folk=[(p.id, p.short)], who=[p.id], book=["bus"]), lang))
    views += [pro.draft_view({"p": {"last": "KARIMOVA", "first": "M", "mid": "", "birth": "2005-03-31", "sex": "F", "kind": "id", "doc": "AD7654321",
                                    "phone": "+998907654321", "student": True, "pinfl": "43103055550017"}, "step": step, "only": "", "fixed": False,
                              "error": "xato", "doubt": ""}, lang) for step in (*pro.FIELDS, "check")]

    assert p.pinfl in pro.copy_view(p, lang) and p.pinfl not in pro.copy_view(replace(p, student=False), lang)
    # saytga oldindan qo'shish: JSHSHIR ni sayt saqlamaydi, shuning uchun u yerda yo'q; maslahat faqat poyezdni odam o'zi band qiladigan holatda
    assert p.doc in pro.ready_view(p, lang) and p.pinfl not in pro.ready_view(p, lang)
    assert "ПИНФЛ" in pro.ready_view(p, lang) or "JSHSHIR" in pro.ready_view(p, lang) or "PINFL" in pro.ready_view(p, lang)
    assert pro.ready_note(w, watcher, lang) == ""
    booker.cfg = replace(cfg, rail_desk=False)
    page = f"https://eticket.uzrailpass.uz/{lang}/cabinet/new-passenger"
    alone = db.add_watch(1, "toshkent", "termiz", ["train"], [day(2)])                # odam 1: profili yo'q
    assert page not in pro.ready_note(w, watcher, lang) and i18n.t(lang, "b_ready") in pro.ready_note(w, watcher, lang)
    assert page in pro.ready_note(alone, watcher, lang) and pro.ready_note(db.add_watch(1, "toshkent", "termiz", ["bus"], [day(2)]), watcher, lang) == ""
    views += [(pro.ready_note(x, watcher, lang), None) for x in (w, alone)] + [("", bot.watch_kb(w, watcher, lang))]
    assert f"p:site:{p.id}" in [k.callback_data for row in bot.watch_kb(w, watcher, lang).inline_keyboard for k in row]
    booker.cfg = cfg
    for st in (train, bus):
        for booking in (False, True):
            await tell.alert(w, st, 1 + booking, booking)
        await tell.held(w, st)
        place = Place(3, "01", "Kupe", "down", 310000) if st is train else Place(3)
        bid = db.add_booking(w, p.id, st.trip.mode, st.trip.date, texts.trip_title(w, st.trip, lang), texts.seat_name(place, lang), "UO1",
                             "" if st is train else "https://s/payments/1", 155000, time.time() + 600)
        held = Held("UO1", place, 155000, time.time() + 600, student=st is train, note="" if st is train else "sabab")
        await tell.booked(db.booking(bid), p, held)
        for values in ({}, {"url": "https://pay.s/1", "page": "Korporativ"}, {"url": "https://pay.s/2", "page": "Korporativ,Xalqaro"}) if st is train else ({},):
            db.set_booking(bid, **values, state="held")
            b = db.booking(bid)
            for send in (tell.hold_soon, tell.hold_ended, tell.paid):
                await send(b)
            if st is train:
                await tell.pay_ready(b, p, held)
                views += [pay.fail_view(b, lang), pay.drop_view(b, lang)] if values else []
        await tell.paid(b, b"%PDF")
    for e in (BookError("be_taken"), BookError("be_form", x="ism"), BookError("be_site", x="HTTP 500"), BookError("be_human"), BookError("be_robot"), no_entry(), no_entry("xato"),
              BookError("x_silent"), BookError("be_fail")):
        await tell.not_booked(w, train.trip, e)
        await tell.desk_closed("bus", e)
    await tell.receipt(db.add_payment(2, 30, 39000, "photo:x"))
    await tell.pro_request(2)
    await tell.newcomer(2)
    await tell.menu(2, "news")
    for days in ("7", "ever", "no"):
        await shop.grant(db, tell, 2, days)

    said = [t for t, _ in views] + [str(v.get("text") or v.get("caption") or (a[1] if len(a) > 1 else "")) for _, a, v in fake.sent]
    said += [i18n.t(lang, f"page_{x}", t="12:00") for x in ("local", "foreign", "only_local", "only_foreign", "none")]
    said += [i18n.t(lang, x, t="12:00", no="", title="x", seat="y") for x in ("a_queue", "a_queue_own", "drop_none", "dropped", "not_paid_late", "hold_over",
                                                                                "copy_who", "no_rail", "tell_hand", "ready_tip")]
    assert len(said) > 95
    for text in said:
        assert not re.search(r"\{\w*\}", text), text
        for name in ("b", "i", "code", "a"):
            assert len(re.findall(rf"<{name}[ >]", text)) == text.count(f"</{name}>"), text
        assert "<b>Odam" not in text or "<b><a" in text or "&lt;b&gt;" in text, text
    keys = [k for _, kb in views if kb for row in kb.inline_keyboard for k in row]
    assert all(len((k.callback_data or "").encode()) <= 64 and k.text for k in keys)
