"""Pro tarif, yo'lovchi profillari, talaba bo'limi va avto-bron matnlari (o'zbek, rus, ingliz). i18n.py dagi lug'atga qo'shiladi."""

PRO: dict[str, tuple[str, str, str]] = {
    # --- menyu
    "menu_people": ("👤 Yo'lovchilar", "👤 Пассажиры", "👤 Passengers"),
    "menu_student": ("🎓 Talabalarga 50%", "🎓 Студентам 50%", "🎓 Students 50%"),
    "menu_tariff": ("⭐️ Tarif", "⭐️ Тариф", "⭐️ Plan"),
    # --- joy turi
    "berth_down": ("pastki", "нижняя", "lower"),
    "berth_up": ("yuqori", "верхняя", "upper"),
    "berth_side_down": ("yon pastki", "боковая нижняя", "side lower"),
    "berth_side_up": ("yon yuqori", "боковая верхняя", "side upper"),
    "berths": ("joy: {x}", "полка: {x}", "berth: {x}"),
    "w_berths": ("💺 Joy: {x}", "💺 Полка: {x}", "💺 Berth: {x}"),
    "berth_row": ("👇 Qayerda o'tirasiz?", "👇 Какая полка?", "👇 Which berth?"),
    "f_berths": ("Joyning farqi yo'q", "Полка не важна", "Any berth"),
    "seat_bus": ("{n}-joy", "место {n}", "seat {n}"),
    "seat_train": ("{c}-vagon, {n}-joy", "вагон {c}, место {n}", "car {c}, seat {n}"),
    # --- tarif
    "forever": ("muddatsiz", "бессрочно", "no end date"),
    "till": ("{d}gacha", "до {d}", "until {d}"),
    "plan_basic": ("Oddiy", "Обычный", "Basic"),
    "b_want_pro": ("⭐️ Pro so'rash", "⭐️ Запросить Pro", "⭐️ Request Pro"),
    "pro_asked": ("✅ So'rovingiz administratorga yuborildi.", "✅ Запрос отправлен администратору.",
                  "✅ Your request was sent to the administrator."),
    "pro_wait": ("So'rovingiz administratorda, javobini kuting.", "Запрос уже у администратора, ждите ответа.",
                 "The administrator already has your request, please wait."),
    "pro_req": ("⭐️ <b>Pro so'rovi</b>\n👤 {name}\n\nQancha muddatga ochilsin?", "⭐️ <b>Запрос Pro</b>\n👤 {name}\n\nНа какой срок открыть?",
                "⭐️ <b>Pro request</b>\n👤 {name}\n\nFor how long?"),
    "b_days_n": ("⭐️ {n} kun", "⭐️ {n} дней", "⭐️ {n} days"),
    "b_forever": ("♾ Muddatsiz", "♾ Бессрочно", "♾ No end date"),
    "b_pro_off": ("⭐️ Pro'ni o'chirish", "⭐️ Отключить Pro", "⭐️ Turn Pro off"),
    "pro_given": ("⭐️ <b>Sizga Pro ochildi!</b>\nMuddati: {x}\n\n<b>Boshlash uchun:</b>\n1. «👤 Yo'lovchilar» da chipta kimga kerak bo'lsa, o'shanga "
                  "profil oching.\n2. Profilda «🎫 Shu odamga chipta qidirish» ni bosing.\n\n🚌 Avtobusda joy chiqishi bilan bot uni o'zi band qiladi va "
                  "to'lash tugmasini yuboradi.\n🚆 Poyezdda sahifa havolasi va nusxalanadigan tayyor ma'lumot keladi.",
                  "⭐️ <b>Вам открыт Pro!</b>\nСрок: {x}\n\n<b>С чего начать:</b>\n1. В «👤 Пассажиры» создайте профиль того, кому нужен билет.\n2. В "
                  "профиле нажмите «🎫 Найти билет этому человеку».\n\n🚌 В автобусе бот сам забронирует место, как только оно появится, и пришлёт кнопку "
                  "оплаты.\n🚆 Для поезда придут ссылка на страницу и данные, готовые для копирования.",
                  "⭐️ <b>You now have Pro!</b>\nValid: {x}\n\n<b>To start:</b>\n1. In “👤 Passengers”, create a profile for the person who needs the "
                  "ticket.\n2. In the profile, tap “🎫 Find a ticket for this person”.\n\n🚌 On buses the bot reserves the seat as soon as it appears and "
                  "sends you the payment button.\n🚆 For trains you get the page link and details ready to copy."),
    "pro_denied": ("Administrator hozircha Pro ochmadi.", "Администратор пока не открыл Pro.", "The administrator has not granted Pro for now."),
    "pro_ended": ("⭐️ Pro muddati tugadi. Qidiruvlaringiz davom etyapti, lekin endi bot faqat xabar beradi.",
                  "⭐️ Срок Pro закончился. Ваши поиски продолжаются, но теперь бот только сообщает.",
                  "⭐️ Your Pro plan has ended. Your searches continue, but the bot will only notify you."),
    # --- yo'lovchilar
    "people": ("👤 <b>Yo'lovchilar</b>\nBron shu odamlarning nomiga qilinadi.\n👇 Profilni ochish uchun ismni bosing",
               "👤 <b>Пассажиры</b>\nБронь оформляется на этих людей.\n👇 Нажмите на имя, чтобы открыть профиль",
               "👤 <b>Passengers</b>\nSeats are reserved for these people.\n👇 Tap a name to open the profile"),
    "people_none": ("👤 <b>Yo'lovchilar</b>\nHali profil yo'q. Chipta kimga kerak bo'lsa, o'sha odamning ma'lumotini bir marta kiritib "
                    "qo'ying: joy chiqqanda bot uni o'zi to'ldiradi.",
                    "👤 <b>Пассажиры</b>\nПрофилей пока нет. Один раз введите данные того, кому нужен билет: когда место появится, бот "
                    "заполнит их сам.",
                    "👤 <b>Passengers</b>\nNo profiles yet. Enter the details of the person who needs the ticket once: when a seat appears, "
                    "the bot fills them in by itself."),
    "b_person_new": ("➕ Yo'lovchi qo'shish", "➕ Добавить пассажира", "➕ Add a passenger"),
    "b_leave": ("🚪 Profildan chiqish", "🚪 Выйти из профиля", "🚪 Leave the profile"),
    "b_leave_x": ("🚪 {x} profilidan chiqish", "🚪 Выйти из профиля {x}", "🚪 Leave {x}'s profile"),
    "b_enter": ("✅ Shu profilga kirish", "✅ Войти в этот профиль", "✅ Enter this profile"),
    "inside": ("🟢 Hozir shu profil ichidasiz: yangi qidiruv shu odamga ochiladi.", "🟢 Вы сейчас в этом профиле: новый поиск будет для него.",
               "🟢 You are in this profile: a new search will be for this person."),
    "entered": ("{x} profiliga kirdingiz", "Вы вошли в профиль {x}", "You entered {x}'s profile"),
    "left": ("Profildan chiqdingiz", "Вы вышли из профиля", "You left the profile"),
    "b_find_for": ("🎫 Shu odamga chipta qidirish", "🎫 Найти билет этому человеку", "🎫 Find a ticket for this person"),
    "b_edit": ("✏️ O'zgartirish", "✏️ Изменить", "✏️ Edit"),
    "card": ("👤 <b>{name}</b>\n\n🎂 {birth}, {sex}\n🪪 {kind}: {doc}\n📱 {phone}\n🎓 {student}",
             "👤 <b>{name}</b>\n\n🎂 {birth}, {sex}\n🪪 {kind}: {doc}\n📱 {phone}\n🎓 {student}",
             "👤 <b>{name}</b>\n\n🎂 {birth}, {sex}\n🪪 {kind}: {doc}\n📱 {phone}\n🎓 {student}"),
    "male": ("erkak", "мужчина", "male"),
    "female": ("ayol", "женщина", "female"),
    "pass": ("Pasport", "Паспорт", "Passport"),
    "id": ("ID-karta", "ID-карта", "ID card"),
    "stud_yes": ("talaba, JSHSHIR {x}", "студент, ПИНФЛ {x}", "student, PINFL {x}"),
    "stud_no": ("talaba chegirmasi yo'q", "без студенческой скидки", "no student discount"),
    "p_limit": ("Ko'pi bilan {n} ta profil bo'lishi mumkin. Avval keraksizini o'chiring.",
                "Можно не больше {n} профилей. Сначала удалите лишний.", "You can have up to {n} profiles. Delete one first."),
    "p_deleted": ("🗑 Profil o'chirildi, ma'lumoti bazadan ham o'chdi.", "🗑 Профиль удалён, данные стёрты и из базы.",
                  "🗑 Profile deleted, its data is erased from the database too."),
    "p_gone": ("Bu profil o'chirilgan", "Этот профиль удалён", "This profile was deleted"),
    "p_what": ("✏️ <b>{name}</b>\nNimasini o'zgartirasiz?", "✏️ <b>{name}</b>\nЧто изменить?", "✏️ <b>{name}</b>\nWhat do you want to change?"),
    # profil ochish
    "pw_new": ("👤 <b>Yangi yo'lovchi</b> ({i}/{n})", "👤 <b>Новый пассажир</b> ({i}/{n})", "👤 <b>New passenger</b> ({i}/{n})"),
    "p_consent": ("🔒 Ma'lumot shifrlab saqlanadi va faqat bron paytida chipta saytiga yuboriladi. Avtobus chiptasi botning umumiy hisobidan olinadi, "
                  "shuning uchun uni administrator ham ko'ra oladi. Profilni istalgan payt o'chirasiz. Boshqa odamning ma'lumotini faqat uning roziligi "
                  "bilan kiriting.",
                  "🔒 Данные хранятся в зашифрованном виде и отправляются только на сайт билетов при бронировании. Автобусный билет оформляется с общего "
                  "аккаунта бота, поэтому его видит и администратор. Удалить профиль можно в любой момент. Данные другого человека вводите только с его "
                  "согласия.",
                  "🔒 The data is stored encrypted and is sent only to the ticket site when booking. A bus ticket is issued from the bot's shared account, "
                  "so the administrator can see it too. You can delete the profile at any time. Enter another person's details only with their consent."),
    "pl_last": ("Familiya", "Фамилия", "Surname"),
    "pl_first": ("Ism", "Имя", "First name"),
    "pl_mid": ("Sharif", "Отчество", "Patronymic"),
    "pl_birth": ("Tug'ilgan sana", "Дата рождения", "Date of birth"),
    "pl_sex": ("Jins", "Пол", "Sex"),
    "pl_kind": ("Hujjat", "Документ", "Document"),
    "pl_doc": ("Raqami", "Номер", "Number"),
    "pl_phone": ("Telefon", "Телефон", "Phone"),
    "pl_student": ("Talaba", "Студент", "Student"),
    "pl_pinfl": ("JSHSHIR", "ПИНФЛ", "PINFL"),
    "pq_last": ("<b>Familiyasini</b> yozing, pasportdagidek lotin harflarida.\nMasalan: <code>KARIMOV</code>",
                "Напишите <b>фамилию</b> латиницей, как в паспорте.\nНапример: <code>KARIMOV</code>",
                "Type the <b>surname</b> in Latin letters, as in the passport.\nExample: <code>KARIMOV</code>"),
    "pq_first": ("<b>Ismini</b> yozing, pasportdagidek.\nMasalan: <code>AZIZ</code>", "Напишите <b>имя</b>, как в паспорте.\nНапример: <code>AZIZ</code>",
                 "Type the <b>first name</b> as in the passport.\nExample: <code>AZIZ</code>"),
    "pq_mid": ("<b>Sharifini</b> yozing.\nMasalan: <code>ANVAR O'G'LI</code>", "Напишите <b>отчество</b>.\nНапример: <code>ANVAROVICH</code>",
               "Type the <b>patronymic</b>.\nExample: <code>ANVAROVICH</code>"),
    "pq_birth": ("<b>Tug'ilgan sanasini</b> yozing.\nMasalan: <code>15.06.1999</code>", "Напишите <b>дату рождения</b>.\nНапример: <code>15.06.1999</code>",
                 "Type the <b>date of birth</b>.\nExample: <code>15.06.1999</code>"),
    "pq_sex": ("<b>Jinsini</b> tanlang.", "Выберите <b>пол</b>.", "Choose the <b>sex</b>."),
    "pq_kind": ("<b>Qaysi hujjat</b> bilan boradi?", "По какому <b>документу</b> поедет?", "Which <b>document</b> will they travel with?"),
    "pq_doc": ("<b>Seriya va raqamini</b> yozing.\nMasalan: <code>AB1234567</code>", "Напишите <b>серию и номер</b>.\nНапример: <code>AB1234567</code>",
               "Type the <b>series and number</b>.\nExample: <code>AB1234567</code>"),
    "pq_phone": ("<b>Telefon raqamini</b> yozing.\nMasalan: <code>90 123 45 67</code>", "Напишите <b>номер телефона</b>.\nНапример: <code>90 123 45 67</code>",
                 "Type the <b>phone number</b>.\nExample: <code>90 123 45 67</code>"),
    "pq_student": ("🎓 <b>Talabami?</b>\nPoyezdda talabalarga 50% chegirma bor, buning uchun JSHSHIR kerak bo'ladi.",
                   "🎓 <b>Это студент?</b>\nВ поездах для студентов скидка 50%, для неё нужен ПИНФЛ.",
                   "🎓 <b>Is this a student?</b>\nTrains have a 50% student discount; it needs the PINFL."),
    "pq_pinfl": ("<b>JSHSHIR</b> ni yozing: pasport yoki ID-kartadagi 14 ta raqam.", "Напишите <b>ПИНФЛ</b>: 14 цифр из паспорта или ID-карты.",
                 "Type the <b>PINFL</b>: the 14 digits from the passport or ID card."),
    "b_male": ("👨 Erkak", "👨 Мужчина", "👨 Male"),
    "b_female": ("👩 Ayol", "👩 Женщина", "👩 Female"),
    "b_passport": ("📘 Biometrik pasport", "📘 Биометрический паспорт", "📘 Biometric passport"),
    "b_idcard": ("🪪 ID-karta", "🪪 ID-карта", "🪪 ID card"),
    "b_no_mid": ("Sharifi yo'q", "Отчества нет", "No patronymic"),
    "b_stud_yes": ("🎓 Ha, talaba", "🎓 Да, студент", "🎓 Yes, a student"),
    "b_stud_no": ("Yo'q", "Нет", "No"),
    "p_check": ("🔎 <b>Tekshiring:</b> hammasi hujjatdagidek bo'lishi shart. Bitta harf xato bo'lsa ham, chipta bilan qo'yishmasligi mumkin.",
                "🔎 <b>Проверьте:</b> всё должно быть точно как в документе. Из-за одной ошибки могут не пустить в поезд или автобус.",
                "🔎 <b>Check it:</b> everything must match the document exactly. One wrong letter can stop the person from boarding."),
    "p_saved": ("✅ {x} saqlandi.", "✅ {x}: сохранено.", "✅ {x} saved."),
    "pe_latin": ("Lotin harflarida yozing, pasportdagidek.", "Напишите латиницей, как в паспорте.", "Use Latin letters, as in the passport."),
    "pe_name": ("Faqat harflar bo'lsin, kamida 2 ta. Qayta yozing.", "Только буквы, минимум 2. Напишите ещё раз.",
                "Letters only, at least 2. Type it again."),
    "pe_birth": ("Sanani tushunmadim. Shunday yozing: 15.06.1999", "Не понял дату. Напишите так: 15.06.1999", "I didn't get the date. Type it like 15.06.1999"),
    "pe_child": ("{n} yoshdan kichik bolaning chiptasi boshqa tartibda olinadi, uni saytda o'zingiz oling.",
                 "Билет ребёнку младше {n} лет оформляется иначе, возьмите его на сайте сами.",
                 "A ticket for a child under {n} is issued differently, please get it on the site yourself."),
    "pe_doc": ("Raqam 2 ta harf va 7 ta raqamdan iborat bo'lishi kerak, masalan AB1234567.", "Номер: 2 буквы и 7 цифр, например AB1234567.",
               "The number has 2 letters and 7 digits, e.g. AB1234567."),
    "pe_phone": ("Telefon raqami noto'g'ri. Masalan: 90 123 45 67", "Неверный номер телефона. Например: 90 123 45 67",
                 "That phone number is not right. Example: 90 123 45 67"),
    "pe_pinfl": ("JSHSHIR 14 ta raqamdan iborat. Qayta yozing.", "ПИНФЛ состоит из 14 цифр. Напишите ещё раз.", "The PINFL has 14 digits. Type it again."),
    "pe_pinfl_fit": ("Bu JSHSHIR tug'ilgan sana yoki jinsga mos kelmayapti. Raqamlarni solishtiring. To'g'ri bo'lsa, xuddi shuni yana bir "
                     "marta yuboring.",
                     "Этот ПИНФЛ не совпадает с датой рождения или полом. Сверьте цифры. Если всё верно, отправьте его ещё раз.",
                     "This PINFL does not match the date of birth or sex. Check the digits. If it is right, send it once more."),
    # --- talabalar
    "student": ("🎓 <b>Talabalarga poyezd chiptasi 50% chegirma bilan</b>\n\n"
                "📅 2026-yil 18-dekabrdan 2027-yil 21-yanvargacha\n🏠 O'qish joyidan uyga borish va qaytish uchun\n"
                "🪪 Hujjat nusxasi shart emas, JSHSHIR yetarli\n🚫 SV va lyuks vagonlarga berilmaydi\n\n"
                "Chegirma chipta narxiga beriladi, yig'imlar to'liq qoladi: masalan, Toshkent → Boysun plaskart 202 920 o'rniga 99 120 so'm.",
                "🎓 <b>Билеты на поезд для студентов со скидкой 50%</b>\n\n"
                "📅 С 18 декабря 2026 до 21 января 2027 года\n🏠 Для поездки с места учёбы домой и обратно\n"
                "🪪 Копии документов не нужны, достаточно ПИНФЛ\n🚫 Не действует в вагонах СВ и люкс\n\n"
                "Скидка даётся на сам билет, сборы остаются полными: например, Ташкент → Байсун, плацкарт 99 120 сум вместо 202 920.",
                "🎓 <b>50% off train tickets for students</b>\n\n"
                "📅 18 December 2026 to 21 January 2027\n🏠 For travel from the place of study home and back\n"
                "🪪 No document copies needed, the PINFL is enough\n🚫 Not valid in SV and luxury cars\n\n"
                "The discount applies to the fare, fees stay full: e.g. Tashkent → Baysun platzkart is 99,120 instead of 202,920 UZS."),
    "student_over": ("🎓 <b>Talabalar chegirmasi</b>\n\nOxirgi e'lon qilingan chegirma 2027-yil 21-yanvarda tugagan. Yangisi boshlansa, saytning yo'lovchi "
                     "shaklida «Men talabaman» belgisi chiqadi: JSHSHIR ni o'sha yerga yozasiz.",
                     "🎓 <b>Студенческая скидка</b>\n\nПоследняя объявленная скидка закончилась 21 января 2027 года. Если начнётся новая, в форме "
                     "пассажира на сайте появится отметка «Я студент»: ПИНФЛ вводится там.",
                     "🎓 <b>Student discount</b>\n\nThe last announced discount ended on 21 January 2027. If a new one starts, the site's passenger form "
                     "shows “I am a student”: enter the PINFL there."),
    "student_how": ("\n\n<b>Saytda o'zingiz olsangiz:</b> yo'lovchi ma'lumotini to'ldirgach, «Men talabaman» ni belgilab, JSHSHIR ni yozing.",
                    "\n\n<b>Если берёте сами на сайте:</b> заполните данные пассажира, отметьте «Я студент» и введите ПИНФЛ.",
                    "\n\n<b>If you buy on the site yourself:</b> fill in the passenger details, tick “I am a student” and enter the PINFL."),
    "student_pro": ("\n\n👇 Profilga JSHSHIR ni yozib qo'ying: joy chiqqanda u nusxalanadigan ma'lumot ichida tayyor turadi. Saytda «Men talabaman» ni "
                    "belgilab, shuni qo'yasiz.",
                    "\n\n👇 Впишите ПИНФЛ в профиль: когда появится место, он будет среди данных для копирования. На сайте отметьте «Я студент» и вставьте "
                    "его.",
                    "\n\n👇 Put the PINFL in the profile: when a seat appears, it is among the details ready to copy. On the site, tick “I am a student” "
                    "and paste it."),
    "b_student_new": ("➕ Talaba qo'shish", "➕ Добавить студента", "➕ Add a student"),
    "b_student_set": ("🎓 {x}: JSHSHIR qo'shish", "🎓 {x}: добавить ПИНФЛ", "🎓 {x}: add the PINFL"),
    "b_student_ok": ("✅ {x}: tayyor", "✅ {x}: готово", "✅ {x}: ready"),
    # --- qidiruvda yo'lovchi tanlash
    "q_who": ("<b>Kimga bron qilay?</b>\n👇 Yo'lovchini belgilang: avtobusda joy chiqishi bilan uning nomiga band qilaman. Bir nechta odam bo'lsa, har "
              "biriga alohida joy band qilinadi.",
              "<b>На кого бронировать?</b>\n👇 Отметьте пассажира: как только появится место в автобусе, забронирую на него. Если людей несколько, каждому "
              "бронируется отдельное место.",
              "<b>Who should I book for?</b>\n👇 Pick the passenger: as soon as a bus seat appears, I'll reserve it for them. For several people, each "
              "gets a separate seat."),
    "no_desk": ("\n\nℹ️ Avto-bron hali ulanmagan ({x}), hozircha faqat xabar beraman.",
                "\n\nℹ️ Автобронь пока не подключена ({x}), буду только сообщать.",
                "\n\nℹ️ Auto-booking is not set up yet ({x}), so for now I'll only notify you."),
    "no_rail": ("\n\n🚆 Poyezdda joyni o'zingiz band qilasiz: signal bilan aynan o'sha poyezd sahifasi va nusxalanadigan tayyor ma'lumot keladi.",
                "\n\n🚆 В поезде место бронируете вы сами: вместе с сигналом придут страница этого поезда и данные, готовые для копирования.",
                "\n\n🚆 On trains you reserve the seat yourself: the alert brings that exact train's page and details ready to copy."),
    "b_only_tell": ("🔔 Bron kerak emas, faqat xabar", "🔔 Без брони, только сообщать", "🔔 No booking, just notify"),
    "auto_for": ("⚡️ Avto-bron: <b>{x}</b>", "⚡️ Автобронь: <b>{x}</b>", "⚡️ Auto-booking: <b>{x}</b>"),
    "tell_auto": ("⚡️ Yangi joy chiqsa, darhol {x} nomiga band qilaman.", "⚡️ Появится место, сразу забронирую на {x}.",
                  "⚡️ As soon as a new seat appears, I'll reserve it for {x}."),
    "tell_now": (" Yuqoridagi joylardan birini hozir band qilish uchun «⚡️ Bron qilish» ni bosing.",
                 " Чтобы забронировать одно из мест выше прямо сейчас, нажмите «⚡️ Забронировать».",
                 " To reserve one of the seats above right now, tap “⚡️ Book”."),
    "tell_hand": ("\n🚆 Poyezdda joyni o'zingiz band qilasiz: havola va tayyor ma'lumotni yuboraman.",
                  "\n🚆 В поезде место бронируете сами: пришлю ссылку и готовые данные.",
                  "\n🚆 On trains you reserve the seat yourself: I'll send the link and ready details."),
    "tell_list": ("\n\n💡 Poyezdda ulgurish uchun yo'lovchini <a href=\"https://eticket.uzrailpass.uz/uz/cabinet/new-passenger\">saytga oldindan qo'shib "
                  "qo'ying</a>: joy chiqqanda uni ro'yxatdan tanlaysiz, yozib o'tirmaysiz.",
                  "\n\n💡 Чтобы успеть на поезд, <a href=\"https://eticket.uzrailpass.uz/ru/cabinet/new-passenger\">добавьте пассажира на сайт "
                  "заранее</a>: когда появится место, выберете его из списка, вводить ничего не придётся.",
                  "\n\n💡 To be quick on trains, <a href=\"https://eticket.uzrailpass.uz/en/cabinet/new-passenger\">add the passenger to the site in "
                  "advance</a>: when a seat appears, you pick them from the list instead of typing."),
    "tell_ready": ("\n\n💡 Poyezdda ulgurish uchun «🚆 Saytga oldindan qo'shish» ni bosing: joy chiqqanda hech narsa yozib o'tirmaysiz.",
                   "\n\n💡 Чтобы успеть на поезд, нажмите «🚆 Добавить на сайт заранее»: когда появится место, вводить ничего не придётся.",
                   "\n\n💡 To be quick on trains, tap “🚆 Add to the site in advance”: there will be nothing to type when a seat appears."),
    # --- bron
    "b_auto_on": ("👤 Avto-bron: {x}", "👤 Автобронь: {x}", "👤 Auto-booking: {x}"),
    "b_auto_off": ("👤 Avto-bronni yoqish", "👤 Включить автобронь", "👤 Turn on auto-booking"),
    "copy_who": ("👤 <b>Kimning ma'lumoti kerak?</b>", "👤 <b>Чьи данные нужны?</b>", "👤 <b>Whose details do you need?</b>"),
    "copy_wipe": ("\n\n🔒 Bu xabar {n} daqiqadan keyin o'zi o'chadi.",
                  "\n\n🔒 Это сообщение само удалится через {n} минут.",
                  "\n\n🔒 This message deletes itself in {n} minutes."),
    "copy_student": ("\n\n🎓 Chegirma uchun saytda «Men talabaman» ni belgilab, JSHSHIR ni yozing.",
                     "\n\n🎓 Для скидки отметьте на сайте «Я студент» и введите ПИНФЛ.",
                     "\n\n🎓 For the discount, tick “I am a student” on the site and enter the PINFL."),
    "copy": ("📋 <b>Bosing, nusxalanadi</b>\n\n{lines}\n\n💡 Bu odamni saytga oldindan qo'shgan bo'lsangiz, uni «saqlangan yo'lovchilar» dan tanlang: shakl "
             "o'zi to'ladi.",
             "📋 <b>Нажмите, чтобы скопировать</b>\n\n{lines}\n\n💡 Если этот человек уже добавлен на сайт, выберите его в «добавить из списка»: форма "
             "заполнится сама.",
             "📋 <b>Tap to copy</b>\n\n{lines}\n\n💡 If you've already added this person to the site, pick them in “add from list”: the form fills itself "
             "in."),
    "b_copy": ("📋 Yo'lovchi ma'lumoti", "📋 Данные пассажира", "📋 Passenger details"),
    "site_id": ("Shaxsni tasdiqlovchi hujjat (UZ)", "Удостоверение личности (РУз)", "ID card (UZ)"),
    "site_pass": ("O'zbekiston passporti", "Паспорт Узбекистана", "Passport of Uzbekistan"),
    "ready_tip": ("\n\n🚆 Poyezd uchun «Saytga oldindan qo'shish» ni ham bosing: joy chiqqanda hech narsa yozib o'tirmaysiz.",
                  "\n\n🚆 Для поезда нажмите ещё «Добавить на сайт заранее»: когда появится место, вводить ничего не придётся.",
                  "\n\n🚆 For trains, tap “Add to the site in advance” too: there will be nothing to type when a seat appears."),
    "ready_student": ("\n\n🎓 JSHSHIR ni sayt eslab qolmaydi: joy chiqqanda uni «📋 Yo'lovchi ma'lumoti» dan nusxalaysiz.",
                      "\n\n🎓 ПИНФЛ сайт не запоминает: когда появится место, скопируете его из «📋 Данные пассажира».",
                      "\n\n🎓 The site doesn't remember the PINFL: when a seat appears, copy it from “📋 Passenger details”."),
    "ready": ("🚆 <b>Saytga bir marta qo'shib qo'ying</b>\n\nShunda poyezdda joy chiqqanda hech narsa yozmaysiz: bu odamni ro'yxatdan tanlaysiz, shaklni "
              "sayt o'zi to'ldiradi.\n\n1. «🌐 Saytni ochish» ni bosib, o'z hisobingiz bilan kiring: «Yangi yo'lovchi qo'shish» sahifasi ochiladi.\n\n2. "
              "Qiymatlarni bosib nusxalang va saytga qo'ying:\n{a}\nJins: <b>{sex}</b>\nTug'ilgan sana: <code>{birth}</code>\nHujjat turi: <b>{kind}</b>\n"
              "Hujjat raqami: <code>{doc}</code>\n\n3. «Saqlash» ni bosing.",
              "🚆 <b>Добавьте на сайт один раз</b>\n\nТогда, когда в поезде появится место, вводить ничего не придётся: выберете этого человека из списка, "
              "и сайт сам заполнит форму.\n\n1. Нажмите «🌐 Открыть сайт» и войдите в свой аккаунт: откроется страница «Добавить нового пассажира».\n\n2. "
              "Нажимайте на значения, чтобы скопировать, и вставляйте на сайт:\n{a}\nПол: <b>{sex}</b>\nДата рождения: <code>{birth}</code>\nТип "
              "документа: <b>{kind}</b>\nНомер документа: <code>{doc}</code>\n\n3. Нажмите «Сохранить».",
              "🚆 <b>Add this person to the site once</b>\n\nThen there is nothing to type when a train seat appears: you pick the person from the list "
              "and the site fills in the form itself.\n\n1. Tap “🌐 Open the site” and sign in to your own account: the “Add a new passenger” page "
              "opens.\n\n2. Tap the values to copy them and paste them on the site:\n{a}\nGender: <b>{sex}</b>\nDate of birth: <code>{birth}</code>\n"
              "Document type: <b>{kind}</b>\nDocument number: <code>{doc}</code>\n\n3. Tap “Save”."),
    "b_site": ("🌐 Saytni ochish", "🌐 Открыть сайт", "🌐 Open the site"),
    "b_ready": ("🚆 Saytga oldindan qo'shish", "🚆 Добавить на сайт заранее", "🚆 Add to the site in advance"),
    "book_desk": ("Avto-bron hali ulanmagan: administrator bron hisobini ulashi kerak. Joy chiqsa, baribir yozaman.",
                  "Автобронь ещё не подключена: администратор должен подключить аккаунт. О местах всё равно напишу.",
                  "Auto-booking is not set up yet: the administrator has to connect an account. I'll still message you about seats."),
    "book_desk_own": ("Bron hisobi ulanmagan. Ulash: 👑 Admin → 🔐 Bron hisoblari.",
                      "Аккаунт для брони не подключён. Подключить: 👑 Админ → 🔐 Аккаунты брони.",
                      "The booking account is not connected. Connect it: 👑 Admin → 🔐 Booking accounts."),
    "book_wasted": ("Oxirgi bir kunda band qilingan bir nechta joy to'lanmay qoldi, shuning uchun avto-bron vaqtincha yopildi. Joy chiqsa, baribir "
                    "yozaman.",
                    "За последние сутки несколько броней остались неоплаченными, поэтому автобронь временно закрыта. О местах всё равно напишу.",
                    "Several reservations were left unpaid in the last day, so auto-booking is closed for a while. I'll still message you about seats."),
    "b_book": ("⚡️ Bron qilish", "⚡️ Забронировать", "⚡️ Book"),
    "book_pick": ("⚡️ <b>Qaysi reysga band qilay?</b>", "⚡️ <b>Какой рейс забронировать?</b>", "⚡️ <b>Which trip should I book?</b>"),
    "book_who": ("👤 <b>Kimning nomiga band qilay?</b>\n{x}", "👤 <b>На кого забронировать?</b>\n{x}", "👤 <b>Who should I book it for?</b>\n{x}"),
    "book_none": ("Hozir band qilsa bo'ladigan joy yo'q. Chiqsa, darhol yozaman.", "Сейчас мест для брони нет. Появятся, сразу напишу.",
                  "There is nothing to book right now. I'll message you as soon as there is."),
    "book_busy": ("Shu qidiruv bo'yicha bron allaqachon ketyapti", "По этому поиску бронь уже оформляется", "A booking for this search is already in progress"),
    "book_queue": ("Sayt bitta hisobda bir vaqtda bitta to'lanmagan bronga ruxsat beradi, hozir boshqa bron to'lovni kutyapti. Joyni saytdan o'zingiz "
                   "oling yoki soat {t} dan keyin yana bosing.",
                   "Сайт разрешает на аккаунте одну неоплаченную бронь, сейчас оплаты ждёт другая. Возьмите место на сайте сами или нажмите ещё раз после "
                   "{t}.",
                   "The site allows one unpaid reservation per account, and another one is waiting for payment. Take the seat on the site yourself or tap "
                   "again after {t}."),
    "book_closed": ("Avto-bron hozir ishlamayapti: {x}", "Автобронь сейчас не работает: {x}", "Auto-booking is not working right now: {x}"),
    "book_start": ("⚡️ <b>{who}</b> nomiga band qilyapman, 1–2 daqiqada natijasini yozaman.\n{x}",
                   "⚡️ Бронирую на <b>{who}</b>, через 1–2 минуты напишу результат.\n{x}",
                   "⚡️ Booking for <b>{who}</b>, I'll write the result in 1–2 minutes.\n{x}"),
    "a_booking": ("⚡️ <b>{x}</b> nomiga band qilyapman, 1–2 daqiqada natijasini yozaman. Kutmasdan o'zingiz ham olishingiz mumkin.",
                  "⚡️ Бронирую на <b>{x}</b>, через 1–2 минуты напишу результат. Можете не ждать и взять место сами.",
                  "⚡️ Booking for <b>{x}</b>, I'll write the result in 1–2 minutes. You can also take the seat yourself without waiting."),
    "a_queue": ("⏳ <b>Avto-bron hozir band.</b> Sayt bitta hisobda bir vaqtda faqat bitta to'lanmagan bronga ruxsat beradi, hozir boshqa bron to'lovni "
                "kutyapti. Kutmasdan joyni pastdagi tugma bilan o'zingiz oling. Hisob ko'pi bilan soat <b>{t}</b> da bo'shaydi: joy tursa, o'sha zahoti "
                "o'zim band qilaman.",
                "⏳ <b>Автобронь сейчас занята.</b> Сайт разрешает на одном аккаунте только одну неоплаченную бронь, сейчас оплаты ждёт другая. Не ждите, "
                "возьмите место сами кнопкой ниже. Аккаунт освободится не позже <b>{t}</b>: если место ещё будет, сразу забронирую сам.",
                "⏳ <b>Auto-booking is busy right now.</b> The site allows only one unpaid reservation per account, and another one is waiting for "
                "payment. Don't wait, take the seat yourself with the button below. The account is free by <b>{t}</b> at the latest: if the seat is still "
                "there, I'll reserve it right away."),
    "a_queue_own": ("⏳ <b>Avval oldingi joyingizni to'lang.</b> Sayt bitta hisobda bir vaqtda faqat bitta to'lanmagan bronga ruxsat beradi. "
                    "To'laganingizdan keyin bu joy tursa, uni ham darrov band qilaman. Kutmasdan pastdagi tugma bilan o'zingiz olsangiz ham bo'ladi.",
                    "⏳ <b>Сначала оплатите предыдущее место.</b> Сайт разрешает на одном аккаунте только одну неоплаченную бронь. Если после оплаты это "
                    "место ещё будет, сразу забронирую и его. Можно не ждать и взять его самому кнопкой ниже.",
                    "⏳ <b>Pay for the previous seat first.</b> The site allows only one unpaid reservation per account. If this seat is still there after "
                    "you pay, I'll reserve it right away too. You can also take it yourself now with the button below."),
    "booked": ("✅ <b>JOY BAND QILINDI!</b>\n{title}\n💺 <b>{seat}</b>\n👤 {who}\n💰 {sum}\n\n⏰ To'lash uchun <b>{n} daqiqa</b> bor, soat <b>{t}</b> "
               "gacha. To'lanmasa, joy o'zi bo'shaydi.",
               "✅ <b>МЕСТО ЗАБРОНИРОВАНО!</b>\n{title}\n💺 <b>{seat}</b>\n👤 {who}\n💰 {sum}\n\n⏰ На оплату есть <b>{n} мин.</b>, до <b>{t}</b>. Без "
               "оплаты бронь снимется сама.",
               "✅ <b>SEAT RESERVED!</b>\n{title}\n💺 <b>{seat}</b>\n👤 {who}\n💰 {sum}\n\n⏰ You have <b>{n} min</b> to pay, until <b>{t}</b>. Unpaid "
               "reservations are released automatically."),
    "with_discount": ("\n🎓 Talaba chegirmasi qo'llandi.", "\n🎓 Студенческая скидка применена.", "\n🎓 Student discount applied."),
    "no_discount": ("\n⚠️ Talaba chegirmasi tasdiqlanmadi ({x}). Joy to'liq narxda band qilindi.",
                    "\n⚠️ Студенческая скидка не подтвердилась ({x}). Место забронировано по полной цене.",
                    "\n⚠️ The student discount was not confirmed ({x}). The seat is reserved at full price."),
    "b_pay": ("💳 To'lash", "💳 Оплатить", "💳 Pay"),
    "b_page": ("🔄 To'lov sahifasini so'rash", "🔄 Запросить страницу оплаты", "🔄 Request the payment page"),
    "b_fail": ("🔁 Kartam o'tmadi", "🔁 Карта не прошла", "🔁 My card didn't work"),
    "b_foreign": ("💳 Visa / Mastercard uchun sahifa", "💳 Страница для Visa / Mastercard", "💳 Page for Visa / Mastercard"),
    "b_again": ("🔁 Boshqa bank sahifasi", "🔁 Страница другого банка", "🔁 Another bank's page"),
    "b_local": ("💳 Uzcard / Humo uchun sahifa", "💳 Страница для Uzcard / Humo", "💳 Page for Uzcard / Humo"),
    "b_paid": ("✅ To'ladim", "✅ Оплачено", "✅ I paid"),
    "b_drop_no": ("↩️ Yo'q, joy qolsin", "↩️ Нет, оставить место", "↩️ No, keep the seat"),
    "b_drop_yes": ("✖️ Ha, bekor qilinsin", "✖️ Да, отменить", "✖️ Yes, cancel it"),
    "b_drop": ("✖️ Bekor qilish", "✖️ Отменить", "✖️ Cancel"),
    "pay_soon": ("\n\n⏳ To'lash tugmasini tayyorlayapman, odatda yarim daqiqa ketadi.",
                 "\n\n⏳ Готовлю кнопку оплаты, обычно это полминуты.",
                 "\n\n⏳ Preparing the payment button, it usually takes half a minute."),
    "pay_bus": ("\n\n👇 «💳 To'lash» ni bosing: saytning to'lov sahifasi ochiladi, kartangizni o'sha yerda o'zingiz kiritasiz. To'lab bo'lgach, shu yerga "
                "qaytib «✅ To'ladim» ni bosing.",
                "\n\n👇 Нажмите «💳 Оплатить»: откроется страница оплаты сайта, карту вы вводите там сами. После оплаты вернитесь сюда и нажмите «✅ "
                "Оплачено».",
                "\n\n👇 Tap “💳 Pay”: the site's payment page opens and you enter your card there yourself. After paying, come back here and tap “✅ I paid”."),
    "pay_how": ("\n\n👇 «💳 To'lash» ni bosing: Hamkorbank sahifasi ochiladi. Kartangiz raqami va muddatini o'zingiz yozing, «Оплатить» ni bosing va SMS "
                "kodni kiriting.\n\nTo'lab bo'lgach, shu yerga qaytib «✅ To'ladim» ni bosing: chiptani yuboraman. Sayt email va parol so'rasa, yozmang: "
                "kerak emas.\n\n<i>Bank sahifasida «Закрыть» ni bosmang: joy bo'shab ketadi. To'lash bilan saytning <a href=\"{u}\">ommaviy oferta</a> va "
                "tashish shartlarini qabul qilasiz.</i>",
                "\n\n👇 Нажмите «💳 Оплатить»: откроется страница Хамкорбанка. Введите там номер и срок своей карты, нажмите «Оплатить» и введите код из "
                "SMS.\n\nПосле оплаты вернитесь сюда и нажмите «✅ Оплачено»: пришлю билет. Если сайт попросит email и пароль, ничего не вводите: это не "
                "нужно.\n\n<i>Не нажимайте «Закрыть» на странице банка: бронь снимется. Оплачивая, вы принимаете <a href=\"{u}\">публичную оферту</a> и "
                "условия перевозки сайта.</i>",
                "\n\n👇 Tap “💳 Pay”: Hamkorbank's page opens. Enter your card number and expiry date there yourself, tap “Оплатить” (Pay) and type the SMS "
                "code.\n\nAfter paying, come back here and tap “✅ I paid”: I'll send the ticket. If the site asks for an email and password, don't type "
                "anything: it's not needed.\n\n<i>Don't tap “Закрыть” (Close) on the bank's page: the seat will be released. By paying you accept the "
                "site's <a href=\"{u}\">public offer</a> and carriage terms.</i>"),
    "pay_foreign": ("\n\n👇 Sayt hozir faqat <b>Visa va Mastercard</b> uchun sahifa berdi. Kartangiz shunday bo'lsa, «💳 To'lash» ni bosing. Uzcard yoki "
                    "Humo bo'lsa, «🔁 Kartam o'tmadi» ni bosing: uning sahifasini qayta so'rayman.\n\nTo'lab bo'lgach, shu yerga qaytib «✅ To'ladim» ni "
                    "bosing: chiptani yuboraman.\n\n<i>To'lash bilan saytning <a href=\"{u}\">ommaviy oferta</a> va tashish shartlarini qabul qilasiz.</i>",
                    "\n\n👇 Сайт сейчас дал страницу только для <b>Visa и Mastercard</b>. Если карта такая, нажмите «💳 Оплатить». Если Uzcard или Humo, "
                    "нажмите «🔁 Карта не прошла»: запрошу страницу ещё раз.\n\nПосле оплаты вернитесь сюда и нажмите «✅ Оплачено»: пришлю билет.\n\n"
                    "<i>Оплачивая, вы принимаете <a href=\"{u}\">публичную оферту</a> и условия перевозки сайта.</i>",
                    "\n\n👇 Right now the site only gave a page for <b>Visa and Mastercard</b>. If you have such a card, tap “💳 Pay”. For Uzcard or Humo "
                    "tap “🔁 My card didn't work”: I'll request that page again.\n\nAfter paying, come back here and tap “✅ I paid”: I'll send the "
                    "ticket.\n\n<i>By paying you accept the site's <a href=\"{u}\">public offer</a> and carriage terms.</i>"),
    "pay_none": ("\n\n👇 Sayt to'lov sahifasini hozir bermadi. Joy sizda turibdi: «🔄 To'lov sahifasini so'rash» ni bosing.",
                 "\n\n👇 Сайт сейчас не дал страницу оплаты. Место за вами: нажмите «🔄 Запросить страницу оплаты».",
                 "\n\n👇 The site did not give a payment page right now. The seat is still yours: tap “🔄 Request the payment page”."),
    "paid_check": ("⏳ To'lovni saytdan tekshiryapman, bir daqiqacha kuting...",
                   "⏳ Проверяю оплату на сайте, подождите около минуты...",
                   "⏳ Checking the payment on the site, please wait about a minute..."),
    "page_open": ("⏳ To'lov sahifasini so'rayapman, bir daqiqacha kuting...",
                  "⏳ Запрашиваю страницу оплаты, подождите около минуты...",
                  "⏳ Requesting the payment page, please wait about a minute..."),
    "page_local": ("✅ <b>Uzcard va Humo</b> uchun sahifa tayyor. Soat <b>{t}</b> gacha to'lang, keyin «✅ To'ladim» ni bosing.",
                   "✅ Страница для <b>Uzcard и Humo</b> готова. Оплатите до <b>{t}</b>, затем нажмите «✅ Оплачено».",
                   "✅ The page for <b>Uzcard and Humo</b> is ready. Pay by <b>{t}</b>, then tap “✅ I paid”."),
    "page_foreign": ("✅ <b>Visa va Mastercard</b> uchun sahifa tayyor, yakuniy narx o'sha yerda yoziladi. Soat <b>{t}</b> gacha to'lang, keyin «✅ "
                     "To'ladim» ni bosing. Oldingi sahifada endi to'lamang.",
                     "✅ Страница для <b>Visa и Mastercard</b> готова, итоговая цена указана там. Оплатите до <b>{t}</b>, затем нажмите «✅ Оплачено». На "
                     "прежней странице больше не платите.",
                     "✅ The page for <b>Visa and Mastercard</b> is ready, the final price is shown there. Pay by <b>{t}</b>, then tap “✅ I paid”. Don't "
                     "pay on the previous page any more."),
    "page_only_local": ("⚠️ Sayt Visa va Mastercard uchun sahifa bermadi. Hozir faqat <b>Uzcard va Humo</b> bilan to'lash mumkin, soat <b>{t}</b> gacha.",
                        "⚠️ Сайт не дал страницу для Visa и Mastercard. Сейчас можно оплатить только <b>Uzcard и Humo</b>, до <b>{t}</b>.",
                        "⚠️ The site did not give a page for Visa and Mastercard. Right now you can pay only with <b>Uzcard and Humo</b>, until "
                        "<b>{t}</b>."),
    "page_only_foreign": ("⚠️ Sayt Uzcard va Humo uchun sahifa bermadi. Hozir faqat <b>Visa va Mastercard</b> bilan to'lash mumkin, soat <b>{t}</b> gacha.",
                          "⚠️ Сайт не дал страницу для Uzcard и Humo. Сейчас можно оплатить только <b>Visa и Mastercard</b>, до <b>{t}</b>.",
                          "⚠️ The site did not give a page for Uzcard and Humo. Right now you can pay only with <b>Visa and Mastercard</b>, until "
                          "<b>{t}</b>."),
    "page_none": ("❌ Sayt to'lov sahifasini hozir bermadi. Bir daqiqadan keyin qayta so'rang: joy soat <b>{t}</b> gacha sizda turadi.",
                  "❌ Сайт сейчас не дал страницу оплаты. Запросите её ещё раз через минуту: место за вами до <b>{t}</b>.",
                  "❌ The site did not give a payment page right now. Request it again in a minute: the seat is yours until <b>{t}</b>."),
    "fail_local": ("🔁 <b>Karta o'tmadimi?</b>\n\nBu sahifa <b>Uzcard va Humo</b> kartalari uchun.\n\n• Kartangiz shunday bo'lsa: pul yetarlimi va "
                   "SMS-xabarnoma yoqilganmi, tekshiring. Keyin «💳 To'lash» ni yana bosing, boshqa karta kiritsangiz ham bo'ladi.\n• Visa yoki Mastercard "
                   "bo'lsa: pastdagi tugma bilan uning sahifasini oling.\n\n⏰ Soat <b>{t}</b> gacha vaqt bor.",
                   "🔁 <b>Карта не прошла?</b>\n\nЭта страница для карт <b>Uzcard и Humo</b>.\n\n• Если карта такая: проверьте, хватает ли денег и "
                   "подключены ли SMS-уведомления. Потом снова нажмите «💳 Оплатить», можно ввести и другую карту.\n• Если Visa или Mastercard: возьмите "
                   "страницу для них кнопкой ниже.\n\n⏰ Время есть до <b>{t}</b>.",
                   "🔁 <b>Card didn't work?</b>\n\nThis page is for <b>Uzcard and Humo</b> cards.\n\n• If you have such a card: check that there is enough "
                   "money and that SMS notifications are on. Then tap “💳 Pay” again; another card is fine too.\n• If it is Visa or Mastercard: get the "
                   "page for it with the button below.\n\n⏰ You have until <b>{t}</b>."),
    "fail_foreign": ("🔁 <b>Karta o'tmadimi?</b>\n\nBu sahifa <b>Visa va Mastercard</b> kartalari uchun.\n\n• Kartangiz shunday bo'lsa: internetda to'lash "
                     "yoqilganini bank ilovasida tekshiring yoki boshqa bank sahifasini oling.\n• Uzcard yoki Humo bo'lsa: pastdagi tugma bilan uning "
                     "sahifasini oling.\n\n⏰ Soat <b>{t}</b> gacha vaqt bor.",
                     "🔁 <b>Карта не прошла?</b>\n\nЭта страница для карт <b>Visa и Mastercard</b>.\n\n• Если карта такая: проверьте в приложении банка, "
                     "включены ли платежи в интернете, или возьмите страницу другого банка.\n• Если Uzcard или Humo: возьмите страницу для них кнопкой "
                     "ниже.\n\n⏰ Время есть до <b>{t}</b>.",
                     "🔁 <b>Card didn't work?</b>\n\nThis page is for <b>Visa and Mastercard</b> cards.\n\n• If you have such a card: check in your bank's "
                     "app that online payments are on, or get another bank's page.\n• If it is Uzcard or Humo: get the page for it with the button "
                     "below.\n\n⏰ You have until <b>{t}</b>."),
    "dropped": ("✖️ <b>Bron bekor qilindi</b>\n{title}\n💺 {seat}\n\nTo'lov sahifasi ochiq qolgan bo'lsa, u yerda endi to'lamang.",
                "✖️ <b>Бронь отменена</b>\n{title}\n💺 {seat}\n\nЕсли страница оплаты ещё открыта, больше там не платите.",
                "✖️ <b>Reservation cancelled</b>\n{title}\n💺 {seat}\n\nIf the payment page is still open, don't pay there any more."),
    "drop_none": ("❌ Sayt hozir bekor qilmadi. Yana urinib ko'ring yoki shunday qoldiring: to'lanmagan bron soat <b>{t}</b> da o'zi tugaydi, pul "
                  "yechilmaydi.",
                  "❌ Сайт сейчас не отменил бронь. Попробуйте ещё раз или оставьте как есть: неоплаченная бронь сама снимется в <b>{t}</b>, деньги не "
                  "спишутся.",
                  "❌ The site didn't cancel it right now. Try again or leave it: an unpaid reservation ends by itself at <b>{t}</b> and no money is taken."),
    "drop_wait": ("⏳ Bekor qilyapman, bir daqiqacha kuting...", "⏳ Отменяю, подождите около минуты...", "⏳ Cancelling, please wait about a minute..."),
    "drop_ask": ("✖️ <b>Bron bekor qilinsinmi?</b>\n{title}\n💺 {seat}\n\nJoy bo'shaydi va uni boshqa odam olishi mumkin. To'lab bo'lgan bo'lsangiz, bekor "
                 "qilmang: «✅ To'ladim» ni bosing.",
                 "✖️ <b>Отменить бронь?</b>\n{title}\n💺 {seat}\n\nМесто освободится, и его может взять другой человек. Если вы уже оплатили, не "
                 "отменяйте: нажмите «✅ Оплачено».",
                 "✖️ <b>Cancel the reservation?</b>\n{title}\n💺 {seat}\n\nThe seat is released and someone else can take it. If you have already paid, "
                 "don't cancel: tap “✅ I paid”."),
    "hold_over": ("Bu bronni to'lash vaqti tugadi, endi to'lamang. To'lab bo'lgan bo'lsangiz, «✅ To'ladim» ni bosing.",
                  "Время на оплату этой брони закончилось, больше не платите. Если уже оплатили, нажмите «✅ Оплачено».",
                  "The time to pay for this reservation is over, don't pay any more. If you have already paid, tap “✅ I paid”."),
    "desk_closed": ("⚠️ <b>Avto-bron vaqtincha to'xtadi</b>\n{site}: {x}.\n\nBir soatdan keyin o'zim yana urinaman. Shu orada saytga shu hisob bilan o'zingiz bir marta "
                    "kirib ko'ring. Parol almashgan bo'lsa, botda hisobni qayta ulang. Joy chiqqani haqida xabar berishda davom etaman.",
                    "⚠️ <b>Автобронь временно остановлена</b>\n{site}: {x}.\n\nЧерез час попробую снова. Пока сами войдите на сайт с этим аккаунтом. Если пароль менялся, "
                    "подключите аккаунт заново. О свободных местах продолжаю сообщать.",
                    "⚠️ <b>Auto-booking is paused</b>\n{site}: {x}.\n\nI'll try again in an hour. Meanwhile sign in to the site with this account yourself. If the password "
                    "changed, connect the account again. I keep telling you about free seats."),
    "not_booked": ("⚠️ <b>Band qilib bo'lmadi:</b> {x}.\n{title}\n\nQidiruv davom etyapti.", "⚠️ <b>Не удалось забронировать:</b> {x}.\n{title}\n\nПоиск продолжается.",
                   "⚠️ <b>Could not reserve:</b> {x}.\n{title}\n\nThe search continues."),
    "be_taken": ("joyni boshqa odam oldi yoki mos joy qolmadi", "место уже занято или подходящих мест не осталось",
                 "the seat was taken or no matching seats are left"),
    "be_limit": ("umumiy hisobda to'lanmagan boshqa bron turibdi, sayt esa bir vaqtda bittasiga ruxsat beradi. Joyni pastdagi tugma bilan o'zingiz oling; "
                 "hisob bo'shasa va joy tursa, o'zim ham urinaman",
                 "на общем аккаунте есть другая неоплаченная бронь, а сайт разрешает только одну. Возьмите место сами кнопкой ниже; если аккаунт "
                 "освободится, а место останется, я тоже попробую",
                 "the shared account has another unpaid reservation and the site allows only one at a time. Take the seat yourself with the button below; "
                 "if the account frees up and the seat is still there, I'll try too"),
    "be_form": ("sayt yo'lovchi ma'lumotini qabul qilmadi ({x}). Profilni tekshiring", "сайт не принял данные пассажира ({x}). Проверьте профиль",
                "the site did not accept the passenger details ({x}). Check the profile"),
    "be_site": ("sayt shunday javob berdi: {x}", "ответ сайта: {x}", "the site replied: {x}"),
    "be_login": ("bron hisobiga kirib bo'lmadi{x}", "не удалось войти в аккаунт брони{x}", "could not sign in to the booking account{x}"),
    "be_human": ("sayt odam ekanini tasdiqlashni so'rayapti", "сайт просит подтвердить, что вы человек", "the site asks to confirm you are human"),
    "be_robot": ("saytning ko'rinmas tekshiruvi botni robot deb hisobladi va kiritmadi",
                 "невидимая проверка сайта приняла бота за робота и не пустила",
                 "the site's invisible check took the bot for a robot and refused it"),
    "be_fail": ("kutilmagan xato, sababi jurnalga yozildi", "неожиданная ошибка, причина записана в журнал", "unexpected error, the reason is in the log"),
    "hold_soon": ("⏰ <b>To'lashga {n} daqiqa qoldi!</b>\n{title}\n💺 {seat}\n\nKeyin to'lash tugmasi yopiladi. To'lab bo'lgan bo'lsangiz, «✅ To'ladim» ni "
                  "bosing.",
                  "⏰ <b>На оплату осталось {n} мин.!</b>\n{title}\n💺 {seat}\n\nПотом кнопка оплаты закроется. Если уже оплатили, нажмите «✅ Оплачено».",
                  "⏰ <b>{n} min left to pay!</b>\n{title}\n💺 {seat}\n\nAfter that the payment button closes. If you have already paid, tap “✅ I paid”."),
    "hold_ended": ("⌛️ <b>To'lash vaqti tugadi</b>\n{title}\n💺 {seat}\n\n• To'lagan bo'lsangiz, «✅ To'ladim» ni bosing.\n• To'lamagan bo'lsangiz, ochiq "
                   "qolgan sahifada <b>endi to'lamang</b>: joy bo'shaydi, pul esa yechilib qolishi mumkin. Qidiruvni davom ettirsangiz bo'ladi.",
                   "⌛️ <b>Время на оплату закончилось</b>\n{title}\n💺 {seat}\n\n• Если вы оплатили, нажмите «✅ Оплачено».\n• Если нет, <b>больше не "
                   "платите</b> на открытой странице: место освобождается, а деньги могут списаться. Можно продолжить поиск.",
                   "⌛️ <b>The time to pay is over</b>\n{title}\n💺 {seat}\n\n• If you paid, tap “✅ I paid”.\n• If not, <b>don't pay any more</b> on a page "
                   "left open: the seat is being released, but the money could still be taken. You can continue the search."),
    "b_go_on": ("▶️ Qidiruvni davom ettirish", "▶️ Продолжить поиск", "▶️ Continue the search"),
    "paid": ("🎉 <b>Chipta olindi!</b>\n{title}\n💺 {seat}{no}\n\nOq yo'l!",
             "🎉 <b>Билет куплен!</b>\n{title}\n💺 {seat}{no}\n\nСчастливого пути!",
             "🎉 <b>Ticket bought!</b>\n{title}\n💺 {seat}{no}\n\nHave a good trip!"),
    "ticket_no": ("\n🎫 Buyurtma: <code>{x}</code>", "\n🎫 Заказ: <code>{x}</code>", "\n🎫 Order: <code>{x}</code>"),
    "ticket_self": ("\n\n📄 Chipta faylini sayt hozir bermadi. O'zingiz olasiz: saytda «Buyurtmani tekshirish» ni bosib, shu raqamni yozing.",
                    "\n\n📄 Файл билета сайт сейчас не отдал. Скачайте сами: на сайте нажмите «Проверить заказ» и введите этот номер.",
                    "\n\n📄 The site did not give the ticket file right now. Download it yourself: on the site tap “Check order” and enter this number."),
    "b_ticket": ("🎫 Chiptani ochish", "🎫 Открыть билет", "🎫 Open the ticket"),
    "b_order_check": ("📄 Saytda yuklab olish", "📄 Скачать на сайте", "📄 Download on the site"),
    "not_paid_yet": ("Sayt to'lovni hali ko'rsatmayapti. To'lagan bo'lsangiz, bir daqiqadan keyin yana bosing.",
                     "Сайт пока не видит оплату. Если вы оплатили, нажмите ещё раз через минуту.",
                     "The site does not show the payment yet. If you paid, tap again in a minute."),
    "not_paid_late": ("Sayt to'lovni ko'rsatmayapti. Pul yechilgan bo'lsa, qayta to'lamang: «✍️ Adminga yozish» ni bosib, shu raqamni yuboring.{no}",
                      "Сайт не видит оплату. Если деньги списались, не платите повторно: нажмите «✍️ Написать админу» и отправьте этот номер.{no}",
                      "The site does not show the payment. If the money was taken, don't pay again: tap “✍️ Contact admin” and send this number.{no}"),
    "paid_unsure": ("⚠️ Sayt hozir javob bermadi, to'lovni tekshira olmadim. Bir daqiqadan keyin yana bosing.{no}",
                    "⚠️ Сайт сейчас не ответил, проверить оплату не удалось. Нажмите ещё раз через минуту.{no}",
                    "⚠️ The site did not respond, so I couldn't check the payment. Tap again in a minute.{no}"),
    # --- bot holati
    "st_memory": ("🧠 Xotira: {a} / {b} MB", "🧠 Память: {a} / {b} МБ", "🧠 Memory: {a} / {b} MB"),
    "st_starts": ("♻️ So'nggi 24 soatda server {n} marta qayta yongan", "♻️ За последние 24 часа сервер перезапускался: {n}",
                  "♻️ Server restarts in the last 24 hours: {n}"),
}
