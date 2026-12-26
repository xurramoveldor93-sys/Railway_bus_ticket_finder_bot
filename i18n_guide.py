"""Yo'riqnoma: bosh sahifa va bo'limlari. Har bir bo'lim alohida tugma bilan ochiladi."""

PAGES = ("search", "signal", "people", "student", "auto", "faq")

GUIDE: dict[str, dict[str, tuple[str, str]]] = {
    "uz": {
        "": ("📖 Yo'riqnoma", """📖 <b>Yo'riqnoma</b>

Bot poyezd va avtobus chiptalari saytini kechayu kunduz tekshirib turadi va siz kutgan joy chiqishi bilan yozadi.

<b>Uch qadam:</b>
1️⃣ «🎫 Chipta qidirish» da yo'nalish va kunni tanlang.
2️⃣ Botni yopib, ishingizni qilavering.
3️⃣ Signal kelsa, havolani bosib chiptani oling.

👇 Batafsil bilish uchun bo'limni tanlang"""),
        "search": ("🎫 Chipta qidirish", """🎫 <b>Chipta qidirish</b>

1. 🚆 poyezd, 🚌 avtobus yoki ikkalasini tanlang.
2. Qayerdan va qayerga: avval viloyat, keyin tuman. Nomini yozib yuborsangiz ham topadi.
3. Poyezd bo'lsa, vagon turi (plaskart, kupe, SV...) va joy: pastki, yuqori, yon.
4. Kunlar: kalendardan bosing yoki yozing, masalan <code>28.12</code> yoki <code>28.12-05.01</code>.
5. Nechta joy kerakligi.

Bot hozirgi natijani darhol ko'rsatadi, keyin o'zi kuzatib boradi.

<b>Belgilar</b>
🟢 joy bor
🟡 joy bor, lekin so'raganingizdan kam
⏳ kimdir band qilgan, hali to'lamagan: qayta ochilishi mumkin
🔴 joy yo'q

O'zgartirish, to'xtatish, o'chirish: «📋 Kuzatuvlarim»."""),
        "signal": ("🚨 Signal kelganda", """🚨 <b>Signal kelganda</b>

1. «🎫 Joyni tanlash» ni bosing: aynan o'sha reys ochiladi.
2. Saytga o'z hisobingiz bilan kiring va joyni tanlang.
3. «📋 Yo'lovchi ma'lumoti» ni bosing: familiya, sana, hujjat raqami bosib nusxalanadi, saytga qo'yasiz.
4. To'lang va «✅ Chipta oldim» ni bosing: qidiruv to'xtaydi.

⚡️ <b>Ulgurish uchun</b>
• avtoticket.uz ga emailingiz bilan oldindan kirib qo'ying, sayt eslab qoladi.
• Poyezd sayti har yangi sahifada kirishni qayta so'raydi: Google yoki Telegram tugmasi bilan parolsiz kirasiz. Birinchi bosishda xato bersa, yana bir marta bosing.
• Poyezd uchun yo'lovchini <a href="https://eticket.uzrailpass.uz/uz/cabinet/new-passenger">saytga oldindan qo'shib qo'ying</a>: joy chiqqanda uni «saqlangan yo'lovchilar» dan tanlaysiz, shakl o'zi to'ladi.
• Kartangiz yoningizda bo'lsin. Bayram oldidan joy bir daqiqada ketib qoladi.
• Avtobusda ulgurmayotgan bo'lsangiz, avto-bronni yoqing: bot joyni o'zi band qiladi («🤖 Avto-bron»).

«⌛️ Bu joyni boshqa odam oldi» degan xabar kelsa, joy chiqib, sizdan oldin olingan. Qidiruv o'zi davom etadi."""),
        "people": ("👤 Yo'lovchi ma'lumoti", """👤 <b>Yo'lovchi ma'lumoti</b>

Joy chiqqanda eng ko'p vaqt yo'lovchi ma'lumotini yozishga ketadi. Uni bir marta botga kiritib qo'ying.

1. «👤 Yo'lovchilar» → «➕ Yo'lovchi qo'shish». Chipta kimga kerak bo'lsa, o'shaning ma'lumoti: familiya, ism, tug'ilgan sana, hujjat raqami, telefon.
2. Signal kelganda «📋 Yo'lovchi ma'lumoti» ni bosing. Har bir qiymat bosilsa, nusxalanadi: saytdagi maydonga qo'yasiz.
3. 🚆 Poyezd va 🚌 avtobus saytida maydonlar har xil, bot har biriga mos tartibda beradi.

Bir nechta odamga profil ochsa bo'ladi: bot kimniki kerakligini so'raydi.

🚌 Avtobusda shu profil bilan avto-bron ham ishlaydi: «🤖 Avto-bron».

🔒 Hujjat raqami va JSHSHIR shifrlab saqlanadi. Ism va telefon raqamini administrator ko'radi. Nusxalash uchun ko'rsatilgan xabar 10 daqiqada o'zi o'chadi. Profilni o'chirsangiz, bazadan ham o'chadi."""),
        "student": ("🎓 Talabalarga 50%", """🎓 <b>Talaba chegirmasi</b>

Qishki ta'tilda (18-dekabr – 21-yanvar) poyezd chiptasi talabalarga 50% arzon.

• O'qish joyidan uyga borish va qaytish uchun.
• JSHSHIR kerak: pasport yoki ID-kartadagi 14 ta raqam.
• SV va lyuks vagonlarga berilmaydi.

<b>Saytda:</b> yo'lovchi ma'lumotini to'ldirgach, «Men talabaman» ni belgilab, JSHSHIR ni yozing.
<b>Bot bilan tezroq:</b> «🎓 Talabalarga 50%» da talabaga profil oching. Joy chiqqanda JSHSHIR ham «📋 Yo'lovchi ma'lumoti» ichida nusxalashga tayyor turadi."""),
        "auto": ("🤖 Avto-bron", """🤖 <b>Avto-bron</b>

🚌 <b>Avtobusda ishlaydi</b>
1. «👤 Yo'lovchilar» da chipta kimga kerak bo'lsa, o'shaning ma'lumotini kiriting.
2. «🎫 Chipta qidirish» da avtobusni tanlang va «Avtobusda kimga bron qilay?» da shu odamni belgilang. Bir nechta odamni belgilasangiz, har biriga alohida joy band qilinadi.
3. Joy chiqqan zahoti bot uni shu odam nomiga band qiladi: «✅ JOY BAND QILINDI» xabari keladi. Saytda ro'yxatdan o'tish shart emas.
4. «💳 To'lash» ni bosing: saytning to'lov sahifasi ochiladi, kartangizni o'sha yerda o'zingiz kiritasiz.
5. To'lab, «✅ To'ladim» ni bosing: chipta havolasi keladi.

⏰ To'lashga 8 daqiqacha vaqt bor. Tugashiga 1,5 daqiqa qolganda to'lash tugmasi o'zi yopiladi: ulgurmay, pul yechilib qolmasin. To'lamasangiz, joy bo'shaydi. Bir kunda 4 ta bronni to'lamagan odamga o'sha kuni boshqa joy band qilinmaydi.

Avto-bronsiz qidiruvda ham signal ostida «⚡️ Bron qilish» tugmasi bo'ladi.

🚆 <b>Poyezdda: qo'shilish jarayonida</b>
Hozircha bot joy chiqishi bilan yozadi va aynan o'sha poyezd sahifasini ochadi. Saytga o'z hisobingiz bilan kirib, joyni o'zingiz olasiz; yo'lovchi ma'lumotini «📋 Yo'lovchi ma'lumoti» dan bosib nusxalaysiz.

Bot bepul. Karta raqamingizni va sayt parolingizni hech qachon so'ramaydi."""),
        "faq": ("❓ Savol-javob", """❓ <b>Ko'p so'raladigan savollar</b>

<b>Bot pullikmi?</b>
Yo'q, hammaga bepul.

<b>Bot chiptani o'zi oladimi?</b>
Yo'q. Avtobusda bot joyni band qilib beradi, to'lovni o'zingiz qilasiz. Poyezdda bot joyni topadi va sahifasini ochadi, chiptani saytda o'zingiz olasiz: u yerda avto-bron qo'shilish jarayonida.

<b>Nega joy bor deb yozdi, kirsam yo'q?</b>
Shu orada boshqa odam olgan: ba'zan joy bir daqiqa ham turmaydi. Bayram oldidan bu ko'p bo'ladi.

<b>Saytda ko'rinyapti, bot nega yozmadi?</b>
Yo'nalishlar navbat bilan tekshiriladi, odatda daqiqada bir. Filtrni ham qarang: vagon turi, pastki yoki yuqori joy, joylar soni.

<b>Bir nechta kun yoki shaharni kuzatsa bo'ladimi?</b>
Ha. Kalendarda bir nechta kun, «Qayerga» da bir nechta shahar belgilang. Kun qancha kam bo'lsa, tekshiruv shuncha tez aylanadi.

<b>Ma'lumotim xavfsizmi?</b>
Hujjat raqami va JSHSHIR shifrlangan; ular faqat avtobusda joy band qilishda saytga yuboriladi. Ism va telefon raqamingizni administrator ko'radi. Profilni o'chirsangiz, bazadan ham o'chadi.

<b>Chiptani qaytarsa bo'ladimi?</b>
Ha, sayt qoidasi bo'yicha. Avtobusda avto-bron bilan olingan bo'lsa, «✍️ Adminga yozish» ni bosing: uni umumiy hisobdan administrator qaytaradi.

Javob topmadingizmi? «✍️ Adminga yozish» ni bosing."""),
    },
    "ru": {
        "": ("📖 Инструкция", """📖 <b>Инструкция</b>

Бот круглосуточно проверяет сайты билетов на поезда и автобусы и пишет вам, как только появится нужное место.

<b>Три шага:</b>
1️⃣ В «🎫 Найти билет» выберите маршрут и день.
2️⃣ Закройте бота и занимайтесь своими делами.
3️⃣ Придёт сигнал, нажмите на ссылку и возьмите билет.

👇 Выберите раздел, чтобы узнать подробнее"""),
        "search": ("🎫 Поиск билета", """🎫 <b>Поиск билета</b>

1. Выберите 🚆 поезд, 🚌 автобус или оба.
2. Откуда и куда: сначала область, потом район. Можно просто написать название.
3. Для поезда: тип вагона (плацкарт, купе, СВ...) и полка: нижняя, верхняя, боковая.
4. Дни: нажмите в календаре или напишите, например <code>28.12</code> или <code>28.12-05.01</code>.
5. Сколько мест нужно.

Бот сразу покажет, что есть сейчас, а потом следит сам.

<b>Значки</b>
🟢 места есть
🟡 места есть, но меньше, чем нужно
⏳ кто-то забронировал, но не оплатил: место может открыться снова
🔴 мест нет

Изменить, поставить на паузу, удалить: «📋 Мои поиски»."""),
        "signal": ("🚨 Когда пришёл сигнал", """🚨 <b>Когда пришёл сигнал</b>

1. Нажмите «🎫 Выбрать место»: откроется именно этот рейс.
2. Войдите на сайт под своим аккаунтом и выберите место.
3. Нажмите «📋 Данные пассажира»: фамилия, дата и номер документа копируются нажатием, остаётся вставить их на сайте.
4. Оплатите и нажмите «✅ Билет куплен»: поиск остановится.

⚡️ <b>Чтобы успеть</b>
• Заранее войдите на avtoticket.uz со своим email, сайт вас запомнит.
• Железнодорожный сайт просит войти на каждой новой странице: кнопкой Google или Telegram это можно сделать без пароля. Если с первого раза выдаст ошибку, нажмите ещё раз.
• Для поезда <a href="https://eticket.uzrailpass.uz/ru/cabinet/new-passenger">добавьте пассажира на сайт заранее</a>: когда появится место, выберете его в «сохранённых пассажирах», и форма заполнится сама.
• Держите рядом карту. Перед праздниками место уходит за минуту.
• Если не успеваете на автобус, включите автобронь: бот забронирует место сам («🤖 Автобронь»).

Сообщение «⌛️ Это место уже заняли» значит, что место появилось, но его взяли раньше вас. Поиск продолжается сам."""),
        "people": ("👤 Данные пассажира", """👤 <b>Данные пассажира</b>

Когда появляется место, больше всего времени уходит на ввод данных пассажира. Введите их в бот один раз.

1. «👤 Пассажиры» → «➕ Добавить пассажира». Данные того, кому нужен билет: фамилия, имя, дата рождения, номер документа, телефон.
2. Когда придёт сигнал, нажмите «📋 Данные пассажира». Каждое значение копируется нажатием: вставляете его в поле на сайте.
3. На сайтах 🚆 поездов и 🚌 автобусов поля разные, бот даёт данные в нужном порядке для каждого.

Можно завести профили на нескольких человек: бот спросит, чьи данные нужны.

🚌 Для автобусов с этим профилем работает и автобронь: «🤖 Автобронь».

🔒 Номер документа и ПИНФЛ хранятся в зашифрованном виде. Имя и телефон видит администратор. Сообщение с данными для копирования само удаляется через 10 минут. Удалите профиль, и он исчезнет из базы."""),
        "student": ("🎓 Студентам 50%", """🎓 <b>Студенческая скидка</b>

На зимних каникулах (18 декабря – 21 января) билет на поезд для студентов дешевле на 50%.

• Для поездки с места учёбы домой и обратно.
• Нужен ПИНФЛ: 14 цифр из паспорта или ID-карты.
• Не действует в вагонах СВ и люкс.

<b>На сайте:</b> заполните данные пассажира, отметьте «Я студент» и введите ПИНФЛ.
<b>С ботом быстрее:</b> в «🎓 Студентам 50%» создайте профиль студента. Когда появится место, ПИНФЛ тоже будет в «📋 Данные пассажира», готовый для копирования."""),
        "auto": ("🤖 Автобронь", """🤖 <b>Автобронь</b>

🚌 <b>Для автобусов работает</b>
1. В «👤 Пассажиры» введите данные того, кому нужен билет.
2. В «🎫 Найти билет» выберите автобус и на шаге «На кого бронировать автобус?» отметьте этого человека. Если отметить нескольких, каждому бронируется отдельное место.
3. Как только появится место, бот забронирует его на имя этого человека: придёт сообщение «✅ МЕСТО ЗАБРОНИРОВАНО». Регистрироваться на сайте не нужно.
4. Нажмите «💳 Оплатить»: откроется страница оплаты сайта, карту вы вводите там сами.
5. Оплатите и нажмите «✅ Оплачено»: придёт ссылка на билет.

⏰ На оплату есть около 8 минут. За 1,5 минуты до конца кнопка оплаты закрывается сама, чтобы деньги не списались впустую. Не оплатите — место освободится. Тому, кто за день не оплатил 4 брони, в этот день больше не бронируем.

В поиске без автоброни под сигналом тоже есть кнопка «⚡️ Забронировать».

🚆 <b>Для поездов: в разработке</b>
Пока бот пишет, как только появится место, и открывает страницу именно этого поезда. На сайт вы входите под своим аккаунтом и место берёте сами; данные пассажира копируются нажатием из «📋 Данные пассажира».

Бот бесплатный. Он никогда не спрашивает номер карты и пароль от сайта."""),
        "faq": ("❓ Вопросы и ответы", """❓ <b>Частые вопросы</b>

<b>Бот платный?</b>
Нет, он бесплатный для всех.

<b>Бот сам покупает билет?</b>
Нет. В автобусе бот бронирует место, а оплачиваете вы сами. Для поезда бот находит место и открывает его страницу, а билет вы берёте на сайте сами: автобронь там в разработке.

<b>Почему бот написал, что место есть, а его нет?</b>
Его уже взял другой человек: иногда место не держится и минуты. Перед праздниками так бывает часто.

<b>На сайте место видно, а бот не написал. Почему?</b>
Маршруты проверяются по очереди, обычно раз в минуту. Проверьте и фильтр: тип вагона, полка, число мест.

<b>Можно следить за несколькими днями или городами?</b>
Да. Отметьте несколько дней в календаре и несколько городов в «Куда». Чем меньше дней, тем быстрее идёт проверка.

<b>Мои данные в безопасности?</b>
Номер документа и ПИНФЛ зашифрованы; они отправляются на сайт только при бронировании автобуса. Имя и телефон видит администратор. Удалите профиль, и он исчезнет из базы.

<b>Можно вернуть билет?</b>
Да, по правилам сайта. Если это автобусный билет через автобронь, нажмите «✍️ Написать админу»: администратор вернёт его из общего аккаунта.

Не нашли ответ? Нажмите «✍️ Написать админу»."""),
    },
    "en": {
        "": ("📖 Guide", """📖 <b>Guide</b>

The bot checks the train and bus ticket sites day and night and messages you as soon as the seat you want appears.

<b>Three steps:</b>
1️⃣ In “🎫 Find a ticket”, choose the route and the day.
2️⃣ Close the bot and get on with your day.
3️⃣ When an alert comes, tap the link and get the ticket.

👇 Choose a section to learn more"""),
        "search": ("🎫 Finding a ticket", """🎫 <b>Finding a ticket</b>

1. Choose 🚆 train, 🚌 bus or both.
2. From and to: first the region, then the district. You can also just type the name.
3. For a train: the car type (platzkart, coupé, SV...) and the berth: lower, upper, side.
4. Days: tap the calendar or type them, e.g. <code>28.12</code> or <code>28.12-05.01</code>.
5. How many seats you need.

The bot shows what is available now and then keeps watching.

<b>Signs</b>
🟢 seats available
🟡 seats available, but fewer than you need
⏳ someone holds it but has not paid: it may open again
🔴 no seats

To change, pause or delete: “📋 My searches”."""),
        "signal": ("🚨 When an alert comes", """🚨 <b>When an alert comes</b>

1. Tap “🎫 Choose the seat”: that exact trip opens.
2. Sign in to the site with your own account and pick the seat.
3. Tap “📋 Passenger details”: the surname, date and document number copy with a tap; paste them on the site.
4. Pay and tap “✅ I bought it”: the search stops.

⚡️ <b>To make it in time</b>
• Sign in to avtoticket.uz with your email in advance: it remembers you.
• The railway site asks you to sign in on every new page: with the Google or Telegram button you don't need a password. If the first tap gives an error, tap again.
• For trains, <a href="https://eticket.uzrailpass.uz/en/cabinet/new-passenger">add the passenger to the site in advance</a>: when a seat appears, pick them under “saved passengers” and the form fills itself in.
• Keep your card at hand. Before holidays a seat is gone in a minute.
• If you keep missing the bus, turn on auto-booking: the bot reserves the seat itself (“🤖 Auto-booking”).

“⌛️ Someone else took this seat” means a seat appeared but was taken before you. The search goes on by itself."""),
        "people": ("👤 Passenger details", """👤 <b>Passenger details</b>

When a seat appears, most of the time goes on typing the passenger details. Enter them in the bot once.

1. “👤 Passengers” → “➕ Add a passenger”. The details of whoever needs the ticket: surname, first name, date of birth, document number, phone.
2. When an alert comes, tap “📋 Passenger details”. Each value copies with a tap: paste it into the field on the site.
3. The 🚆 train and 🚌 bus sites have different fields; the bot gives the details in the right order for each.

You can keep profiles for several people: the bot asks whose details you need.

🚌 On buses, auto-booking works with this profile too: “🤖 Auto-booking”.

🔒 The document number and PINFL are stored encrypted. The administrator can see the name and phone number. The message with details to copy deletes itself after 10 minutes. Delete a profile and it is erased from the database."""),
        "student": ("🎓 Students 50%", """🎓 <b>Student discount</b>

During the winter break (18 December – 21 January) train tickets are 50% off for students.

• For travel from the place of study home and back.
• You need the PINFL: 14 digits from the passport or ID card.
• Not valid in SV and luxury cars.

<b>On the site:</b> fill in the passenger details, tick “I am a student” and enter the PINFL.
<b>Faster with the bot:</b> create a student profile in “🎓 Students 50%”. When a seat appears, the PINFL is in “📋 Passenger details” too, ready to copy."""),
        "auto": ("🤖 Auto-booking", """🤖 <b>Auto-booking</b>

🚌 <b>Works for buses</b>
1. Under “👤 Passengers”, enter the details of whoever needs the ticket.
2. In “🎫 Find a ticket”, choose the bus and tick that person at “Who should I book the bus for?”. Tick several people and each gets a separate seat.
3. The moment a seat appears, the bot reserves it in that person's name: you get “✅ SEAT RESERVED”. No need to register on the site.
4. Tap “💳 Pay”: the site's payment page opens and you enter your card there yourself.
5. Pay and tap “✅ I paid”: the ticket link arrives.

⏰ You have about 8 minutes to pay. The pay button closes itself 1.5 minutes before the end, so money isn't taken for nothing. If you don't pay, the seat is released. Someone who leaves 4 bookings unpaid in a day gets no more that day.

A search without auto-booking also has a “⚡️ Book” button under the alert.

🚆 <b>Trains: in progress</b>
For now the bot messages you the moment a seat appears and opens the page of that exact train. You sign in to the site with your own account and take the seat yourself; the passenger details copy with a tap from “📋 Passenger details”.

The bot is free. It never asks for your card number or your site password."""),
        "faq": ("❓ Questions", """❓ <b>Common questions</b>

<b>Is the bot paid?</b>
No, it is free for everyone.

<b>Does the bot buy the ticket itself?</b>
No. On buses the bot reserves the seat and you pay yourself. For trains the bot finds the seat and opens its page, and you get the ticket on the site yourself: auto-booking there is in progress.

<b>It said there was a seat, but there is none?</b>
Someone else has taken it: sometimes a seat doesn't last a minute. This is common before holidays.

<b>I see a seat on the site, why no message?</b>
Routes are checked in turn, usually once a minute. Check the filter too: car type, berth, number of seats.

<b>Can I watch several days or cities?</b>
Yes. Pick several days in the calendar and several cities in “To”. The fewer the days, the faster each round of checks.

<b>Is my data safe?</b>
The document number and PINFL are encrypted; they are sent to the site only when a bus seat is reserved. The administrator can see your name and phone number. Delete a profile and it is erased from the database.

<b>Can I return a ticket?</b>
Yes, under the site's rules. If it is a bus ticket bought through auto-booking, tap “✍️ Contact admin”: the administrator returns it from the shared account.

No answer here? Tap “✍️ Contact admin”."""),
    },
}
