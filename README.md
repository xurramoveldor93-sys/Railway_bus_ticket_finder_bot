# Chipta kuzatuvchi bot

Poyezd (eticket.uzrailpass.uz) va avtobusda (avtoticket.uz) joy paydo bo'lishi bilan Telegramga xabar beradi. Pro tarifda avtobus joyini yo'lovchi nomiga o'zi band qiladi va to'lash havolasini beradi, poyezdda esa aynan o'sha poyezd sahifasi bilan birga nusxalanadigan tayyor yo'lovchi ma'lumotini yuboradi.

## Foydalanuvchi uchun

Bot hammaga ochiq, parol yo'q: `/start` → til → qidiruv. Qo'llanma botning o'zida: **📖 Yo'riqnoma**.

| Menyu | Nima qiladi |
|---|---|
| 🎫 Chipta qidirish | transport → qayerdan → qayerga (5 tagacha) → vagon va joy (pastki, yuqori, yon) → kunlar → (Pro) kimga bron → nechta joy |
| 📋 Kuzatuvlarim | natija, reys va vagon filtri, kunlar, to'xtatish, o'chirish |
| 🔄 Hozir tekshirish | hamma qidiruvni hozir tekshiradi |
| 👤 Yo'lovchilar | (Pro) bir nechta odamga profil, profilga kirish va chiqish |
| 🎓 Talabalarga 50% | chegirma shartlari, (Pro) talaba profili va JSHSHIR |
| ⭐️ Tarif | nima bepul, nima Pro'da, narxlar va to'lov |
| ✍️ Adminga yozish | savol adminga boradi, javob shu yerga qaytadi |

Tezroq yo'l: avtoticket.uz dagi reyslar sahifasi havolasini botga yuborish.

## Admin

Menyudagi **👑 Admin** faqat sizda ko'rinadi.

- **💳 Tekshirilmagan cheklar**: foydalanuvchi kartangizga o'tkazib, chek rasmini yuboradi. Pul tushganini ko'rib, **✅ Tasdiqlash** ni bossangiz, Pro o'zi ochiladi.
- **✍️ Javobsiz savollar**: tugma bilan yoki savolga reply qilib javob berasiz.
- **👥 Foydalanuvchilar**: har birining kartasi. Pro berish yoki o'chirish, yozish, bloklash.
- **📊 Statistika**: odamlar, faollik, tushum, signallar, bronlar, eng ko'p qidirilgan yo'nalishlar.
- **💰 Narxlar va karta**: har bir muddat narxi (0 = sotilmaydi) va to'lov tushadigan karta.
- **🧩 Bepul va pullik**: har bir xizmatni bitta bosishda bepul yoki pullik qilasiz, bepul cheklovlar ham shu yerda.
- **🔐 Bron hisoblari**: avtobus uchun bitta umumiy hisob, hamma foydalanuvchining joyi shundan band qilinadi. Ulash va uzish shu yerda. Bot email va saytning o'z paroli bilan kiradi. Saytga Google orqali kirsangiz, avval o'sha emailga [parol qo'ying](https://avtoticket.uz/forgot-password). Poyezdda hisob ulanmaydi (sababi pastda).
- **💾 Baza**: to'liq nusxa, Excel, nusxadan tiklash.
- **⚙️ Bot holati**: saytlar qachon tekshirilgani, xotira, necha marta qayta yongani.

## Avto-bron qanday ishlaydi

### Avtobus: bot o'zi band qiladi

Bot brauzerda odam bosadigan tugmalarni bosadi: umumiy hisobga kiradi, joyni tanlaydi, yo'lovchi shaklini foydalanuvchining profilidan to'ldiradi va joyni band qiladi. Foydalanuvchidan sayt hisobi so'ralmaydi. «💳 To'lash» saytning to'lov sahifasini ochadi, kartani har kim o'sha yerda o'zi kiritadi: bot karta raqamini so'ramaydi va ko'rmaydi, admin to'lovga aralashmaydi. «✅ To'ladim» bosilganda bot saytdan tekshiradi va chipta havolasini beradi.

To'lash havolasi o'zi yopiladi: muddat tugashiga 1,5 daqiqa qolganda «💳 To'lash» tugmasi shu bronning hamma xabaridan olib tashlanadi (3 daqiqa oldin eslatma keladi). Foydalanuvchiga aytiladigan soat ham shu payt. Aks holda odam karta va SMS kodga ulgurmay, joy bo'shaydi, pul esa yechilib qolishi mumkin.

- Bitta bron = bitta yo'lovchi, bitta joy. To'lanmagan bron o'zi qayta ochilmaydi.
- Bir odam bir kunda 4 ta bronni to'lamasa, unga boshqa joy band qilinmaydi: sayt umumiy hisobni bloklab qo'ymasin.
- Sayt rasmli tekshiruv yoki SMS kod so'rasa, bot to'xtaydi va adminga yozadi, chetlab o'tmaydi.
- Band qilingan yo'lovchilar sayt hisobining o'zida ham saqlanadi. Hisob parolini hech kimga bermang.
- Sayt ko'rinishi o'zgarsa, bron ishlamay qoladi, xabar berish esa davom etadi. Jurnalda qaysi qadamda to'xtagani yoziladi: `Bron bo'lmadi (bus, joy tanlash)`.

Haqiqiy saytda sinash: `bron_sinov.bat`. Ko'rinib turgan brauzerda hammasini to'ldiradi, lekin oxirgi tugmani bosmaydi.

### Poyezd: bot o'zi band qiladi

Poyezdda ham avto-bron ishlaydi. Bot brauzerda odamdek harakat qiladi: login va parolni sekin kiritadi (har bir harf 50-100ms), reCAPTCHA v3 tekshiruvini kutadi va o'tadi.

Signal kelganda:

1. Bot umumiy hisobga kiradi (login/parolni admin kiritgan bo'ladi)
2. Joyni tanlaydi
3. Yo'lovchi shaklini foydalanuvchi profilidan to'ldiradi
4. Joyni band qiladi
5. Foydalanuvchiga to'lov sahifasi linki yuboriladi

**Admin qilishi kerak:**
- **👑 Admin → 🔐 Bron hisoblari** bo'limiga kiradi
- **Poyezd** tugmasini bosadi
- Eticket.uzrailpass.uz hisobining login va parolini kiritadi
- Bot hisobni tekshiradi va ulaydi

**Eslatma:** Login/parolni sekin kiritish robotdan bo'lishni oldini oladi. Agar sayt botni robot deb topib, rad etsa, bot adminga xabar yuboradi.

## Baza

Bepul serverda disk yo'q, u qayta yonsa, hamma fayl o'chadi. Shuning uchun:

1. **Qadalgan nusxa.** Bot bazani siz bilan suhbatda qadalgan xabarda saqlaydi, o'zgarsa yangilaydi va yonganda o'shandan tiklanadi. Bu xabarni o'chirmang va qadoqdan olmang.
2. **Har kuni soat 9:00 da** to'liq nusxa (`.db`) va Excel jadval keladi.
3. **Boshqa serverga o'tish:** yangi serverda shu token va `OWNER_ID` bilan ishga tushiring. Qadalgan nusxa bo'lsa, bot o'zi tiklanadi. Bo'lmasa: **👑 Admin → 💾 Baza → 📥 Nusxadan tiklash** va faylni yuborasiz.

Pasport, JSHSHIR va sayt parollari shifrlangan. Kalit `KALIT` dan, u bo'sh bo'lsa, bot tokenidan olinadi. **Token yoki KALIT almashsa, eski profillar ochilmaydi.** Tokenni almashtirmoqchi bo'lsangiz, avval `KALIT` qo'yib botni bir marta yoqing: hamma yozuv yangi kalitga o'tadi. Excel faylida pasport ma'lumoti va parollar bo'lmaydi. Nusxalarni begonalarga bermang.

## Serverda ishlatish

Bot [Render](https://dashboard.render.com) ning bepul tarifida ishlaydi, uni [UptimeRobot](https://uptimerobot.com) uyg'oq ushlab turadi. Bitta bot bir vaqtda faqat bitta joyda ishlaydi: **kompyuterdagi `start.bat` oynasi yopiq tursin.**

1. `github.bat` ni oching: kodni GitHub'ga yuklaydi. Token (`.env`) va baza (`data`) yuklanmaydi. Render yangi versiyani o'zi o'rnatadi.
2. Birinchi marta: Render'da **New → Blueprint** → shu ombor, keyin `BOT_TOKEN` va `OWNER_ID` ni kiriting.
3. UptimeRobot'da **Add New Monitor**: turi **HTTP(s)**, manzil `https://<nomi>.onrender.com/`, oralig'i **5 daqiqa**.

Bepul tarifning cheklovlari:

- **Xotira 512 MB.** Brauzer uzoq ishlasa shishib, server botni o'chirib yoqardi. Endi bot brauzerni o'zi, chegaradan oldin yangilaydi. Jurnalda `xotira 310/512 MB` ko'rinadi.
- **Protsessor juda kuchsiz.** Saytga so'rovlar birin-ketin ketadi, shuning uchun qidiruvlar ko'paysa, har bir yo'nalishga navbat sekinroq keladi. Haqiqiy tezlik **⚙️ Bot holati** da yoziladi. Odam ko'paysa, kuchliroq server kerak bo'ladi.
- **Bir oyda 750 soat.** Shu hisobda ikkinchi bepul xizmat ham doim yoniq tursa, soat yetmaydi.

Boshqa serverda (VPS): `docker build -t chipta-bot .`, keyin `docker run -d --restart=always -v chipta:/data -e BOT_TOKEN=... -e OWNER_ID=... chipta-bot`. Xotira 1 GB dan ko'p bo'lsa, `-e LIGHT=0` qo'shing: brauzer tezroq ishlaydi.

## Kompyuterda ishlatish (Windows)

1. `tekshir.bat`: ikkala saytda "✅ sayt o'qildi" chiqsa, hammasi joyida.
2. `start.bat`: tokenni so'raydi (@BotFather bergan), keyin bot egasi bo'lish uchun havola ochadi.

Oyna yopilsa yoki noutbuk uxlasa, kuzatuv to'xtaydi.

## Sozlamalar (muhit o'zgaruvchilari yoki `.env`)

| Nomi | Odatda | Ma'nosi |
|---|---|---|
| `BUS_EVERY` | 45 | avtobus ro'yxati necha soniyada tekshiriladi (30 dan kam bo'lmaydi) |
| `HOT_EVERY` | 20 | kimdir to'lov qilayotgan avtobus reysi (15 dan kam bo'lmaydi) |
| `RAIL_EVERY` | 60 | poyezdlar (45 dan kam bo'lmaydi) |
| `KALIT` | bo'sh | profillarni shifrlash kaliti |
| `LIGHT` | 0 | 1 = kam xotirali server (Docker'da yoqilgan) |
| `MEMORY_MB` | 512 | server xotirasi, tizim o'zi aytmasa |
| `POYEZD_BRON` | 1 | 1 = poyezdda ham avto-bron (login/parol sekin kiritiladi) |

Vaqtlarni kamaytirmang: so'rov ko'paysa, sayt vaqtincha bloklaydi.

## Fayllar

- `bot.py` ishga tushirish, menyu, qidiruv · `watcher.py` tekshirish va signal qoidalari · `sites.py` saytlarni o'qish · `booking.py` joyni band qilish
- `pro.py` yo'lovchilar, talaba, bron tugmalari · `pay.py` chipta to'lovi va chiptani yuborish · `shop.py` tarif va to'lov · `support.py` yo'riqnoma va savollar · `admin.py` admin paneli · `ui.py` tugmalar
- `storage.py` baza · `people.py` profil va shifrlash · `settings.py` narx va xizmatlar · `backup.py` nusxalar
- `i18n*.py` uch tildagi matnlar · `texts.py` xabarlarni yig'ish · `places.py` bekatlar · `dates.py` sanani tushunish
- `check.py` Telegramsiz tekshiruv · `tests/` sinovlar: soxta saytlar va soxta Telegram ustida butun botni yurgizadi (`pip install pytest pytest-asyncio`, keyin `pytest`)
