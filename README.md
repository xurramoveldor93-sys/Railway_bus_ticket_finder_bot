# Chipta kuzatuvchi bot

Poyezd (eticket.uzrailpass.uz) va avtobusda (avtoticket.uz) joy paydo bo'lishi bilan Telegramga xabar beradi. Xabar bilan birga aynan o'sha reys sahifasi va saytga bir bosishda nusxalanadigan tayyor yo'lovchi ma'lumoti keladi. Chiptani odam saytda o'z hisobi bilan o'zi oladi.

Bot hammaga bepul: tarif, to'lov va karta yo'q. Bir odam kuniga 5 ta qidiruv ochadi, hisob har kuni yarim tunda (Toshkent vaqti) noldan boshlanadi; admin buni hammaga yoki bitta odamga uzaytiradi yoki olib tashlaydi.

**Avto-bron:**

- 🚌 **Avtobusda ishlaydi.** Joy chiqishi bilan bot uni tanlangan yo'lovchi nomiga o'zi band qiladi va to'lov sahifasi havolasini yuboradi. Sayt joyni taxminan 10 daqiqa ushlab turadi, kartani odam saytda o'zi kiritadi. Buning uchun admin avtoticket.uz hisobini bir marta ulaydi: **👑 Admin → 🔐 Bron hisobi**.
- 🚆 **Poyezdda qo'shilish jarayonida.** Temir yo'ldan rasmiy API olinganda qo'shiladi. Hozir poyezdda bot xabar va nusxalanadigan tayyor ma'lumot beradi, joyni odam saytda o'zi oladi.

## Foydalanuvchi uchun

Bot hammaga ochiq, parol yo'q: `/start` → til → qidiruv. Qo'llanma botning o'zida: **📖 Yo'riqnoma**.

| Menyu | Nima qiladi |
|---|---|
| 🎫 Chipta qidirish | transport → qayerdan → qayerga (5 tagacha) → vagon va joy (pastki, yuqori, yon) → kunlar → nechta joy |
| 📋 Kuzatuvlarim | natija, reys va vagon filtri, kunlar, to'xtatish, o'chirish |
| 🔄 Hozir tekshirish | hamma qidiruvni hozir tekshiradi |
| 👤 Yo'lovchilar | chipta kimga kerak bo'lsa, o'shaning ma'lumoti: joy chiqqanda saytga yozib o'tirmaydi, bosib nusxalaydi |
| 🎓 Talabalarga 50% | chegirma shartlari, talaba profili va JSHSHIR |
| 🤖 Avto-bron | avtobusda qanday ishlashi, poyezdda qo'shilish jarayonida ekani |
| ✍️ Adminga yozish | savol adminga boradi, javob shu yerga qaytadi |

Tezroq yo'l: avtoticket.uz dagi reyslar sahifasi havolasini botga yuborish.

### Signal kelganda

1. **🎫 Joyni tanlash**: aynan o'sha reys sahifasi ochiladi.
2. Odam saytga o'z hisobi (email) bilan kiradi va joyni tanlaydi.
3. **📋 Yo'lovchi ma'lumoti**: familiya, sana, hujjat raqami, telefon. Har bir qiymat bosilsa, nusxalanadi. Poyezd va avtobus saytida maydonlar har xil, bot har biriga mos tartibda beradi. Bu xabar 10 daqiqadan keyin suhbatdan o'zi o'chadi.
4. To'lagach, **✅ Chipta oldim**: qidiruv to'xtaydi.

Avtobusda qidiruv ochayotganda «kimga bron qilay» deb so'raladi. Yo'lovchi belgilansa, 1-3 qadam o'rniga «✅ JOY BAND QILINDI» xabari va **💳 To'lash** tugmasi keladi. Avto-bronsiz qidiruvda ham signal ostida **⚡️ Bron qilish** tugmasi bo'ladi.

Bot foydalanuvchidan karta raqami va sayt parolini so'ramaydi. Poyezd saytidagi hisobga bot kirmaydi.

## Admin

Menyudagi **👑 Admin** faqat sizda ko'rinadi.

- **✍️ Javobsiz savollar**: tugma bilan yoki savolga reply qilib javob berasiz.
- **👥 Foydalanuvchilar**: ro'yxat (🟢 bugun kirgan, 🚫 bloklangan), ism, @username yoki ID bo'yicha qidirish. Har birining kartasi: qachon qo'shilgan, oxirgi faolligi, tili, qidiruvlari, nechta signal olgani, necha marta «Chipta oldim» bosgani, bronlari, kiritgan yo'lovchilarining ismi va telefoni, kunlik cheklovi va bugun nechta ochgani. Yozish, bloklash, **🎚 Kunlik cheklov** (hamma qatori → 10 → 20 → 50 → cheksiz) va **bugungi hisobni nolga tushirish**.
- **📜 Jurnal**: kim, qachon, nima qilgani, oxirgisi tepada. Bo'limlar: hammasi, 🚨 signallar, 🎫 qidiruvlar, ⚡️ bronlar, 👤 odamlar, ✍️ savollar, 👆 tugmalar (bosilgan tugma va yozilgan matn). Bitta odamning jurnali uning kartasida: «📜 Nima qilgani». **📥 Excel** butun jurnalni va kunlik statistikani faylga chiqaradi.
- **📊 Statistika**: bugun, 7 kun va 30 kun bo'yicha yangi va faol foydalanuvchilar, ochilgan qidiruvlar, yuborilgan signallar, «Chipta oldim», tekshiruvlar, nusxalashlar, savollar; eng faol odamlar; band qilingan va to'langan bronlar, kunlik cheklovga yetganlar; eng faol odamlar; eng ko'p qidirilgan yo'nalishlar.
- **🎛 Cheklovlar**: bir odam **kuniga** nechta qidiruv ochadi (3, 5, 10, 20, 50 yoki cheksiz; odatda 5) va har birida necha kun (odatda 7). Hisob har kuni yarim tunda noldan boshlanadi. O'chirib qayta ochish hisobni kamaytirmaydi. Bitta odamga alohida cheklov uning kartasidan qo'yiladi va u hammanikidan ustun. Shu oynada saytga bir aylanishda nechta so'rov ketayotgani va har bir kun necha daqiqada bir tekshirilayotgani ko'rinadi.
- **🔐 Bron hisobi**: avtobus avto-broni uchun avtoticket.uz hisobi (email va parol). Bitta, hamma uchun umumiy, shifrlab saqlanadi. Ulanmagan bo'lsa, avtobusda ham faqat xabar keladi va panelda ogohlantirish turadi.
- **💾 Baza**: to'liq nusxa, Excel, nusxadan tiklash.
- **⚙️ Bot holati**: saytlar qachon tekshirilgani, tezlik, xotira, necha marta qayta yongani.

### Jurnalga nima yoziladi

Hamma qadam: botga qo'shilish, til, ochilgan menyu bo'limi, **bosilgan har bir tugma**, **yozilgan matn** (bekat nomi, sana, adminga savol), qidiruv ochish, o'chirish, to'xtatish, kun va filtrni o'zgartirish, kunlik cheklovga yetgani, «Hozir tekshirish», yuborilgan signal va eslatma, «Ko'rdim», «Chipta oldim», bron urinishi, band qilingan joy, bron xatosi, to'langani yoki to'lanmagani, yo'lovchi qo'shish, o'zgartirish, o'chirish (**ismi va telefoni bilan**), ma'lumotni nusxalash, adminga savol va javob, cheklov o'zgargani, bloklash, botni to'xtatish.

Excel faylida varaqlar: Foydalanuvchilar (profildagi telefoni bilan), Qidiruvlar, Yo'lovchilar (kim kiritgan, ism, telefon, tug'ilgan yili, talaba), Bronlar, Jurnal, Kunlik statistika.

Hujjat (pasport) raqami, JSHSHIR va sayt paroli jurnalga ham, Excelga ham **yozilmaydi**: profil to'ldirilayotganda yozilgan matn umuman jurnalga tushmaydi, undan faqat ism va telefon olinadi. Telegram odamning o'z telefon raqamini botga bermaydi, shuning uchun telefon faqat yo'lovchi profilida kiritilgani bo'ladi. Jurnal oxirgi 60 kunni (ko'pi bilan 50 000 yozuv) saqlaydi, kunlik sanoq esa o'chmaydi.

## Tezlik

- Bir xil yo'nalishni necha kishi kuzatsa ham, saytga bitta so'rov ketadi.
- Joy chiqsa, xabar shu yo'nalishni kutayotgan hammaga bir vaqtda ketadi (Telegram chegarasi ichida: soniyasiga 25 ta).
- Navbat hammaga bir xil: eng uzoq kutgan yo'nalish birinchi tekshiriladi.
- Bron bir vaqtda bittadan qilinadi va saytni o'qishni to'xtatib qo'ymaydi.
- Poyezdda har bir yo'nalish va kun alohida so'rov, avtobusda bitta so'rov uch kunni beradi. Shuning uchun kun ko'paysa, aylanish uzayadi: **🎛 Cheklovlar** shuni boshqaradi.

Saytga so'rovlar orasidagi tanaffus ataylab qoldirilgan: sayt ko'p so'rovni bloklaydi. Bloklasa, bot o'zi sekinlashadi va bir soat tinch o'tgach, yana tezlashadi.

## Vaqt

Bot hamma joyda **Toshkent vaqti (UTC+5)** bilan ishlaydi, server qayerda turganidan qat'i nazar: kunlik cheklov Toshkent bo'yicha yarim tunda yangilanadi, soat 9:00 dagi nusxa, jurnal, Excel, xabarlardagi soat va bron muddati ham shu vaqtda. `Dockerfile` da `TZ=Asia/Tashkent` qo'yilgan, shuning uchun serverning o'z soati ham Toshkent vaqtini ko'rsatadi. Render'ning Logs oynasi qator boshidagi vaqtni o'zi qo'yadi; botning o'z vaqti qator ichida (`26.12 15:40:07`).

## Baza

Bepul serverda disk yo'q, u qayta yonsa, hamma fayl o'chadi. Shuning uchun:

1. **Qadalgan nusxa.** Bot bazani siz bilan suhbatda qadalgan xabarda saqlaydi, o'zgarsa yangilaydi va yonganda o'shandan tiklanadi. Bu xabarni o'chirmang va qadoqdan olmang.
2. **Har kuni soat 9:00 da** to'liq nusxa (`.db`) va Excel jadval keladi.
3. **Boshqa serverga o'tish:** yangi serverda shu token va `OWNER_ID` bilan ishga tushiring. Qadalgan nusxa bo'lsa, bot o'zi tiklanadi. Bo'lmasa: **👑 Admin → 💾 Baza → 📥 Nusxadan tiklash** va faylni yuborasiz.

Pasport va JSHSHIR shifrlangan. Kalit `KALIT` dan, u bo'sh bo'lsa, bot tokenidan olinadi. **Token yoki KALIT almashsa, eski profillar ochilmaydi.** Tokenni almashtirmoqchi bo'lsangiz, avval `KALIT` qo'yib botni bir marta yoqing: hamma yozuv yangi kalitga o'tadi. Excel faylida pasport ma'lumoti bo'lmaydi. Nusxalarni begonalarga bermang.

Tarif bo'lgan eski versiyaning bazasi o'zi o'tadi: foydalanuvchilar, qidiruvlar, profillar va ulangan avtobus hisobi joyida qoladi.

## Serverda ishlatish

Bot [Render](https://dashboard.render.com) ning bepul tarifida ishlaydi, uni [UptimeRobot](https://uptimerobot.com) uyg'oq ushlab turadi. Bitta bot bir vaqtda faqat bitta joyda ishlaydi: **kompyuterdagi `start.bat` oynasi yopiq tursin.**

1. `github.bat` ni oching: kodni GitHub'ga yuklaydi. Token (`.env`) va baza (`data`) yuklanmaydi. Render yangi versiyani o'zi o'rnatadi.
2. Birinchi marta: Render'da **New → Blueprint** → shu ombor, keyin `BOT_TOKEN` va `OWNER_ID` ni kiriting.
3. UptimeRobot'da **Add New Monitor**: turi **HTTP(s)**, manzil `https://<nomi>.onrender.com/`, oralig'i **5 daqiqa**.

Render'da faqat `BOT_TOKEN` va `OWNER_ID` kerak (ixtiyoriy: `KALIT`). `CHROME_CDP_URL`, `OYNA`, `POYEZD_BRON` endi ishlatilmaydi: Environment bo'limida qolgan bo'lsa, o'chirib tashlang.

Bepul tarifning cheklovlari:

- **Xotira 512 MB.** Brauzer uzoq ishlasa shishadi, shuning uchun bot uni o'zi, chegaradan oldin yangilaydi. Jurnalda `xotira 310/512 MB` ko'rinadi.
- **Protsessor juda kuchsiz.** Saytga so'rovlar birin-ketin ketadi, qidiruvlar ko'paysa, har bir yo'nalishga navbat sekinroq keladi. Haqiqiy tezlik **⚙️ Bot holati** da yoziladi. Odam ko'paysa, kuchliroq server kerak bo'ladi.
- **Bir oyda 750 soat.** Shu hisobda ikkinchi bepul xizmat ham doim yoniq tursa, soat yetmaydi.

Boshqa serverda (VPS): `docker build -t chipta-bot .`, keyin `docker run -d --restart=always -v chipta:/data -e BOT_TOKEN=... -e OWNER_ID=... chipta-bot`. Xotira 1 GB dan ko'p bo'lsa, `-e LIGHT=0` qo'shing: brauzer tezroq ishlaydi.

## Kompyuterda ishlatish (Windows)

1. `tekshir.bat`: ikkala saytda "✅ sayt o'qildi" chiqsa, hammasi joyida.
2. `start.bat`: tokenni so'raydi (@BotFather bergan), keyin bot egasi bo'lish uchun havola ochadi.

Oyna yopilsa yoki noutbuk uxlasa, kuzatuv to'xtaydi.

## Sozlamalar (muhit o'zgaruvchilari yoki `.env`)

| Nomi | Odatda | Ma'nosi |
|---|---|---|
| `BUS_EVERY` | 30 | avtobus ro'yxati necha soniyada tekshiriladi (30 dan kam bo'lmaydi) |
| `HOT_EVERY` | 15 | kimdir to'lov qilayotgan avtobus reysi (15 dan kam bo'lmaydi) |
| `RAIL_EVERY` | 45 | poyezdlar (45 dan kam bo'lmaydi) |
| `KALIT` | bo'sh | profillarni shifrlash kaliti |
| `LIGHT` | 0 | 1 = kam xotirali server (Docker'da yoqilgan) |
| `MEMORY_MB` | 512 | server xotirasi, tizim o'zi aytmasa |

Sayt bloklay boshlasa (jurnalda `ketma-ket qidiruv ko'pligi uchun sayt vaqtincha to'xtatdi`), `BUS_EVERY=45` va `RAIL_EVERY=60` qilib qo'ying.

## Fayllar

- `bot.py` ishga tushirish, menyu, qidiruv, signal · `watcher.py` tekshirish navbati va signal qoidalari · `sites.py` saytlarni o'qish
- `profiles.py` yo'lovchilar, talaba, nusxalanadigan ma'lumot · `people.py` profilni tekshirish va shifrlash
- `booking.py` avtobusda avto-bron · `pay.py` bron xabarlari va to'lov eslatmalari
- `admin.py` admin paneli, jurnal, statistika · `support.py` yo'riqnoma va savollar · `ui.py` tugmalar
- `storage.py` baza va jurnal · `settings.py` cheklovlar · `backup.py` nusxalar va Excel
- `i18n*.py` uch tildagi matnlar · `texts.py` xabarlarni yig'ish · `places.py` bekatlar · `dates.py` sanani tushunish
- `check.py` Telegramsiz tekshiruv · `tests/` sinovlar: soxta saytlar va soxta Telegram ustida butun botni yurgizadi (`pip install pytest pytest-asyncio`, keyin `pytest`)
