"""Barcha matnlar uch tilda: o'zbek, rus, ingliz. Yangi matn qo'shsangiz, uchalasini ham yozing.

Yo'lovchi profillari i18n_people.py da, avtobus avto-broni i18n_book.py da, admin paneli va jurnal i18n_admin.py da,
yo'riqnoma i18n_guide.py da.
"""
from __future__ import annotations

from i18n_admin import ADMIN_T
from i18n_book import BOOK
from i18n_people import PEOPLE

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
    "hello": ("👋 <b>Assalomu alaykum!</b>\n\nMen poyezd va avtobus chiptalarini kuzataman. Joy chiqishi bilan sizga yozaman, saytni qayta-qayta "
              "yangilab o'tirishingiz shart emas.\n\n🎫 Boshlash uchun «Chipta qidirish» ni bosing\n📖 Qanday ishlashi «Yo'riqnoma» da\n"
              "✍️ Savol bo'lsa, «Adminga yozish»",
              "👋 <b>Здравствуйте!</b>\n\nЯ слежу за билетами на поезда и автобусы. Как только появится место, напишу вам, и не нужно без конца обновлять "
              "сайт.\n\n🎫 Чтобы начать, нажмите «Найти билет»\n📖 Как это работает — в «Инструкция»\n✍️ Есть вопрос? «Написать админу»",
              "👋 <b>Hello!</b>\n\nI watch train and bus tickets. As soon as a seat appears, I message you, so there is no need to keep refreshing the "
              "site.\n\n🎫 To start, tap “Find a ticket”\n📖 How it works: “Guide”\n✍️ Questions? “Contact admin”"),
    "use_menu": ("Tushunmadim 🤔 Pastdagi menyudan foydalaning yoki avtoticket.uz dagi reyslar havolasini yuboring.\nSavolingiz bo'lsa: «✍️ Adminga yozish».",
                 "Не понял 🤔 Пользуйтесь меню ниже или пришлите ссылку на рейсы с avtoticket.uz.\nЕсли есть вопрос: «✍️ Написать админу».",
                 "I didn't get that 🤔 Use the menu below or send a trips link from avtoticket.uz.\nIf you have a question: “✍️ Contact admin”."),
    "ready": ("Tayyor! Chipta qidirish uchun pastdagi menyudan «🎫 Chipta qidirish» ni bosing 👇",
              "Готово! Чтобы найти билет, нажмите «🎫 Найти билет» в меню внизу 👇",
              "All set! To look for a ticket, tap “🎫 Find a ticket” in the menu below 👇"),
    "news": (
        "✨ <b>Bot yangilandi</b>\n\n🆓 Bot hammaga bepul: tarif va to'lov yo'q\n⚡️ Avtobusda avto-bron ishlaydi: joy chiqqan zahoti bot "
        "uni o'zi band qiladi\n🚆 Poyezdda avto-bron qo'shilish jarayonida: hozircha joyni saytda o'zingiz olasiz\n📋 Signal ostida "
        "«Yo'lovchi ma'lumoti»: saytga yozib o'tirmaysiz, bosib nusxalaysiz\n🎚 Qidiruvlar soni kunlik cheklangan, hisob har kuni noldan "
        "boshlanadi\n\nQidiruvlaringiz joyida, davom etyapti. Pastdagi menyu yangilandi 👇",
        "✨ <b>Бот обновился</b>\n\n🆓 Бот бесплатный для всех: тарифов и оплаты нет\n⚡️ Автобронь для автобусов работает: бот сам "
        "бронирует место, как только оно появится\n🚆 Автобронь для поездов в разработке: пока место вы берёте на сайте сами\n📋 Под "
        "сигналом есть «Данные пассажира»: не нужно набирать на сайте, копируются нажатием\n🎚 Число поисков в день ограничено, счёт "
        "обнуляется каждый день\n\nВаши поиски на месте и продолжаются. Меню внизу обновилось 👇",
        "✨ <b>The bot has been updated</b>\n\n🆓 The bot is free for everyone: no plans or payments\n⚡️ Bus auto-booking works: the bot "
        "reserves the seat the moment it appears\n🚆 Train auto-booking is in progress: for now you take the seat on the site "
        "yourself\n📋 “Passenger details” under each alert: no typing on the site, copy with a tap\n🎚 The number of searches a day is "
        "limited; the count resets daily\n\nYour searches are in place and still running. The menu below is new 👇"),
    "stale": ("Bu tugma eskirgan. Pastdagi menyudan qayta boshlang.", "Эта кнопка устарела. Начните заново из меню внизу.",
              "This button is out of date. Start again from the menu below."),
    # --- kirish
    "not_ready": ("Bot hali sozlanmagan. Bot egasi kompyuter oynasidagi havola orqali kirishi kerak.",
                  "Бот ещё не настроен. Владелец должен войти по ссылке из окна на компьютере.",
                  "The bot is not set up yet. Its owner has to open the link shown in the window on the computer."),
    # --- admin
    "adm_only": ("Bu bo'lim faqat admin uchun", "Этот раздел только для администратора", "This section is for the admin only"),
    "b_users": ("👥 Foydalanuvchilar", "👥 Пользователи", "👥 Users"),
    "users_none": ("👥 Hozircha sizdan boshqa hech kim yo'q.", "👥 Пока, кроме вас, никого нет.", "👥 Nobody but you so far."),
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
    "full": (
        "⚠️ {x}: bugungi {n} ta qidiruv tugadi, qo'shilmadi",
        "⚠️ {x}: дневной лимит ({n}) исчерпан, не добавлено",
        "⚠️ {x}: today's {n} searches are used up, not added"),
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
    "check_busy": ("⏳ Oldingi tekshiruv hali tugamadi, natijasi hozir chiqadi.", "⏳ Предыдущая проверка ещё идёт, результат сейчас появится.",
                   "⏳ The previous check is still running, the result is on its way."),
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
    "a_free": ("💺 Bo'sh joy: <b>{n} ta</b>", "💺 Свободно мест: <b>{n}</b>", "💺 Free seats: <b>{n}</b>"),
    "a_nums": (" (o'rin: {x})", " (места: {x})", " (seats: {x})"),
    "a_unsure": (" — ro'yxat bo'yicha, xaritada tekshirilmagan", " — по списку, на схеме не проверено",
                 " — from the list, not checked on the seat map"),
    "a_how_train": ("🔐 «Joyni tanlash» ni bosing va saytga o'z hisobingiz bilan kiring (Google yoki Telegram tugmasi bilan parolsiz). "
                    "Yo'lovchini «📋 Yo'lovchi ma'lumoti» dan nusxalaysiz.",
                    "🔐 Нажмите «Выбрать место» и войдите на сайт под своим аккаунтом (кнопкой Google или Telegram, без пароля). "
                    "Данные пассажира копируются из «📋 Данные пассажира».",
                    "🔐 Tap “Choose the seat” and sign in to the site with your own account (Google or Telegram button, no password). "
                    "Copy the passenger from “📋 Passenger details”."),
    "a_how_bus": ("🔐 «Joyni tanlash» ni bosing va saytga o'z emailingiz bilan kiring. Yo'lovchini «📋 Yo'lovchi ma'lumoti» dan nusxalaysiz.",
                  "🔐 Нажмите «Выбрать место» и войдите на сайт со своим email. Данные пассажира копируются из «📋 Данные пассажира».",
                  "🔐 Tap “Choose the seat” and sign in to the site with your own email. Copy the passenger from “📋 Passenger details”."),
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
    "gone": ("⌛️ <b>Bu joyni boshqa odam oldi</b>\n{x}\n🕐 {a} da chiqdi, {b} da ketdi ({n} daqiqa turdi)\n\nQidiruv davom etyapti: yangi "
             "joy chiqsa, yana yozaman.",
             "⌛️ <b>Это место уже заняли</b>\n{x}\n🕐 Появилось в {a}, ушло в {b} (было {n} мин.)\n\nПоиск продолжается: появится новое "
             "место, снова напишу.",
             "⌛️ <b>Someone else took this seat</b>\n{x}\n🕐 Appeared at {a}, gone at {b} (lasted {n} min)\n\nThe search continues: I'll "
             "message you when a new seat appears."),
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
    "backup": ("💾 Baza nusxasi: foydalanuvchilar, qidiruvlar, jurnal va shifrlangan profillar. Server qayta yonganda bot shundan tiklanadi.\n\n"
               "Bu xabarni o'chirmang, qadalganicha qolsin. Hech kimga yubormang.\nOxirgi o'zgarish: {when}",
               "💾 Копия базы: пользователи, поиски, журнал и зашифрованные профили. После перезапуска сервера бот восстановится из неё.\n\n"
               "Не удаляйте и не открепляйте это сообщение. Никому его не пересылайте.\nПоследнее изменение: {when}",
               "💾 Database copy: users, searches, the activity log and encrypted profiles. The bot restores itself from it after a server "
               "restart.\n\nDon't delete or unpin this message, and don't forward it to anyone.\nLast change: {when}"),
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
    "x_browser": ("brauzer ochilmadi", "браузер не открылся", "the browser did not open"),
    "x_page": ("sahifa ochilmadi", "страница не открылась", "the page did not open"),
    "x_site": ("sayt xabari: {x}", "сообщение сайта: {x}", "the site says: {x}"),
    "x_pause": ("tanaffus", "пауза", "paused"),
    "limit_day": (
        "⛔️ Bugun {n} ta qidiruv ochdingiz: kunlik cheklov shu. Ertaga hisob noldan boshlanadi.\nKo'proq kerak bo'lsa, adminga yozing: "
        "u cheklovni uzaytira oladi.",
        "⛔️ Сегодня вы открыли {n} поисков: это дневной лимит. Завтра счёт начнётся заново.\nНужно больше? Напишите админу: он может "
        "увеличить лимит.",
        "⛔️ You've opened {n} searches today: that's the daily limit. The count starts over tomorrow.\nNeed more? Write to the admin: "
        "they can raise the limit."),
    "left_day": (
        "ℹ️ Bugun yana {n} ta qidiruv ochishingiz mumkin (kuniga {k} ta).",
        "ℹ️ Сегодня можно открыть ещё поисков: {n} (в день {k}).",
        "ℹ️ You can open {n} more searches today ({k} a day)."),
}
for extra in (PEOPLE, BOOK, ADMIN_T):
    assert not set(T) & set(extra), f"bir xil kalit ikki joyda: {set(T) & set(extra)}"       # biri ikkinchisini jimgina almashtirib qo'ymasin
    T.update(extra)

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
