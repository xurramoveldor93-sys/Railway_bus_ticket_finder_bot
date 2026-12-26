"""Google OAuth integration: foydalanuvchilarni Google orqali autentifikatsiya qilish."""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import secrets
import urllib.parse
from dataclasses import dataclass
from typing import Callable

import aiohttp

from config import Config

log = logging.getLogger("oauth")

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
]


@dataclass
class GoogleUser:
    id: str
    email: str
    name: str
    picture: str
    verified_email: bool


def generate_state() -> str:
    """OAuth uchun xavfsiz state qiymati."""
    return secrets.token_urlsafe(32)


def get_auth_url(cfg: Config, state: str) -> str:
    """Google OAuth login URL generatsiya qiladi."""
    params = {
        "client_id": cfg.google_client_id,
        "redirect_uri": cfg.oauth_callback_url,
        "scope": " ".join(SCOPES),
        "response_type": "code",
        "state": state,
        "access_type": "offline",
        "prompt": "consent",
    }
    return f"{GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}"


async def exchange_code_for_token(cfg: Config, code: str) -> dict:
    """OAuth kodni access token almashtiradi."""
    data = {
        "code": code,
        "client_id": cfg.google_client_id,
        "client_secret": cfg.google_client_secret,
        "redirect_uri": cfg.oauth_callback_url,
        "grant_type": "authorization_code",
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(GOOGLE_TOKEN_URL, data=data) as resp:
            resp.raise_for_status()
            return await resp.json()


async def get_user_info(access_token: str) -> GoogleUser:
    """Access token orqali foydalanuvchi ma'lumotini oladi."""
    headers = {"Authorization": f"Bearer {access_token}"}
    async with aiohttp.ClientSession() as session:
        async with session.get(GOOGLE_USERINFO_URL, headers=headers) as resp:
            resp.raise_for_status()
            data = await resp.json()
            return GoogleUser(
                id=data["id"],
                email=data["email"],
                name=data["name"],
                picture=data.get("picture", ""),
                verified_email=data.get("verified_email", False),
            )


class OAuthHandler:
    """OAuth callback'ni boshqaradi va foydalanuvchini qayta ishlaydi."""

    def __init__(self, cfg: Config, on_auth: Callable[[GoogleUser, str], None]):
        self.cfg = cfg
        self.on_auth = on_auth  # (GoogleUser, state) -> None

    async def handle_callback(self, code: str, state: str) -> tuple[bool, str]:
        """Callback so'rovini qayta ishlaydi. (success, message) qaytaradi."""
        try:
            token_data = await exchange_code_for_token(self.cfg, code)
            access_token = token_data.get("access_token")
            if not access_token:
                return False, "Access token olinmadi"

            user = await get_user_info(access_token)
            if not user.verified_email:
                return False, "Email tasdiqlanmagan"

            # Foydalanuvchi ma'lumotini qayta ishlash
            self.on_auth(user, state)
            return True, f"Xush kelibsiz, {user.name}!"

        except aiohttp.ClientError as e:
            log.error("OAuth xatosi: %s", e)
            return False, "Google bilan bog'lanishda xatolik"
        except Exception as e:
            log.exception("OAuth callback xatosi")
            return False, "Noma'lum xatolik"


def setup_oauth_routes(app, cfg: Config, on_auth: Callable[[GoogleUser, str], None]) -> None:
    """aiohttp app ga OAuth routes qo'shadi."""
    handler = OAuthHandler(cfg, on_auth)

    async def oauth_callback(request):
        code = request.query.get("code")
        state = request.query.get("state")
        error = request.query.get("error")

        if error:
            return aiohttp.web.Response(text=f"Xatolik: {error}", status=400)

        if not code or not state:
            return aiohttp.web.Response(text="Parametrlar yetmayapti", status=400)

        success, message = await handler.handle_callback(code, state)

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Authentication</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                    background: #f5f5f5;
                }}
                .container {{
                    text-align: center;
                    padding: 40px;
                    background: white;
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .success {{ color: #4CAF50; }}
                .error {{ color: #f44336; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1 class="{'success' if success else 'error'}">
                    {'✅' if success else '❌'} {message}
                </h1>
                <p>Bu oynani yopishingiz mumkin. Telegram botga qayting.</p>
            </div>
        </body>
        </html>
        """
        return aiohttp.web.Response(text=html, content_type="text/html")

    app.router.add_get("/oauth/callback", oauth_callback)
