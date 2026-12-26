"""Yo'riqnoma: bosh sahifa va bo'limlari. Har bir bo'lim alohida tugma bilan ochiladi."""

PAGES = ("search", "signal", "book", "student", "plan", "faq")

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
2. Joyni tanlang, yo'lovchi ma'lumotini yozing va to'lang.
3. Chiptani olsangiz, «✅ Chipta oldim» ni bosing: qidiruv to'xtaydi.

🚆 <b>Poyezdda tezroq</b>
• Yo'lovchini <a href="https://eticket.uzrailpass.uz/uz/cabinet/new-passenger">saytga oldindan qo'shib qo'ying</a>, bir marta. Joy chiqqanda uni «saqlangan yo'lovchilar» dan tanlaysiz: shakl o'zi to'ladi.
• Pro'da signal ostida «📋 Yo'lovchi ma'lumoti» ham bor: familiya, sana, hujjat raqami va JSHSHIR bosib nusxalanadi.

⚡️ <b>Ulgurish uchun</b>
• avtoticket.uz ga oldindan kirib qo'ying, sayt eslab qoladi. Poyezd sayti esa har yangi sahifada kirishni qayta so'raydi: Google yoki Telegram tugmasi bilan parolsiz kirasiz. Birinchi bosishda xato bersa, yana bir marta bosing.
• Kartangiz yoningizda bo'lsin.
• Bayram oldidan joy bir daqiqada ketib qoladi. Avtobusda ulgurmayotgan bo'lsangiz, avto-bronni yoqing: bot joyni o'zi band qiladi.

«⌛️ Bu joyni boshqa odam oldi» degan xabar kelsa, joy chiqib, sizdan oldin olingan. Qidiruv o'zi davom etadi."""),
        "book": ("⚡️ Avto-bron", """⚡️ <b>Avto-bron</b>

«👤 Yo'lovchilar» da chipta kimga kerak bo'lsa, o'shanga profil oching va profilda «🎫 Shu odamga chipta qidirish» ni bosing. Bir nechta odamga ham ochsa bo'ladi.

🚌 <b>Avtobusda bot o'zi band qiladi</b>
1. Joy chiqqan zahoti uni siz aytgan odam nomiga oladi: «✅ JOY BAND QILINDI» xabari keladi. Saytda ro'yxatdan o'tish shart emas.
2. «💳 To'lash» ni bosing: to'lov sahifasi ochiladi, kartangizni o'sha yerda o'zingiz kiritasiz.
3. To'lab, «✅ To'ladim» ni bosing: chipta havolasi keladi.
⏰ To'lashga 8 daqiqacha vaqt bor. Tugashiga 1,5 daqiqa qolganda to'lash tugmasi o'zi yopiladi: ulgurmay, pul yechilib qolmasin. To'lamasangiz, joy bo'shaydi.

🚆 <b>Poyezdda o'zingiz band qilasiz</b>
Poyezd sayti hisobga botni kiritmaydi, shuning uchun bot joyni topadi va aynan o'sha poyezd sahifasini ochib beradi.
1. Oldindan: profilda «🚆 Saytga oldindan qo'shish» ni bosing va yo'lovchini saytga bir marta kiriting.
2. Signal kelganda: sahifani oching, o'z hisobingiz bilan kiring va joyni tanlang.
3. Yo'lovchini «saqlangan yo'lovchilar» dan tanlab, to'lang. Qo'shmagan bo'lsangiz, «📋 Yo'lovchi ma'lumoti» dan nusxalaysiz.

🔒 Pasport ma'lumoti shifrlab saqlanadi, nusxalash uchun yuborilgani 10 daqiqada o'chadi. Bot karta raqamingizni hech qachon so'ramaydi."""),
        "student": ("🎓 Talabalarga 50%", """🎓 <b>Talaba chegirmasi</b>

Qishki ta'tilda (18-dekabr – 21-yanvar) poyezd chiptasi talabalarga 50% arzon.

• O'qish joyidan uyga borish va qaytish uchun.
• JSHSHIR kerak: pasport yoki ID-kartadagi 14 ta raqam.
• SV va lyuks vagonlarga berilmaydi.

<b>Saytda:</b> yo'lovchi ma'lumotini to'ldirgach, «Men talabaman» ni belgilab, JSHSHIR ni yozing.
<b>Bot bilan tezroq:</b> «🎓 Talabalarga 50%» da talabaga profil oching. Joy chiqqanda JSHSHIR ham «📋 Yo'lovchi ma'lumoti» ichida nusxalashga tayyor turadi."""),
        "plan": ("⭐️ Tarif va to'lov", """⭐️ <b>Tarif va to'lov</b>

Nima bepul, nima Pro'da ekani va narxlar «⭐️ Tarif» bo'limida yozilgan.

<b>Pro olish:</b>
1. «⭐️ Tarif» da muddatni tanlang.
2. Ko'rsatilgan kartaga pul o'tkazing.
3. Chek rasmini botga yuboring.
4. Administrator tekshiradi va Pro o'zi ochiladi.

Muddat tugasa, qidiruvlaringiz o'chmaydi: bot xabar berishda davom etadi."""),
        "faq": ("❓ Savol-javob", """❓ <b>Ko'p so'raladigan savollar</b>

<b>Bot chiptani o'zi sotib oladimi?</b>
Yo'q. Joyni topadi, avtobusda band ham qiladi, to'lovni esa o'zingiz qilasiz.

<b>Nega poyezdda o'zi band qilmaydi?</b>
Poyezd sayti hisobga faqat odamni kiritadi, botni qaytaradi. Bot bu qoidani aylanib o'tmaydi: joyni topadi, sahifasini ochadi va ma'lumotni nusxalashga tayyorlab beradi.

<b>Nega joy bor deb yozdi, kirsam yo'q?</b>
Shu orada boshqa odam olgan: ba'zan joy bir daqiqa ham turmaydi. Bayram oldidan bu ko'p bo'ladi.

<b>Saytda ko'rinyapti, bot nega yozmadi?</b>
Yo'nalishlar navbat bilan tekshiriladi, odatda bir necha daqiqada bir. Pro'da navbatsiz. Filtrni ham qarang: vagon turi, pastki yoki yuqori joy, joylar soni.

<b>Bir nechta kun yoki shaharni kuzatsa bo'ladimi?</b>
Ha. Kalendarda bir nechta kun, «Qayerga» da bir nechta shahar belgilang.

<b>Ma'lumotim xavfsizmi?</b>
Pasport ma'lumoti shifrlangan, profilni o'chirsangiz, bazadan ham o'chadi. Avtobusda avto-bron bilan olingan chipta esa botning umumiy hisobida turadi: uni administrator ham ko'radi.

<b>Chiptani qaytarsa bo'ladimi?</b>
Ha, sayt qoidasi bo'yicha. Avtobusda avto-bron bilan olingan bo'lsa, «✍️ Adminga yozish» ni bosing: uni hisobdan administrator qaytaradi. Pul qaysi kartadan to'langan bo'lsa, o'shanga tushadi.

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
2. Выберите место, введите данные пассажира и оплатите.
3. Купили билет? Нажмите «✅ Билет куплен», и поиск остановится.

🚆 <b>Для поезда быстрее</b>
• <a href="https://eticket.uzrailpass.uz/ru/cabinet/new-passenger">Добавьте пассажира на сайт заранее</a>, один раз. Когда появится место, выберете его в «добавить из списка»: форма заполнится сама.
• В Pro под сигналом есть ещё «📋 Данные пассажира»: фамилия, дата, номер документа и ПИНФЛ копируются нажатием.

⚡️ <b>Чтобы успеть</b>
• Заранее войдите на avtoticket.uz, сайт вас запомнит. Железнодорожный сайт просит войти на каждой новой странице: кнопкой Google или Telegram это можно сделать без пароля. Если с первого раза выдаст ошибку, нажмите ещё раз.
• Держите рядом карту.
• Перед праздниками место уходит за минуту. Если не успеваете на автобус, включите автобронь: бот забронирует место сам.

Сообщение «⌛️ Это место уже заняли» значит, что место появилось, но его взяли раньше вас. Поиск продолжается сам."""),
        "book": ("⚡️ Автобронь", """⚡️ <b>Автобронь</b>

В «👤 Пассажиры» создайте профиль того, кому нужен билет, и нажмите в нём «🎫 Найти билет этому человеку». Можно на нескольких людей.

🚌 <b>В автобусе бот бронирует сам</b>
1. Как только место появится, он возьмёт его на указанного человека: придёт «✅ МЕСТО ЗАБРОНИРОВАНО». Регистрироваться на сайте не нужно.
2. Нажмите «💳 Оплатить»: откроется страница оплаты, карту вы вводите там сами.
3. Оплатите и нажмите «✅ Оплачено»: придёт ссылка на билет.
⏰ На оплату около 8 минут. За 1,5 минуты до конца кнопка оплаты закрывается сама, чтобы деньги не списались впустую. Если не оплатить, бронь снимется.

🚆 <b>В поезде бронируете вы</b>
Железнодорожный сайт не пускает бота в аккаунт, поэтому бот находит место и открывает страницу именно этого поезда.
1. Заранее: в профиле нажмите «🚆 Добавить на сайт заранее» и один раз внесите пассажира на сайт.
2. Когда придёт сигнал: откройте страницу, войдите в свой аккаунт и выберите место.
3. Выберите пассажира в «добавить из списка» и оплатите. Если не добавляли, скопируйте данные из «📋 Данные пассажира».

🔒 Паспортные данные хранятся в зашифрованном виде, присланные для копирования удаляются через 10 минут. Бот никогда не спрашивает номер карты."""),
        "student": ("🎓 Студентам 50%", """🎓 <b>Студенческая скидка</b>

На зимних каникулах (18 декабря – 21 января) билет на поезд для студентов дешевле на 50%.

• Для поездки с места учёбы домой и обратно.
• Нужен ПИНФЛ: 14 цифр из паспорта или ID-карты.
• Не действует в вагонах СВ и люкс.

<b>На сайте:</b> заполните данные пассажира, отметьте «Я студент» и введите ПИНФЛ.
<b>С ботом быстрее:</b> в «🎓 Студентам 50%» создайте профиль студента. Когда появится место, ПИНФЛ тоже будет в «📋 Данные пассажира», готовый для копирования."""),
        "plan": ("⭐️ Тариф и оплата", """⭐️ <b>Тариф и оплата</b>

Что бесплатно, что в Pro и сколько стоит, написано в разделе «⭐️ Тариф».

<b>Как получить Pro:</b>
1. Выберите срок в «⭐️ Тариф».
2. Переведите деньги на указанную карту.
3. Отправьте боту фото чека.
4. Администратор проверит, и Pro откроется сам.

Когда срок закончится, поиски не удалятся: бот продолжит присылать уведомления."""),
        "faq": ("❓ Вопросы и ответы", """❓ <b>Частые вопросы</b>

<b>Бот сам покупает билет?</b>
Нет. Он находит место, в автобусе ещё и бронирует его, а оплачиваете вы сами.

<b>Почему в поезде бот не бронирует сам?</b>
Железнодорожный сайт пускает в аккаунт только человека, а бота возвращает. Бот это правило не обходит: он находит место, открывает его страницу и готовит данные для копирования.

<b>Почему бот написал, что место есть, а его нет?</b>
Его уже взял другой человек: иногда место не держится и минуты. Перед праздниками так бывает часто.

<b>На сайте место видно, а бот не написал. Почему?</b>
Маршруты проверяются по очереди, обычно раз в несколько минут. В Pro без очереди. Проверьте и фильтр: тип вагона, полка, число мест.

<b>Можно следить за несколькими днями или городами?</b>
Да. Отметьте несколько дней в календаре и несколько городов в «Куда».

<b>Мои данные в безопасности?</b>
Паспортные данные зашифрованы; удалите профиль, и он исчезнет из базы. Автобусный билет, купленный через автобронь, хранится в общем аккаунте бота, поэтому его видит и администратор.

<b>Можно вернуть билет?</b>
Да, по правилам сайта. Если это автобусный билет через автобронь, нажмите «✍️ Написать админу»: администратор вернёт его из аккаунта. Деньги придут на ту карту, с которой платили.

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
2. Choose the seat, enter the passenger details and pay.
3. Bought it? Tap “✅ I bought it” and the search stops.

🚆 <b>Faster for trains</b>
• <a href="https://eticket.uzrailpass.uz/en/cabinet/new-passenger">Add the passenger to the site in advance</a>, once. When a seat appears, pick them in “add from list”: the form fills itself in.
• In Pro, the alert also has “📋 Passenger details”: tap to copy the surname, date, document number and PINFL.

⚡️ <b>To make it in time</b>
• Sign in to avtoticket.uz in advance: it remembers you. The railway site asks you to sign in on every new page: with the Google or Telegram button you don't need a password. If the first tap gives an error, tap again.
• Keep your card at hand.
• Before holidays a seat is gone in a minute. If you keep missing the bus, turn on auto-booking: the bot reserves the seat itself.

“⌛️ Someone else took this seat” means a seat appeared but was taken before you. The search goes on by itself."""),
        "book": ("⚡️ Auto-booking", """⚡️ <b>Auto-booking</b>

In “👤 Passengers”, create a profile for the person who needs the ticket and tap “🎫 Find a ticket for this person” in it. You can add several people.

🚌 <b>On buses the bot reserves the seat</b>
1. The moment a seat appears, it takes it for the person you chose: you get “✅ SEAT RESERVED”. No need to register on the site.
2. Tap “💳 Pay”: the payment page opens and you enter your card there yourself.
3. Pay and tap “✅ I paid”: you get the ticket link.
⏰ You have about 8 minutes to pay. The payment button closes by itself 1.5 minutes before the end, so that no money is taken in vain. If you don't pay, the seat is released.

🚆 <b>On trains you reserve it yourself</b>
The railway site doesn't let the bot into an account, so the bot finds the seat and opens that exact train's page.
1. In advance: tap “🚆 Add to the site in advance” in the profile and enter the passenger on the site once.
2. When the alert comes: open the page, sign in to your own account and choose the seat.
3. Pick the passenger in “add from list” and pay. If you haven't added them, copy the details from “📋 Passenger details”.

🔒 Passport details are stored encrypted, and those sent for copying are deleted in 10 minutes. The bot never asks for your card number."""),
        "student": ("🎓 Students 50%", """🎓 <b>Student discount</b>

During the winter break (18 December – 21 January) train tickets are 50% off for students.

• For travel from the place of study home and back.
• You need the PINFL: 14 digits from the passport or ID card.
• Not valid in SV and luxury cars.

<b>On the site:</b> fill in the passenger details, tick “I am a student” and enter the PINFL.
<b>Faster with the bot:</b> create a student profile in “🎓 Students 50%”. When a seat appears, the PINFL is in “📋 Passenger details” too, ready to copy."""),
        "plan": ("⭐️ Plan and payment", """⭐️ <b>Plan and payment</b>

What is free, what is in Pro and the prices are listed in “⭐️ Plan”.

<b>How to get Pro:</b>
1. Choose the period in “⭐️ Plan”.
2. Transfer the money to the card shown.
3. Send the bot a photo of the receipt.
4. The administrator checks it and Pro opens by itself.

When it ends, your searches are not deleted: the bot keeps notifying you."""),
        "faq": ("❓ Questions", """❓ <b>Common questions</b>

<b>Does the bot buy the ticket itself?</b>
No. It finds the seat, on buses it also reserves it, and you pay yourself.

<b>Why doesn't it reserve train seats itself?</b>
The railway site lets only a person into an account and turns the bot away. The bot doesn't work around that rule: it finds the seat, opens its page and gets the details ready to copy.

<b>It said there was a seat, but there is none?</b>
Someone else has taken it: sometimes a seat doesn't last a minute. This is common before holidays.

<b>I see a seat on the site, why no message?</b>
Routes are checked in turn, usually every few minutes. On Pro there is no queue. Check the filter too: car type, berth, number of seats.

<b>Can I watch several days or cities?</b>
Yes. Pick several days in the calendar and several cities in “To”.

<b>Is my data safe?</b>
Passport details are encrypted; delete a profile and it is erased from the database. A bus ticket bought through auto-booking stays in the bot's shared account, so the administrator can see it too.

<b>Can I return a ticket?</b>
Yes, under the site's rules. If it is a bus ticket bought through auto-booking, tap “✍️ Contact admin”: the administrator returns it from the account. The money goes back to the card that paid.

No answer here? Tap “✍️ Contact admin”."""),
    },
}
