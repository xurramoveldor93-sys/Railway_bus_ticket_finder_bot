"""Tarif va to'lov, adminga yozish va admin paneli matnlari (o'zbek, rus, ingliz). i18n.py dagi lug'atga qo'shiladi."""

ADMIN_T: dict[str, tuple[str, str, str]] = {
    # --- kirish
    "new_user": ("👋 Yangi foydalanuvchi: {name}\nJami: {n} ta", "👋 Новый пользователь: {name}\nВсего: {n}", "👋 New user: {name}\nTotal: {n}"),
    # --- adminga yozish
    "menu_ask": ("✍️ Adminga yozish", "✍️ Написать админу", "✍️ Contact admin"),
    "ask": ("✍️ <b>Administratorga savol</b>\n\nSavolingizni bitta xabarda yozing. Rasm yoki ovozli xabar ham yuborsa bo'ladi. Javob shu yerga "
            "keladi.\n\n💡 Ko'p so'raladigan savollarga javob «📖 Yo'riqnoma» da bor.",
            "✍️ <b>Вопрос администратору</b>\n\nНапишите вопрос одним сообщением. Можно отправить фото или голосовое. Ответ придёт сюда.\n\n"
            "💡 Ответы на частые вопросы есть в «📖 Инструкция».",
            "✍️ <b>Question to the administrator</b>\n\nWrite your question in one message. A photo or a voice message is fine too. The answer comes "
            "here.\n\n💡 Common questions are answered in “📖 Guide”."),
    "ask_sent": ("✅ Savolingiz yuborildi. Javob shu yerga keladi.", "✅ Вопрос отправлен. Ответ придёт сюда.", "✅ Your question was sent. The answer comes here."),
    "ask_limit": ("Bugun juda ko'p xabar yubordingiz. Javobni kuting yoki ertaga yozing.", "Сегодня вы отправили слишком много сообщений. Дождитесь ответа "
                  "или напишите завтра.", "You have sent too many messages today. Please wait for an answer or write tomorrow."),
    "ask_new": ("✍️ <b>Savol</b>, {name}\n↩️ Javob berish uchun tugmani bosing yoki shu xabarga javob (reply) yozing.",
                "✍️ <b>Вопрос</b>, {name}\n↩️ Чтобы ответить, нажмите кнопку или ответьте на это сообщение (reply).",
                "✍️ <b>Question</b> from {name}\n↩️ To answer, tap the button or reply to this message."),
    "b_reply": ("↩️ Javob berish", "↩️ Ответить", "↩️ Reply"),
    "reply_write": ("↩️ <b>{name}</b> ga javobingizni yozing (rasm ham bo'ladi).", "↩️ Напишите ответ для <b>{name}</b> (можно фото).",
                    "↩️ Write your answer to <b>{name}</b> (a photo is fine)."),
    "reply_ok": ("✅ Javob yuborildi", "✅ Ответ отправлен", "✅ Answer sent"),
    "reply_fail": ("Yuborilmadi: foydalanuvchi botni to'xtatgan.", "Не отправлено: пользователь остановил бота.", "Not sent: the user has stopped the bot."),
    "reply_head": ("👑 <b>Administrator javobi</b>", "👑 <b>Ответ администратора</b>", "👑 <b>Administrator's answer</b>"),
    "b_ask_more": ("✍️ Yana yozish", "✍️ Написать ещё", "✍️ Write again"),
    # --- tarif
    "sv_tell": ("Joy chiqishi bilan xabar", "Сообщение, как только появится место", "A message as soon as a seat appears"),
    "sv_berths": ("Pastki yoki yuqori joyni tanlash", "Выбор нижней или верхней полки", "Choosing a lower or upper berth"),
    "sv_held": ("«Tayyor turing» signali: kimdir band qilib, to'lamay turgan joy", "Сигнал «будьте готовы»: место в чужой неоплаченной брони",
                "“Get ready” signal: a seat someone holds but has not paid for"),
    "sv_fast": ("Navbatsiz tekshiruv: qidiruvlar ko'paysa ham, sizniki birinchi tekshiriladi", "Проверка без очереди: даже когда поисков много, ваш проверяется первым",
                "Priority checks: even with many searches, yours is checked first"),
    "sv_auto": ("Avto-bron: avtobusda bot joyni o'zi band qiladi, poyezdda nusxalanadigan tayyor ma'lumot beradi",
                "Автобронь: в автобусе бот сам бронирует место, для поезда даёт данные, готовые для копирования",
                "Auto-booking: on buses the bot reserves the seat itself, for trains it gives details ready to copy"),
    "sv_student": ("Talaba profili: poyezd chegirmasi uchun JSHSHIR tayyor turadi",
                   "Профиль студента: ПИНФЛ для скидки на поезд всегда под рукой",
                   "Student profile: the PINFL for the train discount is always at hand"),
    "sv_limits": ("Bir vaqtda {n} ta qidiruv, har biri {d} kungacha", "Одновременно поисков: {n}, до {d} дней каждый", "{n} searches at a time, up to {d} days each"),
    "plan_free": ("🆓 <b>Bepul</b>", "🆓 <b>Бесплатно</b>", "🆓 <b>Free</b>"),
    "plan_pro": ("⭐️ <b>Pro</b>", "⭐️ <b>Pro</b>", "⭐️ <b>Pro</b>"),
    "plan_now": ("⭐️ <b>Tarifingiz: {x}</b>", "⭐️ <b>Ваш тариф: {x}</b>", "⭐️ <b>Your plan: {x}</b>"),
    "plan_pick": ("👇 Pro muddatini tanlang", "👇 Выберите срок Pro", "👇 Choose how long you want Pro"),
    "plan_more": ("👇 Muddatni uzaytirish", "👇 Продлить срок", "👇 Extend it"),
    "b_plan": ("⭐️ {d} · {p}", "⭐️ {d} · {p}", "⭐️ {d} · {p}"),
    "d_7": ("7 kun", "7 дней", "7 days"),
    "d_30": ("30 kun", "30 дней", "30 days"),
    "d_90": ("90 kun", "90 дней", "90 days"),
    "d_365": ("1 yil", "1 год", "1 year"),
    "pro_need": ("⭐️ Bu xizmat Pro tarifda ishlaydi.", "⭐️ Эта функция работает в тарифе Pro.", "⭐️ This feature works on the Pro plan."),
    "auto_need": ("⚡️ <b>Avto-bron</b>\nChipta kimga kerak bo'lsa, uning ma'lumotini bir marta kiritib qo'yasiz.\n\n🚌 Avtobusda joy chiqqan zahoti bot "
                  "uni o'sha odam nomiga band qiladi, sizga faqat to'lash qoladi.\n🚆 Poyezdda signal bilan birga nusxalanadigan tayyor ma'lumot keladi: "
                  "joyni saytda o'zingiz tez band qilasiz.\n\n⭐️ Bu Pro tarifda ishlaydi.",
                  "⚡️ <b>Автобронь</b>\nОдин раз введите данные того, кому нужен билет.\n\n🚌 В автобусе бот сразу забронирует появившееся место на этого "
                  "человека, вам останется только оплатить.\n🚆 Для поезда вместе с сигналом придут данные, готовые для копирования: место вы быстро "
                  "бронируете на сайте сами.\n\n⭐️ Работает в тарифе Pro.",
                  "⚡️ <b>Auto-booking</b>\nEnter the details of the person who needs the ticket once.\n\n🚌 On buses the bot reserves a seat for them the "
                  "moment it appears and all you have to do is pay.\n🚆 For trains the alert comes with details ready to copy: you quickly reserve the "
                  "seat on the site yourself.\n\n⭐️ This works on the Pro plan."),
    "limit_watches": ("Bepul tarifda bir vaqtda {n} ta qidiruv ochish mumkin. Keraksizini o'chiring yoki Pro tarifga o'ting.",
                      "На бесплатном тарифе можно держать поисков: {n}. Удалите лишний или перейдите на Pro.",
                      "The free plan allows {n} searches at a time. Delete one or switch to Pro."),
    "limit_days": ("Bepul tarifda bitta qidiruvga ko'pi bilan {n} kun belgilanadi.", "На бесплатном тарифе в одном поиске можно отметить дней: {n}.",
                   "The free plan allows up to {n} days in one search."),
    # --- to'lov
    "pay": ("💳 <b>Pro, {d}: {p}</b>\n\n1️⃣ Shu kartaga o'tkazing:\n<code>{card}</code>\n👤 {holder}\n\n2️⃣ To'lov chekining rasmini <b>shu yerga "
            "yuboring</b>.\n\nAdministrator tekshirgach, Pro o'zi ochiladi va sizga xabar keladi.",
            "💳 <b>Pro, {d}: {p}</b>\n\n1️⃣ Переведите на эту карту:\n<code>{card}</code>\n👤 {holder}\n\n2️⃣ Отправьте фото чека <b>сюда</b>.\n\n"
            "Администратор проверит, Pro откроется сам, и вам придёт сообщение.",
            "💳 <b>Pro, {d}: {p}</b>\n\n1️⃣ Transfer to this card:\n<code>{card}</code>\n👤 {holder}\n\n2️⃣ Send a photo of the receipt <b>here</b>.\n\n"
            "Once the administrator checks it, Pro opens by itself and you get a message."),
    "b_copy_card": ("📋 Karta raqamini nusxalash", "📋 Скопировать номер карты", "📋 Copy the card number"),
    "pay_photo": ("Chekning rasmini yoki faylini yuboring. Bekor qilish uchun pastdagi menyudan boshqa tugmani bosing.",
                  "Отправьте фото или файл чека. Чтобы отменить, нажмите любую кнопку меню.",
                  "Send a photo or a file of the receipt. To cancel, tap any menu button."),
    "pay_which": ("💳 Bu Pro uchun to'lov chekimi? Qaysi muddatga to'ladingiz?", "💳 Это чек за Pro? За какой срок вы оплатили?",
                  "💳 Is this a receipt for Pro? Which period did you pay for?"),
    "pay_sent": ("✅ Chek qabul qilindi. Administrator tekshirib, Pro'ni ochadi, shu yerga xabar keladi.",
                 "✅ Чек получен. Администратор проверит и откроет Pro, сообщение придёт сюда.",
                 "✅ Receipt received. The administrator will check it and open Pro; you'll get a message here."),
    "pay_wait": ("Oldingi chekingiz hali tekshirilyapti, biroz kuting.", "Предыдущий чек ещё проверяется, подождите немного.",
                 "Your previous receipt is still being checked, please wait."),
    "pay_new": ("💳 <b>To'lov cheki</b>\n👤 {name}\n⭐️ Pro, {d}\n💰 {p}\n\nPul kartangizga tushganini tekshirib, tugmani bosing.",
                "💳 <b>Чек об оплате</b>\n👤 {name}\n⭐️ Pro, {d}\n💰 {p}\n\nПроверьте, что деньги пришли на карту, и нажмите кнопку.",
                "💳 <b>Payment receipt</b>\n👤 {name}\n⭐️ Pro, {d}\n💰 {p}\n\nCheck that the money has arrived on your card, then tap a button."),
    "b_pay_ok": ("✅ Tasdiqlash", "✅ Подтвердить", "✅ Confirm"),
    "b_pay_no": ("❌ Pul tushmagan", "❌ Деньги не пришли", "❌ No money received"),
    "pay_ok": ("✅ Tasdiqlandi, Pro ochildi", "✅ Подтверждено, Pro открыт", "✅ Confirmed, Pro is open"),
    "pay_no": ("❌ Rad etildi", "❌ Отклонено", "❌ Declined"),
    "pay_done": ("Bu to'lovga javob berilgan", "На этот платёж уже ответили", "This payment has already been answered"),
    "pay_bad": ("❌ To'lovingiz tasdiqlanmadi: administrator pulni ko'rmadi. Xato bo'lsa, «✍️ Adminga yozish» orqali chekni qayta yuboring.",
                "❌ Оплата не подтверждена: администратор не увидел перевод. Если это ошибка, отправьте чек ещё раз через «✍️ Написать админу».",
                "❌ Your payment was not confirmed: the administrator did not see the transfer. If this is a mistake, send the receipt again via "
                "“✍️ Contact admin”."),
    # --- bron hisobini ulash
    "b_acc_set": ("🔐 Hisobni ulash", "🔐 Подключить аккаунт", "🔐 Connect the account"),
    "b_acc_off": ("🗑 Uzish", "🗑 Отключить", "🗑 Disconnect"),
    "acc_login_train": ("🚆 eticket.uzrailpass.uz saytiga kiradigan <b>email yoki telefon raqamini</b> yozing.\n\n{hint}",
                        "🚆 Напишите <b>email или телефон</b>, с которым входите на eticket.uzrailpass.uz.\n\n{hint}",
                        "🚆 Type the <b>email or phone number</b> you use to sign in to eticket.uzrailpass.uz.\n\n{hint}"),
    "acc_hint": ("Saytga Google yoki Telegram orqali kirsangiz, avval unga <a href=\"{u}\">saytning o'zida parol qo'ying</a>: ro'yxatdan qayta o'tish "
                 "shart emas. Bot faqat email va saytning paroli bilan kiradi, Google parolini yozmang.\n\n🔒 Login va parol shifrlab saqlanadi, faqat joy "
                 "band qilish uchun ishlatiladi. Yozgan xabaringizni darhol o'chirib tashlayman.",
                 "Если вы входите через Google или Telegram, сначала <a href=\"{u}\">задайте пароль на самом сайте</a>: регистрироваться заново не нужно. "
                 "Бот входит только по email и паролю сайта, пароль от Google не пишите.\n\n🔒 Логин и пароль хранятся в зашифрованном виде и используются "
                 "только для бронирования. Ваше сообщение я сразу удалю.",
                 "If you sign in with Google or Telegram, first <a href=\"{u}\">set a password on the site itself</a>: no need to register again. The bot "
                 "signs in only with an email and the site's password; don't type your Google password.\n\n🔒 The login and password are stored encrypted "
                 "and used only for booking. I delete your message right away."),
    "acc_password": ("Endi shu hisobning <b>parolini</b> yozing.", "Теперь напишите <b>пароль</b> от этого аккаунта.", "Now type the <b>password</b> of that account."),
    "acc_try": ("⏳ Saytga kirib tekshiryapman, 1–2 daqiqa kuting...", "⏳ Проверяю вход на сайт, подождите 1–2 минуты...", "⏳ Checking the sign-in, please wait 1–2 minutes..."),
    "acc_saved": ("✅ Hisob ulandi. Endi joy chiqsa, bot uni shu hisobdan band qiladi.", "✅ Аккаунт подключён. Теперь бот будет бронировать с него.",
                  "✅ Account connected. The bot will now book from it."),
    "acc_fail": ("❌ Ulanmadi: {x}.\nLogin va parolni saytda tekshirib, qayta urinib ko'ring.", "❌ Не подключено: {x}.\nПроверьте логин и пароль на сайте и попробуйте ещё раз.",
                 "❌ Not connected: {x}.\nCheck the login and password on the site and try again."),
    "acc_robot": ("❌ <b>Ulanmadi.</b> Saytning ko'rinmas tekshiruvi botni robot deb hisobladi va ikki marta ham kiritmadi. Email va parol xato emas, "
                  "ularni almashtirmang.\n\nYarim soatdan keyin yana bir marta urinib ko'ring.",
                  "❌ <b>Не подключено.</b> Невидимая проверка сайта приняла бота за робота и дважды не пустила. Email и пароль ни при чём, менять их не "
                  "нужно.\n\nПопробуйте ещё раз через полчаса.",
                  "❌ <b>Not connected.</b> The site's invisible check took the bot for a robot and refused it twice. The email and password are fine, "
                  "don't change them.\n\nTry once more in half an hour."),
    "acc_removed": ("🗑 Hisob uzildi, login va parol bazadan o'chirildi. Qayta ulanmaguncha shu sayt bo'yicha avto-bron ishlamaydi, xabar berish davom "
                    "etadi.",
                    "🗑 Аккаунт отключён, логин и пароль удалены из базы. Пока не подключите снова, автобронь на этом сайте не работает, уведомления "
                    "продолжаются.",
                    "🗑 Disconnected, the login and password are erased from the database. Until you connect it again, auto-booking on this site is off; "
                    "notifications continue."),
    # --- admin paneli
    "adm": ("👑 <b>Admin bo'limi</b>\n\n👥 Foydalanuvchilar: <b>{n}</b> (bugun +{new})\n⭐️ Pro: <b>{pro}</b>\n🔔 Faol qidiruvlar: <b>{w}</b>\n"
            "💰 Shu oyda tushum: <b>{sum}</b>",
            "👑 <b>Раздел администратора</b>\n\n👥 Пользователи: <b>{n}</b> (сегодня +{new})\n⭐️ Pro: <b>{pro}</b>\n🔔 Активные поиски: <b>{w}</b>\n"
            "💰 Доход за месяц: <b>{sum}</b>",
            "👑 <b>Admin</b>\n\n👥 Users: <b>{n}</b> (today +{new})\n⭐️ Pro: <b>{pro}</b>\n🔔 Active searches: <b>{w}</b>\n💰 Income this month: <b>{sum}</b>"),
    "adm_card": ("\n\n⚠️ Karta raqami kiritilmagan: foydalanuvchilar hozircha to'lay olmaydi.", "\n\n⚠️ Номер карты не задан: пользователи пока не могут оплатить.",
                 "\n\n⚠️ No card number is set: users can't pay yet."),
    "adm_desk": ("\n\n⚠️ Bron hisobi ulanmagan ({x}): avto-bron ishlamaydi. «🔐 Bron hisoblari» dan ulang.",
                 "\n\n⚠️ Не подключён аккаунт для брони ({x}): автобронь не работает. Подключите в «🔐 Аккаунты брони».",
                 "\n\n⚠️ The booking account is not connected ({x}): auto-booking doesn't work. Connect it in “🔐 Booking accounts”."),
    "b_payments": ("💳 Tekshirilmagan cheklar ({n})", "💳 Непроверенные чеки ({n})", "💳 Receipts to check ({n})"),
    "b_questions": ("✍️ Javobsiz savollar ({n})", "✍️ Вопросы без ответа ({n})", "✍️ Unanswered questions ({n})"),
    "b_stats": ("📊 Statistika", "📊 Статистика", "📊 Statistics"),
    "b_prices": ("💰 Narxlar va karta", "💰 Цены и карта", "💰 Prices and card"),
    "b_services": ("🧩 Bepul va pullik", "🧩 Бесплатно и платно", "🧩 Free and paid"),
    "b_base": ("💾 Baza", "💾 База", "💾 Database"),
    "b_desk": ("🔐 Bron hisoblari", "🔐 Аккаунты брони", "🔐 Booking accounts"),
    "prices": ("💰 <b>Narxlar va karta</b>\n\nNarxni o'zgartirish uchun ustiga bosing. 0 yozsangiz, o'sha muddat sotuvdan olinadi.\n\n💳 Karta: {card}",
               "💰 <b>Цены и карта</b>\n\nЧтобы изменить цену, нажмите на неё. Если написать 0, этот срок не продаётся.\n\n💳 Карта: {card}",
               "💰 <b>Prices and card</b>\n\nTap a price to change it. Type 0 to stop selling that period.\n\n💳 Card: {card}"),
    "no_card": ("kiritilmagan", "не задана", "not set"),
    "price_off": ("sotilmaydi", "не продаётся", "not for sale"),
    "b_card": ("💳 Karta raqamini kiritish", "💳 Ввести номер карты", "💳 Set the card number"),
    "price_ask": ("⭐️ <b>Pro, {d}</b>\nYangi narxni so'mda yozing, masalan <code>39000</code>. 0 = sotilmaydi.",
                  "⭐️ <b>Pro, {d}</b>\nНапишите новую цену в сумах, например <code>39000</code>. 0 = не продаётся.",
                  "⭐️ <b>Pro, {d}</b>\nType the new price in UZS, e.g. <code>39000</code>. 0 = not for sale."),
    "price_bad": ("Faqat raqam yozing, masalan 39000", "Напишите только число, например 39000", "Type a number only, e.g. 39000"),
    "card_ask": ("💳 To'lov tushadigan karta raqamini yozing (16 ta raqam). Uni Pro olmoqchi bo'lgan foydalanuvchilar ko'radi.",
                 "💳 Напишите номер карты для оплаты (16 цифр). Его увидят те, кто покупает Pro.",
                 "💳 Type the card number for payments (16 digits). People buying Pro will see it."),
    "card_bad": ("Karta raqami 16 ta raqamdan iborat bo'lishi kerak. Qayta yozing.", "Номер карты должен состоять из 16 цифр. Напишите ещё раз.",
                 "The card number must have 16 digits. Type it again."),
    "holder_ask": ("👤 Endi karta egasining ismini yozing, masalan <code>AZIZ KARIMOV</code>. To'lovchi shu ismni ko'rib, adashmaydi.",
                   "👤 Теперь напишите имя владельца карты, например <code>AZIZ KARIMOV</code>. По нему плательщик поймёт, что не ошибся.",
                   "👤 Now type the cardholder's name, e.g. <code>AZIZ KARIMOV</code>. The payer sees it and knows the card is right."),
    "services": ("🧩 <b>Qaysi xizmat bepul, qaysi biri pullik</b>\n\n🆓 hammaga ochiq   ⭐️ faqat Pro\nAlmashtirish uchun ustiga bosing, darhol kuchga "
                 "kiradi.\n\n💡 <b>Tavsiya:</b> xabar berish bepul bo'lsin, odam botni sinab ko'radi. Vaqtni tejaydigan navbatsiz tekshiruv, avto-bron va "
                 "talaba profili pullik bo'lsin.",
                 "🧩 <b>Что бесплатно, а что платно</b>\n\n🆓 всем   ⭐️ только Pro\nНажмите, чтобы переключить; действует сразу.\n\n💡 <b>Совет:</b> "
                 "уведомления оставьте бесплатными, чтобы бот попробовали. Проверку без очереди, автобронь и профиль студента сделайте платными.",
                 "🧩 <b>What is free and what is paid</b>\n\n🆓 everyone   ⭐️ Pro only\nTap to switch; it takes effect at once.\n\n💡 <b>Tip:</b> keep "
                 "notifications free so people try the bot. Make priority checks, auto-booking and the student profile paid."),
    "b_free_watches": ("🆓 Bepul qidiruvlar soni: {n}", "🆓 Бесплатных поисков: {n}", "🆓 Free searches: {n}"),
    "b_free_days": ("🆓 Bitta qidiruvda kunlar: {n}", "🆓 Дней в одном поиске: {n}", "🆓 Days per search: {n}"),
    "b_advise": ("↩️ Tavsiya holatiga qaytarish", "↩️ Вернуть как в совете", "↩️ Reset to the suggestion"),
    "desk": ("🔐 <b>Bron hisoblari</b>\n\n🚆 eticket.uzrailpass.uz: {train}\n🚌 avtoticket.uz: {bus}\n\nHamma foydalanuvchining joyi shu ikki hisobdan band "
             "qilinadi. Yo'lovchi ma'lumotini har kim o'z profilida to'ldiradi, kartasini esa to'lov sahifasida o'zi kiritadi: sizdan boshqa hech narsa "
             "kerak emas.\n\n⏳ Poyezd sayti bitta hisobda bir vaqtda faqat bitta to'lanmagan bronga ruxsat beradi, shuning uchun joylar navbat bilan band "
             "qilinadi. Shu hisobdan saytda o'zingiz ham joy band qilsangiz, bot u to'languncha kutib turadi.\n\n🔒 Band qilingan yo'lovchilar hisobning "
             "o'zida ham saqlanadi, shuning uchun parolini hech kimga bermang.",
             "🔐 <b>Аккаунты брони</b>\n\n🚆 eticket.uzrailpass.uz: {train}\n🚌 avtoticket.uz: {bus}\n\nМеста для всех бронируются с этих двух аккаунтов. "
             "Данные пассажира каждый заполняет в своём профиле, а карту сам вводит на странице оплаты: от вас больше ничего не нужно.\n\n⏳ Ж/д сайт "
             "разрешает на аккаунте только одну неоплаченную бронь, поэтому места бронируются по очереди. Если вы сами забронируете место с этого "
             "аккаунта, бот подождёт, пока оно не будет оплачено.\n\n🔒 Забронированные пассажиры сохраняются и в самом аккаунте, поэтому никому не "
             "давайте пароль.",
             "🔐 <b>Booking accounts</b>\n\n🚆 eticket.uzrailpass.uz: {train}\n🚌 avtoticket.uz: {bus}\n\nSeats for everyone are reserved from these two "
             "accounts. Everyone fills in the passenger details in their own profile and enters their card on the payment page: nothing else is needed "
             "from you.\n\n⏳ The railway site allows only one unpaid reservation per account, so seats are reserved one at a time. If you reserve a seat "
             "from this account yourself, the bot waits until it is paid.\n\n🔒 Reserved passengers are also saved in the account itself, so don't give "
             "its password to anyone."),
    "desk_bus": ("🔐 <b>Bron hisobi</b>\n\n🚌 avtoticket.uz: {bus}\n\nAvtobusda hamma foydalanuvchining joyi shu hisobdan band qilinadi. Yo'lovchi "
                 "ma'lumotini har kim o'z profilida to'ldiradi, kartasini esa to'lov sahifasida o'zi kiritadi: sizdan boshqa hech narsa kerak emas.\n\n🚆 "
                 "<b>Poyezdda hisob ulanmaydi.</b> Sayt botni robot deb topib, kiritmaydi, bot esa buni aylanib o'tmaydi. Joyni odam o'z hisobida o'zi "
                 "band qiladi: bot unga sahifani va nusxalanadigan ma'lumotni beradi.\n\n🔒 Band qilingan yo'lovchilar hisobning o'zida ham saqlanadi, "
                 "shuning uchun parolini hech kimga bermang.",
                 "🔐 <b>Аккаунт брони</b>\n\n🚌 avtoticket.uz: {bus}\n\nМеста в автобусе для всех бронируются с этого аккаунта. Данные пассажира каждый "
                 "заполняет в своём профиле, а карту сам вводит на странице оплаты: от вас больше ничего не нужно.\n\n🚆 <b>Для поезда аккаунт не "
                 "подключается.</b> Сайт определяет бота как робота и не пускает, а бот это не обходит. Место человек бронирует сам в своём аккаунте: бот "
                 "даёт ему страницу и данные для копирования.\n\n🔒 Забронированные пассажиры сохраняются и в самом аккаунте, поэтому никому не давайте "
                 "пароль.",
                 "🔐 <b>Booking account</b>\n\n🚌 avtoticket.uz: {bus}\n\nBus seats for everyone are reserved from this account. Everyone fills in the "
                 "passenger details in their own profile and enters their card on the payment page: nothing else is needed from you.\n\n🚆 <b>No account "
                 "for trains.</b> The site detects the bot as a robot and refuses it, and the bot doesn't work around that. People reserve the seat in "
                 "their own account: the bot gives them the page and details to copy.\n\n🔒 Reserved passengers are also saved in the account itself, so "
                 "don't give its password to anyone."),
    "desk_none": ("ulanmagan", "не подключён", "not connected"),
    "b_desk_bus": ("🚌 Avtobus hisobi", "🚌 Аккаунт автобусов", "🚌 Bus account"),
    "b_desk_train": ("🚆 Poyezd hisobi", "🚆 Ж/д аккаунт", "🚆 Railway account"),
    "acc_login_bus": ("🚌 avtoticket.uz saytiga kiradigan <b>emailni</b> yozing.\n\n{hint}",
                      "🚌 Напишите <b>email</b>, с которым входите на avtoticket.uz.\n\n{hint}",
                      "🚌 Type the <b>email</b> you use to sign in to avtoticket.uz.\n\n{hint}"),
    # foydalanuvchilar
    "users": ("👥 <b>Foydalanuvchilar</b> ({n} ta)\n👇 Batafsil ko'rish uchun ismni bosing", "👥 <b>Пользователи</b> ({n})\n👇 Нажмите на имя, чтобы посмотреть",
              "👥 <b>Users</b> ({n})\n👇 Tap a name for details"),
    "user": ("👤 <b>{name}</b>\n🆔 <code>{id}</code>\n\n📅 Qo'shilgan: {d}\n🕐 Oxirgi faollik: {last}\n🔔 Qidiruvlari: {n} ta\n⭐️ Tarifi: {plan}\n💰 To'lagan: {sum}\n{s}",
             "👤 <b>{name}</b>\n🆔 <code>{id}</code>\n\n📅 С нами с: {d}\n🕐 Был активен: {last}\n🔔 Поисков: {n}\n⭐️ Тариф: {plan}\n💰 Оплатил: {sum}\n{s}",
             "👤 <b>{name}</b>\n🆔 <code>{id}</code>\n\n📅 Joined: {d}\n🕐 Last active: {last}\n🔔 Searches: {n}\n⭐️ Plan: {plan}\n💰 Paid: {sum}\n{s}"),
    "user_on": ("✅ foydalanyapti", "✅ пользуется", "✅ active"),
    "user_off": ("🚫 bloklangan", "🚫 заблокирован", "🚫 blocked"),
    "b_kick": ("🚫 Bloklash", "🚫 Заблокировать", "🚫 Block"),
    "b_let": ("✅ Blokdan chiqarish", "✅ Разблокировать", "✅ Unblock"),
    "b_write_user": ("✍️ Yozish", "✍️ Написать", "✍️ Write"),
    "kicked": ("🚫 Administrator sizni bloklagan.", "🚫 Администратор вас заблокировал.", "🚫 The administrator has blocked you."),
    # statistika
    "stats": ("📊 <b>Statistika</b>\n\n👥 <b>Foydalanuvchilar</b>\nJami {n} · bugun +{new1} · 7 kunda +{new7}\nFaol: bugun {act1} · 7 kunda {act7}\n"
              "🇺🇿 {uz} · 🇷🇺 {ru} · 🇬🇧 {en} · bloklangan {off}\n\n⭐️ <b>Pro va tushum</b>\nPro: {pro} ta\nShu oyda: {sum1}\nJami: {sum}\n\n"
              "🔔 <b>Qidiruvlar</b>\nFaol: {w} (🚆 {train} · 🚌 {bus})\nBugungi signallar: {sig}\n\n⚡️ <b>Bronlar</b>\nJami {b} · to'langan {paid}\n\n"
              "📍 <b>Eng ko'p qidirilgan</b>\n{top}",
              "📊 <b>Статистика</b>\n\n👥 <b>Пользователи</b>\nВсего {n} · сегодня +{new1} · за 7 дней +{new7}\nАктивны: сегодня {act1} · за 7 дней {act7}\n"
              "🇺🇿 {uz} · 🇷🇺 {ru} · 🇬🇧 {en} · заблокированы {off}\n\n⭐️ <b>Pro и доход</b>\nPro: {pro}\nЗа месяц: {sum1}\nВсего: {sum}\n\n"
              "🔔 <b>Поиски</b>\nАктивных: {w} (🚆 {train} · 🚌 {bus})\nСигналов сегодня: {sig}\n\n⚡️ <b>Брони</b>\nВсего {b} · оплачено {paid}\n\n"
              "📍 <b>Чаще всего ищут</b>\n{top}",
              "📊 <b>Statistics</b>\n\n👥 <b>Users</b>\nTotal {n} · today +{new1} · 7 days +{new7}\nActive: today {act1} · 7 days {act7}\n"
              "🇺🇿 {uz} · 🇷🇺 {ru} · 🇬🇧 {en} · blocked {off}\n\n⭐️ <b>Pro and income</b>\nPro: {pro}\nThis month: {sum1}\nTotal: {sum}\n\n"
              "🔔 <b>Searches</b>\nActive: {w} (🚆 {train} · 🚌 {bus})\nAlerts today: {sig}\n\n⚡️ <b>Bookings</b>\nTotal {b} · paid {paid}\n\n"
              "📍 <b>Top routes</b>\n{top}"),
    # baza
    "base": ("💾 <b>Baza</b>\n\n📤 <b>To'liq nusxa</b>: hamma narsa bitta faylda, boshqa serverda shundan tiklanadi.\n📊 <b>Excel</b>: foydalanuvchilar, qidiruvlar, "
             "to'lovlar va bronlar jadvali (pasport ma'lumotisiz).\n📥 <b>Tiklash</b>: oldingi nusxani qaytarish.\n\n⏰ To'liq nusxa har kuni soat 9:00 da shu yerga o'zi "
             "keladi.{note}",
             "💾 <b>База</b>\n\n📤 <b>Полная копия</b>: всё в одном файле, из него бот восстановится на другом сервере.\n📊 <b>Excel</b>: таблицы пользователей, поисков, "
             "платежей и броней (без паспортных данных).\n📥 <b>Восстановить</b>: вернуть прежнюю копию.\n\n⏰ Полная копия сама приходит сюда каждый день в 9:00.{note}",
             "💾 <b>Database</b>\n\n📤 <b>Full copy</b>: everything in one file; the bot is restored from it on another server.\n📊 <b>Excel</b>: tables of users, searches, "
             "payments and bookings (no passport data).\n📥 <b>Restore</b>: bring back an earlier copy.\n\n⏰ The full copy arrives here every day at 9:00.{note}"),
    "base_key": ("\n\n🔑 Yangi serverga o'tganda KALIT qiymatini ham ko'chiring, busiz profillar ochilmaydi.",
                 "\n\n🔑 При переезде перенесите и значение KALIT, без него профили не откроются.",
                 "\n\n🔑 When you move servers, copy the KALIT value too; profiles can't be opened without it."),
    "base_token": ("\n\n🔑 Yangi serverda ham aynan shu bot tokeni bo'lsin: profillar u bilan shifrlangan.",
                   "\n\n🔑 На новом сервере оставьте тот же токен бота: профили зашифрованы им.",
                   "\n\n🔑 Keep the same bot token on the new server: the profiles are encrypted with it."),
    "b_dump": ("📤 To'liq nusxani olish", "📤 Получить полную копию", "📤 Get the full copy"),
    "b_excel": ("📊 Excel jadval", "📊 Таблица Excel", "📊 Excel table"),
    "b_restore": ("📥 Nusxadan tiklash", "📥 Восстановить из копии", "📥 Restore from a copy"),
    "dump": ("💾 <b>Bazaning to'liq nusxasi</b>, {when}\n\n👥 {n} foydalanuvchi (24 soatda +{new}) · ⭐️ {pro} Pro\n🔔 {w} faol qidiruv · 💳 {pay} to'lov\n\nBoshqa serverga "
             "o'tganda: 👑 Admin → 💾 Baza → 📥 Nusxadan tiklash. Faylni begonalarga bermang.",
             "💾 <b>Полная копия базы</b>, {when}\n\n👥 Пользователей: {n} (за сутки +{new}) · ⭐️ Pro: {pro}\n🔔 Активных поисков: {w} · 💳 платежей: {pay}\n\nПри переезде: "
             "👑 Админ → 💾 База → 📥 Восстановить из копии. Никому не передавайте файл.",
             "💾 <b>Full database copy</b>, {when}\n\n👥 {n} users (+{new} in 24 h) · ⭐️ {pro} Pro\n🔔 {w} active searches · 💳 {pay} payments\n\nWhen moving servers: 👑 Admin → "
             "💾 Database → 📥 Restore from a copy. Don't share the file."),
    "excel": ("📊 Foydalanuvchilar, qidiruvlar, to'lovlar va bronlar, {when}", "📊 Пользователи, поиски, платежи и брони, {when}", "📊 Users, searches, payments and bookings, {when}"),
    "restore_ask": ("📥 Baza faylini shu yerga yuboring (<code>chipta_bot_baza_….db</code>).", "📥 Пришлите сюда файл базы (<code>chipta_bot_baza_….db</code>).",
                    "📥 Send the database file here (<code>chipta_bot_baza_….db</code>)."),
    "restore_bad": ("❌ Bu fayl bot bazasi emas yoki buzilgan.", "❌ Этот файл не база бота или повреждён.", "❌ This file is not the bot's database or it is damaged."),
    "restore_sure": ("📥 <b>Fayldagi baza</b>\n👥 {n} foydalanuvchi · 🔔 {w} qidiruv · 💳 {pay} to'lov\n📅 Oxirgi yozuv: {when}\n{keys}\n\n<b>Hozirgi baza shu bilan "
                     "almashtiriladi.</b> Ehtiyot uchun hozirgisining nusxasini avval sizga yuboraman.",
                     "📥 <b>База в файле</b>\n👥 Пользователей: {n} · 🔔 поисков: {w} · 💳 платежей: {pay}\n📅 Последняя запись: {when}\n{keys}\n\n<b>Текущая база будет заменена.</b> "
                     "На всякий случай сначала пришлю вам копию текущей.",
                     "📥 <b>Database in the file</b>\n👥 {n} users · 🔔 {w} searches · 💳 {pay} payments\n📅 Last record: {when}\n{keys}\n\n<b>The current database will be replaced.</b> "
                     "I'll send you a copy of the current one first, just in case."),
    "restore_keys_ok": ("🔑 Yo'lovchi profillari ochiladi", "🔑 Профили пассажиров откроются", "🔑 Passenger profiles can be opened"),
    "restore_keys_bad": ("⚠️ Yo'lovchi profillari boshqa kalit bilan shifrlangan: ular ochilmaydi. Eski KALIT yoki tokenni qo'ying.",
                         "⚠️ Профили пассажиров зашифрованы другим ключом и не откроются. Укажите прежний KALIT или токен.",
                         "⚠️ Passenger profiles are encrypted with another key and won't open. Set the old KALIT or token."),
    "b_restore_ok": ("✅ Ha, almashtirilsin", "✅ Да, заменить", "✅ Yes, replace"),
    "restored": ("✅ Baza tiklandi: {n} foydalanuvchi, {w} faol qidiruv. Bot shu bilan davom etyapti.", "✅ База восстановлена: пользователей {n}, активных поисков {w}. Бот "
                 "продолжает работу.", "✅ Database restored: {n} users, {w} active searches. The bot carries on with it."),
}
