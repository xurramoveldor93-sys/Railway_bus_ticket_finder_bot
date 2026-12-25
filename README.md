# Chipta kuzatuvchi bot

Poyezd (eticket.uzrailpass.uz) va avtobusda (avtoticket.uz) joy paydo bo'lishi bilan Telegramga xabar beradi. Pro tarifda joyni yo'lovchi nomiga o'zi band qiladi va to'lash havolasini beradi, to'langach, chiptani suhbatga yuboradi.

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
- **🔐 Bron hisoblari**: poyezd va avtobus uchun bittadan umumiy hisob, hamma foydalanuvchining joyi shulardan band qilinadi. Ulash va uzish shu yerda. Bot email va saytning o'z paroli bilan kiradi. Saytga Google orqali kirsangiz, avval o'sha emailga parol qo'ying, qayta ro'yxatdan o'tish shart emas: [poyezd](https://eticket.uzrailpass.uz/uz/auth/forgot), [avtobus](https://avtoticket.uz/forgot-password).
- **💾 Baza**: to'liq nusxa, Excel, nusxadan tiklash.
- **⚙️ Bot holati**: saytlar qachon tekshirilgani, xotira, necha marta qayta yongani.

## Avto-bron qanday ishlaydi

Bot brauzerda odam bosadigan tugmalarni bosadi: umumiy hisobga kiradi, joyni tanlaydi, yo'lovchi shaklini foydalanuvchining profilidan to'ldiradi va joyni band qiladi. Foydalanuvchidan sayt hisobi so'ralmaydi. Karta raqamini bot so'ramaydi va ko'rmaydi.

Kartani har kim o'zi kiritadi, admin to'lovga aralashmaydi:

- **Avtobus**: «💳 To'lash» saytning to'lov sahifasini ochadi, hisobga kirish shart emas.
- **Poyezd**: bot saytning to'lov oynasida «Korporativ» usulini tanlaydi va sayt yubormoqchi bo'lgan **Hamkorbank sahifasi** havolasini foydalanuvchiga beradi. Uni ham hisobga kirmagan odam ochadi, u yerda Uzcard yoki Humo kiritiladi. («Shaxsiy» da sayt gohida shu sahifani, gohida Payme'ni beradi. Payme oynasi faqat hisobga kirgan brauzerda ochiladi, shuning uchun bot doim Hamkorbank chiqadigan usulni tanlaydi.)
- **Karta o'tmasa** yoki u Visa/Mastercard bo'lsa: «🔁 Kartam o'tmadi» → bot buyurtmani qayta ochib, «Xalqaro» yoki «Trainhub» sahifasini oladi. Joy qayta band qilinmaydi.
- **Fikridan qaytsa**: «✖️ Bekor qilish» → bot to'lanmaganini tekshiradi va saytning «Buyurtmani bekor qilish» sahifasini ochadi. Joy ham, hisob ham bo'shaydi.

«✅ To'ladim» bosilganda bot umumiy hisobning «Faol chiptalar» sahifasidan tekshiradi. Chipta u yerda bo'lmasa, saytning «To'lov amalga oshirilmoqda» sahifasini ochadi: sayt to'lovni bankdan o'sha yerda so'raydi (odatda buni bankdan qaytgan odamning brauzeri qiladi, bizning to'lovchi esa saytga kirmagan). To'langan bo'lsa, PDF chipta egasiga ketadi.

To'lash havolasi o'zi yopiladi, poyezdda ham, avtobusda ham: muddat tugashiga 1,5 daqiqa qolganda «💳 To'lash» tugmasi shu bronning hamma xabaridan olib tashlanadi (3 daqiqa oldin eslatma keladi). Foydalanuvchiga aytiladigan soat ham shu payt. Aks holda odam karta va SMS kodga ulgurmay, joy bo'shaydi, pul esa yechilib qolishi mumkin. 35 soniya qolganda bot bankdan oxirgi marta so'raydi: to'lab, botga qaytmagan odamning chiptasi yo'qolmasin.

Qoidalar:

- Bitta bron = bitta yo'lovchi, bitta joy. To'lanmagan bron o'zi qayta ochilmaydi.
- **Poyezdda navbat.** Sayt bitta hisobda bir vaqtda faqat bitta to'lanmagan bronga ruxsat beradi («Sizda to'lanmagan faol bron mavjud»). Birinchi odam to'laguncha (ko'pi bilan 12–13 daqiqa) qolganlarga joy havolasi darhol boradi, hisob bo'shasa va joy tursa, bot o'zi band qiladi. Avtobusda bunday cheklov uchramagan.
- Bir odam bir kunda 4 ta bronni to'lamasa, unga boshqa joy band qilinmaydi: sayt umumiy hisobni bloklab qo'ymasin.
- Sayt rasmli tekshiruv yoki SMS kod so'rasa, bot to'xtaydi va adminga yozadi, chetlab o'tmaydi.
- Poyezd saytining kirish sahifasida ko'rinmas tekshiruv (reCAPTCHA v3) ham bor. Bot uning tugashini kutadi, rad etilsa, sayt yozganidek yana bir marta bosadi va to'xtaydi. Jurnalda: `ko'rinmas tekshiruv 7 soniyada tugadi`.
- Band qilingan yo'lovchilar sayt hisobining o'zida ham saqlanadi. Hisob parolini hech kimga bermang.
- Sayt ko'rinishi o'zgarsa, bron ishlamay qoladi, xabar berish esa davom etadi. Jurnalda qaysi qadamda to'xtagani yoziladi: `Bron bo'lmadi (train, vagon va joy tanlash)`.

Haqiqiy saytda sinash: `bron_sinov.bat`. Ko'rinib turgan brauzerda hammasini to'ldiradi, lekin oxirgi tugmani bosmaydi.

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

Vaqtlarni kamaytirmang: so'rov ko'paysa, sayt vaqtincha bloklaydi.

## Fayllar

- `bot.py` ishga tushirish, menyu, qidiruv · `watcher.py` tekshirish va signal qoidalari · `sites.py` saytlarni o'qish · `booking.py` joyni band qilish
- `pro.py` yo'lovchilar, talaba, bron tugmalari · `pay.py` chipta to'lovi va chiptani yuborish · `shop.py` tarif va to'lov · `support.py` yo'riqnoma va savollar · `admin.py` admin paneli · `ui.py` tugmalar
- `storage.py` baza · `people.py` profil va shifrlash · `settings.py` narx va xizmatlar · `backup.py` nusxalar
- `i18n*.py` uch tildagi matnlar · `texts.py` xabarlarni yig'ish · `places.py` bekatlar · `dates.py` sanani tushunish
- `check.py` Telegramsiz tekshiruv · `tests/` sinovlar: soxta saytlar va soxta Telegram ustida butun botni yurgizadi (`pip install pytest pytest-asyncio`, keyin `pytest`)
