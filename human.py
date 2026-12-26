"""human.py — Odam xatti-harakatini tabiiy simulyatsiya qilish moduli.

Maqsad: brauzer avtomatizatsiyasida "bot ekanligi" izini kamaytirish.
Bu anti-bot tizimlarini CHETLAB O'TISH emas — bu haqiqiy foydalanuvchi
tajribasini takrorlash. CAPTCHA, rasmli tekshiruv, SMS kod kabi
xavfsizlik qatlamlariga aralashmaydi.
"""
from __future__ import annotations
import asyncio
import math
import secrets
import time
from dataclasses import dataclass
from playwright.async_api import Page, Locator


# ─────────────────────────────────────────────────────────────
# 1. BEZIER EGRISI BO'YICHA SICHQONCHA HARAKATI
# ─────────────────────────────────────────────────────────────
# Haqiqiy odam sichqonchani to'g'ri chiziq bo'yicha emas,
# biroz egri chiziq bo'yicha harakatlantiradi.

@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def distance_to(self, other: Point) -> float:
        return math.hypot(self.x - other.x, self.y - other.y)


def _bezier(t: float, p0: Point, p1: Point, p2: Point, p3: Point) -> Point:
    """Kubik Bezier egri chizig'i: 4 ta nazorat nuqtasi bo'yicha t∈[0,1] dagi nuqta."""
    u = 1 - t
    return Point(
        x=u**3 * p0.x + 3 * u**2 * t * p1.x + 3 * u * t**2 * p2.x + t**3 * p3.x,
        y=u**3 * p0.y + 3 * u**2 * t * p1.y + 3 * u * t**2 * p2.y + t**3 * p3.y,
    )


def _human_path(start: Point, end: Point, steps: int = 0) -> list[Point]:
    """Start → end orasida odamga xos egri chiziqli trayektoriya.

    - Uzoq masofa = ko'proq qadamlar (odam tezroq harakatlanadi)
    - Ikki tasodifiy nazorat nuqtasi egri chiziq hosil qiladi
    - Boshida sekin, o'rtasida tez, oxirida sekin (easing)
    """
    dist = start.distance_to(end)
    if steps <= 0:
        steps = max(12, min(60, int(dist / 8)))

    dx, dy = end.x - start.x, end.y - start.y
    perp_x, perp_y = -dy, dx
    norm = math.hypot(perp_x, perp_y) or 1
    perp_x, perp_y = perp_x / norm, perp_y / norm

    deviation = dist * (0.15 + secrets.randbelow(15) / 100)
    sign1 = 1 if secrets.randbelow(2) else -1
    sign2 = 1 if secrets.randbelow(2) else -1

    p1 = Point(
        start.x + dx * 0.3 + perp_x * deviation * sign1 * 0.6,
        start.y + dy * 0.3 + perp_y * deviation * sign1 * 0.6,
    )
    p2 = Point(
        start.x + dx * 0.7 + perp_x * deviation * sign2 * 0.4,
        start.y + dy * 0.7 + perp_y * deviation * sign2 * 0.4,
    )

    path: list[Point] = []
    for i in range(steps + 1):
        t = i / steps
        eased = _ease_in_out(t)
        pt = _bezier(eased, start, p1, p2, end)
        jitter_x = (secrets.randbelow(100) - 50) / 100
        jitter_y = (secrets.randbelow(100) - 50) / 100
        path.append(Point(pt.x + jitter_x, pt.y + jitter_y))
    return path


def _ease_in_out(t: float) -> float:
    """Silliq tezlashish/sekinlashish."""
    return t * t * (3 - 2 * t)


async def human_move(page: Page, x: float, y: float) -> None:
    """Sichqonchani hozirgi pozitsiyadan (x, y) gacha odamdek harakatlantiradi."""
    try:
        viewport = page.viewport_size or {"width": 1280, "height": 720}
        try:
            cur = await page.evaluate(
                "() => window.__mouse || {x: arguments[0], y: arguments[1]}",
                viewport["width"] / 2, viewport["height"] / 2,
            )
            start = Point(cur.get("x", viewport["width"] / 2), cur.get("y", viewport["height"] / 2))
        except Exception:
            start = Point(viewport["width"] / 2, viewport["height"] / 2)

        end = Point(float(x), float(y))
        path = _human_path(start, end)

        total_dist = start.distance_to(end)
        base_delay = 0.004 + min(0.012, total_dist / 50000)

        for pt in path:
            await page.mouse.move(pt.x, pt.y)
            await page.evaluate(f"window.__mouse = {{x:{pt.x}, y:{pt.y}}}")
            delay = base_delay * (1.5 if secrets.randbelow(5) == 0 else 1.0)
            await asyncio.sleep(delay)
    except Exception:
        await page.mouse.move(x, y)


async def human_click(page: Page, locator: Locator) -> None:
    """Elementga odamdek yaqinlashib, bosish."""
    box = await locator.bounding_box()
    if not box:
        await locator.click()
        return

    margin_x = box["width"] * 0.1
    margin_y = box["height"] * 0.1
    target_x = box["x"] + margin_x + secrets.randbelow(int(box["width"] * 0.8))
    target_y = box["y"] + margin_y + secrets.randbelow(int(box["height"] * 0.8))

    await human_move(page, target_x, target_y)
    await asyncio.sleep(0.08 + secrets.randbelow(120) / 1000)

    await page.mouse.down()
    await asyncio.sleep(0.04 + secrets.randbelow(60) / 1000)
    await page.mouse.up()


# ─────────────────────────────────────────────────────────────
# 2. TABIIY KLAVIATURA KIRITISH
# ─────────────────────────────────────────────────────────────
_BASE_DELAY_MIN = 75
_BASE_DELAY_MAX = 155
_COMMON_CHARS = set("aeioubcdlmnoprst AEIOUBCDLMNOPRST")


def _char_delay(char: str) -> int:
    """Bitta harf uchun kechikish (ms)."""
    base = _BASE_DELAY_MIN + secrets.randbelow(_BASE_DELAY_MAX - _BASE_DELAY_MIN)
    if char == " ":
        return int(base * 0.75)
    if char.isdigit():
        return int(base * 0.85)
    if char in _COMMON_CHARS:
        return int(base * 0.9)
    return int(base * 1.15)


async def human_type(locator: Locator, text: str, *,
                     mistake_prob: float = 0.0,
                     pause_after_chars: int = 0) -> None:
    """Matnni odamdek harfma-harf kiritadi."""
    if not hasattr(locator, "press_sequentially"):
        raise TypeError("Locator kerak")

    await locator.click()
    await asyncio.sleep(0.15 + secrets.randbelow(100) / 1000)

    if pause_after_chars <= 0:
        pause_after_chars = 5 + secrets.randbelow(6)

    for i, char in enumerate(text):
        if mistake_prob > 0 and secrets.random() < mistake_prob:
            wrong = chr(ord(char) + (1 if secrets.randbelow(2) else -1))
            await locator.press_sequentially(wrong, delay=_char_delay(wrong))
            await asyncio.sleep(0.15 + secrets.randbelow(200) / 1000)
            await locator.press("Backspace")
            await asyncio.sleep(0.1 + secrets.randbelow(150) / 1000)

        await locator.press_sequentially(char, delay=_char_delay(char))

        if pause_after_chars and (i + 1) % pause_after_chars == 0:
            await asyncio.sleep(0.2 + secrets.randbelow(300) / 1000)
        elif secrets.randbelow(20) == 0:
            await asyncio.sleep(0.1 + secrets.randbelow(150) / 1000)


# ─────────────────────────────────────────────────────────────
# 3. TABIIY SCROLL
# ─────────────────────────────────────────────────────────────
async def human_scroll(page: Page, direction: int = 1, distance: int = 0) -> None:
    """Sahifani odamdek scroll qiladi."""
    if distance <= 0:
        distance = 100 + secrets.randbelow(300)

    viewport = page.viewport_size or {"height": 720}
    distance = min(distance, viewport["height"])

    steps = max(3, distance // 40)
    per_step = distance / steps

    for _ in range(steps):
        delta = per_step * (0.8 + secrets.randbelow(40) / 100)
        await page.mouse.wheel(0, delta * direction)
        await asyncio.sleep(0.02 + secrets.randbelow(40) / 1000)

    await asyncio.sleep(0.15 + secrets.randbelow(200) / 1000)


async def human_browse(page: Page) -> None:
    """Sahifani 'ko'zdan kechirish' — scroll pastga, biroz kutish, scroll tepaga."""
    await human_scroll(page, direction=1)
    await asyncio.sleep(0.3 + secrets.randbelow(500) / 1000)

    if secrets.randbelow(3) == 0:
        await human_scroll(page, direction=-1, distance=50 + secrets.randbelow(80))
        await asyncio.sleep(0.2 + secrets.randbelow(300) / 1000)


# ─────────────────────────────────────────────────────────────
# 4. FOCUS / VISIBILITY
# ─────────────────────────────────────────────────────────────
async def ensure_focus(page: Page) -> None:
    """Sahifani 'faol' holatga keltiradi."""
    try:
        await page.evaluate("""() => {
            if (document.hidden) {
                try {
                    Object.defineProperty(document, 'hidden', {value: false, configurable: true});
                    Object.defineProperty(document, 'visibilityState', {value: 'visible', configurable: true});
                } catch(e) {}
            }
            window.focus();
            document.dispatchEvent(new Event('visibilitychange'));
            document.dispatchEvent(new Event('focus'));
        }""")
    except Exception:
        pass


async def simulate_idle(page: Page, seconds: float = 0) -> None:
    """Foydalanuvchi 'bo'sh turibdi' — sichqoncha mikro harakati."""
    if seconds <= 0:
        seconds = 1 + secrets.randbelow(3)

    end = time.monotonic() + seconds
    while time.monotonic() < end:
        await asyncio.sleep(0.5 + secrets.randbelow(1000) / 1000)
        try:
            viewport = page.viewport_size or {"width": 1280, "height": 720}
            x = secrets.randbelow(viewport["width"])
            y = secrets.randbelow(viewport["height"])
            await page.mouse.move(x, y, steps=3)
        except Exception:
            break


async def wait_like_human(page: Page, min_s: float = 1.0, max_s: float = 2.5) -> None:
    """Sahifa yuklangandan keyin odamdek biroz kutadi."""
    delay = min_s + secrets.random() * (max_s - min_s)
    await asyncio.sleep(delay)


# ─────────────────────────────────────────────────────────────
# 5. YUQORI DARAJALI API
# ─────────────────────────────────────────────────────────────
class HumanBehavior:
    """Booking.py uchun qulay wrapper."""

    def __init__(self, page: Page):
        self.page = page

    async def move_to(self, x: float, y: float) -> None:
        await human_move(self.page, x, y)

    async def click(self, locator: Locator) -> None:
        await human_click(self.page, locator)

    async def type_into(self, locator: Locator, text: str, **kwargs) -> None:
        await human_type(locator, text, **kwargs)

    async def scroll(self, direction: int = 1, distance: int = 0) -> None:
        await human_scroll(self.page, direction, distance)

    async def browse(self) -> None:
        await human_browse(self.page)

    async def focus(self) -> None:
        await ensure_focus(self.page)

    async def idle(self, seconds: float = 0) -> None:
        await simulate_idle(self.page, seconds)

    async def wait(self, min_s: float = 1.0, max_s: float = 2.5) -> None:
        await wait_like_human(self.page, min_s, max_s)