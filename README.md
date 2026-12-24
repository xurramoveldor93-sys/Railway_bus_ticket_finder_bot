# Chipta kuzatuvchi bot

Poyezd (eticket.uzrailpass.uz) va avtobusda (avtoticket.uz) joy paydo bo'lishi bilan Telegramga xabar beradi.

## Ishga tushirish (Windows)

1. Papkani arxivdan chiqaring, masalan `Desktop\chipta_kuzatuvchi_bot`.
2. `tekshir.bat` ni oching. Ikkala saytda "✅ sayt o'qildi" chiqsa, hammasi joyida.
3. Telegramda **@BotFather** ga `/newbot` yozib, yangi bot oching va tokenini nusxalang.
4. `start.bat` ni oching, tokenni o'sha oynaga qo'ying (sichqonchaning o'ng tugmasi) va Enter bosing. Token faqat shu kompyuterdagi `.env` faylida saqlanadi, uni hech kimga yubormang.
5. Ochilgan havolada **START** ni bosing. Shu bilan bot egasi bo'lasiz.

Oynani yopmang. Bot ishlab turganda Windows o'zi uyquga ketmaydi, lekin noutbuk qopqog'i yopilsa, kompyuter o'chsa yoki internet uzilsa, kuzatuv to'xtaydi. Windows bilan birga ochilsin desangiz, `Win+R` → `shell:startup` papkasiga `start.bat` yorlig'ini qo'ying.

## Foydalanish

Bot eng avval **tilni** so'raydi: o'zbekcha, ruscha yoki inglizcha. Keyin almashtirish: menyudagi **🌐 Til** yoki `/start`. Foydalanuvchilar uchun qo'llanma botning o'zida: **📖 Yo'riqnoma**.

**🎫 Chipta qidirish** birma-bir so'raydi:

1. **Transport:** poyezd, avtobus yoki ikkalasi.
2. **Qayerdan:** avval viloyat, keyin tuman yoki shahar. Tanlangan transport bormaydigan joylar ko'rsatilmaydi.
3. **Qayerga:** xuddi shunday. 5 tagacha manzil belgilash mumkin, har biriga alohida kuzatuv ochiladi.
4. **Vagon** (poyezd uchun): Plaskart, Kupe, SV, O'tirish joyi, Umumiy. Bir nechtasini belgilash mumkin.
5. **Kunlar:** kalendardan tanlang yoki yozib yuboring: `28.12`, `28.12-05.01`, `28-dekabrdan 5-yanvargacha`. Ko'pi bilan 31 kun.
6. **Nechta joy kerak:** 1 dan 4 gacha.

Tuman nomini yozib yuborsangiz ham topadi. Tezroq yo'l: avtoticket.uz dagi reyslar sahifasi havolasini botga yuboring.

Menyuning qolgan tugmalari: **📋 Kuzatuvlarim** (natijani ko'rish, kunlar va reyslarni o'zgartirish, to'xtatish, o'chirish), **🔄 Hozir tekshirish**, **📖 Yo'riqnoma**, **🌐 Til**.

Natijada poyezd va avtobus alohida bo'limda, har bir reysning jo'nash va yetib borish vaqti bilan chiqadi. Joyi bor reys yonida va signalda **🎫 Joyni tanlash** havolasi bo'ladi: u aynan o'sha avtobus yoki poyezdni ochadi. Poyezd saytida vagon tanlash uchun hisobingizga kirgan bo'lishingiz kerak. Avtobus sayti ba'zi yo'nalishlarda (masalan, Sherobod) yetib borish vaqtini bermaydi, o'rnida `?` turadi.

## Admin

Yangi odam tilni tanlaydi, keyin botga ikki yo'l bilan kiradi (ikkalasi ham bir martalik, keyin bot unga ochiq turadi):

- **parolni yozadi** (5 marta xato yozsa, bir soat kutadi), yoki
- **✍️ Administratorga yozish** tugmasini bosib, so'rov yuboradi. So'rov sizga uning ismi va xabari bilan keladi: **✅ Ruxsat berish** yoki **❌ Rad etish** ni bosasiz. Bir odam kuniga ko'pi bilan 3 ta so'rov yubora oladi.

Menyudagi **👑 Admin** faqat sizda ko'rinadi:

- **parol**: birinchi parolni bot o'zi yaratadi. **🔑 Parolni almashtirish** orqali o'zingiznikini qo'yasiz. Oldin kirganlar chiqib ketmaydi.
- **📨 So'rovlar**: javob kutayotgan so'rovlar bo'lsa chiqadi, xabarlar orasida yo'qolib qolmaydi.
- **👥 Foydalanuvchilar**: kim kirgani va nechta qidiruvi borligi. **🚫 Ruxsatini yopish** bosilsa, u odam parol bilan ham qayta kira olmaydi.
- **⚙️ Bot holati**: saytlar oxirgi marta qachon tekshirilgani.

## Sozlamalar

Kerak bo'lsa, `.env` fayliga qo'shing va botni qayta oching:

| Nomi | Odatda | Ma'nosi |
|---|---|---|
| `BUS_EVERY` | 45 | avtobus ro'yxati necha soniyada tekshiriladi (30 dan kam bo'lmaydi) |
| `HOT_EVERY` | 20 | kimdir to'lov qilayotgan reys (15 dan kam bo'lmaydi) |
| `RAIL_EVERY` | 60 | poyezdlar (45 dan kam bo'lmaydi) |
| `LIGHT` | 0 | 1 bo'lsa, brauzer kamroq xotira oladi (serverda yoqilgan) |

Kunlar ko'p bo'lsa, poyezdda har bir kunga navbat sekinroq keladi: 7 kungacha taxminan har daqiqada, 31 kunda har 4 daqiqada. Bot buni o'zi aytadi.

Vaqtlarni kamaytirmaslikni maslahat beraman: poyezd sayti ketma-ket qidiruv ko'paysa, foydalanuvchini vaqtincha bloklaydi va shu internetdan o'zingiz ham chipta ololmay qolishingiz mumkin.

## Serverda ishlatish

Kompyuterga bog'lanib qolmaslik uchun botni serverga qo'yish mumkin. Bitta bot bir vaqtda faqat bitta joyda ishlaydi: **serverda yoqishdan oldin kompyuterdagi qora oynani yoping.**

1. `github.bat` ni oching: kodni GitHub'ga yuklaydi. Token (`.env`) va baza (`data`) yuklanmaydi.
2. [Render](https://dashboard.render.com) da **New → Blueprint** ni bosib, shu omborni tanlang. Sozlamalar `render.yaml` dan o'qiladi.
3. Render so'ragan ikki qiymatni kiriting: `BOT_TOKEN` (@BotFather bergan token) va `OWNER_ID` (Telegram ID raqamingiz, u kompyuterdagi `data/bot.log` da "Bot egasi" qatorida turadi).
4. **Logs** da "ishga tushdi" va 5 daqiqadan keyin "Ishlayapti: ..." chiqsa, bot saytlarni o'qiyapti. Telegramda `/start` bosing.

Bilib qo'ying:

- **Bepul tarif to'g'ri kelmaydi.** 15 daqiqa hech kim kirmasa, u uxlab qoladi va saytlar tekshirilmaydi, baza ham o'chib ketadi. `render.yaml` da eng arzon doimiy tarif yozilgan: 512 MB xotira va 1 GB disk.
- **Baza yangidan boshlanadi:** til, parol va kuzatuvlarni serverda qayta kiritasiz.
- **Sayt serverni rad etishi mumkin,** chunki server chet elda. Bunday bo'lsa, bot Telegramda yozadi: u holda O'zbekistondagi server yoki kompyuter qoladi.
- **Xotira yetmasa** (Render "out of memory" desa), kattaroq tarif kerak.

Boshqa serverda (VPS): `docker build -t chipta-bot .`, keyin `docker run -d --restart=always -v chipta:/data -e BOT_TOKEN=... -e OWNER_ID=... chipta-bot`.

## Fayllar

`bot.py` Telegram qismi · `watcher.py` tekshirish va signal qoidalari · `sites.py` saytlarni o'qish · `places.py` bekat kodlari · `dates.py` yozilgan sanani tushunish · `i18n.py` uch tildagi matnlar · `texts.py` xabarlarni yig'ish · `storage.py` baza (`data/bot.db`) · `check.py` Telegramsiz tekshiruv (natijasi `data/tekshir.log` da) · `Dockerfile`, `render.yaml` server uchun · `github.bat` kodni GitHub'ga yuklash
