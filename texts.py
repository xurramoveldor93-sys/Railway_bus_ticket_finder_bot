"""Matnlarni yig'ish: sana, natija, signal. Matnlarning o'zi i18n.py da."""
from __future__ import annotations

import time
from datetime import date, datetime, timedelta
from html import escape as _escape

import places
from config import TZ, now
from i18n import MONTHS, ORDER, WEEK, t
from sites import BERTHS, SiteError, Status, Trip
from storage import Seen, Watch
from watcher import fits, free_for, matching

ICON = {"bus": "🚌", "train": "🚆"}


def escape(text: str) -> str:
    return _escape(text, quote=False)


# ---------------------------------------------------------------- sana, vaqt, pul

def money(n: int | None, lang: str = "uz") -> str:
    return f"{n:,}".replace(",", " ") + f" {t(lang, 'sum')}" if n else ""


def clock(ts: float) -> str:
    """Toshkent vaqti: 14:52"""
    return f"{datetime.fromtimestamp(ts, TZ):%H:%M}"


def month(d: date, lang: str) -> str:
    return ("-" if lang == "uz" else " ") + MONTHS[lang][d.month - 1]


def day(d: date | str, week: bool = False, lang: str = "uz") -> str:
    d = date.fromisoformat(d) if isinstance(d, str) else d
    return f"{d.day}{month(d, lang)}" + (f", {WEEK[lang][d.weekday()]}" if week else "")


def days(dates: list[str], lang: str = "uz") -> str:
    """Ketma-ket kunlarni oraliq qilib yozadi: '28-dekabr – 5-yanvar', '28, 30-dekabr'."""
    known = set(map(date.fromisoformat, dates))
    runs: list[list[date]] = []
    for d in sorted(known):
        if runs and (d - runs[-1][-1]).days == 1 and (len(runs[-1]) > 1 or d + timedelta(days=1) in known):
            runs[-1].append(d)
        else:
            runs.append([d])
    out = []
    for i, r in enumerate(runs):
        first, last = r[0], r[-1]
        after = runs[i + 1] if i + 1 < len(runs) else None
        if first.month != last.month:
            out.append(f"{day(first, lang=lang)} – {day(last, lang=lang)}")
            continue
        text = str(first.day) if first == last else f"{first.day}–{last.day}"
        # keyingi kunlar ham shu oyda bo'lsa, oy nomini oxirida bir marta yozamiz
        joined = after and after[0].month == after[-1].month == last.month
        out.append(text if joined else text + month(last, lang))
    return ", ".join(out)


def pace(seconds: float, lang: str = "uz") -> str:
    if seconds < 75:
        return t(lang, "pace_1")
    n = f"{round(seconds / 30) / 2:g}"
    return t(lang, "pace_n", n=n if lang == "en" else n.replace(".", ","))


def way(trip: Trip, lang: str) -> str:
    h, m = divmod(int((trip.arrive - trip.depart).total_seconds() // 60), 60)
    return t(lang, "hm", h=h, m=m) if h and m else t(lang, "h", h=h) if h else t(lang, "m", m=m)


def times(trip: Trip, lang: str) -> str:
    """Ro'yxat uchun qisqa: '21:13 → 11:16 (29-dekabr)'."""
    if not trip.arrive:
        return f"{trip.depart:%H:%M} → ?"
    later = f" ({day(trip.arrive.date(), lang=lang)})" if trip.arrive.date() != trip.depart.date() else ""
    return f"{trip.depart:%H:%M} → {trip.arrive:%H:%M}{later}"


# ---------------------------------------------------------------- kuzatuv

def place(pid: str, lang: str = "uz") -> str:
    return places.get(pid).label(lang)


def route(w: Watch, lang: str = "uz") -> str:
    return f"{place(w.frm, lang)} → {place(w.dest, lang)}"


def title(w: Watch, lang: str = "uz") -> str:
    icons = "".join(ICON[m] for m in ("train", "bus") if m in w.modes)
    return f"{icons} {route(w, lang)} · {days(w.dates, lang)}"


def name(trip: Trip, lang: str = "uz") -> str:
    """Reys nomi vaqtsiz: '080Ф Yo'lovchi' yoki 'Toshkent - Termiz'."""
    return trip.names[ORDER.index(lang)] or (trip.label if trip.mode == "train" else trip.label.split(" ", 1)[-1])


def link(trip: Trip, lang: str) -> str:
    """Reysning o'zini ochadigan havola; poyezd sayti foydalanuvchi tilida ochiladi."""
    return trip.url.replace("/uz/pages/", f"/{lang}/pages/")


def car(kind: str, lang: str) -> str:
    try:
        return t(lang, kind)
    except KeyError:
        return kind


def berth(code: str, lang: str) -> str:
    """down -> 'pastki', side_up -> 'yon yuqori'."""
    return t(lang, f"berth_{code}")


def filters(w: Watch, lang: str = "uz") -> str:
    parts = [t(lang, "need", n=w.need)]
    if w.only:
        parts.append(t(lang, "only", x=", ".join(x.split(" ")[0] for x in w.only)))   # poyezd raqami yoki avtobus vaqti
    if w.classes:
        parts.append(t(lang, "cars", x=", ".join(car(c, lang) for c in w.classes)))
    if w.berths:
        parts.append(t(lang, "berths", x=", ".join(berth(b, lang) for b in w.berths)))
    return "; ".join(parts)


def head(w: Watch, lang: str, who: str = "") -> str:
    """`who`: avtobusda avto-bron shu yo'lovchi nomiga."""
    text = f"<b>{escape(title(w, lang))}</b>\n<i>{escape(filters(w, lang))}</i>"
    return text + (f"\n{t(lang, 'auto_for', x=escape(who))}" if who else "")


def mention(user) -> str:
    """Admin uchun: ismini bossa, suhbati ochiladi."""
    name = f'<a href="tg://user?id={user["id"]}">{escape(user["name"] or str(user["id"]))}</a>'
    return name + (f" @{escape(user['username'])}" if user["username"] else "")


def seat_name(seat: int, lang: str) -> str:
    """Avtobusda: '13-joy'."""
    return t(lang, "seat_bus", n=seat)


def trip_title(w: Watch, trip: Trip, lang: str = "uz") -> str:
    """Bitta qatorda: '🚆 Toshkent → Boysun · 129Ф Yo'lovchi · 25-dekabr, 23:15'."""
    return f"{ICON[trip.mode]} {route(w, lang)} · {name(trip, lang)} · {day(trip.depart.date(), lang=lang)}, {trip.depart:%H:%M}"


# ---------------------------------------------------------------- signal

def seat_lines(w: Watch, st: Status, lang: str) -> list[str]:
    trip = st.trip
    if trip.mode == "train":
        out = []
        for c, free in matching(w, st):
            if free:
                line = t(lang, "a_car", x=escape(car(c.name, lang)), n=free)
                line += f", {money(c.price, lang)}" if c.price else ""
                berths = [f"{berth(b, lang)} {getattr(c, b)}" for b in w.berths or BERTHS if getattr(c, b)]
                out.append(line + (f" ({', '.join(berths)})" if berths else ""))
        return out
    line = t(lang, "a_free", n=st.free)
    if st.seats and len(st.seats) <= 12:
        line += t(lang, "a_nums", x=", ".join(map(str, st.seats)))
    if not st.verified:
        line += t(lang, "a_unsure")
    return [line] + ([f"💰 {money(trip.price, lang)}"] if trip.price else [])


def alert_body(w: Watch, st: Status, lang: str) -> str:
    trip = st.trip
    what = " · ".join(x for x in (name(trip, lang), trip.info) if x)
    lines = [f"<b>{escape(route(w, lang))}</b>", f"{ICON[trip.mode]} {escape(what)}", "",
             t(lang, "a_dep", d=day(trip.depart.date(), True, lang), t=f"{trip.depart:%H:%M}")]
    if trip.arrive:
        lines += [t(lang, "a_arr", d=day(trip.arrive.date(), True, lang), t=f"{trip.arrive:%H:%M}"),
                  t(lang, "a_way", x=way(trip, lang))]
    else:
        lines.append(t(lang, "a_arr_no"))
    return "\n".join([*lines, *seat_lines(w, st, lang)])


def alert(w: Watch, st: Status, n: int, lang: str, note: str = "") -> str:
    """`note`: bot shu joyni hozir o'zi band qilyapti (avtobus). Bo'lmasa, joyni saytda qanday olish aytiladi."""
    first = t(lang, f"a_{st.trip.mode}") if n == 1 else t(lang, f"a_{st.trip.mode}_n", n=n)
    tail = "\n\n" + t(lang, "a_seen", x=f"{now():%H:%M:%S}") + ("\n\n" + note if note else "\n" + t(lang, f"a_how_{st.trip.mode}"))
    return f"{first}\n{alert_body(w, st, lang)}{tail}"


def logged(w: Watch, st: Status) -> str:
    """Jurnal uchun bitta qator: 'Toshkent → Termiz · 28-dekabr 21:13 · 129Ф Yo'lovchi · 5 joy'."""
    trip = st.trip
    return f"{ICON[trip.mode]} {route(w)} · {day(trip.depart.date())} {trip.depart:%H:%M} · {name(trip)} · {free_for(w, st)} joy"


def brief(w: Watch, st: Status, lang: str) -> str:
    """Joy ketgandan keyin suhbatda qoladigan qisqa yozuv."""
    kinds = ", ".join(f"{car(c.name, lang)} {n}" for c, n in matching(w, st) if n) if st.trip.classes else t(lang, "r_seats", n=st.free)
    return f"{escape(trip_title(w, st.trip, lang))}\n💺 {escape(kinds)}"


def gone(s: Seen, lang: str) -> str:
    """Joy bor edi, endi yo'q: qachon chiqqani va qancha turgani bilan."""
    since = s.since or s.alert_at
    lived = max(1, round((time.time() - since) / 60))
    return t(lang, "gone", a=f"{datetime.fromtimestamp(since, TZ):%H:%M}", b=f"{now():%H:%M}", n=lived, x=s.text)


def held(w: Watch, st: Status, every: float, lang: str) -> str:
    trip = st.trip
    where = f"{escape(route(w, lang))}, {day(trip.depart.date(), lang=lang)}, {trip.depart:%H:%M}"
    return t(lang, "held", x=where, n=st.held, s=f"{every:.0f}")


# ---------------------------------------------------------------- qidiruv natijasi

def searching(done: dict[str, tuple[int, int]], lang: str) -> str:
    """Qidiruv paytida qaysi transport tekshirilayotgani alohida ko'rinib turadi."""
    lines = []
    for mode, (ready, total) in done.items():
        if ready >= total:
            lines.append(f"{ICON[mode]} {t(lang, f's_{mode}_ok')} ✅")
        else:
            lines.append(f"{ICON[mode]} {t(lang, f's_{mode}')} ⏳"
                         + (f" {t(lang, 's_days', a=ready, b=total)}" if total > 1 else ""))
    return "\n".join(lines)


def report(w: Watch, found: list[Status], problems: dict[str, SiteError], lang: str, limit: int = 12,
           final: bool = True) -> str:
    """Natija: poyezd va avtobus alohida bo'limda. Reyslar ko'p bo'lsa, faqat joyi borlari ko'rsatiladi."""
    parts = []
    for mode in w.modes:
        every = [st for st in found if st.trip.mode == mode]
        if not every and not final and mode not in problems:
            continue
        lines = [f"{ICON[mode]} <b>{t(lang, mode.upper())}</b>" + (f" <i>({t(lang, 'r_legend')})</i>" if every else "")]
        shown = every if len(every) <= limit else [st for st in every if fits(w, st.trip) and (free_for(w, st) or st.held)]
        last = ""
        for st in shown[:limit]:
            if st.trip.date != last:
                last = st.trip.date
                lines.append(f"<b>{day(last, True, lang)}</b>")
            lines.append(_row(w, st, lang))
        if len(shown) > limit:
            lines.append(t(lang, "r_more", n=len(shown) - limit))
        if len(every) > len(shown):
            lines.append(t(lang, "r_rest" if shown else "r_none", n=len(every) - len(shown)))
        if any(not st.trip.arrive for st in shown[:limit]):
            lines.append(f"<i>{t(lang, 'r_unknown')}</i>")
        if mode in problems:
            lines.append(t(lang, "r_failed", x=escape(problems[mode].text(lang))))
        elif not every:
            lines.append(t(lang, "r_no_trips"))
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def _row(w: Watch, st: Status, lang: str) -> str:
    trip, free = st.trip, free_for(w, st)
    if free >= w.need:
        mark, note = "🟢", t(lang, "r_seats", n=free)
        if trip.mode == "train":
            note = ", ".join(f"{car(c.name, lang)} {n}" for c, n in matching(w, st) if n)
        note = f"<b>{escape(note)}</b>"
    elif free:
        mark, note = "🟡", t(lang, "r_few", n=free, k=w.need)
    elif st.held:
        mark, note = "⏳", t(lang, "r_held", n=st.held)
    else:
        mark, note = "🔴", t(lang, "r_no")
    line = f"{mark} {times(trip, lang)} · {escape(name(trip, lang))} · {note}"
    if free:                             # joyi bor reysni shu yerdan ochsa bo'ladi
        line += f' · <a href="{_escape(link(trip, lang))}">{t(lang, "r_pick")}</a>'
    return line if fits(w, trip) else f"<i>{line} · {t(lang, 'r_skip')}</i>"
