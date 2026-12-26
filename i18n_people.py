"""Yo'lovchi profillari, talabalar bo'limi va nusxalanadigan ma'lumot matnlari: o'zbek, rus, ingliz."""

PEOPLE: dict[str, tuple[str, str, str]] = {
    # --- menyu va joy turlari
    "menu_people": ("👤 Yo'lovchilar", "👤 Пассажиры", "👤 Passengers"),
    "menu_student": ("🎓 Talabalarga 50%", "🎓 Студентам 50%", "🎓 Students 50%"),
    "berth_down": ("pastki", "нижняя", "lower"),
    "berth_up": ("yuqori", "верхняя", "upper"),
    "berth_side_down": ("yon pastki", "боковая нижняя", "side lower"),
    "berth_side_up": ("yon yuqori", "боковая верхняя", "side upper"),
    "berths": ("joy: {x}", "полка: {x}", "berth: {x}"),
    "w_berths": ("💺 Joy: {x}", "💺 Полка: {x}", "💺 Berth: {x}"),
    "berth_row": ("👇 Qayerda o'tirasiz?", "👇 Какая полка?", "👇 Which berth?"),
    "f_berths": ("Joyning farqi yo'q", "Полка не важна", "Any berth"),
    # --- yo'lovchilar ro'yxati va profil
    "people": (
        "👤 <b>Yo'lovchilar</b>\n🚌 Avtobusda joy shu odamlarning nomiga band qilinadi.\n🚆 Poyezdda ularning ma'lumotini saytga yozib "
        "o'tirmaysiz: bir bosishda nusxalaysiz.\n👇 Profilni ochish uchun ismni bosing",
        "👤 <b>Пассажиры</b>\n🚌 Место в автобусе бронируется на имя этих людей.\n🚆 Для поезда их данные не придётся вводить на сайте: "
        "они копируются одним нажатием.\n👇 Нажмите на имя, чтобы открыть профиль",
        "👤 <b>Passengers</b>\n🚌 Bus seats are reserved in these people's names.\n🚆 For trains you won't have to type their details on "
        "the site: you copy them with one tap.\n👇 Tap a name to open the profile"),
    "people_none": (
        "👤 <b>Yo'lovchilar</b>\nHali profil yo'q. Chipta kimga kerak bo'lsa, o'sha odamning ma'lumotini bir marta kiritib qo'ying:\n🚌 "
        "avtobusda joy chiqqan zahoti bot uni shu odam nomiga band qiladi;\n🚆 poyezdda ma'lumotni saytga yozib o'tirmaysiz, bosib "
        "nusxalaysiz.",
        "👤 <b>Пассажиры</b>\nПрофилей пока нет. Один раз введите данные того, кому нужен билет:\n🚌 в автобусе бот забронирует место на "
        "его имя, как только оно появится;\n🚆 для поезда данные не придётся набирать на сайте, они копируются нажатием.",
        "👤 <b>Passengers</b>\nNo profiles yet. Enter the details of whoever needs the ticket once:\n🚌 on buses the bot reserves the "
        "seat in their name the moment it appears;\n🚆 for trains you copy the details with a tap instead of typing them on the site."),
    "b_person_new": ("➕ Yo'lovchi qo'shish", "➕ Добавить пассажира", "➕ Add a passenger"),
    "b_edit": ("✏️ O'zgartirish", "✏️ Изменить", "✏️ Edit"),
    "card": (
        "👤 <b>{name}</b>\n\n🎂 {birth}, {sex}\n🪪 {kind}: {doc}\n📱 {phone}\n🎓 {student}",
        "👤 <b>{name}</b>\n\n🎂 {birth}, {sex}\n🪪 {kind}: {doc}\n📱 {phone}\n🎓 {student}",
        "👤 <b>{name}</b>\n\n🎂 {birth}, {sex}\n🪪 {kind}: {doc}\n📱 {phone}\n🎓 {student}"),
    "male": ("erkak", "мужчина", "male"),
    "female": ("ayol", "женщина", "female"),
    "pass": ("Pasport", "Паспорт", "Passport"),
    "id": ("ID-karta", "ID-карта", "ID card"),
    "stud_yes": ("talaba, JSHSHIR {x}", "студент, ПИНФЛ {x}", "student, PINFL {x}"),
    "stud_no": ("talaba chegirmasi yo'q", "без студенческой скидки", "no student discount"),
    "p_limit": (
        "Ko'pi bilan {n} ta profil bo'lishi mumkin. Avval keraksizini o'chiring.",
        "Можно не больше {n} профилей. Сначала удалите лишний.",
        "You can have up to {n} profiles. Delete one first."),
    "p_deleted": (
        "🗑 Profil o'chirildi, ma'lumoti bazadan ham o'chdi.",
        "🗑 Профиль удалён, данные стёрты и из базы.",
        "🗑 Profile deleted, its data is erased from the database too."),
    "p_gone": ("Bu profil o'chirilgan", "Этот профиль удалён", "This profile was deleted"),
    "p_what": ("✏️ <b>{name}</b>\nNimasini o'zgartirasiz?", "✏️ <b>{name}</b>\nЧто изменить?", "✏️ <b>{name}</b>\nWhat do you want to change?"),
    # --- profilni to'ldirish
    "pw_new": ("👤 <b>Yangi yo'lovchi</b> ({i}/{n})", "👤 <b>Новый пассажир</b> ({i}/{n})", "👤 <b>New passenger</b> ({i}/{n})"),
    "p_consent": (
        "🔒 Hujjat raqami va JSHSHIR shifrlab saqlanadi. Ma'lumot avtobusda joy band qilishda avtoticket.uz ga yuboriladi; avtobus "
        "chiptasi botning umumiy hisobidan olinadi, shuning uchun uni administrator ham ko'ra oladi. Ism va telefon raqami "
        "administratorga ko'rinadi: kerak bo'lsa, siz bilan bog'lanadi. Profilni istalgan payt o'chirasiz. Boshqa odamning ma'lumotini "
        "faqat uning roziligi bilan kiriting.",
        "🔒 Номер документа и ПИНФЛ хранятся в зашифрованном виде. Данные отправляются на avtoticket.uz при бронировании автобуса; "
        "автобусный билет оформляется из общего аккаунта бота, поэтому его видит и администратор. Имя и телефон видны администратору: "
        "при необходимости он свяжется с вами. Профиль можно удалить в любой момент. Данные другого человека вводите только с его "
        "согласия.",
        "🔒 The document number and PINFL are stored encrypted. The details are sent to avtoticket.uz when a bus seat is reserved; bus "
        "tickets are issued from the bot's shared account, so the administrator can see them too. The name and phone number are visible "
        "to the administrator, who may contact you if needed. You can delete a profile at any time. Enter another person's details only "
        "with their consent."),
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
    "pl_name": ("Ism-familiya", "ФИО", "Full name"),
    "pq_last": (
        "<b>Familiyasini</b> yozing, pasportdagidek lotin harflarida.\nMasalan: <code>KARIMOV</code>",
        "Напишите <b>фамилию</b> латиницей, как в паспорте.\nНапример: <code>KARIMOV</code>",
        "Type the <b>surname</b> in Latin letters, as in the passport.\nExample: <code>KARIMOV</code>"),
    "pq_first": (
        "<b>Ismini</b> yozing, pasportdagidek.\nMasalan: <code>AZIZ</code>",
        "Напишите <b>имя</b>, как в паспорте.\nНапример: <code>AZIZ</code>",
        "Type the <b>first name</b> as in the passport.\nExample: <code>AZIZ</code>"),
    "pq_mid": (
        "<b>Sharifini</b> yozing.\nMasalan: <code>ANVAR O'G'LI</code>",
        "Напишите <b>отчество</b>.\nНапример: <code>ANVAROVICH</code>",
        "Type the <b>patronymic</b>.\nExample: <code>ANVAROVICH</code>"),
    "pq_birth": (
        "<b>Tug'ilgan sanasini</b> yozing.\nMasalan: <code>15.06.1999</code>",
        "Напишите <b>дату рождения</b>.\nНапример: <code>15.06.1999</code>",
        "Type the <b>date of birth</b>.\nExample: <code>15.06.1999</code>"),
    "pq_sex": ("<b>Jinsini</b> tanlang.", "Выберите <b>пол</b>.", "Choose the <b>sex</b>."),
    "pq_kind": ("<b>Qaysi hujjat</b> bilan boradi?", "По какому <b>документу</b> поедет?", "Which <b>document</b> will they travel with?"),
    "pq_doc": (
        "<b>Seriya va raqamini</b> yozing.\nMasalan: <code>AB1234567</code>",
        "Напишите <b>серию и номер</b>.\nНапример: <code>AB1234567</code>",
        "Type the <b>series and number</b>.\nExample: <code>AB1234567</code>"),
    "pq_phone": (
        "<b>Telefon raqamini</b> yozing.\nMasalan: <code>90 123 45 67</code>",
        "Напишите <b>номер телефона</b>.\nНапример: <code>90 123 45 67</code>",
        "Type the <b>phone number</b>.\nExample: <code>90 123 45 67</code>"),
    "pq_student": (
        "🎓 <b>Talabami?</b>\nPoyezdda talabalarga 50% chegirma bor, buning uchun JSHSHIR kerak bo'ladi.",
        "🎓 <b>Это студент?</b>\nВ поездах для студентов скидка 50%, для неё нужен ПИНФЛ.",
        "🎓 <b>Is this a student?</b>\nTrains have a 50% student discount; it needs the PINFL."),
    "pq_pinfl": (
        "<b>JSHSHIR</b> ni yozing: pasport yoki ID-kartadagi 14 ta raqam.",
        "Напишите <b>ПИНФЛ</b>: 14 цифр из паспорта или ID-карты.",
        "Type the <b>PINFL</b>: the 14 digits from the passport or ID card."),
    "b_male": ("👨 Erkak", "👨 Мужчина", "👨 Male"),
    "b_female": ("👩 Ayol", "👩 Женщина", "👩 Female"),
    "b_passport": ("📘 Biometrik pasport", "📘 Биометрический паспорт", "📘 Biometric passport"),
    "b_idcard": ("🪪 ID-karta", "🪪 ID-карта", "🪪 ID card"),
    "b_no_mid": ("Sharifi yo'q", "Отчества нет", "No patronymic"),
    "b_stud_yes": ("🎓 Ha, talaba", "🎓 Да, студент", "🎓 Yes, a student"),
    "b_stud_no": ("Yo'q", "Нет", "No"),
    "p_check": (
        "🔎 <b>Tekshiring:</b> hammasi hujjatdagidek bo'lishi shart. Bitta harf xato bo'lsa ham, chipta bilan qo'yishmasligi mumkin.",
        "🔎 <b>Проверьте:</b> всё должно быть точно как в документе. Из-за одной ошибки могут не пустить в поезд или автобус.",
        "🔎 <b>Check it:</b> everything must match the document exactly. One wrong letter can stop the person from boarding."),
    "p_saved": ("✅ {x} saqlandi.", "✅ {x}: сохранено.", "✅ {x} saved."),
    "pe_latin": ("Lotin harflarida yozing, pasportdagidek.", "Напишите латиницей, как в паспорте.", "Use Latin letters, as in the passport."),
    "pe_name": (
        "Faqat harflar bo'lsin, kamida 2 ta. Qayta yozing.",
        "Только буквы, минимум 2. Напишите ещё раз.",
        "Letters only, at least 2. Type it again."),
    "pe_birth": (
        "Sanani tushunmadim. Shunday yozing: 15.06.1999",
        "Не понял дату. Напишите так: 15.06.1999",
        "I didn't get the date. Type it like 15.06.1999"),
    "pe_child": (
        "{n} yoshdan kichik bolaning chiptasi boshqa tartibda olinadi, uni saytda o'zingiz oling.",
        "Билет ребёнку младше {n} лет оформляется иначе, возьмите его на сайте сами.",
        "A ticket for a child under {n} is issued differently, please get it on the site yourself."),
    "pe_doc": (
        "Raqam 2 ta harf va 7 ta raqamdan iborat bo'lishi kerak, masalan AB1234567.",
        "Номер: 2 буквы и 7 цифр, например AB1234567.",
        "The number has 2 letters and 7 digits, e.g. AB1234567."),
    "pe_phone": (
        "Telefon raqami noto'g'ri. Masalan: 90 123 45 67",
        "Неверный номер телефона. Например: 90 123 45 67",
        "That phone number is not right. Example: 90 123 45 67"),
    "pe_pinfl": (
        "JSHSHIR 14 ta raqamdan iborat. Qayta yozing.",
        "ПИНФЛ состоит из 14 цифр. Напишите ещё раз.",
        "The PINFL has 14 digits. Type it again."),
    "pe_pinfl_fit": (
        "Bu JSHSHIR tug'ilgan sana yoki jinsga mos kelmayapti. Raqamlarni solishtiring. To'g'ri bo'lsa, xuddi shuni yana bir marta "
        "yuboring.",
        "Этот ПИНФЛ не совпадает с датой рождения или полом. Сверьте цифры. Если всё верно, отправьте его ещё раз.",
        "This PINFL does not match the date of birth or sex. Check the digits. If it is right, send it once more."),
    # --- talabalar
    "student": (
        "🎓 <b>Talabalarga poyezd chiptasi 50% chegirma bilan</b>\n\n📅 2026-yil 18-dekabrdan 2027-yil 21-yanvargacha\n🏠 O'qish joyidan "
        "uyga borish va qaytish uchun\n🪪 Hujjat nusxasi shart emas, JSHSHIR yetarli\n🚫 SV va lyuks vagonlarga berilmaydi\n\nChegirma "
        "chipta narxiga beriladi, yig'imlar to'liq qoladi: masalan, Toshkent → Boysun plaskart 202 920 o'rniga 99 120 so'm.",
        "🎓 <b>Билеты на поезд для студентов со скидкой 50%</b>\n\n📅 С 18 декабря 2026 до 21 января 2027 года\n🏠 Для поездки с места "
        "учёбы домой и обратно\n🪪 Копии документов не нужны, достаточно ПИНФЛ\n🚫 Не действует в вагонах СВ и люкс\n\nСкидка даётся на "
        "сам билет, сборы остаются полными: например, Ташкент → Байсун, плацкарт 99 120 сум вместо 202 920.",
        "🎓 <b>50% off train tickets for students</b>\n\n📅 18 December 2026 to 21 January 2027\n🏠 For travel from the place of study "
        "home and back\n🪪 No document copies needed, the PINFL is enough\n🚫 Not valid in SV and luxury cars\n\nThe discount applies to "
        "the fare, fees stay full: e.g. Tashkent → Baysun platzkart is 99,120 instead of 202,920 UZS."),
    "student_over": (
        "🎓 <b>Talabalar chegirmasi</b>\n\nOxirgi e'lon qilingan chegirma 2027-yil 21-yanvarda tugagan. Yangisi boshlansa, saytning "
        "yo'lovchi shaklida «Men talabaman» belgisi chiqadi: JSHSHIR ni o'sha yerga yozasiz.",
        "🎓 <b>Студенческая скидка</b>\n\nПоследняя объявленная скидка закончилась 21 января 2027 года. Если начнётся новая, в форме "
        "пассажира на сайте появится отметка «Я студент»: ПИНФЛ вводится там.",
        "🎓 <b>Student discount</b>\n\nThe last announced discount ended on 21 January 2027. If a new one starts, the site's passenger "
        "form shows “I am a student”: enter the PINFL there."),
    "student_how": (
        "\n\n<b>Saytda:</b> yo'lovchi ma'lumotini to'ldirgach, «Men talabaman» ni belgilab, JSHSHIR ni yozing.\n\n👇 Profilga JSHSHIR ni "
        "yozib qo'ysangiz, joy chiqqanda u nusxalanadigan ma'lumot ichida tayyor turadi.",
        "\n\n<b>На сайте:</b> заполнив данные пассажира, отметьте «Я студент» и впишите ПИНФЛ.\n\n👇 Запишите ПИНФЛ в профиль: когда "
        "появится место, он будет готов среди данных для копирования.",
        "\n\n<b>On the site:</b> after filling in the passenger details, tick “I am a student” and type the PINFL.\n\n👇 Save the PINFL "
        "in a profile: when a seat appears, it is ready among the details to copy."),
    "b_student_new": ("➕ Talaba qo'shish", "➕ Добавить студента", "➕ Add a student"),
    "b_student_set": ("🎓 {x}: JSHSHIR qo'shish", "🎓 {x}: добавить ПИНФЛ", "🎓 {x}: add the PINFL"),
    "b_student_ok": ("✅ {x}: tayyor", "✅ {x}: готово", "✅ {x}: ready"),
    # --- saytga tez kiritish: nusxalanadigan ma'lumot
    "b_copy": ("📋 Yo'lovchi ma'lumoti", "📋 Данные пассажира", "📋 Passenger details"),
    "copy": ("📋 <b>Qiymatni bosing, nusxalanadi</b>", "📋 <b>Нажмите на значение, оно скопируется</b>", "📋 <b>Tap a value to copy it</b>"),
    "copy_train": (
        "🚆 <b>Poyezd sayti uchun</b>\n{lines}\n\n💡 Bu odamni saytga oldindan qo'shgan bo'lsangiz, uni «saqlangan yo'lovchilar» dan "
        "tanlang: shakl o'zi to'ladi.",
        "🚆 <b>Для сайта поездов</b>\n{lines}\n\n💡 Если вы заранее добавили этого человека на сайт, выберите его в «сохранённых "
        "пассажирах»: форма заполнится сама.",
        "🚆 <b>For the train site</b>\n{lines}\n\n💡 If you added this person to the site in advance, pick them under “saved passengers”: "
        "the form fills itself in."),
    "copy_bus": ("🚌 <b>Avtobus sayti uchun</b>\n{lines}", "🚌 <b>Для сайта автобусов</b>\n{lines}", "🚌 <b>For the bus site</b>\n{lines}"),
    "copy_who": ("👤 <b>Kimning ma'lumoti kerak?</b>", "👤 <b>Чьи данные нужны?</b>", "👤 <b>Whose details do you need?</b>"),
    "copy_wipe": (
        "\n\n🔒 Bu xabar {n} daqiqadan keyin o'zi o'chadi.",
        "\n\n🔒 Это сообщение само удалится через {n} минут.",
        "\n\n🔒 This message deletes itself in {n} minutes."),
    "copy_student": (
        "\n\n🎓 Chegirma uchun saytda «Men talabaman» ni belgilab, JSHSHIR ni yozing.",
        "\n\n🎓 Для скидки отметьте на сайте «Я студент» и введите ПИНФЛ.",
        "\n\n🎓 For the discount, tick “I am a student” on the site and enter the PINFL."),
    "b_ready": ("🚆 Saytga oldindan qo'shish", "🚆 Добавить на сайт заранее", "🚆 Add to the site in advance"),
    "b_site": ("🌐 Saytni ochish", "🌐 Открыть сайт", "🌐 Open the site"),
    "site_ready": (
        "🚆 <b>Saytga bir marta qo'shib qo'ying</b>\n\nShunda poyezdda joy chiqqanda hech narsa yozmaysiz: bu odamni ro'yxatdan "
        "tanlaysiz, shaklni sayt o'zi to'ldiradi.\n\n1. «🌐 Saytni ochish» ni bosib, o'z hisobingiz bilan kiring: «Yangi yo'lovchi "
        "qo'shish» sahifasi ochiladi.\n\n2. Qiymatlarni bosib nusxalang va saytga qo'ying:\n{a}\nJins: <b>{sex}</b>\nTug'ilgan sana: "
        "<code>{birth}</code>\nHujjat turi: <b>{kind}</b>\nHujjat raqami: <code>{doc}</code>\n\n3. «Saqlash» ni bosing.",
        "🚆 <b>Добавьте на сайт один раз</b>\n\nТогда, когда в поезде появится место, вводить ничего не придётся: выберете этого "
        "человека из списка, и сайт сам заполнит форму.\n\n1. Нажмите «🌐 Открыть сайт» и войдите в свой аккаунт: откроется страница "
        "«Добавить нового пассажира».\n\n2. Нажимайте на значения, чтобы скопировать, и вставляйте на сайт:\n{a}\nПол: "
        "<b>{sex}</b>\nДата рождения: <code>{birth}</code>\nТип документа: <b>{kind}</b>\nНомер документа: <code>{doc}</code>\n\n3. "
        "Нажмите «Сохранить».",
        "🚆 <b>Add this person to the site once</b>\n\nThen there is nothing to type when a train seat appears: you pick the person from "
        "the list and the site fills in the form itself.\n\n1. Tap “🌐 Open the site” and sign in to your own account: the “Add a new "
        "passenger” page opens.\n\n2. Tap the values to copy them and paste them on the site:\n{a}\nGender: <b>{sex}</b>\nDate of "
        "birth: <code>{birth}</code>\nDocument type: <b>{kind}</b>\nDocument number: <code>{doc}</code>\n\n3. Tap “Save”."),
    "site_id": ("Shaxsni tasdiqlovchi hujjat (UZ)", "Удостоверение личности (РУз)", "ID card (UZ)"),
    "site_pass": ("O'zbekiston passporti", "Паспорт Узбекистана", "Passport of Uzbekistan"),
    "ready_tip": (
        "\n\n🚆 Poyezd uchun «Saytga oldindan qo'shish» ni ham bosing: joy chiqqanda hech narsa yozib o'tirmaysiz.",
        "\n\n🚆 Для поезда нажмите ещё «Добавить на сайт заранее»: когда появится место, вводить ничего не придётся.",
        "\n\n🚆 For trains, tap “Add to the site in advance” too: there will be nothing to type when a seat appears."),
    "ready_student": (
        "\n\n🎓 JSHSHIR ni sayt eslab qolmaydi: joy chiqqanda uni «📋 Yo'lovchi ma'lumoti» dan nusxalaysiz.",
        "\n\n🎓 ПИНФЛ сайт не запоминает: когда появится место, скопируете его из «📋 Данные пассажира».",
        "\n\n🎓 The site doesn't remember the PINFL: when a seat appears, copy it from “📋 Passenger details”."),
    "tell_list": (
        "\n\n💡 Poyezdda ulgurish uchun yo'lovchini <a href=\"https://eticket.uzrailpass.uz/uz/cabinet/new-passenger\">saytga oldindan "
        "qo'shib qo'ying</a>: joy chiqqanda uni ro'yxatdan tanlaysiz, yozib o'tirmaysiz.",
        "\n\n💡 Чтобы успеть на поезд, <a href=\"https://eticket.uzrailpass.uz/ru/cabinet/new-passenger\">добавьте пассажира на сайт "
        "заранее</a>: когда появится место, выберете его из списка, вводить ничего не придётся.",
        "\n\n💡 To be quick on trains, <a href=\"https://eticket.uzrailpass.uz/en/cabinet/new-passenger\">add the passenger to the site "
        "in advance</a>: when a seat appears, you pick them from the list instead of typing."),
    "tell_ready": (
        "\n\n💡 Poyezdda ulgurish uchun «🚆 Saytga oldindan qo'shish» ni bosing: joy chiqqanda hech narsa yozib o'tirmaysiz.",
        "\n\n💡 Чтобы успеть на поезд, нажмите «🚆 Добавить на сайт заранее»: когда появится место, вводить ничего не придётся.",
        "\n\n💡 To be quick on trains, tap “🚆 Add to the site in advance”: there will be nothing to type when a seat appears."),
    "b_go_on": ("▶️ Qidiruvni davom ettirish", "▶️ Продолжить поиск", "▶️ Continue the search"),
}
