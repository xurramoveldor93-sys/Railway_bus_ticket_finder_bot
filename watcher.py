"""Kuzatuv yuragi: saytlarni navbat bilan tekshiradi va joy chiqqan zahoti xabar beradi.

Avtobus uchun ikki bosqich:
  1) reyslar ro'yxati — "open" = hali TO'LANMAGAN joylar soni (kimdir band qilib turgan joy ham shu yerga kiradi);
  2) open > 0 bo'lsa, joylar xaritasi — haqiqatan TANLASA bo'ladigan o'rinlar. Xabar faqat shunga qarab yuboriladi.
Joy band-u, lekin to'lanmagan bo'lsa ("hot"), xarita tezroq (20 s) tekshiriladi: to'lanmasa, joy yana ochiladi.
"""
from __future__ import annotations

import asyncio
import logging
import random
import time
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from itertools import count

import places
from config import Config, now
from sites import SiteBlocked, SiteError, Status, Trip, memory
from storage import DB, Watch

log = logging.getLogger("kuzatuv")

MAX_ALERTS = 3          # bitta joy uchun ko'pi bilan necha marta signal
HELD_EVERY = 2 * 3600   # "tayyor turing" xabari bir reys uchun shuncha vaqtda bir marta
MAX_REMIND = 3          # shundan ko'p joy birdan chiqsa, eslatmalar yuborilmaydi (faqat birinchi signal)
MAX_HOT = 3             # bir vaqtda tez tekshiriladigan reyslar soni
PLENTY = 5              # shuncha ortiqcha joy bo'lsa, xaritani har safar ochib o'tirmaymiz
SOON = timedelta(minutes=5)
IDLE = 60               # kuzatuv yo'q paytda navbat shuncha soniyada bir qaraladi (yangi qidiruv ochilsa, darhol uyg'onadi)
TIDY = 60               # tozalash (o'tgan kunlar, muddati kelgan xabarlar, eski jurnal) necha soniyada bir
SENDERS = 12            # bitta reys haqida bir vaqtda shuncha odamga xabar ketadi (Telegram chegarasini bot.py dagi Tell ushlab turadi)


@dataclass
class Site:
    mode: str
    client: object
    every: float
    gap: float
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    wake: asyncio.Event = field(default_factory=asyncio.Event)
    next: dict = field(default_factory=dict)      # ish -> keyingi tekshiruv vaqti (monotonic)
    paused_until: float = 0
    backoff: float = 0
    fails: int = 0
    fail_since: float = 0
    warned: bool = False
    last_ok: datetime | None = None
    checks: int = 0
    error: SiteError | None = None
    last_call: float = 0
    took: float = 0       # bitta murojaat o'rtacha necha soniya olyapti (kuchsiz serverda uzayadi)
    slow: float = 1       # sayt bloklasa, shuncha marta sekinlashamiz; bir soat tinch o'tsa, qaytadan tezlashamiz
    slow_at: float = 0


def matching(w: Watch, st: Status) -> list[tuple]:
    """Poyezddagi mos vagonlar: (vagon turi, shu kuzatuvga mos bo'sh joylar soni)."""
    return [(c, c.count(w.berths)) for c in st.trip.classes if not w.classes or c.name in w.classes]


def free_for(w: Watch, st: Status) -> int:
    """Shu kuzatuv uchun mos bo'sh joylar (poyezdda vagon turi va pastki-yuqori filtri hisobga olinadi)."""
    if st.trip.mode == "train" and st.trip.classes and (w.classes or w.berths):
        return sum(n for _, n in matching(w, st))
    return st.free


def fits(w: Watch, t: Trip) -> bool:
    return (t.mode in w.modes and t.date in w.dates and t.depart > now() + SOON
            and (not w.only or t.label in w.only))


def route(w: Watch, mode: str) -> tuple[str, str]:
    frm, dest = places.get(w.frm), places.get(w.dest)
    return (frm.bus, dest.bus) if mode == "bus" else (frm.rail, dest.rail)


class Watcher:
    def __init__(self, cfg: Config, db: DB, bus, rail, tell, booker=None):
        self.cfg, self.db, self.tell, self.booker = cfg, db, tell, booker      # booker: avtobusda avto-bron (booking.py)
        self.sites = {"bus": Site("bus", bus, cfg.bus_every, cfg.gap * 0.75),
                      "train": Site("train", rail, cfg.rail_every, cfg.gap * 1.5)}
        self.hot: dict[tuple, tuple[float, Trip]] = {}      # (ish, reys) -> (qachon, reys): tez tekshiriladiganlar
        self.cache: dict[tuple, tuple[float, set, dict]] = {}   # (tur, ish) -> (vaqt, kunlar, natijalar)
        self.checking: set[int] = set()     # birinchi tekshiruvi ketayotgan kuzatuvlar (natijasi ekranda ko'rsatiladi)
        # Har bir kuzatuvning o'z qulfi: bitta odamga xabar ketayotgani boshqalarnikini kutdirmaydi.
        self._locks: defaultdict[int, asyncio.Lock] = defaultdict(asyncio.Lock)
        self._senders = asyncio.Semaphore(SENDERS)

    # ------------------------------------------------------------ ishlar ro'yxati

    def jobs(self, mode: str, watches: list[Watch] | None = None) -> dict[tuple, list[str]]:
        """Bir xil yo'nalishni necha kishi kuzatsa ham, saytga bitta so'rov ketadi."""
        today = now().date().isoformat()
        out: dict[tuple, set] = {}
        for w in self._active() if watches is None else watches:
            if mode in w.modes:
                for d in w.dates:
                    if d >= today:
                        key = route(w, mode) + (() if mode == "bus" else (d,))
                        out.setdefault(key, set()).add(d)
        return {k: sorted(v) for k, v in out.items()}

    @contextmanager
    def first(self, *watches: Watch):
        """Yangi kuzatuv natijasi avval ekranda ko'rsatiladi; shu paytda u fonda alohida signal bermay turadi."""
        ids = {w.id for w in watches}
        self.checking |= ids
        try:
            yield
        finally:
            self.checking -= ids

    def _active(self) -> list[Watch]:
        return [w for w in self.db.watches(active=True) if w.id not in self.checking]

    def _watchers(self, mode: str, job: tuple) -> list[Watch]:
        return [w for w in self._active() if mode in w.modes and route(w, mode) == job[:2]]

    def calls(self, mode: str) -> int:
        """Bir aylanishda saytga nechta so'rov ketadi: poyezdda har bir yo'nalish va kun alohida, avtobusda bitta so'rov uch kunni beradi."""
        jobs = self.jobs(mode)
        return len(jobs) if mode == "train" else sum(-(-len(d) // 3) for d in jobs.values())

    def cycle(self, mode: str) -> float:
        """Har bir kun amalda necha soniyada bir tekshiriladi (qidiruvlar ko'paysa, uzayadi). Navbat hammaga bir xil."""
        site = self.sites[mode]
        one = site.gap * site.slow * 1.05 + (site.took or (1.5 if mode == "train" else 3))
        return max(site.every * site.slow, self.calls(mode) * one)

    def pace(self, w: Watch) -> float:
        """Shu kuzatuv necha soniyada bir tekshirilib turibdi."""
        return max(self.cycle(mode) for mode in w.modes)

    # ------------------------------------------------------------ saytga murojaat

    async def _call(self, site: Site, func, *args):
        """Bitta saytga so'rovlar birin-ketin, orasida tanaffus bilan ketadi."""
        async with site.lock:
            pause = site.last_call + site.gap * site.slow * random.uniform(0.8, 1.3) - time.monotonic()
            if pause > 0:
                await asyncio.sleep(pause)
            began = time.monotonic()
            try:
                return await func(*args)
            finally:
                site.last_call = time.monotonic()
                spent = site.last_call - began
                site.took = site.took * 0.8 + spent * 0.2 if site.took else spent

    async def _bus_status(self, t: Trip) -> Status:
        if t.open <= 0:
            return Status(t, 0)
        if not t.checkable:
            return Status(t, t.open, verified=False)
        site = self.sites["bus"]
        seats = await self._call(site, site.client.seats, t)
        return Status(t, len(seats), seats, held=max(0, t.open - len(seats)))

    async def scan(self, mode: str, job: tuple, dates: list[str], want):
        """Ishni bajaradi, har bir reys natijasini tayyor bo'lishi bilan qaytaradi.

        `want(reys)` — avtobusda joylar xaritasini ochish kerakmi.
        """
        site = self.sites[mode]
        if mode == "train":
            for t in await self._call(site, site.client.trains, *job):
                yield Status(t, t.open)
            return
        left = list(dates)
        while left:
            trips, covered = await self._call(site, site.client.trips, job[0], job[1], left[0])
            left = [d for d in left[1:] if d not in covered]
            trips = [t for t in trips if t.date in dates]
            for t in sorted(trips, key=lambda t: t.open <= 0):   # avval joyi bor reyslar
                yield await self._bus_status(t) if t.open <= 0 or want(t) else Status(t, t.open, verified=False)

    # ------------------------------------------------------------ xabar berish qarori

    async def deliver(self, w: Watch, st: Status, quiet: bool = False) -> None:
        async with self._locks[w.id]:
            t, free, ts = st.trip, free_for(w, st), time.time()
            s = self.db.seen(w.id, t.mode, t.key, t.date)
            if free >= w.need:
                if quiet:                                          # hozirgina ekranda ko'rsatildi
                    s.state, s.acked = "yes", 1
                elif s.state != "yes":
                    booking = bool(self.booker) and self.booker.offer(w, st)      # avtobus: bron xabardan ham oldin boshlanadi
                    s.msg_id, s.text = await self.tell.alert(w, st, 1, booking)
                    s.state, s.acked, s.alerts, s.alert_at, s.since = "yes", int(booking), 1, ts, ts
                elif self.booker and self.booker.retry(w, st):     # bron sayt javob bermagani uchun o'xshamagan edi, joy hali bor
                    return
                elif (not s.acked and s.alerts < MAX_ALERTS and ts - s.alert_at >= self.cfg.remind
                      and self.db.waiting(w.id) <= MAX_REMIND):
                    old = s.msg_id
                    s.msg_id, s.text = await self.tell.alert(w, st, s.alerts + 1)
                    s.alerts, s.alert_at = s.alerts + 1, ts
                    await self.tell.delete(w.user_id, old)
                else:
                    return
            elif self._ours(w):
                return
            else:
                get_ready = st.held >= w.need and not quiet and ts - s.held_at > HELD_EVERY
                if s.state != "yes" and not get_ready:
                    return
                if s.state == "yes":
                    if s.msg_id:
                        await self.tell.gone(w, s)
                    s.state, s.msg_id, s.acked = "no", None, 0
                if get_ready:
                    await self.tell.held(w, st)
                    s.held_at = ts
            self.db.save_seen(s)

    def _ours(self, w: Watch) -> bool:
        """Joyni hozir botning o'zi band qilyapti: "joy ketdi" deb adashtirmaymiz, natijani bron xabari aytadi. O'xshamasa, holatni
        keyingi tekshiruv to'g'rilaydi."""
        return bool(self.booker) and w.id in self.booker.busy

    async def _deliver(self, w: Watch, st: Status) -> None:
        async with self._senders:
            try:
                await self.deliver(w, st)
            except Exception as e:   # Telegram javob bermadi: holat saqlanmadi, keyingi tekshiruvda qayta yuboriladi
                log.warning("Xabar yuborilmadi (kuzatuv %s): %r", w.id, e)

    async def dispatch(self, mode: str, job: tuple, st: Status) -> None:
        """Bitta reys natijasini shu yo'nalishni kutayotgan hammaga yetkazadi: bir vaqtda, navbat kutdirmasdan."""
        watches = [w for w in self._watchers(mode, job) if fits(w, st.trip)]
        if len(watches) == 1:
            await self._deliver(watches[0], st)
        elif watches:
            await asyncio.gather(*(self._deliver(w, st) for w in watches))
        if mode == "bus":
            self._plan_hot(job, st, min((w.need for w in watches), default=0))

    def _plan_hot(self, job: tuple, st: Status, need: int) -> None:
        key = (job, st.trip.date, st.trip.key)
        self.hot.pop(key, None)
        if (need and st.verified and st.trip.checkable and st.trip.open > 0 and st.free < need + 3
                and len(self.hot) < MAX_HOT):
            self.hot[key] = (time.monotonic() + self.cfg.hot_every, st.trip)

    async def _close_missing(self, mode: str, job: tuple, dates: list[str], keys: set) -> None:
        """Reys ro'yxatdan butunlay yo'qolgan bo'lsa, eski xabarni "ketdi" deb belgilaymiz."""
        for w in self._watchers(mode, job):
            for s in self.db.seen_open(w.id, mode):
                if s.date in dates and (s.date, s.key) not in keys and not self._ours(w):
                    if s.msg_id:
                        await self.tell.gone(w, s)
                    s.state, s.msg_id, s.acked = "no", None, 0
                    self.db.save_seen(s)

    # ------------------------------------------------------------ xatolarni boshqarish

    def _people(self, mode: str) -> set[int]:
        return {w.user_id for w in self.db.watches(active=True) if mode in w.modes}

    async def _ok(self, site: Site) -> None:
        warned = site.warned
        site.fails, site.fail_since, site.backoff, site.warned, site.error = 0, 0, 0, False, None
        site.last_ok = now()
        site.checks += 1
        if site.slow > 1 and time.monotonic() - site.slow_at > 3600:
            site.slow, site.slow_at = site.slow / 2, time.monotonic()
        if warned:
            for uid in self._people(site.mode):
                await self.tell.up(uid, site.client.title)

    async def _failed(self, site: Site, e: SiteError) -> None:
        ts, title = time.time(), site.client.title
        site.fails += 1
        site.fail_since = site.fail_since or ts
        site.error = e
        if isinstance(e, SiteBlocked):
            site.backoff = min(max(site.backoff * 2, 300), 3600)
            wait = max(e.retry_after, site.backoff)
            site.slow, site.slow_at = min(site.slow * 2, 8), time.monotonic()
        else:
            wait = min(15 * 2 ** min(site.fails - 1, 4), 240)
            if site.fails % 3 == 0:
                await site.client.reset()
        site.paused_until = time.monotonic() + wait
        log.warning("%s: %s — %d soniyadan keyin qayta urinamiz", title, e, wait)
        if not site.warned and (isinstance(e, SiteBlocked) or ts - site.fail_since >= self.cfg.warn_after):
            site.warned = True
            for uid in self._people(site.mode):
                await self.tell.down(uid, title, e, now() + timedelta(seconds=wait))

    @staticmethod
    def rail_break() -> bool:
        """Ekspress-3 tizimining har kungi texnik tanaffusi: 02:30–03:00."""
        t = now()
        return t.hour == 2 and t.minute >= 30

    # ------------------------------------------------------------ asosiy sikl

    def _want(self, mode: str, job: tuple):
        """Xarita kerak: hali xabar berilmagan yoki joyi oz qolgan reyslar uchun."""
        watches = self._watchers(mode, job)

        def want(t: Trip) -> bool:
            return any(t.open < w.need + PLENTY or self.db.seen(w.id, t.mode, t.key, t.date).state != "yes"
                       for w in watches if fits(w, t))
        return want

    async def step(self, mode: str) -> float:
        """Navbatdagi bitta ishni bajaradi va keyingisigacha necha soniya kutishni qaytaradi."""
        site, clock = self.sites[mode], time.monotonic()
        jobs = self.jobs(mode)
        site.next = {k: v for k, v in site.next.items() if k in jobs or v > clock - 600}
        if mode == "bus":
            self.hot = {k: v for k, v in self.hot.items() if k[0] in jobs and k[1] in jobs[k[0]]}
        if not jobs:
            return IDLE
        if site.paused_until > clock:
            return min(site.paused_until - clock, 30)
        if mode == "train" and self.rail_break():
            return 60
        queue = [(site.next.get(k, 0), 0, k) for k in jobs]
        if mode == "bus":
            queue += [(due, 1, k) for k, (due, _) in self.hot.items()]
        due, is_hot, key = min(queue, key=lambda x: x[0])       # eng uzoq kutgani birinchi: navbat hammaga bir xil
        if due > clock:
            return max(0.1, due - clock)
        try:
            if is_hot:
                _, trip = self.hot.pop(key)
                await self.dispatch(mode, key[0], await self._bus_status(trip))
            else:
                await self._run_job(site, key, jobs[key])
            await self._ok(site)
            return 0
        except SiteError as e:
            await self._failed(site, e)
            return 1

    async def _run_job(self, site: Site, job: tuple, dates: list[str]) -> None:
        site.next[job] = time.monotonic() + site.every * site.slow * random.uniform(0.9, 1.1)
        items = {}
        async for st in self.scan(site.mode, job, dates, self._want(site.mode, job)):
            items[(st.trip.date, st.trip.key)] = st
            await self.dispatch(site.mode, job, st)
        await self._close_missing(site.mode, job, dates, set(items))
        self.cache[(site.mode, job)] = (time.time(), set(dates), items)

    async def loop(self, mode: str) -> None:
        site = self.sites[mode]
        while True:
            try:
                delay = await self.step(mode)
            except Exception:
                log.exception("Kutilmagan xato (%s)", mode)
                delay = 10
            if delay > 0:
                try:
                    await asyncio.wait_for(site.wake.wait(), delay)
                except asyncio.TimeoutError:
                    pass
                site.wake.clear()

    async def housekeeping(self) -> None:
        """O'tib ketgan kunlarni olib tashlaydi va jurnalga bot ishlayotganini yozib turadi."""
        for n in count():
            try:
                parts = [f"{s.client.title} {s.checks} marta, oxirgisi {s.last_ok:%H:%M:%S}"
                         + (f", hozir xato: {s.error}" if s.fails else "") for s in self.sites.values() if s.last_ok]
                if self.cfg.light:
                    parts.append("xotira {}/{} MB".format(*memory(self.cfg.memory)))
                if parts and n % 5 == 0:
                    log.info("Ishlayapti: %s", "; ".join(parts))
                today, alive = now().date().isoformat(), set()
                for w in self.db.watches():
                    left = [d for d in w.dates if d >= today]
                    if not left:
                        self.db.delete(w.id)
                        self.db.log(w.user_id, "watch_end", self.tell.title(w))
                        await self.tell.expired(w)
                        continue
                    alive.add(w.id)
                    if left != w.dates:
                        w.dates = left
                        self.db.save(w)
                for wid in [x for x, lock in self._locks.items() if x not in alive and not lock.locked()]:
                    del self._locks[wid]
                await self.tell.wipe()                     # yo'lovchi ma'lumoti ko'rsatilgan xabarlar suhbatda qolib ketmasin
                self.db.prune_events()
            except Exception:
                log.exception("Tozalashda xato")
            await asyncio.sleep(TIDY)

    async def run(self) -> None:
        await asyncio.gather(self.loop("bus"), self.loop("train"), self.housekeeping())

    # ------------------------------------------------------------ foydalanuvchi so'raganda

    async def check(self, w: Watch, progress=None) -> tuple[list[Status], dict[str, SiteError]]:
        """Kuzatuvni hozir tekshiradi. Natija darhol ekranda ko'rinadi, shuning uchun alohida signal bermaydi.

        Qaytaradi: topilgan reyslar va {transport: xato}. `progress({transport: (bajarildi, jami)}, topilgan)`
        jarayonni ko'rsatib turish uchun.
        """
        todo = {mode: self.jobs(mode, [w]) for mode in w.modes}
        first, done = w.id in self.checking, {mode: (0, len(jobs)) for mode, jobs in todo.items()}
        found, problems = [], {}

        async def run(mode: str) -> None:
            site, jobs = self.sites[mode], todo[mode]
            fresh = 15 if first or len(jobs) <= 4 else self.cycle(mode) * 1.5   # uzun oraliq fonda aylanib turibdi
            for i, (job, dates) in enumerate(jobs.items(), 1):
                try:
                    found.extend(await self._check_job(site, job, dates, w, fresh))
                except SiteError as e:
                    problems[mode] = e
                    return
                done[mode] = (i, len(jobs))
                if progress:
                    await progress(done, self._sorted(found))

        await asyncio.gather(*(run(mode) for mode in todo))
        if not w.paused:
            await self._quiet(w, found)
        for site in self.sites.values():
            site.wake.set()
        return self._sorted(found), problems

    @staticmethod
    def _sorted(found: list[Status]) -> list[Status]:
        return sorted((st for st in found if st.trip.depart > now()), key=lambda st: (st.trip.depart, st.trip.label))

    async def _quiet(self, w: Watch, found: list[Status]) -> None:
        for st in found:
            if fits(w, st.trip):
                await self.deliver(w, st, quiet=True)
                if st.trip.mode == "bus":
                    self._plan_hot(route(w, "bus"), st, w.need)

    def find(self, w: Watch, mode: str, date: str, key: str) -> Status | None:
        """Oxirgi tekshiruvda ko'ringan aynan shu reys."""
        return next((st for st in self.known(w) if (st.trip.mode, st.trip.date, st.trip.key) == (mode, date, key)), None)

    def known(self, w: Watch) -> list[Status]:
        """Oxirgi tekshiruvlardan ma'lum bo'lgan natijalar."""
        out = []
        for mode in w.modes:
            for job in self.jobs(mode, [w]):
                out += [st for st in self.cache.get((mode, job), (0, set(), {}))[2].values() if st.trip.date in w.dates]
        return self._sorted(out)

    async def settle(self, w: Watch) -> None:
        """Filtr o'zgardi: hozir ma'lum joylar ekranda ko'rsatiladi, signal esa faqat yangi chiqqaniga yuboriladi."""
        self.db.forget(w.id)
        await self._quiet(w, self.known(w))
        for site in self.sites.values():
            site.wake.set()

    async def _check_job(self, site: Site, job: tuple, dates: list[str], w: Watch, fresh: float) -> list[Status]:
        ts, have, items = self.cache.get((site.mode, job), (0, set(), {}))
        if time.time() - ts < fresh and set(dates) <= have:
            return [st for st in items.values() if st.trip.date in dates]
        if site.paused_until > time.monotonic():
            raise site.error or SiteError("x_pause")
        if site.mode == "train" and self.rail_break():
            raise SiteError("x_night")
        opened = 0

        def want(t: Trip) -> bool:   # reyslar juda ko'p bo'lsa, xaritani faqat dastlabki 6 tasida ochamiz
            nonlocal opened
            opened += fits(w, t)
            return fits(w, t) and opened <= 6

        try:
            got = [st async for st in self.scan(site.mode, job, dates, want)]
        except SiteError as e:
            await self._failed(site, e)
            raise
        await self._ok(site)
        self.cache[(site.mode, job)] = (time.time(), set(dates), {(s.trip.date, s.trip.key): s for s in got})
        if set(self.jobs(site.mode).get(job, dates)) <= set(dates):
            site.next[job] = time.monotonic() + site.every * site.slow
        return got
