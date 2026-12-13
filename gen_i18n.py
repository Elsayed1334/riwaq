import json, os

D = "/downloads/riwaq-site/data"
books = json.load(open(f"{D}/books.json"))

AUTH = {
    "الجاحظ": "Al-Jahiz", "ابن المقفع": "Ibn al-Muqaffa'", "أبو العلاء المعري": "Abu al-'Ala' al-Ma'arri",
    "ابن حزم الأندلسي": "Ibn Hazm al-Andalusi", "الحريري": "Al-Hariri", "ابن الجوزي": "Ibn al-Jawzi",
    "الغزالي": "Al-Ghazali", "ابن خلدون": "Ibn Khaldun", "ابن خلكان": "Ibn Khallikan",
    "ياقوت الحموي": "Yaqut al-Hamawi", "الثعالبي": "Al-Tha'alibi", "المبرد": "Al-Mubarrad",
    "ابن قتيبة": "Ibn Qutayba", "ابن عبد ربه": "Ibn 'Abd Rabbih", "سيبويه": "Sibawayh",
    "أبو الفرج الأصفهاني": "Abu al-Faraj al-Isfahani", "الشريف الرضي": "Al-Sharif al-Radi",
    "ابن جني": "Ibn Jinni", "السيوطي": "Al-Suyuti", "ابن كثير": "Ibn Kathir", "الذهبي": "Al-Dhahabi",
    "الطبري": "Al-Tabari", "ابن الأثير": "Ibn al-Athir", "ابن القيم": "Ibn al-Qayyim",
    "الشاطبي": "Al-Shatibi", "الشافعي": "Al-Shafi'i", "الكاساني": "Al-Kasani", "الحصكفي": "Al-Haskafi",
    "حاجي خليفة": "Hajji Khalifa", "ابن النديم": "Ibn al-Nadim", "البلاذري": "Al-Baladhuri",
    "ابن عذاري": "Ibn 'Idhari", "الإدريسي": "Al-Idrisi", "ابن بطوطة": "Ibn Battuta",
    "ابن جبير": "Ibn Jubayr", "أسامة بن منقذ": "Usama ibn Munqidh", "ابن طفيل": "Ibn Tufayl",
    "ابن باجة": "Ibn Bajja", "ابن رشد": "Ibn Rushd", "الفارابي": "Al-Farabi", "ابن سينا": "Ibn Sina",
    "الرازي": "Al-Razi", "محمد بن عبد الوهاب": "Muhammad ibn Abd al-Wahhab",
    "المتنبي": "Al-Mutanabbi", "أبو نواس": "Abu Nuwas", "ابن نباتة المصري": "Ibn Nubata al-Misri",
    "البحتري": "Al-Buhturi", "أبو تمام": "Abu Tammam", "جرير": "Jarir", "الفرزدق": "Al-Farazdaq",
    "امرؤ القيس": "Imru' al-Qays", "حافظ إبراهيم": "Hafiz Ibrahim", "أحمد شوقي": "Ahmed Shawqi",
    "خليل مطران": "Khalil Mutran", "ابن زيدون": "Ibn Zaydun", "ابن الرومي": "Ibn al-Rumi",
    "جرجي زيدان": "Jurji Zaydan", "جبران خليل جبران": "Kahlil Gibran",
    "مصطفى لطفي المنفلوطي": "Mustafa Lutfi al-Manfaluti", "مصطفى صادق الرافعي": "Mustafa Sadiq al-Rafi'i",
    "مي زيادة": "May Ziadeh", "قاسم أمين": "Qasim Amin", "محمد عبده": "Muhammad Abduh",
    "فرح أنطون": "Farah Antun", "مارك توين": "Mark Twain", "مؤلف مجهول": "Unknown author",
    "وو تشنغ إن": "Wu Cheng'en", "جيمس مورير": "James Morier", "سعدي الشيرازي": "Sa'di Shirazi",
    "الفردوسي": "Ferdowsi", "فالميكي": "Valmiki", "الحارث بن حلزة": "al-Harith ibn Hilliza",
    "ابن دراج القسطلي": "Ibn Darraj al-Qastalli", "كيت شوبان": "Kate Chopin",
    "أبو حنيفة الدينوري": "Abu Hanifa al-Dinawari", "الحصري القيرواني": "Al-Husri al-Qayrawani",
    "المقري التلمساني": "Al-Maqqari al-Tilimsani", "أبو علي القالي": "Abu Ali al-Qali",
    "بديع الزمان الهمذاني": "Badi' al-Zaman al-Hamadhani", "الكليني": "Al-Kulayni",
}

TITLES = {
    "البخلاء": "The Book of Misers", "الحيوان": "The Book of Animals", "البيان والتبيين": "Eloquence and Exposition",
    "كليلة ودمنة": "Kalila wa-Dimna", "الأدب الكبير": "The Greater Book of Conduct",
    "الأدب الصغير": "The Lesser Book of Conduct", "رسالة الغفران": "Epistle of Forgiveness",
    "طوق الحمامة": "The Ring of the Dove", "مقامات الحريري": "The Maqamat of al-Hariri",
    "مقامات الهمذاني": "The Maqamat of al-Hamadhani", "صيد الخاطر": "The Hunt of Thoughts",
    "تلبيس إبليس": "Delusion of Satan", "المنقذ من الضلال": "The Deliverer from Error",
    "تهافت الفلاسفة": "The Incoherence of the Philosophers", "إحياء علوم الدين": "The Revival of the Religious Sciences",
    "كيمياء السعادة": "The Alchemy of Happiness", "الاقتصاد في الاعتقاد": "Moderation in Belief",
    "مقدمة ابن خلدون": "The Muqaddimah", "وفيات الأعيان": "Obituaries of Eminent Men",
    "معجم البلدان": "Dictionary of Countries", "يتيمة الدهر": "The Unique Pearl of the Age",
    "عيون الأخبار": "The Sources of Information", "الشعر والشعراء": "Poetry and Poets",
    "العقد الفريد": "The Unique Necklace", "الأغاني": "The Book of Songs", "الخصائص": "The Characteristics",
    "المزهر في علوم اللغة": "The Blooming Flowers of Language Sciences", "تاريخ الخلفاء": "History of the Caliphs",
    "البداية والنهاية": "The Beginning and the End", "سير أعلام النبلاء": "Biographies of Noble Figures",
    "تاريخ الطبري": "The History of al-Tabari", "الكامل في التاريخ": "The Complete History",
    "مدارج السالكين": "Ranks of the Seekers", "زاد المعاد": "Provisions for the Hereafter",
    "إغاثة اللهفان": "Relief for the Afflicted", "الرسالة": "Al-Risala", "الأم": "Al-Umm",
    "المحلى": "Al-Muhalla", "كشف الظنون": "The Removal of Doubts", "الفهرست": "The Index",
    "الأخبار الطوال": "The Long Narratives", "فتوح البلدان": "Conquests of the Lands",
    "رحلة ابن بطوطة": "The Travels of Ibn Battuta", "رحلة ابن جبير": "The Travels of Ibn Jubayr",
    "حي بن يقظان": "Hayy ibn Yaqzan", "فصل المقال": "The Decisive Treatise", "الشفاء": "The Book of Healing",
    "القانون في الطب": "The Canon of Medicine", "كشف الشبهات": "Removal of Doubts",
    "ديوان ابن نباتة": "Diwan of Ibn Nubata", "ديوان الشافعي": "Diwan of al-Shafi'i",
    "ديوان البحتري": "Diwan of al-Buhturi", "ديوان الفرزدق": "Diwan of al-Farazdaq",
    "المعلقات": "The Mu'allaqat", "الشوقيات": "Al-Shawqiyyat", "ألف ليلة وليلة": "One Thousand and One Nights",
    "عبد الرحمن الناصر": "Abd al-Rahman al-Nasir", "هارون الرشيد": "Harun al-Rashid",
    "الأجنحة المتكسرة": "The Broken Wings", "مغامرات توم سوير": "The Adventures of Tom Sawyer",
    "أميرة إنكلترة": "The Princess of England", "النظرات": "Reflections",
    "وحي القلم": "The Inspiration of the Pen", "رسائل الأحزان": "Letters of Sorrow",
    "تاريخ آداب العرب": "History of Arabic Literature", "الشاعر": "The Poet",
    "مغامرات حاجي بابا الإصفهاني": "The Adventures of Hajji Baba of Ispahan",
    "الشاهنامة": "The Shahnameh", "النبي": "The Prophet", "العواصف": "The Tempests",
    "دمعة وابتسامة": "A Tear and a Smile", "الأرواح المتمردة": "Spirits Rebellious",
    "أخبار الحمقى والمغفلين": "Tales of Fools and Simpletons", "أدب الكاتب": "The Writer's Craft",
    "نهج البلاغة": "The Peak of Eloquence", "الجامع الصغير": "The Small Collection",
    "حسن المحاضرة": "The Best of Gatherings", "الاعتبار": "The Book of Contemplation",
    "فقه اللغة": "The Philology of Language", "زهر الآداب": "Flowers of Literature",
    "نفح الطيب": "The Fragrant Breeze", "الأمالي": "The Dictations", "الكتاب": "Al-Kitab",
    "الحماسة": "The Hamasa", "سقط الزند": "The Spark of the Fire-Stick", "اللزوميات": "The Luzumiyyat",
    "الدر المختار": "The Chosen Pearl", "بدائع الصنائع": "The Wonders of Crafts",
    "الموافقات": "The Reconciler", "أنساب الأشراف": "Lineages of the Nobles",
    "البيان المغرب": "The Clear Account of the Maghreb", "نزهة المشتاق": "The Pleasure of the Seeker",
    "تدبير المتوحد": "The Governance of the Solitary", "تهافت التهافت": "The Incoherence of the Incoherence",
    "السياسة المدنية": "The Political Regime", "آراء أهل المدينة الفاضلة": "Opinions of the Inhabitants of the Virtuous City",
    "إحصاء العلوم": "The Enumeration of the Sciences", "الإشارات والتنبيهات": "Remarks and Admonitions",
    "الحاوي": "Al-Hawi", "العبر": "The Book of Lessons", "الكامل في اللغة والأدب": "The Complete in Language and Literature",
    "الفوائد": "The Benefits", "حي بن يقظان (ابن طفيل)": "Hayy ibn Yaqzan",
}

TOPICS = {
    "أدب": "Literature", "علم وأدب": "Science and literature", "بلاغة": "Rhetoric", "رسائل": "Epistles",
    "حكايات": "Tales", "مقامات": "Maqamat", "وعظ": "Homiletics", "فكر": "Thought", "فلسفة": "Philosophy",
    "دين": "Religion", "تاريخ": "History", "تراجم": "Biography", "جغرافيا": "Geography", "لغة": "Language",
    "نحو": "Grammar", "حديث": "Hadith", "أصول": "Jurisprudence", "فقه": "Law", "ببليوغرافيا": "Bibliography",
    "رحلات": "Travel", "مذكرات": "Memoirs", "طب": "Medicine", "شعر": "Poetry", "رواية": "Novel",
    "رواية تاريخية": "Historical novel", "رواية مترجمة": "Translated novel", "نصوص": "Texts",
    "قصص": "Short stories", "مقالات": "Essays", "رسائل ": "Letters", "تراث": "Heritage",
    "مسرحية": "Play", "ترجمة عن الفرنسية": "Translated from French",
    "ترجمة عن الفارسية": "Translated from Persian", "ترجمة عن الصينية": "Translated from Chinese",
    "ترجمة عن السنسكريتية": "Translated from Sanskrit", "رواية أجنبية": "Foreign novel",
    "طرائف": "Anecdotes",
}

SECTIONS = {
    "turath": ("Arabic books and heritage", "Core works of Arabic literature, history, thought and language, in full."),
    "riwayat": ("Novels", "Arabic novels from the public-domain era, and older translated novels."),
    "qisas": ("Short stories and texts", "Short stories, essays and literary letters in full."),
    "ajnabi": ("Foreign novels", "World classics in their original language, with an Arabic introduction to each."),
    "shir": ("Poetry", "Poetry collections and anthologies from the Arabic tradition."),
    "mutarjama": ("Old translations", "Arabic translations whose copyright term has ended."),
}

LANG_EN = {"الإنجليزية": "English", "الفرنسية": "French", "الألمانية": "German", "الروسية": "Russian",
           "الإسبانية": "Spanish", "البرتغالية": "Portuguese"}

out = {}
for b in books:
    tid = b["id"]
    ar_title = b["title"]
    en_title = TITLES.get(ar_title)
    if not en_title:
        en_title = b.get("title") if b["section"] == "ajnabi" else ar_title
    author_en = AUTH.get(b["author"], b.get("authorOrig") or b["author"])
    topic_en = TOPICS.get(b["topic"], b["topic"])
    if b["section"] == "ajnabi":
        topic_en = "Foreign novel"
    sec_en, sec_blurb = SECTIONS[b["section"]]
    lang_en = LANG_EN.get(b.get("lang", ""), b.get("lang", ""))
    died = b.get("died")
    if b["section"] == "ajnabi":
        desc_ar = f"عمل أدبي كلاسيكي لـ{b['author']} (ت. {died}م)، بنصه الأصلي باللغة {b.get('lang','')}. الصفحة تعريف عربي، والنص الكامل على مشروع جوتنبرج."
        desc_en = f"A classic work by {author_en} (d. {died}), in the original {lang_en}. This page is an introduction; the full original text is on Project Gutenberg."
        lic_ar = "ملكية عامة — نص أصلي بلغته، بلا ترجمة عربية"
        lic_en = "Public domain — original-language text, no Arabic translation published"
        prov_en = "Project Gutenberg"
    else:
        d_txt_ar = f"(ت. {died}م)" if died else "(تاريخ الوفاة غير مسجل في المصدر)"
        d_txt_en = f"(d. {died})" if died else "(death date not recorded in the source)"
        desc_ar = f"{ar_title} لـ{b['author']} {d_txt_ar}، من {b['topic']}. النص الكامل {b['words']:,} كلمة في {b['chapters']} فصل، من ويكي مصدر."
        desc_en = f"{en_title} by {author_en} {d_txt_en}, on {topic_en.lower()}. Full text: {b['words']:,} words in {b['chapters']} chapters, from Arabic Wikisource."
        lic_ar = b["license"]
        lic_en = "Public domain (author died before 1950) — text from Arabic Wikisource, CC BY-SA" if died else "Free-licensed text from Arabic Wikisource (CC BY-SA); author death date not recorded in the source"
        prov_en = "Arabic Wikisource"
    out[tid] = {
        "title_en": en_title,
        "author_en": author_en,
        "topic_en": topic_en,
        "section_en": sec_en,
        "desc_ar": desc_ar,
        "desc_en": desc_en,
        "license_en": lic_en,
        "license_ar": lic_ar,
        "provider_en": prov_en,
        "lang_en": lang_en,
    }

json.dump(out, open(f"{D}/i18n.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("i18n entries", len(out), "size", os.path.getsize(f"{D}/i18n.json"))
