# Google OAuth Integratsiyasi

Bu botda Google OAuth qo'shildi, shunda foydalanuvchilar Google orqali ro'yxatdan o'tishi mumkin.

## O'zgarishlar

### 1. Yangi fayllar
- `oauth.py` - Google OAuth bilan ishlash uchun modul

### 2. O'zgartirilgan fayllar
- `.env.example` - OAuth sozlamalari qo'shildi
- `config.py` - OAuth parametrlari qo'shildi
- `bot.py` - OAuth callback va login tugmasi qo'shildi

## Sozlash

### 1. Google Console'da OAuth yaratish

1. [Google Cloud Console](https://console.cloud.google.com/) ga kiring
2. Yangi project yarating yoki mavjudni tanlang
3. **APIs & Services** → **Credentials** → **Create Credentials** → **OAuth client ID**
4. Application type: **Web application**
5. Authorized redirect URIs:
   - Local: `http://localhost:PORT/oauth/callback`
   - Render/Server: `https://nomi.onrender.com/oauth/callback`
6. Client ID va Client Secret ni oling

### 2. .env faylga sozlamalarni qo'shing

```env
GOOGLE_CLIENT_ID=sizning_client_id
GOOGLE_CLIENT_SECRET=sizning_client_secret
OAUTH_CALLBACK_URL=https://nomi.onrender.com/oauth/callback
```

### 3. Serverda ishlatish

Render yoki boshqa serverda `PORT` muhit o'zgaruvchisini o'rnatishingiz kerak (masalan, `PORT=8080`).

## Ishlash tartibi

1. Foydalanuvchi `/start` buyrug'ini yuboradi
2. Agar Google OAuth sozlangan bo'lsa va foydalanuvchi ro'yxatdan o'tmagan bo'lsa:
   - "🔐 Google bilan kirish" tugmasi chiqadi
3. Foydalanuvchi tugmani bosadi → Google login sahifasi ochiladi
4. Foydalanuvchi Google bilan kiradi
5. Google botning callback URL ga qaytaradi
6. Bot foydalanuvchi ma'lumotini oladi va bazaga yozadi
7. Agar bu birinchi foydalanuvchi bo'lsa, u admin bo'ladi
8. Foydalanuvchiga menyu yuboriladi

## Admin panel

Admin paneli hali ham `OWNER_ID` orqali ishlaydi. Google orqali kirgan birinchi foydalanuvchi admin bo'ladi, lekin siz `.env` da `OWNER_ID` ni ham belgilashni tavsiya qilaman.

## Boshqa foydalanuvchilar

Boshqa foydalanuvchilar:
- Google orqali ro'yxatdan o'tishi mumkin
- O'z profillarini yaratishi mumkin (👤 Yo'lovchilar bo'limi)
- Pro tarifda avto-bron qilishi mumkin
