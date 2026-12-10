import re

EXTRA_STOP = {
    "aa", "aati", "aata", "aaye", "aane", "aana", "aaya", "aayi", "ban", "lag", "me", "he", "rahi", "raha", "rahe", "kiya", "kia", "karon", "karoon", "karun", "kru", "hun", "hoon", "mai", "ap", "aap",
    "apna", "apni", "apne", "kese", "kaisay", "kaise", "ye", "yeh", "wo", "woh", "jab", "hi", "kay", "tha", "thi", "the",
    "is", "us", "unko", "usko", "unka", "uska", "meri", "mera", "hamara", "hamari", "kijiye", "kijiyega", "bataiye", "batayen",
    "bataen", "bata", "batao", "dijiye", "please", "plz", "mein", "main", "gaya", "gayi", "gaye", "raha", "wala", "walay",
    "لگ", "رہی", "رہا", "رہے", "کروں", "کریں", "بتائیں", "بتائیے", "ہوں", "تھا", "تھی", "یہ", "وہ", "جب", "اس", "ان", "ہی",
}

GROUPS = [
    (["migraine", "migrane", "migrain", "migrian"], ["headache"]),
    (["flu", "influenza", "fluu"], ["cold"]),
    (["saans", "sans", "sanss", "saas", "sanse", "سانس"], ["breath", "breathing"]),
    (["mushkil", "mushkal", "mushqil", "mushkel", "mushikil", "dushwari", "مشکل"], ["difficulty", "trouble"]),
    (["takleef", "taklif", "takleef", "dikkat", "تکلیف"], ["trouble", "pain"]),
    (["dard", "derd", "درد"], ["pain"]),
    (["bukhar", "bukhaar", "bokhar", "bukhaar", "tez bukhar", "بخار"], ["fever"]),
    (["khansi", "khaansi", "khasi", "کھانسی"], ["cough"]),
    (["zukam", "zukaam", "zukham", "nazla", "nazlah", "زکام", "نزلہ"], ["cold", "flu"]),
    (["ulti", "ulty", "qay", "qai", "الٹی", "قے"], ["vomit", "vomiting"]),
    (["matli", "matlee", "متلی"], ["nausea"]),
    (["dast", "dasth", "patla", "pakhana", "loose motion", "loose motions", "دست", "اسہال"], ["diarrhoea", "diarrhea", "ors"]),
    (["pait", "pet", "peit", "پیٹ"], ["stomach"]),
    (["gas", "gais", "ganas", "گیس"], ["gas", "acidity", "stomach"]),
    (["jalan", "jalen", "جلن", "taizabiyat", "tezabiyat", "tezabiat", "تیزابیت"], ["acidity", "burn", "stomach"]),
    (["seena", "seene", "sina", "sine", "سینہ", "سینے"], ["chest"]),
    (["dil", "دل"], ["heart"]),
    (["sir", "sar", "سر"], ["head"]),
    (["chakkar", "chakar", "چکر"], ["dizzy", "faint"]),
    (["kamzori", "kamzoori", "کمزوری"], ["weak", "weakness"]),
    (["khoon", "khun", "khoon", "خون"], ["blood", "bleeding"]),
    (["jalna", "jal", "jala", "جل"], ["burn"]),
    (["chot", "zakhm", "zakham", "چوٹ", "زخم"], ["injury", "wound", "bleeding"]),
    (["sugar", "shugar", "madhumeh", "zyabetes", "ziabetes", "ذیابیطس", "شوگر"], ["diabetes", "sugar"]),
    (["bp", "blood pressure", "فشار"], ["pressure"]),
    (["dawa", "dawai", "dawaiyan", "dawayi", "dava", "davai", "dawae", "دوا", "دوائی", "ادویات"], ["medicine", "medicines"]),
    (["goli", "goliyan", "golian", "گولی", "گولیاں"], ["tablet", "tablets", "medicine"]),
    (["doodh", "dudh", "دودھ"], ["milk"]),
    (["chai", "chay", "چائے"], ["tea"]),
    (["roza", "rozay", "rozah", "ramzan", "ramadan", "روزہ", "رمضان"], ["ramadan", "fasting"]),
    (["bhool", "bhol", "bhul", "bhoolna", "bhool jana", "بھول"], ["missed", "forget"]),
    (["parhez", "parheiz", "پرہیز"], ["avoid", "food"]),
    (["khana", "khanay", "khane", "کھانا", "کھانے"], ["food", "eat", "eating"]),
    (["gurda", "gurde", "gurdon", "گردہ", "گردے"], ["kidney"]),
    (["jigar", "جگر"], ["liver"]),
    (["behosh", "bayhosh", "بے ہوش"], ["unconscious", "faint"]),
    (["daura", "dora", "دورہ"], ["attack", "seizure"]),
    (["pasina", "paseena", "پسینہ"], ["sweat", "sweating"]),
    (["sujan", "soojan", "سوجن"], ["swelling", "swell"]),
    (["kharish", "khujli", "khujlee", "خارش", "کھجلی"], ["itch", "rash"]),
    (["gala", "gale", "gla", "گلا", "گلے"], ["throat"]),
    (["pyas", "piyas", "پیاس"], ["thirst"]),
    (["zehar", "zeher", "زہر"], ["poison", "poisoning"]),
    (["antibiotic", "antibiotics", "اینٹی بائیوٹک"], ["antibiotic"]),
    (["bachon", "bacha", "bacchon", "bachay", "بچے", "بچوں"], ["child", "children"]),
    (["hamal", "hamila", "pregnancy", "حمل"], ["pregnant", "pregnancy"]),
    (["neend", "nind", "نیند"], ["sleep"]),
    (["thakan", "thakawat", "تھکاوٹ", "تھکن"], ["tired", "weak"]),
    (["pani", "paani", "پانی"], ["water"]),
    (["nuksan", "nuqsan", "نقصان"], ["harm", "side", "effects"]),
]

SPELLING = [("aa", "a"), ("ee", "i"), ("oo", "u"), ("ii", "i"), ("uu", "u"), ("ai", "e"), ("ay", "e"), ("ei", "e"), ("kh", "k"), ("gh", "g"), ("q", "k"), ("z", "j"), ("w", "v")]


def canon(word):
    word = word.lower()
    if re.search(r"[؀-ۿ]", word):
        return word
    for old, new in SPELLING:
        word = word.replace(old, new)
    word = re.sub(r"(.)\1+", r"\1", word)
    if len(word) > 3:
        word = word.rstrip("h")
    return word


def _build():
    table = {}
    for variants, english in GROUPS:
        for variant in variants:
            if " " in variant:
                continue
            table.setdefault(variant.lower(), english)
            table.setdefault(canon(variant), english)
    return table


ALIASES = _build()


def expand(word):
    word = word.lower()
    return ALIASES.get(word) or ALIASES.get(canon(word)) or []


ROMAN_WORDS = {
    "mujhe", "mjhe", "mera", "meri", "mere", "hamara", "hamari", "aap", "apna", "apni", "apne", "hai", "hain", "hay", "he", "hu", "hoon", "tha", "thi",
    "kya", "kiya", "kia", "kaise", "kese", "kaisay", "kyun", "kyon", "kab", "kahan", "kaun", "kitna", "kitni", "kitne", "nahi", "nahin", "nai", "mat",
    "ka", "ki", "ke", "ko", "se", "mein", "ne", "aur", "ya", "bhi", "sirf", "bohat", "bahut", "zyada", "kam", "thoda", "thori", "sab", "kuch", "koi",
    "kar", "karna", "karo", "karein", "karen", "karun", "karon", "karoon", "lena", "lein", "len", "lun", "loon", "dena", "dein", "den", "khana", "khaun",
    "khayen", "khaye", "peena", "piyen", "pi", "sakta", "sakti", "sakte", "chahiye", "chahie", "liye", "lie", "agar", "toh", "tou", "phir", "abhi",
    "rahi", "raha", "rahe", "ho", "hota", "hoti", "hote", "hoga", "hogi", "gaya", "gayi", "gaye", "jata", "jati", "jaye", "jaun", "saath", "sath",
    "pehle", "baad", "wala", "wali", "wale", "dawa", "dawai", "dawaiyan", "goli", "goliyan", "bukhar", "dard", "pait", "saans", "sans", "mushkil",
    "takleef", "dikkat", "khansi", "zukam", "nazla", "ulti", "dast", "chakkar", "kamzori", "khoon", "doodh", "chai", "roza", "roze", "ramzan", "parhez",
    "bimari", "bemari", "mareez", "doctor", "sehat", "alamaat", "alamat", "ilaj", "nuskha", "gurda", "jigar", "sar", "seena", "seene", "dil", "behosh",
    "bachon", "bacha", "bachay", "zehar", "jalan", "gas", "sugar", "shugar", "bp",
}
ROMAN_WORDS -= {"he", "hu", "pi", "lie", "mat", "sar", "gas", "sugar", "bp", "doctor", "ne", "sab", "kam", "sirf", "len", "den", "ya", "se"}
