"""Avtobusda avto-bron, to'lov va bron hisobi matnlari: o'zbek, rus, ingliz. Poyezdda avto-bron qo'shilish jarayonida."""

BOOK: dict[str, tuple[str, str, str]] = {
    "b_book": ("⚡️ Bron qilish", "⚡️ Забронировать", "⚡️ Book"),
    "b_auto_on": ("👤 Avto-bron: {x}", "👤 Автобронь: {x}", "👤 Auto-booking: {x}"),
    "b_auto_off": ("👤 Avto-bronni yoqish", "👤 Включить автобронь", "👤 Turn on auto-booking"),
    "b_only_tell": ("🔔 Bron kerak emas, faqat xabar", "🔔 Без брони, только сообщать", "🔔 No booking, just notify"),
    "auto_for": ("⚡️ Avto-bron: <b>{x}</b>", "⚡️ Автобронь: <b>{x}</b>", "⚡️ Auto-booking: <b>{x}</b>"),
    "tell_auto": (
        "⚡️ Yangi joy chiqsa, darhol {x} nomiga band qilaman.",
        "⚡️ Появится место, сразу забронирую на {x}.",
        "⚡️ As soon as a new seat appears, I'll reserve it for {x}."),
    "tell_now": (
        "Yuqoridagi joylardan birini hozir band qilish uchun «⚡️ Bron qilish» ni bosing.",
        "Чтобы забронировать одно из мест выше прямо сейчас, нажмите «⚡️ Забронировать».",
        "To reserve one of the seats above right now, tap “⚡️ Book”."),
    "a_booking": (
        "⚡️ <b>{x}</b> nomiga band qilyapman, 1–2 daqiqada natijasini yozaman. Kutmasdan o'zingiz ham olishingiz mumkin.",
        "⚡️ Бронирую на <b>{x}</b>, через 1–2 минуты напишу результат. Можете не ждать и взять место сами.",
        "⚡️ Booking for <b>{x}</b>, I'll write the result in 1–2 minutes. You can also take the seat yourself without waiting."),
    "book_pick": ("⚡️ <b>Qaysi reysga band qilay?</b>", "⚡️ <b>Какой рейс забронировать?</b>", "⚡️ <b>Which trip should I book?</b>"),
    "book_who": ("👤 <b>Kimning nomiga band qilay?</b>\n{x}", "👤 <b>На кого забронировать?</b>\n{x}", "👤 <b>Who should I book it for?</b>\n{x}"),
    "book_none": (
        "Hozir band qilsa bo'ladigan joy yo'q. Chiqsa, darhol yozaman.",
        "Сейчас мест для брони нет. Появятся, сразу напишу.",
        "There is nothing to book right now. I'll message you as soon as there is."),
    "book_busy": (
        "Shu qidiruv bo'yicha bron allaqachon ketyapti",
        "По этому поиску бронь уже оформляется",
        "A booking for this search is already in progress"),
    "book_wasted": (
        "Oxirgi bir kunda band qilingan bir nechta joy to'lanmay qoldi, shuning uchun avto-bron vaqtincha yopildi. Joy chiqsa, baribir "
        "yozaman.",
        "За последние сутки несколько броней остались неоплаченными, поэтому автобронь временно закрыта. О местах всё равно напишу.",
        "Several reservations were left unpaid in the last day, so auto-booking is closed for a while. I'll still message you about "
        "seats."),
    "book_closed": ("Avto-bron hozir ishlamayapti: {x}", "Автобронь сейчас не работает: {x}", "Auto-booking is not working right now: {x}"),
    "book_desk": (
        "Avto-bron hali ulanmagan: administrator bron hisobini ulashi kerak. Joy chiqsa, baribir yozaman.",
        "Автобронь ещё не подключена: администратор должен подключить аккаунт. О местах всё равно напишу.",
        "Auto-booking is not set up yet: the administrator has to connect an account. I'll still message you about seats."),
    "book_start": (
        "⚡️ <b>{who}</b> nomiga band qilyapman, 1–2 daqiqada natijasini yozaman.\n{x}",
        "⚡️ Бронирую на <b>{who}</b>, через 1–2 минуты напишу результат.\n{x}",
        "⚡️ Booking for <b>{who}</b>, I'll write the result in 1–2 minutes.\n{x}"),
    "b_pay": ("💳 To'lash", "💳 Оплатить", "💳 Pay"),
    "b_paid": ("✅ To'ladim", "✅ Оплачено", "✅ I paid"),
    "b_ticket": ("🎫 Chiptani ochish", "🎫 Открыть билет", "🎫 Open the ticket"),
    "seat_bus": ("{n}-joy", "место {n}", "seat {n}"),
    "hold_soon": (
        "⏰ <b>To'lashga {n} daqiqa qoldi!</b>\n{title}\n💺 {seat}\n\nKeyin to'lash tugmasi yopiladi. To'lab bo'lgan bo'lsangiz, «✅ "
        "To'ladim» ni bosing.",
        "⏰ <b>На оплату осталось {n} мин.!</b>\n{title}\n💺 {seat}\n\nПотом кнопка оплаты закроется. Если уже оплатили, нажмите «✅ "
        "Оплачено».",
        "⏰ <b>{n} min left to pay!</b>\n{title}\n💺 {seat}\n\nAfter that the payment button closes. If you have already paid, tap “✅ I "
        "paid”."),
    "hold_ended": (
        "⌛️ <b>To'lash vaqti tugadi</b>\n{title}\n💺 {seat}\n\n• To'lagan bo'lsangiz, «✅ To'ladim» ni bosing.\n• To'lamagan bo'lsangiz, "
        "ochiq qolgan sahifada <b>endi to'lamang</b>: joy bo'shaydi, pul esa yechilib qolishi mumkin. Qidiruvni davom ettirsangiz "
        "bo'ladi.",
        "⌛️ <b>Время на оплату закончилось</b>\n{title}\n💺 {seat}\n\n• Если вы оплатили, нажмите «✅ Оплачено».\n• Если нет, <b>больше "
        "не платите</b> на открытой странице: место освобождается, а деньги могут списаться. Можно продолжить поиск.",
        "⌛️ <b>The time to pay is over</b>\n{title}\n💺 {seat}\n\n• If you paid, tap “✅ I paid”.\n• If not, <b>don't pay any more</b> on "
        "a page left open: the seat is being released, but the money could still be taken. You can continue the search."),
    "paid_check": (
        "⏳ To'lovni saytdan tekshiryapman, bir daqiqacha kuting...",
        "⏳ Проверяю оплату на сайте, подождите около минуты...",
        "⏳ Checking the payment on the site, please wait about a minute..."),
    "not_paid_yet": (
        "Sayt to'lovni hali ko'rsatmayapti. To'lagan bo'lsangiz, bir daqiqadan keyin yana bosing.",
        "Сайт пока не видит оплату. Если вы оплатили, нажмите ещё раз через минуту.",
        "The site does not show the payment yet. If you paid, tap again in a minute."),
    "not_paid_late": (
        "Sayt to'lovni ko'rsatmayapti. Pul yechilgan bo'lsa, qayta to'lamang: «✍️ Adminga yozish» ni bosib, shu raqamni yuboring.{no}",
        "Сайт не видит оплату. Если деньги списались, не платите повторно: нажмите «✍️ Написать админу» и отправьте этот номер.{no}",
        "The site does not show the payment. If the money was taken, don't pay again: tap “✍️ Contact admin” and send this number.{no}"),
    "ticket_no": ("\n🎫 Buyurtma: <code>{x}</code>", "\n🎫 Заказ: <code>{x}</code>", "\n🎫 Order: <code>{x}</code>"),
    "not_booked": (
        "⚠️ <b>Band qilib bo'lmadi:</b> {x}.\n{title}\n\nQidiruv davom etyapti.",
        "⚠️ <b>Не удалось забронировать:</b> {x}.\n{title}\n\nПоиск продолжается.",
        "⚠️ <b>Could not reserve:</b> {x}.\n{title}\n\nThe search continues."),
    "be_taken": (
        "joyni boshqa odam oldi yoki mos joy qolmadi",
        "место уже занято или подходящих мест не осталось",
        "the seat was taken or no matching seats are left"),
    "be_form": (
        "sayt yo'lovchi ma'lumotini qabul qilmadi ({x}). Profilni tekshiring",
        "сайт не принял данные пассажира ({x}). Проверьте профиль",
        "the site did not accept the passenger details ({x}). Check the profile"),
    "be_login": ("bron hisobiga kirib bo'lmadi{x}", "не удалось войти в аккаунт брони{x}", "could not sign in to the booking account{x}"),
    "be_human": ("sayt odam ekanini tasdiqlashni so'rayapti", "сайт просит подтвердить, что вы человек", "the site asks to confirm you are human"),
    "be_fail": (
        "kutilmagan xato, sababi jurnalga yozildi",
        "неожиданная ошибка, причина записана в журнал",
        "unexpected error, the reason is in the log"),
    "b_acc_set": ("🔐 Hisobni ulash", "🔐 Подключить аккаунт", "🔐 Connect the account"),
    "b_acc_off": ("🗑 Uzish", "🗑 Отключить", "🗑 Disconnect"),
    "acc_hint": (
        "Saytga Google yoki Telegram orqali kirsangiz, avval unga <a href=\"{u}\">saytning o'zida parol qo'ying</a>: ro'yxatdan qayta "
        "o'tish shart emas. Bot faqat email va saytning paroli bilan kiradi, Google parolini yozmang.\n\n🔒 Login va parol shifrlab "
        "saqlanadi, faqat joy band qilish uchun ishlatiladi. Yozgan xabaringizni darhol o'chirib tashlayman.",
        "Если вы входите через Google или Telegram, сначала <a href=\"{u}\">задайте пароль на самом сайте</a>: регистрироваться заново "
        "не нужно. Бот входит только по email и паролю сайта, пароль от Google не пишите.\n\n🔒 Логин и пароль хранятся в зашифрованном "
        "виде и используются только для бронирования. Ваше сообщение я сразу удалю.",
        "If you sign in with Google or Telegram, first <a href=\"{u}\">set a password on the site itself</a>: no need to register "
        "again. The bot signs in only with an email and the site's password; don't type your Google password.\n\n🔒 The login and "
        "password are stored encrypted and used only for booking. I delete your message right away."),
    "acc_password": (
        "Endi shu hisobning <b>parolini</b> yozing.",
        "Теперь напишите <b>пароль</b> от этого аккаунта.",
        "Now type the <b>password</b> of that account."),
    "acc_try": (
        "⏳ Saytga kirib tekshiryapman, 1–2 daqiqa kuting...",
        "⏳ Проверяю вход на сайт, подождите 1–2 минуты...",
        "⏳ Checking the sign-in, please wait 1–2 minutes..."),
    "acc_saved": (
        "✅ Hisob ulandi. Endi joy chiqsa, bot uni shu hisobdan band qiladi.",
        "✅ Аккаунт подключён. Теперь бот будет бронировать с него.",
        "✅ Account connected. The bot will now book from it."),
    "acc_fail": (
        "❌ Ulanmadi: {x}.\nLogin va parolni saytda tekshirib, qayta urinib ko'ring.",
        "❌ Не подключено: {x}.\nПроверьте логин и пароль на сайте и попробуйте ещё раз.",
        "❌ Not connected: {x}.\nCheck the login and password on the site and try again."),
    "acc_removed": (
        "🗑 Hisob uzildi, login va parol bazadan o'chirildi. Qayta ulanmaguncha shu sayt bo'yicha avto-bron ishlamaydi, xabar berish "
        "davom etadi.",
        "🗑 Аккаунт отключён, логин и пароль удалены из базы. Пока не подключите снова, автобронь на этом сайте не работает, уведомления "
        "продолжаются.",
        "🗑 Disconnected, the login and password are erased from the database. Until you connect it again, auto-booking on this site is "
        "off; notifications continue."),
    "desk_none": ("ulanmagan", "не подключён", "not connected"),
    "booked": (
        "✅ <b>JOY BAND QILINDI!</b>\n{title}\n💺 <b>{seat}</b>\n👤 {who}\n💰 {sum}\n\n⏰ To'lash uchun <b>{n} daqiqa</b> bor, soat "
        "<b>{t}</b> gacha. To'lanmasa, joy o'zi bo'shaydi.\n\n👇 «💳 To'lash» ni bosing: saytning to'lov sahifasi ochiladi, kartangizni "
        "o'sha yerda o'zingiz kiritasiz. To'lab bo'lgach, shu yerga qaytib «✅ To'ladim» ni bosing.",
        "✅ <b>МЕСТО ЗАБРОНИРОВАНО!</b>\n{title}\n💺 <b>{seat}</b>\n👤 {who}\n💰 {sum}\n\n⏰ На оплату есть <b>{n} мин.</b>, до <b>{t}</b>. "
        "Без оплаты бронь снимется сама.\n\n👇 Нажмите «💳 Оплатить»: откроется страница оплаты сайта, карту вы вводите там сами. После "
        "оплаты вернитесь сюда и нажмите «✅ Оплачено».",
        "✅ <b>SEAT RESERVED!</b>\n{title}\n💺 <b>{seat}</b>\n👤 {who}\n💰 {sum}\n\n⏰ You have <b>{n} min</b> to pay, until <b>{t}</b>. "
        "Unpaid reservations are released automatically.\n\n👇 Tap “💳 Pay”: the site's payment page opens and you enter your card there "
        "yourself. After paying, come back here and tap “✅ I paid”."),
    "paid": (
        "🎉 <b>Chipta olindi!</b>\n{title}\n💺 {seat}\n\nOq yo'l!",
        "🎉 <b>Билет куплен!</b>\n{title}\n💺 {seat}\n\nСчастливого пути!",
        "🎉 <b>Ticket bought!</b>\n{title}\n💺 {seat}\n\nHave a good trip!"),
    "paid_unsure": (
        "⚠️ Sayt hozir javob bermadi, to'lovni tekshira olmadim. Bir daqiqadan keyin yana bosing.",
        "⚠️ Сайт сейчас не ответил, проверить оплату не удалось. Нажмите ещё раз через минуту.",
        "⚠️ The site did not respond, so I couldn't check the payment. Tap again in a minute."),
    "acc_login": (
        "🚌 avtoticket.uz saytiga kiradigan <b>emailni</b> yozing.\n\n{hint}",
        "🚌 Напишите <b>email</b>, с которым входите на avtoticket.uz.\n\n{hint}",
        "🚌 Type the <b>email</b> you use to sign in to avtoticket.uz.\n\n{hint}"),
    "acc_email": (
        "Email yozing, masalan <code>ism@gmail.com</code>. avtoticket.uz ga bot email va parol bilan kiradi.",
        "Напишите email, например <code>name@gmail.com</code>. На avtoticket.uz бот входит по email и паролю.",
        "Type an email, e.g. <code>name@gmail.com</code>. The bot signs in to avtoticket.uz with an email and password."),
    "q_who": (
        "<b>Avtobusda kimga bron qilay?</b>\n👇 Yo'lovchini belgilang: joy chiqishi bilan uning nomiga band qilaman. Bir nechta odam "
        "bo'lsa, har biriga alohida joy band qilinadi.",
        "<b>На кого бронировать автобус?</b>\n👇 Отметьте пассажира: как только появится место, забронирую на его имя. Если людей "
        "несколько, каждому бронируется отдельное место.",
        "<b>Who should I book the bus for?</b>\n👇 Tick the passenger: the moment a seat appears, I reserve it in their name. With "
        "several people, each gets a separate seat."),
    "no_desk": (
        "\n\nℹ️ Avtobusda avto-bron hali ulanmagan, hozircha faqat xabar beraman.",
        "\n\nℹ️ Автобронь для автобусов ещё не подключена, пока только сообщу о месте.",
        "\n\nℹ️ Bus auto-booking is not connected yet; for now I'll only alert you."),
    "no_rail": (
        "\n\n🚆 Poyezdda avto-bron qo'shilish jarayonida: joy chiqsa, xabar va nusxalanadigan tayyor ma'lumot yuboraman, joyni saytda "
        "o'zingiz olasiz.",
        "\n\n🚆 Автобронь для поездов в разработке: когда появится место, пришлю сообщение и готовые данные для копирования, а место вы "
        "берёте на сайте сами.",
        "\n\n🚆 Train auto-booking is in progress: when a seat appears I send an alert and details ready to copy, and you take the seat "
        "on the site yourself."),
    "book_rail": (
        "Poyezdda avto-bron qo'shilish jarayonida. Hozircha joyni saytda o'zingiz olasiz.",
        "Автобронь для поездов в разработке. Пока место вы берёте на сайте сами.",
        "Train auto-booking is in progress. For now you take the seat on the site yourself."),
    "book_desk_own": (
        "Bron hisobi ulanmagan. Ulash: 👑 Admin → 🔐 Bron hisobi.",
        "Аккаунт для брони не подключён. Подключить: 👑 Админ → 🔐 Аккаунт брони.",
        "The booking account is not connected. Connect it: 👑 Admin → 🔐 Booking account."),
    "desk_closed": (
        "⚠️ <b>Avtobusda avto-bron vaqtincha to'xtadi</b>\n{x}.\n\nBir soatdan keyin o'zim yana urinaman. Shu orada avtoticket.uz ga "
        "shu hisob bilan o'zingiz bir marta kirib ko'ring. Parol almashgan bo'lsa, botda hisobni qayta ulang. Joy chiqqani haqida xabar "
        "berishda davom etaman.",
        "⚠️ <b>Автобронь для автобусов временно остановлена</b>\n{x}.\n\nЧерез час попробую снова. А пока зайдите на avtoticket.uz под "
        "этим аккаунтом сами. Если пароль сменился, подключите аккаунт в боте заново. О появившихся местах сообщаю как прежде.",
        "⚠️ <b>Bus auto-booking is paused</b>\n{x}.\n\nI'll try again in an hour. Meanwhile, sign in to avtoticket.uz with this account "
        "yourself once. If the password changed, reconnect the account in the bot. Seat alerts keep coming."),
    "b_desk": ("🔐 Bron hisobi", "🔐 Аккаунт брони", "🔐 Booking account"),
    "desk": (
        "🔐 <b>Avtobus bron hisobi</b>\n\n🚌 avtoticket.uz: {bus}\n\nAvtobusda hamma foydalanuvchining joyi shu bitta hisobdan band "
        "qilinadi. Yo'lovchi ma'lumotini har kim o'z profilida to'ldiradi, kartasini esa saytning to'lov sahifasida o'zi kiritadi: "
        "sizdan boshqa hech narsa kerak emas.\n\n🚆 Poyezdda avto-bron qo'shilish jarayonida, unga hisob ulanmaydi.\n\n🔒 Band qilingan "
        "yo'lovchilar hisobning o'zida ham saqlanadi, shuning uchun parolini hech kimga bermang.",
        "🔐 <b>Аккаунт для брони автобусов</b>\n\n🚌 avtoticket.uz: {bus}\n\nМеста на автобус для всех пользователей бронируются из этого "
        "одного аккаунта. Данные пассажира каждый заполняет в своём профиле, а карту вводит сам на странице оплаты сайта: от вас больше "
        "ничего не нужно.\n\n🚆 Автобронь для поездов в разработке, аккаунт для неё не подключается.\n\n🔒 Забронированные пассажиры "
        "сохраняются и в самом аккаунте, поэтому никому не давайте его пароль.",
        "🔐 <b>Bus booking account</b>\n\n🚌 avtoticket.uz: {bus}\n\nBus seats for all users are reserved from this one account. Everyone "
        "fills in the passenger details in their own profile and enters their card on the site's payment page: nothing else is needed "
        "from you.\n\n🚆 Train auto-booking is in progress; no account is connected for it.\n\n🔒 Reserved passengers are also kept in "
        "the account itself, so don't share its password."),
    "adm_desk": (
        "\n\n⚠️ Avtobus bron hisobi ulanmagan: avto-bron ishlamaydi. «🔐 Bron hisobi» dan ulang.",
        "\n\n⚠️ Аккаунт для брони автобусов не подключён: автобронь не работает. Подключите в «🔐 Аккаунт брони».",
        "\n\n⚠️ The bus booking account is not connected: auto-booking is off. Connect it under “🔐 Booking account”."),
    "st_book_ok": ("⚡️ Avtobus avto-broni: ishlayapti", "⚡️ Автобронь автобусов: работает", "⚡️ Bus auto-booking: working"),
    "st_book_off": (
        "⚡️ Avtobus avto-broni: hisob ulanmagan",
        "⚡️ Автобронь автобусов: аккаунт не подключён",
        "⚡️ Bus auto-booking: no account connected"),
    "st_book_bad": (
        "⚡️ Avtobus avto-broni: vaqtincha to'xtagan ({x})",
        "⚡️ Автобронь автобусов: временно остановлена ({x})",
        "⚡️ Bus auto-booking: paused ({x})"),
    "be_site": ("sayt shunday javob berdi: {x}", "ответ сайта: {x}", "the site replied: {x}"),
}
