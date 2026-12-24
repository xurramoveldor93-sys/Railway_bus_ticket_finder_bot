"""Barcha matnlar uch tilda: o'zbek, rus, ingliz. Yangi matn qo'shsangiz, uchalasini ham yozing."""
from __future__ import annotations

LANGS = {"uz": "🇺🇿 O'zbekcha", "ru": "🇷🇺 Русский", "en": "🇬🇧 English"}
ORDER = list(LANGS)
CHOOSE = "🌐 Tilni tanlang\n🌐 Выберите язык\n🌐 Choose your language"

T: dict[str, tuple[str, str, str]] = {
    # --- asosiy menyu
    "menu_new": ("🎫 Chipta qidirish", "🎫 Найти билет", "🎫 Find a ticket"),
    "menu_list": ("📋 Kuzatuvlarim", "📋 Мои поиски", "📋 My searches"),
    "menu_check": ("🔄 Hozir tekshirish", "🔄 Проверить сейчас", "🔄 Check now"),
    "menu_lang": ("🌐 Til", "🌐 Язык", "🌐 Language"),
    "menu_help": ("📖 Yo'riqnoma", "📖 Инструкция", "📖 Guide"),
    "menu_admin": ("👑 Admin", "👑 Админ", "👑 Admin"),
    "cmd_status": ("⚙️ Bot holati", "⚙️ Состояние бота", "⚙️ Bot status"),
    "hello": ("👋 Assalomu alaykum! Poyezd va avtobuslarda bo'sh joyni kuzataman: joy chiqishi bilan shu yerga yozaman.\n\n"
              "🔎 Chipta qidirish uchun istalgan payt pastdagi menyudan «🎫 Chipta qidirish» tugmasini bosing.\n"
              "📖 Qanday ishlatish «📖 Yo'riqnoma» tugmasida yozilgan.",
              "👋 Здравствуйте! Я слежу за местами в поездах и автобусах: как только место появится, сразу напишу сюда.\n\n"
              "🔎 Чтобы найти билет, в любой момент нажмите «🎫 Найти билет» в меню внизу.\n"
              "📖 Как пользоваться ботом, написано в «📖 Инструкция».",
              "👋 Hello! I watch for free seats on trains and buses and message you here as soon as one appears.\n\n"
              "🔎 To look for a ticket, tap “🎫 Find a ticket” in the menu below at any time.\n"
              "📖 “📖 Guide” explains how to use the bot."),
    "ready": ("Tayyor! Chipta qidirish uchun pastdagi menyudan «🎫 Chipta qidirish» ni bosing 👇",
              "Готово! Чтобы найти билет, нажмите «🎫 Найти билет» в меню внизу 👇",
              "All set! To look for a ticket, tap “🎫 Find a ticket” in the menu below 👇"),
    "use_menu": ("Tushunmadim. Pastdagi menyudan foydalaning yoki avtoticket.uz dagi reyslar havolasini yuboring.",
                 "Не понял. Пользуйтесь меню ниже или пришлите ссылку на рейсы с avtoticket.uz.",
                 "I didn't get that. Use the menu below or send a trips link from avtoticket.uz."),
    "stale": ("Bu tugma eskirgan. «🎫 Chipta qidirish» dan qayta boshlang.",
              "Эта кнопка устарела. Начните заново: «🎫 Найти билет».",
              "This button is out of date. Start again with “🎫 Find a ticket”."),
    # --- kirish paroli
    "not_ready": ("Bot hali sozlanmagan. Bot egasi kompyuter oynasidagi havola orqali kirishi kerak.",
                  "Бот ещё не настроен. Владелец должен войти по ссылке из окна на компьютере.",
                  "The bot is not set up yet. Its owner has to open the link shown in the window on the computer."),
    "ask_pass": ("🔐 Botdan foydalanish uchun parolni yozib yuboring.\n\nParolingiz yo'qmi? Administratorga so'rov yuboring 👇",
                 "🔐 Чтобы пользоваться ботом, напишите пароль.\n\nНет пароля? Отправьте запрос администратору 👇",
                 "🔐 Type the password to use the bot.\n\nNo password? Send a request to the administrator 👇"),
    "b_write": ("✍️ Administratorga yozish", "✍️ Написать администратору", "✍️ Write to the administrator"),
    "b_to_pass": ("🔐 Parolni yozaman", "🔐 Введу пароль", "🔐 I'll type the password"),
    "ask_text": ("✍️ <b>Administratorga so'rov</b>\nIsmingizni va bot nima uchun kerakligini bitta xabarda yozib yuboring.",
                 "✍️ <b>Запрос администратору</b>\nНапишите одним сообщением, как вас зовут и зачем вам бот.",
                 "✍️ <b>Request to the administrator</b>\nWrite your name and why you need the bot in one message."),
    "ask_only": ("So'rovni matn qilib yozing.", "Напишите запрос текстом.", "Please write the request as text."),
    "ask_sent": ("✅ So'rovingiz administratorga yuborildi. Javobini shu yerga yozaman.\n\nParolni bilib olsangiz, kutmasdan "
                 "yozib yuborishingiz mumkin.",
                 "✅ Запрос отправлен администратору. Ответ придёт сюда.\n\nЕсли узнаете пароль, можно не ждать, а просто "
                 "написать его.",
                 "✅ Your request was sent to the administrator. The answer will come here.\n\nIf you get the password, you can "
                 "type it without waiting."),
    "ask_wait": ("⏳ So'rovingiz administratorda, javobini kuting.\nParolni bilsangiz, yozib yuboring.",
                 "⏳ Ваш запрос у администратора, дождитесь ответа.\nЕсли знаете пароль, напишите его.",
                 "⏳ The administrator has your request, please wait for the answer.\nIf you know the password, type it."),
    "ask_limit": ("Bugun boshqa so'rov yuborib bo'lmaydi. Ertaga yozing yoki parolni kiriting.",
                  "Сегодня больше нельзя отправить запрос. Напишите завтра или введите пароль.",
                  "You can't send more requests today. Try tomorrow or type the password."),
    "ask_ok": ("✅ Administrator ruxsat berdi, bot siz uchun ochildi.", "✅ Администратор разрешил доступ, бот для вас открыт.",
               "✅ The administrator let you in, the bot is open for you."),
    "ask_no": ("❌ Administrator so'rovingizni rad etdi.", "❌ Администратор отклонил ваш запрос.",
               "❌ The administrator declined your request."),
    "bad_pass": ("❌ Parol noto'g'ri. Yana {n} marta urinish mumkin.", "❌ Неверный пароль. Осталось попыток: {n}.",
                 "❌ Wrong password. Attempts left: {n}."),
    "lock_pass": ("⛔️ Parol {k} marta noto'g'ri yozildi. Soat {t} dan keyin qayta urinib ko'ring.",
                  "⛔️ Пароль введён неверно {k} раз. Попробуйте снова после {t}.",
                  "⛔️ The password was wrong {k} times. Try again after {t}."),
    "bad_wait": ("⏳ So'rovingiz administratorda, javobini kuting.\nBu parol emas. Yana {n} marta urinish mumkin.",
                 "⏳ Ваш запрос у администратора, дождитесь ответа.\nЭто не пароль. Осталось попыток: {n}.",
                 "⏳ The administrator has your request, please wait.\nThat is not the password. Attempts left: {n}."),
    "good_pass": ("✅ Parol to'g'ri, bot siz uchun ochildi. Boshqa so'ralmaydi.",
                  "✅ Пароль верный, бот для вас открыт. Больше вводить его не нужно.",
                  "✅ Correct password, the bot is open for you. You won't be asked again."),
    "no_access": ("Bot siz uchun hali ochilmagan: parolni yozing yoki administratorga yozing",
                  "Бот для вас ещё закрыт: введите пароль или напишите администратору",
                  "The bot is not open for you yet: type the password or write to the administrator"),
    "kicked": ("🚫 Administrator ruxsatingizni yopdi.", "🚫 Администратор закрыл вам доступ.",
               "🚫 The administrator has removed your access."),
    "back_in": ("✅ Sizga yana ruxsat berildi.", "✅ Вам снова открыт доступ.", "✅ Your access is back."),
    # --- admin
    "adm": ("👑 <b>Admin bo'limi</b>\n\n🔑 Kirish paroli: <code>{p}</code>\n📨 Kutayotgan so'rovlar: {r} ta\n👥 Foydalanuvchilar: {n} ta\n"
            "🔔 Faol qidiruvlar: {w} ta\n\n"
            "Yangi odam parolni bir marta yozadi yoki sizga so'rov yuboradi va siz ruxsat berasiz. Shundan keyin bot unga ochiq "
            "turadi. Parolni almashtirsangiz, oldin kirganlar qoladi.",
            "👑 <b>Раздел администратора</b>\n\n🔑 Пароль для входа: <code>{p}</code>\n📨 Запросов в ожидании: {r}\n👥 Пользователей: {n}\n"
            "🔔 Активных поисков: {w}\n\n"
            "Новый человек один раз пишет пароль или отправляет вам запрос, а вы его разрешаете. После этого бот для него открыт. "
            "Если сменить пароль, те, кто уже вошёл, останутся.",
            "👑 <b>Admin</b>\n\n🔑 Entry password: <code>{p}</code>\n📨 Waiting requests: {r}\n👥 Users: {n}\n"
            "🔔 Active searches: {w}\n\n"
            "A new person types the password once, or sends you a request and you allow it. After that the bot stays open for "
            "them. If you change the password, people who are already in keep their access."),
    "b_asks": ("📨 So'rovlar ({n})", "📨 Запросы ({n})", "📨 Requests ({n})"),
    "req": ("📨 <b>Botga kirish so'rovi</b>\n👤 {name}\n\n<blockquote>{text}</blockquote>",
            "📨 <b>Запрос на доступ к боту</b>\n👤 {name}\n\n<blockquote>{text}</blockquote>",
            "📨 <b>Request for access</b>\n👤 {name}\n\n<blockquote>{text}</blockquote>"),
    "b_yes": ("✅ Ruxsat berish", "✅ Разрешить", "✅ Allow"),
    "b_deny": ("❌ Rad etish", "❌ Отклонить", "❌ Decline"),
    "req_yes": ("✅ Ruxsat berildi", "✅ Доступ разрешён", "✅ Access granted"),
    "req_deny": ("❌ Rad etildi", "❌ Отклонено", "❌ Declined"),
    "req_pass": ("🔑 O'zi parol bilan kirdi", "🔑 Вошёл сам, по паролю", "🔑 Got in with the password"),
    "req_done": ("Bu so'rovga javob berilgan", "На этот запрос уже ответили", "This request has already been answered"),
    "adm_only": ("Bu bo'lim faqat admin uchun", "Этот раздел только для администратора", "This section is for the admin only"),
    "b_pass": ("🔑 Parolni almashtirish", "🔑 Сменить пароль", "🔑 Change the password"),
    "b_users": ("👥 Foydalanuvchilar", "👥 Пользователи", "👥 Users"),
    "b_random": ("🎲 Bot o'zi tanlasin", "🎲 Пусть выберет бот", "🎲 Let the bot choose"),
    "b_kick": ("🚫 Ruxsatini yopish", "🚫 Закрыть доступ", "🚫 Remove access"),
    "b_let": ("✅ Qayta ruxsat berish", "✅ Вернуть доступ", "✅ Give access back"),
    "pass_ask": ("🔑 Yangi parolni yozib yuboring: 4 dan 32 belgigacha, bo'sh joysiz.",
                 "🔑 Напишите новый пароль: от 4 до 32 символов, без пробелов.",
                 "🔑 Type the new password: 4 to 32 characters, no spaces."),
    "pass_bad": ("Parol 4 dan 32 belgigacha va bo'sh joysiz bo'lishi kerak. Qayta yozing.",
                 "Пароль должен быть от 4 до 32 символов и без пробелов. Напишите ещё раз.",
                 "The password must be 4 to 32 characters with no spaces. Type it again."),
    "pass_easy": ("Bu parolni osongina topish mumkin. Boshqasini yozing.", "Такой пароль легко угадать. Напишите другой.",
                  "That password is easy to guess. Type another one."),
    "pass_new": ("✅ Parol almashtirildi", "✅ Пароль изменён", "✅ Password changed"),
    "joined": ("👤 {name} parolni kiritib, botga kirdi.", "👤 {name}: вход по паролю.", "👤 {name} joined with the password."),
    "users": ("👥 <b>Foydalanuvchilar</b>\n👇 Batafsil ko'rish uchun ismni bosing", "👥 <b>Пользователи</b>\n👇 Нажмите на имя, чтобы посмотреть",
              "👥 <b>Users</b>\n👇 Tap a name for details"),
    "users_none": ("👥 Hozircha sizdan boshqa hech kim yo'q.", "👥 Пока, кроме вас, никого нет.", "👥 Nobody but you so far."),
    "user": ("👤 <b>{name}</b>\n\nKirgan: {d}\nQidiruvlari: {n} ta\nHolati: {s}", "👤 <b>{name}</b>\n\nВошёл: {d}\nПоисков: {n}\nСтатус: {s}",
             "👤 <b>{name}</b>\n\nJoined: {d}\nSearches: {n}\nStatus: {s}"),
    "user_on": ("✅ ruxsat bor", "✅ доступ открыт", "✅ has access"),
    "user_off": ("🚫 ruxsati yopilgan", "🚫 доступ закрыт", "🚫 access removed"),
    # --- transport va vagonlar
    "train": ("🚆 Poyezd", "🚆 Поезд", "🚆 Train"),
    "bus": ("🚌 Avtobus", "🚌 Автобус", "🚌 Bus"),
    "both": ("🚆🚌 Ikkalasi ham bo'ladi", "🚆🚌 Подойдёт и то, и другое", "🚆🚌 Either is fine"),
    "and": (" va ", " и ", " and "),
    "only_train": ("faqat poyezd", "только поезд", "train only"),
    "only_bus": ("faqat avtobus", "только автобус", "bus only"),
    "TRAIN": ("POYEZD", "ПОЕЗД", "TRAIN"),
    "BUS": ("AVTOBUS", "АВТОБУС", "BUS"),
    "Plaskart": ("Plaskart", "Плацкарт", "Platzkart"),
    "Kupe": ("Kupe", "Купе", "Coupé"),
    "SV": ("SV", "СВ", "SV"),
    "O'tirish joyi": ("O'tirish joyi", "Сидячий", "Seat"),
    "Umumiy": ("Umumiy", "Общий", "Common"),
    "Lyuks": ("Lyuks", "Люкс", "Lux"),
    "Yumshoq": ("Yumshoq", "Мягкий", "Soft"),
    # --- qidiruv bosqichlari
    "w_title": ("🎫 Chipta qidirish", "🎫 Поиск билета", "🎫 Ticket search"),
    "w_edit": ("📅 Kunlarni o'zgartirish", "📅 Изменить даты", "📅 Change the dates"),
    "w_from": ("📍 Qayerdan: <b>{x}</b>", "📍 Откуда: <b>{x}</b>", "📍 From: <b>{x}</b>"),
    "w_to": ("🏁 Qayerga: <b>{x}</b>", "🏁 Куда: <b>{x}</b>", "🏁 To: <b>{x}</b>"),
    "w_cars": ("🛏 Vagon: {x}", "🛏 Вагон: {x}", "🛏 Car: {x}"),
    "w_any": ("farqi yo'q", "любой", "any"),
    "w_days": ("🗓 {x} ({n} kun)", "🗓 {x} (дней: {n})", "🗓 {x} (days: {n})"),
    "q_mode": ("<b>Nimada borasiz?</b>\n👇 Transportni tanlang", "<b>На чём поедете?</b>\n👇 Выберите транспорт",
               "<b>How will you travel?</b>\n👇 Choose the transport"),
    "q_from": ("Qayerdan jo'naysiz?", "Откуда поедете?", "Where are you leaving from?"),
    "q_to": ("Qayerga borasiz?", "Куда поедете?", "Where are you going?"),
    "pick_region": ("👇 Viloyatni tanlang", "👇 Выберите область", "👇 Choose the region"),
    "in_region": ("Viloyat: <b>{x}</b>", "Область: <b>{x}</b>", "Region: <b>{x}</b>"),
    "pick_district": ("👇 Tuman yoki shaharni tanlang", "👇 Выберите район или город", "👇 Choose the district or city"),
    "several": (" (bir nechta bo'lishi mumkin)", " (можно несколько)", " (you can pick several)"),
    "icons": ("🚆 poyezd bor, 🚌 avtobus bor", "🚆 есть поезд, 🚌 есть автобус", "🚆 train available, 🚌 bus available"),
    "found": ("Topilganlar", "Найдено", "Matches"),
    "q_cars": ("<b>Qaysi vagonlar?</b>\n👇 Bir nechtasini belgilash mumkin", "<b>Какие вагоны?</b>\n👇 Можно отметить несколько",
               "<b>Which cars?</b>\nPlatzkart: open berths. Coupé: 4-berth compartment. SV: 2-berth compartment.\n"
               "👇 You can pick several"),
    "any_cars": ("Farqi yo'q, hammasi", "Неважно, любой", "Doesn't matter, any"),
    "q_dates": ("<b>Qaysi kunlar?</b>\n👇 Kunlarni bosing yoki yozib yuboring:\n<code>28.12</code> yoki "
                "<code>28.12-05.01</code> (ko'pi bilan {n} kun)",
                "<b>Какие даты?</b>\n👇 Нажмите на дни или напишите:\n<code>28.12</code> или <code>28.12-05.01</code> "
                "(не больше {n} дней)",
                "<b>Which dates?</b>\n👇 Tap the days or type them:\n<code>28.12</code> or <code>28.12-05.01</code> "
                "(up to {n} days)"),
    "range_first": ("<b>Oraliq</b>\n👇 Birinchi kunini bosing", "<b>Период</b>\n👇 Нажмите первый день",
                    "<b>Date range</b>\n👇 Tap the first day"),
    "range_last": ("<b>Oraliq</b>\nBoshlanishi: {x}\n👇 Endi oxirgi kunini bosing",
                   "<b>Период</b>\nНачало: {x}\n👇 Теперь нажмите последний день",
                   "<b>Date range</b>\nStarts: {x}\n👇 Now tap the last day"),
    "range": ("↔️ Oraliq tanlash", "↔️ Выбрать период", "↔️ Pick a range"),
    "range_off": ("↔️ Oraliqni bekor qilish", "↔️ Отменить период", "↔️ Cancel the range"),
    "clear": ("🧹 Tozalash", "🧹 Очистить", "🧹 Clear"),
    "q_need": ("<b>Nechta joy kerak?</b>", "<b>Сколько мест нужно?</b>", "<b>How many seats do you need?</b>"),
    "next": ("✅ Davom etish", "✅ Продолжить", "✅ Continue"),
    "save": ("✅ Saqlash", "✅ Сохранить", "✅ Save"),
    "back": ("◀️ Orqaga", "◀️ Назад", "◀️ Back"),
    "regions": ("◀️ Viloyatlar", "◀️ Области", "◀️ Regions"),
    "cancel": ("✖️ Bekor qilish", "✖️ Отмена", "✖️ Cancel"),
    "cancelled": ("Bekor qilindi", "Отменено", "Cancelled"),
    "e_same": ("Bu jo'nash joyi. Boshqa manzilni tanlang.", "Это место отправления. Выберите другое.",
               "That is your starting point. Choose another place."),
    "e_route": ("{a} va {b} orasida tanlangan transport topilmadi.", "Между {a} и {b} нет выбранного транспорта.",
                "The chosen transport does not run between {a} and {b}."),
    "e_dests": ("Ko'pi bilan {n} ta manzil", "Не больше {n} направлений", "Up to {n} destinations"),
    "e_place": ("Bunday joyni topmadim (tanlangan transport u yerga bormasligi ham mumkin). Viloyatdan tanlab ko'ring.",
                "Не нашёл такое место (возможно, выбранный транспорт туда не ходит). Попробуйте выбрать область.",
                "I couldn't find that place (the chosen transport may not go there). Try choosing the region."),
    "e_buttons": ("Yuqoridagi tugmalardan birini tanlang.", "Выберите одну из кнопок выше.", "Please use the buttons above."),
    "e_past": ("Bu sana o'tib ketgan.", "Эта дата уже прошла.", "That date has passed."),
    "e_far": ("Eng ko'pi {n} kun oldindan kuzataman.", "Слежу не дальше чем на {n} дней вперёд.", "I can look up to {n} days ahead."),
    "e_days": ("Ko'pi bilan {n} kun kuzatish mumkin.", "Можно следить не больше чем за {n} днями.", "You can track up to {n} days."),
    "e_watches": ("Bir vaqtda {n} ta kuzatuv bo'lishi mumkin. Avval keraksizini o'chiring.",
                  "Одновременно можно вести {n} поисков. Сначала удалите ненужный.",
                  "You can have {n} searches at a time. Delete one you don't need first."),
    "date_what": ("Sanani tushunmadim", "Не понял дату", "I didn't understand the date"),
    "date_none": ("Bunday sana yo'q: {x}", "Такой даты нет: {x}", "There is no such date: {x}"),
    "date_order": ("Oraliqning oxiri boshidan oldin turibdi", "Конец периода раньше начала", "The range ends before it starts"),
    "date_long": ("Oraliq juda uzun", "Слишком длинный период", "The range is too long"),
    "date_hint": ("Masalan: <code>28.12</code>, <code>28.12-05.01</code> yoki <code>28-dekabrdan 5-yanvargacha</code>.",
                  "Например: <code>28.12</code>, <code>28.12-05.01</code> или <code>с 28 декабря до 5 января</code>.",
                  "For example: <code>28.12</code>, <code>28.12-05.01</code> or <code>28 December - 5 January</code>."),
    # --- kuzatuvlar
    "opened": ("Kuzatuv boshlandi", "Поиск запущен", "Search started"),
    "full": ("⚠️ {x}: kuzatuvlar soni {n} taga yetdi, qo'shilmadi", "⚠️ {x}: уже {n} поисков, не добавлено",
             "⚠️ {x}: you already have {n} searches, not added"),
    "twin": ("ℹ️ {x}: xuddi shunday kuzatuvingiz bor, takror ochilmadi", "ℹ️ {x}: такой поиск уже есть, второй не создан",
             "ℹ️ {x}: you already have the same search, not added again"),
    "new_days": ("✅ Kunlar o'zgardi: {x}", "✅ Даты изменены: {x}", "✅ Dates changed: {x}"),
    "saved": ("Saqlandi", "Сохранено", "Saved"),
    "gone_watch": ("Bu kuzatuv o'chirilgan", "Этот поиск удалён", "This search was deleted"),
    "b_check": ("🔄 Hozir tekshirish", "🔄 Проверить сейчас", "🔄 Check now"),
    "b_filter": ("🎚 Reys va vagon", "🎚 Рейсы и вагоны", "🎚 Trips and cars"),
    "b_filter_bus": ("🎚 Reyslar", "🎚 Рейсы", "🎚 Trips"),
    "b_days": ("📅 Kunlar", "📅 Даты", "📅 Dates"),
    "b_pause": ("⏸ To'xtatish", "⏸ Пауза", "⏸ Pause"),
    "b_resume": ("▶️ Davom etish", "▶️ Возобновить", "▶️ Resume"),
    "b_delete": ("🗑 O'chirish", "🗑 Удалить", "🗑 Delete"),
    "b_sure": ("🗑 Ha, o'chirilsin", "🗑 Да, удалить", "🗑 Yes, delete"),
    "b_keep": ("↩️ Yo'q", "↩️ Нет", "↩️ No"),
    "deleted": ("🗑 O'chirildi: {x}", "🗑 Удалено: {x}", "🗑 Deleted: {x}"),
    "paused": ("To'xtatildi", "Приостановлено", "Paused"),
    "resumed": ("Davom etyapti", "Возобновлено", "Resumed"),
    "is_paused": ("⏸ To'xtatib qo'yilgan", "⏸ Приостановлен", "⏸ Paused"),
    "is_active": ("🔔 Kuzatilmoqda. Oxirgi tekshiruv natijasi:", "🔔 Слежу. Результат последней проверки:",
                  "🔔 Watching. Latest result:"),
    "empty": ("Hali kuzatuv yo'q. «🎫 Chipta qidirish» ni bosing.", "Пока нет поисков. Нажмите «🎫 Найти билет».",
              "No searches yet. Tap “🎫 Find a ticket”."),
    "mine": ("Kuzatuvlaringiz", "Ваши поиски", "Your searches"),
    "need": ("kamida {n} ta joy", "мест: от {n}", "at least {n} seat(s)"),
    "only": ("faqat: {x}", "только: {x}", "only: {x}"),
    "cars": ("vagon: {x}", "вагон: {x}", "car: {x}"),
    "f_ask": ("Qaysi reyslarni kuzatay? Hech biri belgilanmasa, hammasini kuzataman.",
              "За какими рейсами следить? Если ничего не отмечено, слежу за всеми.",
              "Which trips should I watch? If none is ticked, I watch them all."),
    "f_all": ("Hamma reyslar", "Все рейсы", "All trips"),
    "f_cars": ("Hamma vagonlar", "Все вагоны", "All cars"),
    "f_need": ("{n} joy", "Мест: {n}", "Seats: {n}"),
    "f_done": ("↩️ Tayyor", "↩️ Готово", "↩️ Done"),
    "f_changed": ("Ro'yxat yangilandi, filtrni qayta oching", "Список обновился, откройте фильтр заново",
                  "The list has changed, open the filter again"),
    # --- qidiruv va natija
    "s_train": ("Poyezdlardan joy qidiryapman", "Ищу места в поездах", "Searching trains"),
    "s_bus": ("Avtobuslardan joy qidiryapman", "Ищу места в автобусах", "Searching buses"),
    "s_train_ok": ("Poyezdlardan joy qidirildi", "Поезда проверены", "Trains checked"),
    "s_bus_ok": ("Avtobuslardan joy qidirildi", "Автобусы проверены", "Buses checked"),
    "s_days": ("{a}/{b} kun", "дни: {a}/{b}", "days: {a}/{b}"),
    "r_legend": ("jo'nash → yetib borish", "отправление → прибытие", "departure → arrival"),
    "r_more": ("… yana {n} ta reysda joy bor", "… ещё рейсов с местами: {n}", "… {n} more trips with seats"),
    "r_rest": ("🔴 Qolgan {n} ta reysda mos joy yo'q", "🔴 В остальных рейсах ({n}) подходящих мест нет",
               "🔴 No matching seats on the other {n} trips"),
    "r_none": ("🔴 Hamma {n} ta reysda mos joy yo'q", "🔴 Подходящих мест нет ни в одном рейсе ({n})",
               "🔴 No matching seats on any of the {n} trips"),
    "r_unknown": ("? — sayt yetib borish vaqtini ko'rsatmagan", "? — сайт не указал время прибытия",
                  "? — the site doesn't show the arrival time"),
    "r_failed": ("⚠️ Tekshirib bo'lmadi: {x}", "⚠️ Не удалось проверить: {x}", "⚠️ Could not check: {x}"),
    "r_no_trips": ("Bu kunlarga hozircha reys yo'q. Sotuvga chiqsa, xabar beraman.",
                   "На эти даты рейсов пока нет. Появятся в продаже, сразу сообщу.",
                   "No trips on these dates yet. I'll tell you when they go on sale."),
    "r_pick": ("🎫 joy tanlash", "🎫 выбрать место", "🎫 choose a seat"),
    "r_seats": ("{n} ta joy", "мест: {n}", "{n} seat(s)"),
    "r_few": ("{n} ta joy (sizga {k} ta kerak)", "мест: {n} (вам нужно {k})", "{n} seat(s) (you need {k})"),
    "r_held": ("{n} tasi band, to'lanmagan", "в брони, не оплачено: {n}", "{n} on hold, unpaid"),
    "r_no": ("joy yo'q", "мест нет", "no seats"),
    "r_skip": ("kuzatilmayapti", "не отслеживается", "not watched"),
    "tell": ("🔔 Yangi joy chiqsa, darhol yozaman.", "🔔 Появится место, сразу напишу.", "🔔 I'll message you as soon as a seat appears."),
    "tell_slow": (" Kunlar ko'p bo'lgani uchun har bir kun {x} tekshiriladi.", " Дней много, поэтому каждый проверяется {x}.",
                  " With this many days, each one is checked {x}."),
    "pace_1": ("taxminan har daqiqada", "примерно раз в минуту", "about once a minute"),
    "pace_n": ("taxminan har {n} daqiqada", "примерно раз в {n} мин.", "about every {n} min"),
    # --- signal
    "a_train": ("🚨 <b>POYEZDDA JOY CHIQDI!</b>", "🚨 <b>ПОЯВИЛОСЬ МЕСТО В ПОЕЗДЕ!</b>", "🚨 <b>TRAIN SEAT AVAILABLE!</b>"),
    "a_bus": ("🚨 <b>AVTOBUSDA JOY CHIQDI!</b>", "🚨 <b>ПОЯВИЛОСЬ МЕСТО В АВТОБУСЕ!</b>", "🚨 <b>BUS SEAT AVAILABLE!</b>"),
    "a_train_n": ("🔔 <b>POYEZDDA JOY HALI HAM BOR</b> ({n}-eslatma)", "🔔 <b>МЕСТО В ПОЕЗДЕ ЕЩЁ ЕСТЬ</b> (напоминание {n})",
                  "🔔 <b>TRAIN SEAT STILL AVAILABLE</b> (reminder {n})"),
    "a_bus_n": ("🔔 <b>AVTOBUSDA JOY HALI HAM BOR</b> ({n}-eslatma)", "🔔 <b>МЕСТО В АВТОБУСЕ ЕЩЁ ЕСТЬ</b> (напоминание {n})",
                "🔔 <b>BUS SEAT STILL AVAILABLE</b> (reminder {n})"),
    "a_dep": ("🕘 Jo'nash: {d}, <b>{t}</b>", "🕘 Отправление: {d}, <b>{t}</b>", "🕘 Departs: {d}, <b>{t}</b>"),
    "a_arr": ("🏁 Yetib borish: {d}, <b>{t}</b>", "🏁 Прибытие: {d}, <b>{t}</b>", "🏁 Arrives: {d}, <b>{t}</b>"),
    "a_arr_no": ("🏁 Yetib borish: sayt ko'rsatmagan", "🏁 Прибытие: сайт не указал", "🏁 Arrives: not shown on the site"),
    "a_way": ("⏱ Yo'lda: {x}", "⏱ В пути: {x}", "⏱ Travel time: {x}"),
    "hm": ("{h} soat {m} daqiqa", "{h} ч {m} мин", "{h} h {m} min"),
    "h": ("{h} soat", "{h} ч", "{h} h"),
    "m": ("{m} daqiqa", "{m} мин", "{m} min"),
    "a_car": ("💺 {x}: <b>{n} ta</b>", "💺 {x}: <b>{n}</b>", "💺 {x}: <b>{n}</b>"),
    "a_low": ("pastki {n}", "нижних {n}", "lower {n}"),
    "a_up": ("yuqori {n}", "верхних {n}", "upper {n}"),
    "a_free": ("💺 Bo'sh joy: <b>{n} ta</b>", "💺 Свободно мест: <b>{n}</b>", "💺 Free seats: <b>{n}</b>"),
    "a_nums": (" (o'rin: {x})", " (места: {x})", " (seats: {x})"),
    "a_unsure": (" — ro'yxat bo'yicha, xaritada tekshirilmagan", " — по списку, на схеме не проверено",
                 " — from the list, not checked on the seat map"),
    "a_login": ("🔐 Sayt kirishni so'rasa, kiring: keyin shu poyezdning vagonlari ochiladi.",
                "🔐 Если сайт попросит войти, войдите: потом откроются вагоны этого поезда.",
                "🔐 If the site asks you to sign in, do so: the cars of this train will open next."),
    "a_seen": ("🕐 {x} da tekshirildi", "🕐 Проверено в {x}", "🕐 Checked at {x}"),
    "sum": ("so'm", "сум", "UZS"),
    "b_seat": ("🎫 Joyni tanlash", "🎫 Выбрать место", "🎫 Choose the seat"),
    "b_seen": ("👀 Ko'rdim", "👀 Вижу", "👀 Got it"),
    "b_got": ("✅ Chipta oldim", "✅ Билет куплен", "✅ I bought it"),
    "b_wait": ("🎫 Sahifani ochib turish", "🎫 Держать страницу открытой", "🎫 Keep the page open"),
    "seen_ok": ("Yaxshi, bu joy haqida qayta eslatmayman", "Хорошо, об этом месте больше не напомню",
                "OK, I won't remind you about this seat again"),
    "got_ok": ("Tabriklayman! 🎉", "Поздравляю! 🎉", "Congratulations! 🎉"),
    "got": ("🎉 Oq yo'l! Kuzatuv to'xtatildi: {x}", "🎉 Счастливого пути! Поиск остановлен: {x}", "🎉 Have a good trip! Search stopped: {x}"),
    "b_again": ("▶️ Yana kuzatish", "▶️ Следить дальше", "▶️ Watch again"),
    "gone": ("❌ <b>Bu joy ketdi</b> ({t})\n<s>{x}</s>\n\nKuzatuv davom etyapti.", "❌ <b>Место уже занято</b> ({t})\n<s>{x}</s>\n\nПродолжаю следить.",
             "❌ <b>That seat is gone</b> ({t})\n<s>{x}</s>\n\nStill watching."),
    "held": ("⏳ <b>AVTOBUS: tayyor turing</b>\n{x}\n{n} ta joyni kimdir band qilgan, lekin hali to'lamagan. To'lamasa, joy yana "
             "ochiladi. Endi har {s} soniyada tekshiraman.\n\nSaytga oldindan kirib turing: joy bir daqiqa ham turmasligi mumkin.",
             "⏳ <b>АВТОБУС: будьте готовы</b>\n{x}\nКто-то забронировал мест: {n}, но ещё не оплатил. Если не оплатит, место снова "
             "откроется. Теперь проверяю каждые {s} секунд.\n\nЗаранее войдите на сайт: место может исчезнуть меньше чем за минуту.",
             "⏳ <b>BUS: get ready</b>\n{x}\nSeats on hold but not paid yet: {n}. If the payment doesn't go through, they open again. "
             "I'm now checking every {s} seconds.\n\nSign in to the site in advance: a seat can be gone in under a minute."),
    # --- bot holati
    "st_idle": ("💤 kuzatuv yo'q", "💤 нет поисков", "💤 no searches"),
    "st_ok": ("✅ {t} da tekshirildi; har bir kun {x} tekshiriladi", "✅ проверено в {t}; каждый день проверяется {x}",
              "✅ checked at {t}; each day is checked {x}"),
    "st_first": ("⏳ birinchi tekshiruv ketyapti", "⏳ идёт первая проверка", "⏳ first check in progress"),
    "st_count": ("Faol kuzatuvlar: {n} ta", "Активных поисков: {n}", "Active searches: {n}"),
    "st_hot": ("Kimdir to'lov qilayotgan avtobus reysi har {n} soniyada tekshiriladi",
               "Автобусный рейс, где кто-то оплачивает место, проверяется каждые {n} секунд",
               "A bus trip where someone is paying for a seat is checked every {n} seconds"),
    "backup": ("💾 Baza nusxasi: foydalanuvchilar, qidiruvlar va parol. Server qayta yonganda bot shundan tiklanadi.\n\n"
               "Bu xabarni o'chirmang, qadalganicha qolsin. Hech kimga yubormang.\nOxirgi o'zgarish: {when}",
               "💾 Копия базы: пользователи, поиски и пароль. После перезапуска сервера бот восстановится из неё.\n\n"
               "Не удаляйте и не открепляйте это сообщение. Никому его не пересылайте.\nПоследнее изменение: {when}",
               "💾 Database copy: users, searches and the password. The bot restores itself from it after a server restart.\n\n"
               "Don't delete or unpin this message, and don't forward it to anyone.\nLast change: {when}"),
    "restarted": ("♻️ Bot qayta ishga tushdi, {n} ta kuzatuv davom etyapti.", "♻️ Бот перезапущен, активных поисков: {n}.",
                  "♻️ The bot restarted, active searches: {n}."),
    "expired": ("⌛️ Kuzatuv tugadi, sana o'tdi: {x}", "⌛️ Поиск завершён, дата прошла: {x}", "⌛️ Search finished, the date has passed: {x}"),
    "down": ("⚠️ {site} hozir tekshirilmayapti: {x}.\nKeyingi urinish soat {t} da. Tiklansa, xabar beraman. Shu orada saytni "
             "o'zingiz ham ko'rib turing.",
             "⚠️ {site} сейчас не проверяется: {x}.\nСледующая попытка в {t}. Когда заработает, сообщу. Пока загляните на сайт сами.",
             "⚠️ {site} is not being checked right now: {x}.\nNext try at {t}. I'll tell you when it's back. Meanwhile, keep an eye on "
             "the site yourself."),
    "up": ("✅ {site} yana ishlayapti, kuzatuv davom etmoqda.", "✅ {site} снова работает, продолжаю следить.",
           "✅ {site} is back, still watching."),
    # --- sayt xatolari
    "x_silent": ("sayt javob bermadi", "сайт не ответил", "the site did not respond"),
    "x_unclear": ("sayt tushunarsiz javob berdi", "сайт ответил непонятно", "the site sent an unreadable reply"),
    "x_http": ("sayt xatosi ({n})", "ошибка сайта ({n})", "site error ({n})"),
    "x_denied": ("sayt so'rovni rad etdi ({n})", "сайт отклонил запрос ({n})", "the site refused the request ({n})"),
    "x_often": ("ketma-ket qidiruv ko'pligi uchun sayt vaqtincha to'xtatdi", "сайт временно приостановил поиск из-за частых запросов",
                "the site paused searching because of too many requests"),
    "x_break": ("saytda texnik tanaffus", "на сайте технический перерыв", "the site is under maintenance"),
    "x_night": ("poyezd tizimida 02:30–03:00 texnik tanaffus", "в системе поездов технический перерыв 02:30–03:00",
                "the train system is on its nightly break, 02:30–03:00"),
    "x_map": ("joylar xaritasi bo'sh keldi", "схема мест пришла пустой", "the seat map came back empty"),
    "x_result": ("qidiruv natijasi chiqmadi", "результат поиска не появился", "the search result did not appear"),
    "x_browser": ("brauzer ochilmadi", "браузер не открылся", "the browser did not open"),
    "x_page": ("sahifa ochilmadi", "страница не открылась", "the page did not open"),
    "x_site": ("sayt xabari: {x}", "сообщение сайта: {x}", "the site says: {x}"),
    "x_pause": ("tanaffus", "пауза", "paused"),
}

GUIDE = {
    "uz": """📖 <b>Yo'riqnoma</b>

🎫 <b>Chipta qidirish</b>
1. Menyudan «🎫 Chipta qidirish» ni bosing.
2. Transportni tanlang: 🚆 poyezd, 🚌 avtobus yoki ikkalasi.
3. Qayerdan va qayerga: avval viloyat, keyin tuman.
4. Poyezd bo'lsa, vagon turini belgilang.
5. Kunlarni belgilang yoki yozib yuboring: <code>28.12</code> yoki <code>28.12-05.01</code>.
6. Nechta joy kerakligini tanlang.
Bo'ldi! Bot saytlarni o'zi tekshirib turadi va joy chiqishi bilan sizga yozadi.

🚨 <b>Signal kelganda</b>
1. «🎫 Joyni tanlash» ni bosing: aynan o'sha reys ochiladi.
2. Joyni tanlang, pasport ma'lumotini yozing va to'lang.
3. Chipta olgan bo'lsangiz, «✅ Chipta oldim» ni bosing: qidiruv to'xtaydi. Bu joy kerak bo'lmasa, «👀 Ko'rdim» ni bosing: qayta eslatmaydi.

⚡️ <b>Oldindan tayyorlab qo'ying</b>
• eticket.uzrailpass.uz va avtoticket.uz saytlariga kirib qo'ying. Ro'yxatdan o'tmagan bo'lsangiz, hozir o'ting.
• Pasport ma'lumoti va to'lov kartasi yoningizda bo'lsin: joy bir daqiqada ketib qolishi mumkin.

📋 <b>Boshqa tugmalar</b>
• «📋 Kuzatuvlarim»: qidiruvlaringiz. Kunlar va reyslarni o'zgartirish, to'xtatib turish, o'chirish shu yerda.
• «🔄 Hozir tekshirish»: hozirgi natijani ko'rsatadi.
• «🌐 Til»: tilni almashtirish.

<b>Belgilar</b>
🟢 joy bor
🟡 joy bor, lekin siz so'raganidan kam
⏳ kimdir band qilgan, hali to'lamagan: yana ochilishi mumkin
🔴 joy yo'q

Bot chiptani o'zi sotib olmaydi, faqat xabar beradi.""",
    "ru": """📖 <b>Инструкция</b>

🎫 <b>Как искать билет</b>
1. Нажмите «🎫 Найти билет» в меню.
2. Выберите транспорт: 🚆 поезд, 🚌 автобус или оба.
3. Откуда и куда: сначала область, потом район.
4. Для поезда отметьте тип вагона.
5. Отметьте дни или напишите их: <code>28.12</code> или <code>28.12-05.01</code>.
6. Выберите, сколько мест нужно.
Готово! Бот сам проверяет сайты и напишет вам, как только появится место.

🚨 <b>Когда пришёл сигнал</b>
1. Нажмите «🎫 Выбрать место»: откроется именно этот рейс.
2. Выберите место, введите паспортные данные и оплатите.
3. Если билет куплен, нажмите «✅ Билет куплен»: поиск остановится. Если место не нужно, нажмите «👀 Вижу»: бот больше не напомнит.

⚡️ <b>Подготовьтесь заранее</b>
• Войдите на сайты eticket.uzrailpass.uz и avtoticket.uz. Если вы там не зарегистрированы, сделайте это сейчас.
• Держите под рукой паспортные данные и карту для оплаты: место может уйти за минуту.

📋 <b>Другие кнопки</b>
• «📋 Мои поиски»: ваши поиски. Здесь можно изменить даты и рейсы, поставить на паузу, удалить.
• «🔄 Проверить сейчас»: показывает, что есть прямо сейчас.
• «🌐 Язык»: сменить язык.

<b>Значки</b>
🟢 места есть
🟡 места есть, но меньше, чем вам нужно
⏳ кто-то забронировал, но не оплатил: место может снова открыться
🔴 мест нет

Бот не покупает билет, а только сообщает.""",
    "en": """📖 <b>Guide</b>

🎫 <b>Finding a ticket</b>
1. Tap “🎫 Find a ticket” in the menu.
2. Choose the transport: 🚆 train, 🚌 bus or both.
3. From and to: first the region, then the district.
4. For a train, pick the car type.
5. Pick the days or type them: <code>28.12</code> or <code>28.12-05.01</code>.
6. Choose how many seats you need.
That's it! The bot checks the sites by itself and messages you as soon as a seat appears.

🚨 <b>When you get an alert</b>
1. Tap “🎫 Choose the seat”: that exact trip opens.
2. Choose the seat, enter the passport details and pay.
3. If you bought the ticket, tap “✅ I bought it” and the search stops. If you don't need this seat, tap “👀 Got it” and the bot won't remind you.

⚡️ <b>Prepare in advance</b>
• Sign in to eticket.uzrailpass.uz and avtoticket.uz. If you have no account there, register now.
• Keep the passport details and a payment card at hand: a seat can be gone in a minute.

📋 <b>Other buttons</b>
• “📋 My searches”: your searches. Change the dates and trips, pause or delete them here.
• “🔄 Check now”: shows what is available right now.
• “🌐 Language”: change the language.

<b>Signs</b>
🟢 seats available
🟡 seats available, but fewer than you need
⏳ someone reserved it but has not paid: it may open again
🔴 no seats

The bot does not buy tickets, it only tells you.""",
}

MONTHS = {
    "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
    "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
}
MONTH_TITLES = {
    "uz": [m.capitalize() for m in MONTHS["uz"]],
    "ru": ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"],
    "en": MONTHS["en"],
}
WEEK = {
    "uz": ["dushanba", "seshanba", "chorshanba", "payshanba", "juma", "shanba", "yakshanba"],
    "ru": ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
}
WEEK_SHORT = {"uz": ["Du", "Se", "Cho", "Pa", "Ju", "Sha", "Ya"], "ru": ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
              "en": ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]}


def t(lang: str, key: str, **values) -> str:
    text = T[key][ORDER.index(lang if lang in LANGS else "uz")]
    return text.format(**values) if values else text


def every(key: str) -> set[str]:
    """Menyu tugmasining uchala tildagi yozuvi: foydalanuvchi eski tildagi tugmani bossa ham ishlasin."""
    return set(T[key])


def guess(code: str | None) -> str:
    """Til hali tanlanmagan paytda Telegram ilovasi tilidan taxmin."""
    return code[:2] if (code or "")[:2] in LANGS else "uz"
