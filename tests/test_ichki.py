"""Brauzersiz tez sinovlar: navbat, xabar yuborish, jurnal, shifrlash, yo'lovchi ma'lumotini tekshirish, matnlar."""
from __future__ import annotations

import asyncio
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
from config import Config, now
from i18n_guide import GUIDE, PAGES
from people import FieldError, Person, Vault
from sites import Browser, SeatClass, Status, Trip
from storage import DB, GROUPS, KEEP_ROWS, KINDS, Watch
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


async def test_navbat_hammaga_bir_xil(db, tmp_path, monkeypatch, day):
    """Tarif yo'q: qidiruv ko'paysa, hamma yo'nalish navbat bilan, bir xil tez-tez tekshiriladi. Bitta yo'nalishni necha kishi
    kuzatsa ham, saytga bitta so'rov ketadi."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setattr(Watcher, "rail_break", staticmethod(lambda: False))
    for uid in range(2, 12):
        db.set_user(uid, f"Odam{uid}", "ok")
        for n in range(1, 4):
            db.add_watch(uid, "toshkent", "termiz", ["train"], [day(uid * 3 + n)])
    for uid in range(12, 40):                                # yana 28 kishi aynan bir kunni kutyapti
        db.set_user(uid, f"Odam{uid}", "ok")
        db.add_watch(uid, "toshkent", "termiz", ["train"], [day(7)])
    client = Client()
    w = Watcher(Config.load(), db, client, client, None)
    site = w.sites["train"]
    site.gap = 0
    site.every = 0.0001
    assert w.calls("train") == 30
    for _ in range(90):
        await w.step("train")
    count = Counter(d for _, d in client.asked)
    assert len(count) == 30 and 2 <= min(count.values()) and max(count.values()) <= 4, count


class Chat:
    """Xabarlarni qabul qiladigan soxta "Tell": har bir yuborish `slow` soniya oladi."""

    def __init__(self, slow: float = 0):
        self.slow, self.got, self.lost, self.now, self.most = slow, [], 0, 0, 0

    async def alert(self, w, st, n, booking=False):
        self.now += 1
        self.most = max(self.most, self.now)
        await asyncio.sleep(self.slow)
        self.now -= 1
        self.got.append(w.user_id)
        return 77, "x"

    async def gone(self, w, s):
        self.lost += 1


def seats(free: int, hours: int = 48) -> Status:
    leave = now() + timedelta(hours=hours)
    return Status(Trip("train", "129Ф", "129Ф", leave, None, free, 1, "", "u", (SeatClass("Kupe", free, 1),) if free else ()), free)


async def test_signal_hammaga_bir_vaqtda(db, tmp_path, monkeypatch, day):
    """Bitta reysni 60 kishi kutyapti: xabar birin-ketin emas, birga ketadi; har kimga bir marta; joy ketsa, hammasi yopiladi."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    for uid in range(2, 62):
        db.set_user(uid, f"Odam{uid}", "ok")
        db.add_watch(uid, "toshkent", "termiz", ["train"], [day(2)])
    db.add_watch(1, "toshkent", "termiz", ["train"], [day(2)], need=3)                      # bunga 3 ta joy kerak: 2 tasi yetmaydi
    chat = Chat(slow=0.05)
    watcher = Watcher(Config.load(), db, Client(), Client(), chat)
    job = next(iter(watcher.jobs("train")))
    began = time.monotonic()
    await watcher.dispatch("train", job, seats(2))
    assert time.monotonic() - began < 1.5, "xabarlar birin-ketin ketdi"                     # ketma-ket bo'lsa, 60 × 0,05 = 3 soniya
    assert sorted(chat.got) == list(range(2, 62)) and 1 < chat.most <= 12
    await watcher.dispatch("train", job, seats(2))                                          # keyingi tekshiruv: takror yuborilmaydi
    assert len(chat.got) == 60
    await asyncio.gather(*(watcher.dispatch("train", job, seats(0)) for _ in range(2)))     # bir vaqtda ikki tekshiruv ham adashtirmaydi
    assert chat.lost == 60 and not any(db.seen_open(w.id, "train") for w in db.watches())


async def test_band_qilinayotgan_joy_ketdi_deyilmaydi(db, tmp_path, monkeypatch, day):
    """Bot avtobus joyini band qilib turganda keyingi tekshiruv uni bo'sh ko'rmaydi: "joy chiqdi" xabari kuzatuvdan chiqib, suhbatda
    qolib ketmasin. Bron o'xshamasa, keyingi tekshiruv holatni to'g'rilaydi."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))

    class Booker:
        busy = set()
        offer = retry = lambda self, w, st: False

    w = db.add_watch(1, "toshkent", "termiz", ["train"], [day(2)])
    chat = Chat()
    watcher = Watcher(Config.load(), db, Client(), Client(), chat, Booker())
    await watcher.deliver(w, seats(1))
    Booker.busy = {w.id}
    await watcher.deliver(w, seats(0))
    await watcher._close_missing("train", next(iter(watcher.jobs("train"))), w.dates, set())
    assert [s.msg_id for s in db.seen_open(w.id, "train")] == [77] and not chat.lost
    Booker.busy = set()                                     # bron o'xshamadi: endi rostdan ham ketgan
    await watcher.deliver(w, seats(0))
    assert not db.seen_open(w.id, "train") and chat.lost == 1


def test_kunlik_cheklov(db, monkeypatch):
    """Kunlik hisob har kuni yangilanadi; bitta odamga alohida cheklov hammanikidan ustun; 0 = cheksiz; admin cheklanmaydi."""
    import storage
    db.set_user(2, "Ali", "ok")
    assert (db.daily_limit(2), db.left_today(2), db.daily_limit(1), db.left_today(1)) == (5, 5, 0, None)
    for _ in range(5):
        db.count_opened(2)
    assert db.opened_today(2) == 5 and db.left_today(2) == 0
    assert [db.step_limit(2) for _ in range(5)] == [10, 20, 50, 0, -1] and db.left_today(2) == 0
    db.step_limit(2)
    assert db.left_today(2) == 5 and db.personal_limit(2) == 10
    for _ in range(5):                                       # hammaga: 5 → 10 → 20 → 50 → cheksiz → 3
        db.conf.step("daily")
    assert db.conf["daily"] == 3 and db.left_today(2) == 5   # alohida qo'yilgani o'zgarmaydi
    db.reset_opened(2)
    assert db.left_today(2) == 10
    db.count_opened(2)
    tomorrow = now() + timedelta(days=1)
    monkeypatch.setattr(storage, "now", lambda: tomorrow)    # ertasi kuni: hisob noldan
    assert db.opened_today(2) == 0 and db.left_today(2) == 10
    db.prune_events()
    assert db.c.execute("SELECT COUNT(*) FROM opened").fetchone()[0] == 0


def test_kuzatuvlar_keshi(db, tmp_path, day):
    """Kuzatuvlar ro'yxati xotiradan beriladi, lekin har qanday o'zgarishni (boshqa ulanishdan bo'lsa ham) darhol ko'radi."""
    db.set_user(2, "Ali", "ok")
    w = db.add_watch(2, "toshkent", "termiz", ["bus"], [day(2), day(3)])
    reads = []
    assert len(db.watches()) == 1
    db.c.set_trace_callback(lambda sql: reads.append(sql) if "FROM watches" in sql else None)
    for _ in range(50):
        assert [x.id for x in db.watches(active=True)] == [w.id]
    assert not reads                                                     # ellik marta so'raldi, baza bir marta ham o'qilmadi
    got = db.watches()[0]
    got.dates.clear()                                                    # qaytgan nusxani buzish keshga ta'sir qilmaydi
    assert db.watches()[0].dates == [day(2), day(3)]
    w.paused = True
    db.save(w)
    assert db.watches(active=True) == [] and len(db.watches(2)) == 1
    w.paused = False
    db.save(w)
    db.set_status(2, "no")                                               # bloklangan odamning qidiruvi faol emas
    assert db.watches(active=True) == []
    db.set_status(2, "ok")
    other = DB(tmp_path / "bot.db", Vault("", "1:token"))                # boshqa ulanish (masalan, tiklash) yozdi
    other.add_watch(2, "toshkent", "samarqand", ["train"], [day(4)])
    other.c.close()
    assert len(db.watches(active=True)) == 2
    db.delete(w.id)
    assert [x.dest for x in db.watches()] == ["samarqand"]


def test_jurnal(db, monkeypatch):
    """Kim nima qilgani: yozish, saralash, sanoq. Jurnal cheklangan (baza Telegramga sig'sin), kunlik sanoq esa qoladi."""
    assert all(f"ev_{k}" in i18n.T for k in KINDS) and all(f"lg_{g}" in i18n.T for g in GROUPS)
    assert all(k in KINDS for kinds in GROUPS.values() for k in kinds)
    import backup
    assert set(backup.EVENTS) == set(KINDS)
    db.set_user(2, "Ali", "ok")
    db.set_user(3, "Vali", "ok")
    for uid, kind, detail in ((2, "join", "uz"), (2, "watch_add", "🚆 Toshkent → Termiz"), (3, "join", "ru"), (2, "signal", "x" * 500),
                              (2, "check", ""), (2, "got", ""), (3, "menu", "menu_auto"), (2, "menu", "menu_auto"), (2, "menu", "menu_auto")):
        db.log(uid, kind, detail)
    assert not set(KINDS) - {k for kinds in GROUPS.values() for k in kinds}, "biror harakat jurnalning hech bir bo'limida yo'q"
    assert [e["kind"] for e in db.events(limit=3)] == ["menu", "menu", "menu"]
    assert [e["kind"] for e in db.events(2, GROUPS["sig"])] == ["got", "signal"] and db.events_total(2, GROUPS["sig"]) == 2
    assert [e["user_id"] for e in db.events(kinds=("join",))] == [3, 2] and db.events_total(3) == 2
    assert len(db.events(2, limit=2, offset=1)) == 2 and len(db.events(2, ("signal",))[0]["detail"]) == 200
    today = now().date().isoformat()
    assert db.tally(today) == {"join": 2, "watch_add": 1, "signal": 1, "check": 1, "got": 1, "menu": 3}
    assert db.tally(uid=3) == {"join": 1, "menu": 1} and db.tally("2999-01-01") == {}
    assert db.reached("menu", "menu_auto") == 2
    assert db.busiest(0) == [(2, 6), (3, 2)]                             # bot yuborgan signal odamning harakati emas
    # eski va ortiqcha yozuvlar o'chadi, kunlik sanoq joyida qoladi
    db.c.execute("UPDATE events SET at=? WHERE user_id=3", (time.time() - 90 * 86400,))
    db.prune_events()
    assert db.events_total(3) == 0 and db.events_total(2) == 7 and db.tally(today)["join"] == 2
    db.c.executemany("INSERT INTO events(at,user_id,kind) VALUES(?,2,'menu')", [(time.time(),)] * (KEEP_ROWS + 50))
    db.prune_events()
    assert db.events_total() == KEEP_ROWS
    # jurnal faylida har bir qatorda odamning telefoni ham bor; hujjat raqami esa yo'q
    db.save_person(2, Person(last="KARIMOV", first="AZIZ", birth="1999-06-15", sex="M", kind="pass", doc="AB1234567", phone="+998901234567"))
    data = backup.journal(db)
    book = __import__("openpyxl").load_workbook(__import__("io").BytesIO(data))
    assert book["Jurnal"].max_row == backup.JOURNAL_ROWS + 1 and book["Kunlik statistika"].max_row == 2
    rows = list(book["Jurnal"].iter_rows(min_row=1, max_row=3, values_only=True))
    assert rows[0][4] == "Telefon (profildan)" and rows[1][1] == 2 and rows[1][4] == "+998901234567"
    assert not any("AB1234567" in str(c) for s in book for r in s.iter_rows(values_only=True) for c in r if c)


def test_eski_sozlamalar(db):
    """Pro davridagi sozlamalardan faqat kun cheklovi olinadi; noto'g'ri qiymat tavsiyaga almashadi."""
    db.set_meta("settings", '{"free": {"tell": false}, "watches": 2, "days": 14, "daily": 4, "prices": {"30": 1}, "card": "8600"}')
    db.conf.load()
    assert db.conf.data == {"daily": 5, "days": 14}
    db.set_user(2, "Ali", "ok")
    assert db.days_limit(2) == 14 and db.days_limit(1) == 31             # admin o'zi cheklanmaydi
    db.conf.step("days")
    assert db.conf["days"] == 31 and "card" not in db.meta("settings")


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


@pytest.mark.parametrize("zone", ["UTC", "America/Los_Angeles", "Asia/Tokyo"])
def test_vaqt_hamma_joyda_toshkent_boyicha(db, monkeypatch, zone):
    """Server soati qaysi mintaqada bo'lmasin (Render: UTC), bot Toshkent vaqti bilan ishlaydi: kunlik cheklov yarim tunda Toshkent bo'yicha
    yangilanadi, jurnal va xabarlardagi soat ham shu."""
    import datetime as dt
    import pathlib

    import backup
    import booking
    import config
    monkeypatch.setenv("TZ", zone)
    time.tzset()
    try:
        utc = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
        assert abs((config.now() - utc).total_seconds() - 5 * 3600) < 5
        # 2026-12-26 19:30 UTC = Toshkentda 27-dekabr 00:30: kun allaqachon almashgan
        ts = dt.datetime(2026, 12, 26, 19, 30, tzinfo=dt.timezone.utc).timestamp()
        assert texts.clock(ts) == "00:30" and backup._moment(ts) == dt.datetime(2026, 12, 27, 0, 30)
        db.set_user(2, "Ali", "ok")
        for late, day_ in ((dt.datetime(2026, 12, 26, 23, 59), "2026-12-26"), (dt.datetime(2026, 12, 27, 0, 1), "2026-12-27")):
            for module in ("storage", "booking"):
                monkeypatch.setattr(f"{module}.now", lambda late=late: late)
            db.count_opened(2)
            assert db.opened_today(2) == 1 and db.c.execute("SELECT MAX(day) FROM opened").fetchone()[0] == day_
            assert booking.Booker._today(None, __import__("types").SimpleNamespace(id=7)) == (7, day_)
    finally:
        monkeypatch.undo()
        time.tzset()
    # kodda server soatiga qaraydigan chaqiruv yo'q: hammasi config.now() va config.TZ orqali
    for path in pathlib.Path(config.HERE).glob("*.py"):
        code = path.read_text(encoding="utf-8")
        for bad in ("time.strftime(", "time.localtime(", "date.today()", "datetime.today()", "datetime.now()", "utcnow()"):
            assert bad not in code, f"{path.name}: {bad} server soatini oladi"
        for found in re.findall(r"fromtimestamp\(([^()]*(?:\([^()]*\))?[^()]*)\)", code):
            assert "TZ" in found, f"{path.name}: fromtimestamp({found}) mintaqasiz"


def test_shifr_va_kalit_almashishi(tmp_path):
    path = tmp_path / "a.db"
    db = DB(path, Vault("", "1:token"))
    db.set_user(5, "Ali", "ok")
    db.save_person(5, Person(last="KARIMOV", first="AZIZ", birth="1999-06-15", sex="M", kind="pass", doc="AB1234567", phone="+998901234567"))
    db.set_account("bus", "a@b.uz", "parol")
    db.c.close()
    assert b"KARIMOV" not in path.read_bytes() and b"AB1234567" not in path.read_bytes() and b"parol" not in path.read_bytes()
    db = DB(path, Vault("yangi-kalit", "1:token"))                       # KALIT keyin qo'shildi: eski yozuvlar ham ochiladi
    assert db.people(5)[0].doc == "AB1234567" and db.account("bus") == ("a@b.uz", "parol")
    db.c.close()
    assert DB(path, Vault("yangi-kalit", "2:boshqa")).people(5)          # endi token almashsa ham bo'ladi
    assert DB(path, Vault("", "2:boshqa")).people(5) == []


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
    assert i18n.t("uz", "ready").startswith("Tayyor!")                   # bir xil kalit ikki faylda bo'lib, biri ikkinchisini yopib qo'ymagan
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
    import backup
    import bot
    import pay
    import profiles
    import support
    from booking import BookError, Booker, no_entry
    from sites import SiteError
    from storage import Seen

    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    cfg = Config.load()
    for uid in (1, 2):
        db.set_lang(uid, f"<b>Odam{uid}", lang)
    db.set_user(2, "<b>Odam2", "ok")
    db.touch(2, "<b>Odam2", "odam2")
    p = db.save_person(2, Person(last="KARIMOVA", first="MALIKA", birth="2005-03-31", sex="F", kind="id", doc="AD7654321",
                                 phone="+998907654321", student=True, pinfl="43103055550017"))
    w = db.add_watch(2, "toshkent", "termiz", ["train", "bus"], [day(2), day(3)], classes=["Kupe"], berths=["down", "side_up"], person=p.id)
    alone = db.add_watch(1, "toshkent", "termiz", ["train"], [day(2)])                # odam 1: profili yo'q
    fake = FakeBot()
    tell = bot.Tell(fake, db, cfg)
    booker = tell.booker = Booker(cfg, db, None, tell)
    watcher = Watcher(cfg, db, Client(), Client(), tell, booker)
    leave = now() + timedelta(days=2)
    train = Status(Trip("train", "129Ф", "129Ф Yo'lovchi", leave, leave + timedelta(hours=11), 5, 310000, "", "https://s/uz/pages/controller?a=1",
                        (SeatClass("Kupe", 5, 310000, 3, 2),), names=("129Ф Yo'lovchi", "129Ф Пассажирский", "129Ф Passenger")), 5)
    bus = Status(Trip("bus", "0-1", "20:00 Toshkent - Termiz", leave, None, 4, 205000, "YUTONG", "https://s/tickets/1/2/3/4/0",
                      names=("Toshkent - Termiz", "Ташкент - Термез", "Tashkent - Termez")), 2, (3, 4), held=2)
    for st in (train, bus):
        for n in (1, 2):
            await tell.alert(w, st, n)
        await tell.held(w, st)
    hidden = (profiles.watch_keys(w, watcher, lang), admin.panel(db, lang), admin.desk_view(db, lang))      # bron hisobi ulanmagan payt
    db.set_account("bus", "a@b.uz", "x")
    assert booker.can(bus.trip) and not booker.can(train.trip)                        # avto-bron faqat avtobusda
    await tell.alert(w, bus, 1, True)
    await tell.alert(w, bus, 1)
    bid = db.add_booking(w, p.id, "bus", bus.trip.date, texts.trip_title(w, bus.trip, lang), texts.seat_name(3, lang), "UO1",
                         "https://s/payments/1", 205000, time.time() + 600)
    for send in (tell.hold_soon, tell.pay_closed, tell.hold_ended, tell.paid):
        await send(db.booking(bid))
    await tell.booked(db.booking(bid), p)
    for e in (BookError("be_taken"), BookError("be_form", x="ism"), BookError("be_site", x="HTTP 500"), BookError("be_human"), no_entry(),
              no_entry("xato"), BookError("x_silent"), BookError("be_fail")):
        await tell.not_booked(w, bus.trip, e)
        await tell.desk_closed(e)
    for kind in KINDS:                                                                # jurnalda har xil harakatdan bittadan
        db.log(2, kind, {"menu": "menu_auto", "lang": lang}.get(kind, "<u>Toshkent → Termiz"))
    db.log(2, "menu", "noma'lum_tugma")
    db.log(99, "join", "uz")                                                          # bazada yo'q odam ham jurnalni buzmaydi

    views = [(profiles.copy_view(p, lang, m), None) for m in "tba"] + [
        (profiles.ready_view(p, lang), None), profiles.card(p, lang), profiles.people_view(db, 2, lang), profiles.people_view(db, 1, lang),
        admin.panel(db, lang), admin.users_view(db, 0, lang), admin.user_view(db, 2, lang), admin.user_view(db, 1, lang),
        admin.desk_view(db, lang), ("", hidden[1][1]), hidden[2], (pay.pay_keys(db.booking(bid), lang) and "", pay.pay_keys(db.booking(bid), lang)),
        admin.limits_view(db, watcher, lang), *(admin.log_view(db, lang, g, page, uid) for g in GROUPS for page in (0, 1) for uid in (None, 2)),
        *(support.guide_view(x, lang) for x in ("", *PAGES)), (admin.stats(db, lang), None), (admin.status_text(db, watcher, cfg, lang), None),
        (texts.report(w, [train, bus], {"bus": SiteError("x_often")}, lang), bot.watch_kb(w, watcher, lang)),
        (texts.head(alone, lang), bot.watch_kb(alone, watcher, lang)), ("", bot.filter_kb(w, watcher, lang)),
        (texts.gone(Seen(1, "train", "k", day(2), text="x", since=time.time() - 90), lang), None)]
    for step in ("modes", "frm", "dest", "classes", "dates", "who", "need"):
        for book in (True, False) if step != "who" else (True,):      # "kimga bron" faqat hisob ulangan bo'lsa so'raladi
            views.append(bot.screen(bot.draft(step=step, modes=["train", "bus"], frm="toshkent", dests=["termiz"], classes=["Kupe"], berths=["up"],
                                              dates=[day(2)], folk=[(p.id, p.short)], who=[p.id], book=book), lang))
    views += [profiles.draft_view({"p": {"last": "KARIMOVA", "first": "M", "mid": "", "birth": "2005-03-31", "sex": "F", "kind": "id", "doc": "AD7654321",
                                         "phone": "+998907654321", "student": True, "pinfl": "43103055550017"}, "step": step, "only": "", "fixed": False,
                                   "error": "xato", "doubt": ""}, lang) for step in (*profiles.FIELDS, "check")]

    # nusxalanadigan ma'lumot: poyezd va avtobus saytining shakli har xil; JSHSHIR faqat talabada va faqat poyezdda
    train_copy, bus_copy = profiles.copy_view(p, lang, "t"), profiles.copy_view(p, lang, "b")
    assert p.pinfl in train_copy and p.pinfl not in profiles.copy_view(replace(p, student=False), lang, "t") and p.pinfl not in bus_copy
    assert "<code>31/03/2005</code>" in train_copy and "<code>31-03-2005</code>" in bus_copy and "<code>KARIMOVA MALIKA</code>" in bus_copy
    assert p.phone in bus_copy and p.phone not in train_copy
    # saytga oldindan qo'shish: JSHSHIR ni sayt saqlamaydi, shuning uchun u yerda yo'q
    assert p.doc in profiles.ready_view(p, lang) and p.pinfl not in profiles.ready_view(p, lang)
    page = f"https://eticket.uzrailpass.uz/{lang}/cabinet/new-passenger"
    assert page not in profiles.ready_note(w, db, lang) and i18n.t(lang, "b_ready") in profiles.ready_note(w, db, lang)
    assert page in profiles.ready_note(alone, db, lang) and profiles.ready_note(db.add_watch(1, "toshkent", "termiz", ["bus"], [day(2)]), db, lang) == ""
    views += [(profiles.ready_note(x, db, lang), None) for x in (w, alone)]
    data = [k.callback_data for row in bot.watch_kb(w, watcher, lang).inline_keyboard for k in row]
    assert f"p:site:{p.id}" in data and f"cp:{w.id}:a" in data and f"bk:list:{w.id}" in data and f"bk:who:{w.id}" in data
    assert not any("bk:" in (k.callback_data or "") for row in bot.watch_kb(alone, watcher, lang).inline_keyboard for k in row)     # poyezd: bron yo'q
    # signal: sahifa havolasi va nusxalash tugmasi; «Bron qilish» faqat avtobusda va faqat hisob ulangan bo'lsa
    alerts = [v["reply_markup"].inline_keyboard for name, _, v in fake.sent if name == "send_message" and v.get("reply_markup")]
    assert [k.callback_data for k in alerts[0][1]] == [f"cp:{w.id}:t"] and alerts[0][0][0].url.endswith(f"/{lang}/pages/controller?a=1")
    books = [[k.callback_data for row in kb for k in row if (k.callback_data or "").startswith("bk:go")] for kb in alerts[:8]]
    assert [bool(x) for x in books] == [False] * 7 + [True]      # hisob ulanmagan payt va "band qilyapman" xabarida tugma yo'q, oxirgisida bor
    assert [e["kind"] for e in db.events(2, ("signal", "remind"), limit=50)].count("remind") == 3     # 2 ta eslatma + sinov uchun yozilgani
    await tell.newcomer(2)
    for key in ("news", "hello", "ready"):
        await tell.menu(2, key)
    for key, values in (("down", dict(site="s", x="x", t="12:00")), ("up", dict(site="s")), ("kicked", {}), ("expired", dict(x="x"))):
        await tell.plain(2, key, **values)

    said = [t for t, _ in views] + [str(v.get("text") or v.get("caption") or (a[1] if len(a) > 1 else "")) for _, a, v in fake.sent]
    said += [i18n.t(lang, x, n=3, when="x", name="x", a=1, b=2, x="y", d="z", k=5, who="w", hint="h", u="https://s") for x in (
        "auto_soon", "copy_who", "ready_tip", "find_ask", "find_none", "log_excel", "excel", "backup", "ask", "ask_sent", "ask_new", "reply_write",
        "limit_day", "left_day", "full", "book_rail", "book_desk", "book_desk_own", "book_closed", "book_none", "book_busy", "book_wasted",
        "book_pick", "book_who", "book_start", "q_who", "no_desk", "no_rail", "tell_auto", "tell_now", "acc_login", "acc_hint", "acc_email",
        "acc_password", "acc_try", "acc_saved", "acc_fail", "acc_removed", "not_paid_yet", "paid_check", "paid_unsure", "st_book_ok",
        "st_book_off", "st_book_bad")]
    said += [i18n.t(lang, "restore_sure", n=1, w=2, when="x", keys="k"), i18n.t(lang, "dump", when="x", n=1, new=2, w=3, p=4, e=5, b=6),
             i18n.t(lang, "not_paid_late", no="1")]
    assert len(said) > 85
    for text in said:
        assert not re.search(r"\{\w*\}", text), text
        for name in ("b", "i", "code", "a"):
            assert len(re.findall(rf"<{name}[ >]", text)) == text.count(f"</{name}>"), text
        assert "<b>Odam" not in text and "<u>" not in text, text                           # ism va jurnal tafsiloti HTML bo'lib o'tib ketmaydi
        assert len(text) <= 4096, len(text)
    keys = [k for _, kb in views if kb for row in kb.inline_keyboard for k in row]
    assert all(len((k.callback_data or "").encode()) <= 64 and k.text for k in keys)
    # Excel fayllari ham yig'iladi; ularda hujjat raqami, JSHSHIR va telefon yo'q
    for file in (backup.excel(db), backup.journal(db)):
        book = __import__("openpyxl").load_workbook(__import__("io").BytesIO(file))
        cells = [str(c.value) for sheet in book for row in sheet.iter_rows() for c in row if c.value is not None]
        assert cells and not [x for x in cells if p.doc in x or p.pinfl in x]
