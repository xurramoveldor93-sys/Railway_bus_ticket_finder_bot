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
2. Joyni tanlang, pasport ma'lumotini yozing va to'lang.
3. Chiptani olsangiz, «✅ Chipta oldim» ni bosing: qidiruv to'xtaydi.

⚡️ <b>Ulgurish uchun</b>
• Saytlarga oldindan kirib qo'ying: eticket.uzrailpass.uz va avtoticket.uz.
• Pasport va karta yoningizda bo'lsin.
• Bayram oldidan joy bir daqiqada ketib qoladi. Ulgurmayotgan bo'lsangiz, avto-bronni yoqing: bot joyni o'zi band qiladi.

«⌛️ Bu joyni boshqa odam oldi» degan xabar kelsa, joy chiqib, sizdan oldin olingan. Qidiruv o'zi davom etadi."""),
        "book": ("⚡️ Avto-bron", """⚡️ <b>Avto-bron</b>

Joy chiqqan zahoti bot uni siz aytgan odam nomiga o'zi band qiladi. Sizga to'lash uchun taxminan 10 daqiqa qoladi. Saytda ro'yxatdan o'tish shart emas.

1. «👤 Yo'lovchilar» da chipta kimga kerak bo'lsa, o'shanga profil oching. Bir nechta odamga ham ochsa bo'ladi.
2. Profilda «🎫 Shu odamga chipta qidirish» ni bosing. Boshqa odamga o'tish uchun «🚪 Profildan chiqish».
3. Joy chiqsa, «✅ JOY BAND QILINDI» xabari va to'lash tugmasi keladi.
4. To'lab, «✅ To'ladim» ni bosing: chipta shu yerga keladi.

<b>Qanday to'lanadi</b>
«💳 To'lash» ni bossangiz, to'lov sahifasi ochiladi va kartangizni o'sha yerda o'zingiz kiritasiz. Email yoki parol kerak emas.
Poyezdda bu Hamkorbankning Uzcard va Humo uchun sahifasi. Kartangiz o'tmasa yoki u Visa, Mastercard bo'lsa, «🔁 Kartam o'tmadi» ni bosing: mos sahifani beraman.
Fikringizdan qaytsangiz, «✖️ Bekor qilish» ni bosing.

<b>Poyezdda navbat bor</b>
Sayt botning hisobida bir vaqtda faqat bitta to'lanmagan bronga ruxsat beradi. Hozir boshqa odam to'layotgan bo'lsa, bot sizga joy havolasini darhol yuboradi: uni o'zingiz olsangiz ham bo'ladi. Hisob bo'shasa va joy tursa, o'zi band qiladi.

🔒 Pasport ma'lumoti shifrlab saqlanadi. Bot karta raqamingizni hech qachon so'ramaydi: uni faqat to'lov sahifasida kiritasiz.
⏰ Muddat tugashiga 1,5 daqiqa qolganda to'lash tugmasi o'zi yopiladi: ulgurmay, pul yechilib qolmasin. To'lamasangiz, joy bo'shaydi."""),
        "student": ("🎓 Talabalarga 50%", """🎓 <b>Talaba chegirmasi</b>

Qishki ta'tilda (18-dekabr – 21-yanvar) poyezd chiptasi talabalarga 50% arzon.

• O'qish joyidan uyga borish va qaytish uchun.
• JSHSHIR kerak: pasport yoki ID-kartadagi 14 ta raqam.
• SV va lyuks vagonlarga berilmaydi.

<b>Bot bilan:</b> «🎓 Talabalarga 50%» da talabaga profil oching. Bot joyni chegirma bilan band qiladi.
<b>O'zingiz olsangiz:</b> saytda yo'lovchi ma'lumotini to'ldirgach, «Men talabaman» ni belgilang."""),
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
Yo'q. Joyni topadi, avto-bronda band qiladi, to'lovni esa o'zingiz qilasiz.

<b>Nega joy bor deb yozdi, kirsam yo'q?</b>
Shu orada boshqa odam olgan: ba'zan joy bir daqiqa ham turmaydi. Bayram oldidan bu ko'p bo'ladi.

<b>Saytda ko'rinyapti, bot nega yozmadi?</b>
Yo'nalishlar navbat bilan tekshiriladi, odatda bir necha daqiqada bir. Pro'da navbatsiz. Filtrni ham qarang: vagon turi, pastki yoki yuqori joy, joylar soni.

<b>Bir nechta kun yoki shaharni kuzatsa bo'ladimi?</b>
Ha. Kalendarda bir nechta kun, «Qayerga» da bir nechta shahar belgilang.

<b>Ma'lumotim xavfsizmi?</b>
Pasport ma'lumoti shifrlangan, profilni o'chirsangiz, bazadan ham o'chadi. Avto-bron bilan olingan chipta esa botning umumiy hisobida turadi: uni administrator ham ko'radi.

<b>Chiptani qaytarsa bo'ladimi?</b>
Ha, sayt qoidasi bo'yicha. Avto-bron bilan olingan bo'lsa, «✍️ Adminga yozish» ni bosing: uni hisobdan administrator qaytaradi. Pul qaysi kartadan to'langan bo'lsa, o'shanga tushadi.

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
2. Выберите место, введите паспортные данные и оплатите.
3. Купили билет? Нажмите «✅ Билет куплен», и поиск остановится.

⚡️ <b>Чтобы успеть</b>
• Заранее войдите на сайты eticket.uzrailpass.uz и avtoticket.uz.
• Держите рядом паспорт и карту.
• Перед праздниками место уходит за минуту. Если не успеваете, включите автобронь: бот забронирует место сам.

Сообщение «⌛️ Это место уже заняли» значит, что место появилось, но его взяли раньше вас. Поиск продолжается сам."""),
        "book": ("⚡️ Автобронь", """⚡️ <b>Автобронь</b>

Как только место появится, бот сам забронирует его на указанного человека. На оплату у вас будет около 10 минут. Регистрироваться на сайте не нужно.

1. В «👤 Пассажиры» создайте профиль того, кому нужен билет. Можно на нескольких людей.
2. В профиле нажмите «🎫 Найти билет этому человеку». Чтобы перейти к другому, нажмите «🚪 Выйти из профиля».
3. Когда место появится, придёт «✅ МЕСТО ЗАБРОНИРОВАНО» и кнопка оплаты.
4. Оплатите и нажмите «✅ Оплачено»: билет придёт сюда.

<b>Как оплатить</b>
Нажмите «💳 Оплатить»: откроется страница оплаты, карту вы вводите там сами. Email и пароль не нужны.
Для поезда это страница Хамкорбанка для Uzcard и Humo. Если карта не прошла или это Visa, Mastercard, нажмите «🔁 Карта не прошла»: дам подходящую страницу.
Передумали? Нажмите «✖️ Отменить».

<b>В поезде есть очередь</b>
Сайт разрешает на аккаунте бота только одну неоплаченную бронь. Если сейчас платит другой человек, бот сразу пришлёт ссылку на место: можно взять его самому. Когда аккаунт освободится, а место останется, бот забронирует его сам.

🔒 Паспортные данные хранятся в зашифрованном виде. Бот никогда не спрашивает номер карты: вы вводите её только на странице оплаты.
⏰ За 1,5 минуты до конца срока кнопка оплаты закрывается сама, чтобы деньги не списались впустую. Если не оплатить, бронь снимется."""),
        "student": ("🎓 Студентам 50%", """🎓 <b>Студенческая скидка</b>

На зимних каникулах (18 декабря – 21 января) билет на поезд для студентов дешевле на 50%.

• Для поездки с места учёбы домой и обратно.
• Нужен ПИНФЛ: 14 цифр из паспорта или ID-карты.
• Не действует в вагонах СВ и люкс.

<b>С ботом:</b> в «🎓 Студентам 50%» создайте профиль студента. Бот забронирует место со скидкой.
<b>Самостоятельно:</b> на сайте заполните данные пассажира и отметьте «Я студент»."""),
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
Нет. Он находит место, в автоброни бронирует его, а оплачиваете вы сами.

<b>Почему бот написал, что место есть, а его нет?</b>
Его уже взял другой человек: иногда место не держится и минуты. Перед праздниками так бывает часто.

<b>На сайте место видно, а бот не написал. Почему?</b>
Маршруты проверяются по очереди, обычно раз в несколько минут. В Pro без очереди. Проверьте и фильтр: тип вагона, полка, число мест.

<b>Можно следить за несколькими днями или городами?</b>
Да. Отметьте несколько дней в календаре и несколько городов в «Куда».

<b>Мои данные в безопасности?</b>
Паспортные данные зашифрованы; удалите профиль, и он исчезнет из базы. Билет, купленный через автобронь, хранится в общем аккаунте бота, поэтому его видит и администратор.

<b>Можно вернуть билет?</b>
Да, по правилам сайта. Если он куплен через автобронь, нажмите «✍️ Написать админу»: администратор вернёт его из аккаунта. Деньги придут на ту карту, с которой платили.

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
2. Choose the seat, enter the passport details and pay.
3. Bought it? Tap “✅ I bought it” and the search stops.

⚡️ <b>To make it in time</b>
• Sign in in advance: eticket.uzrailpass.uz and avtoticket.uz.
• Keep your passport and card at hand.
• Before holidays a seat is gone in a minute. If you keep missing it, turn on auto-booking: the bot reserves the seat itself.

“⌛️ Someone else took this seat” means a seat appeared but was taken before you. The search goes on by itself."""),
        "book": ("⚡️ Auto-booking", """⚡️ <b>Auto-booking</b>

The moment a seat appears, the bot reserves it for the person you chose. You then have about 10 minutes to pay. No need to register on the site.

1. In “👤 Passengers”, create a profile for the person who needs the ticket. You can add several people.
2. In the profile, tap “🎫 Find a ticket for this person”. To switch, tap “🚪 Leave the profile”.
3. When a seat appears, you get “✅ SEAT RESERVED” and the payment button.
4. Pay and tap “✅ I paid”: the ticket comes here.

<b>How to pay</b>
Tap “💳 Pay”: the payment page opens and you enter your card there yourself. No email or password needed.
For trains this is Hamkorbank's page for Uzcard and Humo. If your card doesn't work or it is a Visa or Mastercard, tap “🔁 My card didn't work”: I'll give you the right page.
Changed your mind? Tap “✖️ Cancel”.

<b>Trains have a queue</b>
The site allows only one unpaid reservation on the bot's account. If someone else is paying right now, the bot sends you the link to the seat at once: you can take it yourself. When the account is free and the seat is still there, the bot reserves it.

🔒 Passport details are stored encrypted. The bot never asks for your card number: you enter it only on the payment page.
⏰ The payment button closes by itself 1.5 minutes before the end, so that no money is taken in vain. If you don't pay, the seat is released."""),
        "student": ("🎓 Students 50%", """🎓 <b>Student discount</b>

During the winter break (18 December – 21 January) train tickets are 50% off for students.

• For travel from the place of study home and back.
• You need the PINFL: 14 digits from the passport or ID card.
• Not valid in SV and luxury cars.

<b>With the bot:</b> create a student profile in “🎓 Students 50%”. The bot reserves the seat with the discount.
<b>On your own:</b> fill in the passenger details on the site and tick “I am a student”."""),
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
No. It finds the seat, reserves it in auto-booking, and you pay yourself.

<b>It said there was a seat, but there is none?</b>
Someone else has taken it: sometimes a seat doesn't last a minute. This is common before holidays.

<b>I see a seat on the site, why no message?</b>
Routes are checked in turn, usually every few minutes. On Pro there is no queue. Check the filter too: car type, berth, number of seats.

<b>Can I watch several days or cities?</b>
Yes. Pick several days in the calendar and several cities in “To”.

<b>Is my data safe?</b>
Passport details are encrypted; delete a profile and it is erased from the database. A ticket bought through auto-booking stays in the bot's shared account, so the administrator can see it too.

<b>Can I return a ticket?</b>
Yes, under the site's rules. If it was bought through auto-booking, tap “✍️ Contact admin”: the administrator returns it from the account. The money goes back to the card that paid.

No answer here? Tap “✍️ Contact admin”."""),
    },
}
