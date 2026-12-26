"""Admin paneli, jurnal, statistika, savol-javob va avto-bron bo'limi matnlari: o'zbek, rus, ingliz."""

ADMIN_T: dict[str, tuple[str, str, str]] = {
    # --- avto-bron: qo'shilish jarayonida
    "menu_auto": ("🤖 Avto-bron", "🤖 Автобронь", "🤖 Auto-booking"),
    "auto_soon": (
        "🤖 <b>Avto-bron</b>\n\n🚌 <b>Avtobusda ishlaydi.</b> Joy chiqqan zahoti bot uni yo'lovchi nomiga o'zi band qiladi va to'lash "
        "tugmasini yuboradi:\n1. «👤 Yo'lovchilar» da chipta kimga kerak bo'lsa, o'shaning ma'lumotini kiriting.\n2. «🎫 Chipta qidirish» "
        "da avtobusni tanlang va «Avtobusda kimga bron qilay?» da shu odamni belgilang.\n3. Joy band bo'lgach, «💳 To'lash» ni bosib, "
        "kartangizni saytning to'lov sahifasida o'zingiz kiriting. To'lashga 8 daqiqacha vaqt bor.\n\n🚆 <b>Poyezdda: qo'shilish "
        "jarayonida.</b> Hozircha bot joy chiqishi bilan yozadi, aynan o'sha poyezd sahifasini ochadi va yo'lovchi ma'lumotini "
        "nusxalashga tayyorlab beradi. Saytga o'z hisobingiz bilan kirib, joyni o'zingiz olasiz.\n\nBot bepul. Karta raqamingizni va "
        "sayt parolingizni hech qachon so'ramaydi.",
        "🤖 <b>Автобронь</b>\n\n🚌 <b>Для автобусов работает.</b> Как только появится место, бот сам бронирует его на имя пассажира и "
        "присылает кнопку оплаты:\n1. В «👤 Пассажиры» введите данные того, кому нужен билет.\n2. В «🎫 Найти билет» выберите автобус и "
        "на шаге «На кого бронировать автобус?» отметьте этого человека.\n3. Когда место забронировано, нажмите «💳 Оплатить» и сами "
        "введите карту на странице оплаты сайта. На оплату есть около 8 минут.\n\n🚆 <b>Для поездов: в разработке.</b> Пока бот пишет, "
        "как только появится место, открывает страницу именно этого поезда и готовит данные пассажира для копирования. На сайт вы "
        "входите под своим аккаунтом и место берёте сами.\n\nБот бесплатный. Он никогда не спрашивает номер карты и пароль от сайта.",
        "🤖 <b>Auto-booking</b>\n\n🚌 <b>Works for buses.</b> The moment a seat appears, the bot reserves it in the passenger's name and "
        "sends a pay button:\n1. Under “👤 Passengers”, enter the details of whoever needs the ticket.\n2. In “🎫 Find a ticket”, choose "
        "the bus and tick that person at “Who should I book the bus for?”.\n3. Once the seat is reserved, tap “💳 Pay” and enter your "
        "card on the site's payment page yourself. You have about 8 minutes to pay.\n\n🚆 <b>Trains: in progress.</b> For now the bot "
        "messages you the moment a seat appears, opens the page of that exact train and gets the passenger details ready to copy. You "
        "sign in to the site with your own account and take the seat yourself.\n\nThe bot is free. It never asks for your card number "
        "or your site password."),
    # --- administratorga savol
    "new_user": ("👋 Yangi foydalanuvchi: {name}\nJami: {n} ta", "👋 Новый пользователь: {name}\nВсего: {n}", "👋 New user: {name}\nTotal: {n}"),
    "menu_ask": ("✍️ Adminga yozish", "✍️ Написать админу", "✍️ Contact admin"),
    "ask": (
        "✍️ <b>Administratorga savol</b>\n\nSavolingizni bitta xabarda yozing. Rasm yoki ovozli xabar ham yuborsa bo'ladi. Javob shu "
        "yerga keladi.\n\n💡 Ko'p so'raladigan savollarga javob «📖 Yo'riqnoma» da bor.",
        "✍️ <b>Вопрос администратору</b>\n\nНапишите вопрос одним сообщением. Можно отправить фото или голосовое. Ответ придёт "
        "сюда.\n\n💡 Ответы на частые вопросы есть в «📖 Инструкция».",
        "✍️ <b>Question to the administrator</b>\n\nWrite your question in one message. A photo or a voice message is fine too. The "
        "answer comes here.\n\n💡 Common questions are answered in “📖 Guide”."),
    "ask_sent": (
        "✅ Savolingiz yuborildi. Javob shu yerga keladi.",
        "✅ Вопрос отправлен. Ответ придёт сюда.",
        "✅ Your question was sent. The answer comes here."),
    "ask_limit": (
        "Bugun juda ko'p xabar yubordingiz. Javobni kuting yoki ertaga yozing.",
        "Сегодня вы отправили слишком много сообщений. Дождитесь ответа или напишите завтра.",
        "You have sent too many messages today. Please wait for an answer or write tomorrow."),
    "ask_new": (
        "✍️ <b>Savol</b>, {name}\n↩️ Javob berish uchun tugmani bosing yoki shu xabarga javob (reply) yozing.",
        "✍️ <b>Вопрос</b>, {name}\n↩️ Чтобы ответить, нажмите кнопку или ответьте на это сообщение (reply).",
        "✍️ <b>Question</b> from {name}\n↩️ To answer, tap the button or reply to this message."),
    "b_reply": ("↩️ Javob berish", "↩️ Ответить", "↩️ Reply"),
    "reply_write": (
        "↩️ <b>{name}</b> ga javobingizni yozing (rasm ham bo'ladi).",
        "↩️ Напишите ответ для <b>{name}</b> (можно фото).",
        "↩️ Write your answer to <b>{name}</b> (a photo is fine)."),
    "reply_ok": ("✅ Javob yuborildi", "✅ Ответ отправлен", "✅ Answer sent"),
    "reply_fail": (
        "Yuborilmadi: foydalanuvchi botni to'xtatgan.",
        "Не отправлено: пользователь остановил бота.",
        "Not sent: the user has stopped the bot."),
    "reply_head": ("👑 <b>Administrator javobi</b>", "👑 <b>Ответ администратора</b>", "👑 <b>Administrator's answer</b>"),
    "b_ask_more": ("✍️ Yana yozish", "✍️ Написать ещё", "✍️ Write again"),
    # --- admin: bosh oyna
    "adm": (
        "👑 <b>Admin bo'limi</b>\n\n👥 Foydalanuvchilar: <b>{n}</b> (bugun +{new})\n🟢 Bugun faol: <b>{act}</b>\n🔔 Faol qidiruvlar: "
        "<b>{w}</b>\n🚨 Bugungi signallar: <b>{sig}</b>\n⚡️ Bugungi bronlar: <b>{b}</b>",
        "👑 <b>Раздел администратора</b>\n\n👥 Пользователи: <b>{n}</b> (сегодня +{new})\n🟢 Активны сегодня: <b>{act}</b>\n🔔 Активные "
        "поиски: <b>{w}</b>\n🚨 Сигналов сегодня: <b>{sig}</b>\n⚡️ Броней сегодня: <b>{b}</b>",
        "👑 <b>Admin</b>\n\n👥 Users: <b>{n}</b> (today +{new})\n🟢 Active today: <b>{act}</b>\n🔔 Active searches: <b>{w}</b>\n🚨 Alerts "
        "today: <b>{sig}</b>\n⚡️ Bookings today: <b>{b}</b>"),
    "b_questions": ("✍️ Javobsiz savollar ({n})", "✍️ Вопросы без ответа ({n})", "✍️ Unanswered questions ({n})"),
    "b_stats": ("📊 Statistika", "📊 Статистика", "📊 Statistics"),
    "b_log": ("📜 Jurnal", "📜 Журнал", "📜 Activity log"),
    "b_limits": ("🎛 Cheklovlar", "🎛 Ограничения", "🎛 Limits"),
    "b_base": ("💾 Baza", "💾 База", "💾 Database"),
    # --- foydalanuvchilar
    "users": (
        "👥 <b>Foydalanuvchilar</b> ({n} ta)\n👇 Batafsil ko'rish uchun ismni bosing",
        "👥 <b>Пользователи</b> ({n})\n👇 Нажмите на имя, чтобы посмотреть",
        "👥 <b>Users</b> ({n})\n👇 Tap a name for details"),
    "b_find": ("🔎 Ism yoki ID bo'yicha qidirish", "🔎 Найти по имени или ID", "🔎 Find by name or ID"),
    "find_ask": (
        "🔎 Foydalanuvchining ismini, @username ini yoki ID raqamini yozing.",
        "🔎 Напишите имя, @username или ID пользователя.",
        "🔎 Type the user's name, @username or ID."),
    "find_none": ("Hech kim topilmadi.", "Никого не нашлось.", "Nobody found."),
    "user": (
        "👤 <b>{name}</b>\n🆔 <code>{id}</code>\n\n📅 Qo'shilgan: {d}\n🕐 Oxirgi faollik: {last}\n🌐 Til: {tl}\n🔔 Qidiruvlari: {n} ta (faol "
        "{on})\n🎚 Kunlik cheklov: {lim} · bugun {today} ta ochdi\n⚡️ Bronlari: {b} ta (to'langan {paid})\n\n<b>Oxirgi {days} "
        "kunda</b>\n🎫 Ochgan qidiruvlari: {add}\n🚨 Olgan signallari: {sig}\n✅ «Chipta oldim»: {got}\n🔄 Tekshiruvlar: {check}\n📋 "
        "Ma'lumot nusxalagan: {copy}\n✍️ Savollari: {ask}\n\n{s}",
        "👤 <b>{name}</b>\n🆔 <code>{id}</code>\n\n📅 С нами с: {d}\n🕐 Был активен: {last}\n🌐 Язык: {tl}\n🔔 Поисков: {n} (активных "
        "{on})\n🎚 Лимит в день: {lim} · сегодня открыл {today}\n⚡️ Броней: {b} (оплачено {paid})\n\n<b>За последние {days} дней</b>\n🎫 "
        "Открыл поисков: {add}\n🚨 Получил сигналов: {sig}\n✅ «Билет куплен»: {got}\n🔄 Проверок: {check}\n📋 Копировал данные: {copy}\n✍️ "
        "Вопросов: {ask}\n\n{s}",
        "👤 <b>{name}</b>\n🆔 <code>{id}</code>\n\n📅 Joined: {d}\n🕐 Last active: {last}\n🌐 Language: {tl}\n🔔 Searches: {n} ({on} "
        "active)\n🎚 Daily limit: {lim} · opened {today} today\n⚡️ Bookings: {b} ({paid} paid)\n\n<b>In the last {days} days</b>\n🎫 "
        "Searches opened: {add}\n🚨 Alerts received: {sig}\n✅ “I bought it”: {got}\n🔄 Checks: {check}\n📋 Details copied: {copy}\n✍️ "
        "Questions: {ask}\n\n{s}"),
    "user_on": ("✅ foydalanyapti", "✅ пользуется", "✅ active"),
    "user_off": ("🚫 bloklangan", "🚫 заблокирован", "🚫 blocked"),
    "b_user_log": ("📜 Nima qilgani (jurnal)", "📜 Что делал (журнал)", "📜 What they did (log)"),
    "b_kick": ("🚫 Bloklash", "🚫 Заблокировать", "🚫 Block"),
    "b_let": ("✅ Blokdan chiqarish", "✅ Разблокировать", "✅ Unblock"),
    "b_write_user": ("✍️ Yozish", "✍️ Написать", "✍️ Write"),
    "kicked": ("🚫 Administrator sizni bloklagan.", "🚫 Администратор вас заблокировал.", "🚫 The administrator has blocked you."),
    # --- jurnal: kim nima qilgani
    "log": ("📜 <b>Jurnal: kim, qachon, nima qildi</b>", "📜 <b>Журнал: кто, когда и что сделал</b>", "📜 <b>Activity log: who did what, and when</b>"),
    "log_user": ("📜 <b>Jurnal</b>: {name}", "📜 <b>Журнал</b>: {name}", "📜 <b>Activity log</b>: {name}"),
    "log_page": ("{a}/{b}-sahifa · jami {n} ta yozuv", "Страница {a}/{b} · всего записей: {n}", "Page {a}/{b} · {n} records"),
    "log_none": ("Hozircha yozuv yo'q.", "Записей пока нет.", "No records yet."),
    "b_log_excel": ("📥 Excel", "📥 Excel", "📥 Excel"),
    "log_excel": (
        "📜 Jurnal va kunlik statistika, {when}. Jurnal oxirgi {n} kunni saqlaydi, kunlik sanoq esa o'chmaydi.",
        "📜 Журнал и статистика по дням, {when}. Журнал хранит последние {n} дней, счёт по дням не удаляется.",
        "📜 Activity log and daily statistics, {when}. The log keeps the last {n} days; the daily counts are kept for good."),
    "lg_all": ("Hammasi", "Все", "All"),
    "lg_sig": ("🚨 Signallar", "🚨 Сигналы", "🚨 Alerts"),
    "lg_find": ("🎫 Qidiruvlar", "🎫 Поиски", "🎫 Searches"),
    "lg_ppl": ("👤 Odamlar", "👤 Люди", "👤 People"),
    "lg_talk": ("✍️ Savollar", "✍️ Вопросы", "✍️ Questions"),
    "ev_join": ("👋 Botga qo'shildi", "👋 Присоединился", "👋 Joined"),
    "ev_lang": ("🌐 Tilni almashtirdi", "🌐 Сменил язык", "🌐 Changed language"),
    "ev_menu": ("👆 Menyu", "👆 Меню", "👆 Menu"),
    "ev_watch_add": ("🎫 Qidiruv ochdi", "🎫 Открыл поиск", "🎫 Opened a search"),
    "ev_watch_del": ("🗑 Qidiruvni o'chirdi", "🗑 Удалил поиск", "🗑 Deleted a search"),
    "ev_watch_pause": ("⏸ Qidiruvni to'xtatdi", "⏸ Остановил поиск", "⏸ Paused a search"),
    "ev_watch_resume": ("▶️ Qidiruvni davom ettirdi", "▶️ Возобновил поиск", "▶️ Resumed a search"),
    "ev_watch_days": ("📅 Kunlarni o'zgartirdi", "📅 Изменил дни", "📅 Changed the days"),
    "ev_watch_filter": ("🎚 Filtrni o'zgartirdi", "🎚 Изменил фильтр", "🎚 Changed the filter"),
    "ev_watch_end": ("⌛️ Qidiruv muddati tugadi", "⌛️ Поиск закончился по дате", "⌛️ Search expired"),
    "ev_check": ("🔄 Hozir tekshirdi", "🔄 Проверил сейчас", "🔄 Checked now"),
    "ev_signal": ("🚨 Signal oldi", "🚨 Получил сигнал", "🚨 Got an alert"),
    "ev_remind": ("🔔 Eslatma oldi", "🔔 Получил напоминание", "🔔 Got a reminder"),
    "ev_seen": ("👀 «Ko'rdim» ni bosdi", "👀 Нажал «Вижу»", "👀 Tapped “Got it”"),
    "ev_got": ("✅ «Chipta oldim» ni bosdi", "✅ Нажал «Билет куплен»", "✅ Tapped “I bought it”"),
    "ev_person_add": ("👤 Yo'lovchi qo'shdi", "👤 Добавил пассажира", "👤 Added a passenger"),
    "ev_person_edit": ("✏️ Yo'lovchini o'zgartirdi", "✏️ Изменил пассажира", "✏️ Edited a passenger"),
    "ev_person_del": ("🗑 Yo'lovchini o'chirdi", "🗑 Удалил пассажира", "🗑 Deleted a passenger"),
    "ev_copy": ("📋 Yo'lovchi ma'lumotini nusxaladi", "📋 Скопировал данные пассажира", "📋 Copied passenger details"),
    "ev_ask": ("✍️ Adminga yozdi", "✍️ Написал админу", "✍️ Wrote to the admin"),
    "ev_answer": ("↩️ Admin javob berdi", "↩️ Админ ответил", "↩️ Admin replied"),
    "ev_block": ("🚫 Bloklandi", "🚫 Заблокирован", "🚫 Blocked"),
    "ev_unblock": ("✅ Blokdan chiqarildi", "✅ Разблокирован", "✅ Unblocked"),
    "ev_left": ("🚪 Botni to'xtatdi", "🚪 Остановил бота", "🚪 Stopped the bot"),
    # --- statistika, cheklovlar, holat
    "stats": (
        "📊 <b>Statistika</b>\n<i>bugun · 7 kun · 30 kun</i>\n\n👥 <b>Foydalanuvchilar</b>: {n}\nYangi: +{new1} · +{new7} · "
        "+{new30}\nFaol: {act1} · {act7} · {act30}\n🇺🇿 {uz} · 🇷🇺 {ru} · 🇬🇧 {en} · 🚫 {off}\n\n🔔 <b>Qidiruvlar</b>\nFaol: {w} (🚆 {train} "
        "· 🚌 {bus}) · to'xtatilgan: {paused}\nOchilgan: {watch_add1} · {watch_add7} · {watch_add30}\nKunlik cheklovga yetganlar: "
        "{watch_full1} · {watch_full7} · {watch_full30}\n\n🚨 <b>Signallar</b>\nYuborilgan: {signal1} · {signal7} · {signal30}\n«Chipta "
        "oldim»: {got1} · {got7} · {got30}\n\n⚡️ <b>Avtobus bronlari</b>\nBand qilingan: {booked1} · {booked7} · {booked30}\nTo'langan: "
        "{paid1} · {paid7} · {paid30}\nJami: {ball} ta, to'langani {bpaid} ta\n\n👆 <b>Harakatlar</b>\nTekshiruv: {check1} · {check7} · "
        "{check30}\nMa'lumot nusxalash: {copy1} · {copy7} · {copy30}\nAdminga savol: {ask1} · {ask7} · {ask30}\n👤 Yo'lovchi profillari: "
        "{people}\n🤖 Avto-bron bo'limini ochganlar: {auto} kishi\n\n🏆 <b>Eng faol (7 kun)</b>\n{busy}\n\n📍 <b>Eng ko'p "
        "qidirilgan</b>\n{top}",
        "📊 <b>Статистика</b>\n<i>сегодня · 7 дней · 30 дней</i>\n\n👥 <b>Пользователи</b>: {n}\nНовые: +{new1} · +{new7} · "
        "+{new30}\nАктивные: {act1} · {act7} · {act30}\n🇺🇿 {uz} · 🇷🇺 {ru} · 🇬🇧 {en} · 🚫 {off}\n\n🔔 <b>Поиски</b>\nАктивных: {w} (🚆 "
        "{train} · 🚌 {bus}) · остановлено: {paused}\nОткрыто: {watch_add1} · {watch_add7} · {watch_add30}\nУпёрлись в дневной лимит: "
        "{watch_full1} · {watch_full7} · {watch_full30}\n\n🚨 <b>Сигналы</b>\nОтправлено: {signal1} · {signal7} · {signal30}\n«Билет "
        "куплен»: {got1} · {got7} · {got30}\n\n⚡️ <b>Брони автобусов</b>\nЗабронировано: {booked1} · {booked7} · {booked30}\nОплачено: "
        "{paid1} · {paid7} · {paid30}\nВсего: {ball}, оплачено {bpaid}\n\n👆 <b>Действия</b>\nПроверки: {check1} · {check7} · "
        "{check30}\nКопирование данных: {copy1} · {copy7} · {copy30}\nВопросы админу: {ask1} · {ask7} · {ask30}\n👤 Профилей пассажиров: "
        "{people}\n🤖 Открывали раздел автоброни: {auto} чел.\n\n🏆 <b>Самые активные (7 дней)</b>\n{busy}\n\n📍 <b>Чаще всего "
        "ищут</b>\n{top}",
        "📊 <b>Statistics</b>\n<i>today · 7 days · 30 days</i>\n\n👥 <b>Users</b>: {n}\nNew: +{new1} · +{new7} · +{new30}\nActive: {act1} "
        "· {act7} · {act30}\n🇺🇿 {uz} · 🇷🇺 {ru} · 🇬🇧 {en} · 🚫 {off}\n\n🔔 <b>Searches</b>\nActive: {w} (🚆 {train} · 🚌 {bus}) · paused: "
        "{paused}\nOpened: {watch_add1} · {watch_add7} · {watch_add30}\nHit the daily limit: {watch_full1} · {watch_full7} · "
        "{watch_full30}\n\n🚨 <b>Alerts</b>\nSent: {signal1} · {signal7} · {signal30}\n“I bought it”: {got1} · {got7} · {got30}\n\n⚡️ "
        "<b>Bus bookings</b>\nReserved: {booked1} · {booked7} · {booked30}\nPaid: {paid1} · {paid7} · {paid30}\nTotal: {ball}, {bpaid} "
        "paid\n\n👆 <b>Actions</b>\nChecks: {check1} · {check7} · {check30}\nDetails copied: {copy1} · {copy7} · {copy30}\nQuestions to "
        "admin: {ask1} · {ask7} · {ask30}\n👤 Passenger profiles: {people}\n🤖 Opened the auto-booking section: {auto} people\n\n🏆 "
        "<b>Most active (7 days)</b>\n{busy}\n\n📍 <b>Top routes</b>\n{top}"),
    "limits": (
        "🎛 <b>Cheklovlar</b>\n\nBot hammaga bepul. Har bir odam bir kunda cheklangan miqdorda qidiruv ochadi; hisob har kuni yarim "
        "tunda noldan boshlanadi. Cheklov tezlik uchun: har bir yo'nalish va kun saytga alohida so'rov, ular ko'paysa, har bir "
        "qidiruvga navbat kechroq keladi.\n\n<b>Hozir bir aylanishda</b>\n🚆 Poyezd: {a} ta so'rov, har bir kun {ta} tekshiriladi\n🚌 "
        "Avtobus: {b} ta so'rov, har bir kun {tb} tekshiriladi\n\n👇 O'zgartirish uchun ustiga bosing (ro'yxat oxirida «cheksiz» bor). "
        "Bitta odamga alohida cheklov yoki bugungi hisobni nolga tushirish: 👥 Foydalanuvchilar → odamning kartasi.",
        "🎛 <b>Ограничения</b>\n\nБот бесплатный для всех. Каждый открывает ограниченное число поисков в день; счёт обнуляется каждую "
        "полночь. Лимит нужен ради скорости: каждое направление и день — отдельный запрос к сайту, и чем их больше, тем реже очередь "
        "доходит до каждого поиска.\n\n<b>Сейчас за один круг</b>\n🚆 Поезда: запросов {a}, каждый день проверяется {ta}\n🚌 Автобусы: "
        "запросов {b}, каждый день проверяется {tb}\n\n👇 Нажмите, чтобы изменить (в конце списка есть «без лимита»). Отдельный лимит "
        "для одного человека или обнуление его сегодняшнего счёта: 👥 Пользователи → карточка человека.",
        "🎛 <b>Limits</b>\n\nThe bot is free for everyone. Each person opens a limited number of searches a day; the count resets every "
        "midnight. The limit exists for speed: every route and day is a separate request to the site, and the more there are, the later "
        "each search gets its turn.\n\n<b>One round right now</b>\n🚆 Trains: {a} requests, each day is checked {ta}\n🚌 Buses: {b} "
        "requests, each day is checked {tb}\n\n👇 Tap to change (the list ends with “unlimited”). A separate limit for one person, or "
        "resetting their count for today: 👥 Users → the person's card."),
    "b_max_watches": ("🔔 Bir odamga qidiruvlar: {n} ta", "🔔 Поисков на человека: {n}", "🔔 Searches per person: {n}"),
    "b_max_days": ("🗓 Bitta qidiruvda kunlar: {n} ta", "🗓 Дней в одном поиске: {n}", "🗓 Days per search: {n}"),
    "b_advise": ("↩️ Tavsiya holatiga qaytarish", "↩️ Вернуть как в совете", "↩️ Reset to the suggestion"),
    "st_calls": ("Bir aylanishda so'rovlar: 🚆 {a} · 🚌 {b}", "Запросов за круг: 🚆 {a} · 🚌 {b}", "Requests per round: 🚆 {a} · 🚌 {b}"),
    "st_log": ("📜 Jurnalda {n} ta yozuv", "📜 Записей в журнале: {n}", "📜 {n} records in the log"),
    "st_memory": ("🧠 Xotira: {a} / {b} MB", "🧠 Память: {a} / {b} МБ", "🧠 Memory: {a} / {b} MB"),
    "st_starts": (
        "♻️ So'nggi 24 soatda server {n} marta qayta yongan",
        "♻️ За последние 24 часа сервер перезапускался: {n}",
        "♻️ Server restarts in the last 24 hours: {n}"),
    # --- baza
    "base": (
        "💾 <b>Baza</b>\n\n📤 <b>To'liq nusxa</b>: hamma narsa bitta faylda, boshqa serverda shundan tiklanadi.\n📊 <b>Excel</b>: "
        "foydalanuvchilar, yo'lovchilar (ism va telefon), qidiruvlar, bronlar va kunlik statistika. Hujjat raqami va JSHSHIR "
        "chiqmaydi.\n📥 <b>Tiklash</b>: oldingi nusxani qaytarish.\n\n⏰ To'liq nusxa har kuni soat 9:00 da shu yerga o'zi keladi.{note}",
        "💾 <b>База</b>\n\n📤 <b>Полная копия</b>: всё в одном файле, из него бот восстановится на другом сервере.\n📊 <b>Excel</b>: "
        "пользователи, пассажиры (имя и телефон), поиски, брони и статистика по дням. Номера документов и ПИНФЛ туда не попадают.\n📥 "
        "<b>Восстановить</b>: вернуть прежнюю копию.\n\n⏰ Полная копия сама приходит сюда каждый день в 9:00.{note}",
        "💾 <b>Database</b>\n\n📤 <b>Full copy</b>: everything in one file; the bot is restored from it on another server.\n📊 "
        "<b>Excel</b>: users, passengers (name and phone), searches, bookings and daily statistics. Document numbers and PINFL are not "
        "included.\n📥 <b>Restore</b>: bring back an earlier copy.\n\n⏰ The full copy arrives here every day at 9:00.{note}"),
    "base_key": (
        "\n\n🔑 Yangi serverga o'tganda KALIT qiymatini ham ko'chiring, busiz profillar ochilmaydi.",
        "\n\n🔑 При переезде перенесите и значение KALIT, без него профили не откроются.",
        "\n\n🔑 When you move servers, copy the KALIT value too; profiles can't be opened without it."),
    "base_token": (
        "\n\n🔑 Yangi serverda ham aynan shu bot tokeni bo'lsin: profillar u bilan shifrlangan.",
        "\n\n🔑 На новом сервере оставьте тот же токен бота: профили зашифрованы им.",
        "\n\n🔑 Keep the same bot token on the new server: the profiles are encrypted with it."),
    "b_dump": ("📤 To'liq nusxani olish", "📤 Получить полную копию", "📤 Get the full copy"),
    "b_excel": ("📊 Excel jadval", "📊 Таблица Excel", "📊 Excel table"),
    "b_restore": ("📥 Nusxadan tiklash", "📥 Восстановить из копии", "📥 Restore from a copy"),
    "dump": (
        "💾 <b>Bazaning to'liq nusxasi</b>, {when}\n\n👥 {n} foydalanuvchi (24 soatda +{new})\n🔔 {w} faol qidiruv · 👤 {p} profil · ⚡️ {b} "
        "bron · 📜 {e} jurnal yozuvi\n\nBoshqa serverga o'tganda: 👑 Admin → 💾 Baza → 📥 Nusxadan tiklash. Faylni begonalarga bermang.",
        "💾 <b>Полная копия базы</b>, {when}\n\n👥 Пользователей: {n} (за сутки +{new})\n🔔 Активных поисков: {w} · 👤 профилей: {p} · ⚡️ "
        "броней: {b} · 📜 записей журнала: {e}\n\nПри переезде: 👑 Админ → 💾 База → 📥 Восстановить из копии. Никому не передавайте файл.",
        "💾 <b>Full database copy</b>, {when}\n\n👥 {n} users (+{new} in 24 h)\n🔔 {w} active searches · 👤 {p} profiles · ⚡️ {b} bookings "
        "· 📜 {e} log records\n\nWhen moving servers: 👑 Admin → 💾 Database → 📥 Restore from a copy. Don't share the file."),
    "excel": (
        "📊 Foydalanuvchilar, yo'lovchilar (ism va telefon), qidiruvlar, bronlar va kunlik statistika, {when}",
        "📊 Пользователи, пассажиры (имя и телефон), поиски, брони и статистика по дням, {when}",
        "📊 Users, passengers (name and phone), searches, bookings and daily statistics, {when}"),
    "restore_ask": (
        "📥 Baza faylini shu yerga yuboring (<code>chipta_bot_baza_….db</code>).",
        "📥 Пришлите сюда файл базы (<code>chipta_bot_baza_….db</code>).",
        "📥 Send the database file here (<code>chipta_bot_baza_….db</code>)."),
    "restore_bad": (
        "❌ Bu fayl bot bazasi emas yoki buzilgan.",
        "❌ Этот файл не база бота или повреждён.",
        "❌ This file is not the bot's database or it is damaged."),
    "restore_sure": (
        "📥 <b>Fayldagi baza</b>\n👥 {n} foydalanuvchi · 🔔 {w} qidiruv\n📅 Oxirgi yozuv: {when}\n{keys}\n\n<b>Hozirgi baza shu bilan "
        "almashtiriladi.</b> Ehtiyot uchun hozirgisining nusxasini avval sizga yuboraman.",
        "📥 <b>База в файле</b>\n👥 Пользователей: {n} · 🔔 поисков: {w}\n📅 Последняя запись: {when}\n{keys}\n\n<b>Текущая база будет "
        "заменена.</b> На всякий случай сначала пришлю вам копию текущей.",
        "📥 <b>Database in the file</b>\n👥 {n} users · 🔔 {w} searches\n📅 Last record: {when}\n{keys}\n\n<b>The current database will be "
        "replaced.</b> I'll send you a copy of the current one first, just in case."),
    "restore_keys_ok": ("🔑 Yo'lovchi profillari ochiladi", "🔑 Профили пассажиров откроются", "🔑 Passenger profiles can be opened"),
    "restore_keys_bad": (
        "⚠️ Yo'lovchi profillari boshqa kalit bilan shifrlangan: ular ochilmaydi. Eski KALIT yoki tokenni qo'ying.",
        "⚠️ Профили пассажиров зашифрованы другим ключом и не откроются. Укажите прежний KALIT или токен.",
        "⚠️ Passenger profiles are encrypted with another key and won't open. Set the old KALIT or token."),
    "b_restore_ok": ("✅ Ha, almashtirilsin", "✅ Да, заменить", "✅ Yes, replace"),
    "restored": (
        "✅ Baza tiklandi: {n} foydalanuvchi, {w} faol qidiruv. Bot shu bilan davom etyapti.",
        "✅ База восстановлена: пользователей {n}, активных поисков {w}. Бот продолжает работу.",
        "✅ Database restored: {n} users, {w} active searches. The bot carries on with it."),
    "user_people": (
        "<b>Yo'lovchi profillari</b> (ism va telefon)",
        "<b>Профили пассажиров</b> (имя и телефон)",
        "<b>Passenger profiles</b> (name and phone)"),
    "b_user_limit": ("🎚 Kunlik cheklov: {x}", "🎚 Лимит в день: {x}", "🎚 Daily limit: {x}"),
    "b_user_reset": ("🔄 Bugungi hisobni nolga tushirish ({n})", "🔄 Обнулить сегодняшний счёт ({n})", "🔄 Reset today's count ({n})"),
    "lim_all": ("hamma qatori", "как у всех", "same as everyone"),
    "lim_n": ("kuniga {n} ta", "{n} в день", "{n} a day"),
    "lim_none": ("cheksiz", "без лимита", "unlimited"),
    "lim_own": (" (alohida qo'yilgan)", " (задан отдельно)", " (set individually)"),
    "b_max_daily": ("🎚 Bir odamga kunlik qidiruvlar: {x}", "🎚 Поисков на человека в день: {x}", "🎚 Searches per person a day: {x}"),
    "lg_book": ("⚡️ Bronlar", "⚡️ Брони", "⚡️ Bookings"),
    "lg_tap": ("👆 Tugmalar", "👆 Кнопки", "👆 Taps"),
    "ev_tap": ("🔘 Tugmani bosdi", "🔘 Нажал кнопку", "🔘 Tapped"),
    "ev_text": ("✏️ Yozdi", "✏️ Написал", "✏️ Typed"),
    "ev_watch_full": ("⛔️ Kunlik cheklovga yetdi", "⛔️ Упёрся в дневной лимит", "⛔️ Hit the daily limit"),
    "ev_book": ("⚡️ Bron boshlandi", "⚡️ Началась бронь", "⚡️ Booking started"),
    "ev_booked": ("✅ Joy band qilindi", "✅ Место забронировано", "✅ Seat reserved"),
    "ev_book_fail": ("⚠️ Bron bo'lmadi", "⚠️ Бронь не удалась", "⚠️ Booking failed"),
    "ev_paid": ("🎉 Chipta to'landi", "🎉 Билет оплачен", "🎉 Ticket paid"),
    "ev_unpaid": ("⌛️ Bron to'lanmadi", "⌛️ Бронь не оплачена", "⌛️ Booking not paid"),
    "ev_limit": ("🎚 Cheklovi o'zgartirildi", "🎚 Лимит изменён", "🎚 Limit changed"),
    "ev_desk": ("🔐 Bron hisobi", "🔐 Аккаунт брони", "🔐 Booking account"),
}
