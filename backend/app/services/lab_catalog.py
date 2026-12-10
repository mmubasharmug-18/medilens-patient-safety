GENERIC_TEXT = {
    "high": (
        "This value is above the normal range. Please show the report to your doctor.",
        "یہ قدر نارمل حد سے زیادہ ہے۔ براہِ کرم رپورٹ ڈاکٹر کو دکھائیں۔",
        "Yeh qadar normal had se zyada hai. Barah-e-meharbani report doctor ko dikhayein.",
    ),
    "low": (
        "This value is below the normal range. Please show the report to your doctor.",
        "یہ قدر نارمل حد سے کم ہے۔ براہِ کرم رپورٹ ڈاکٹر کو دکھائیں۔",
        "Yeh qadar normal had se kam hai. Barah-e-meharbani report doctor ko dikhayein.",
    ),
    "normal": (
        "Within the normal range.",
        "نارمل ہے۔",
        "Normal hai.",
    ),
}

def _test(key, name, aliases, unit, ranges, organ, plausible, ur, ro, texts, exclude=()):
    return {
        "key": key,
        "name": name,
        "aliases": aliases,
        "unit": unit,
        "ranges": ranges,
        "organ": organ,
        "plausible": plausible,
        "name_ur": ur,
        "name_ro": ro,
        "texts": texts,
        "exclude": exclude,
    }


TESTS = [
    _test(
        "creatinine", "Creatinine", ["serum creatinine", "s. creatinine", "creatinine"], "mg/dL",
        {"male": (0.7, 1.3), "female": (0.6, 1.1), "default": (0.6, 1.3)}, "kidney", (0.1, 20),
        "کریٹینن", "Creatinine",
        {
            "high": (
                "May mean the kidneys are not clearing waste well.",
                "اس کا مطلب ہو سکتا ہے کہ گردے خون کو اچھی طرح صاف نہیں کر رہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Is ka matlab ho sakta hai ke gurde khoon ko achi tarah saaf nahi kar rahe. Doctor se mashwara karein.",
            ),
            "low": (
                "Usually not a concern. It can happen with low muscle mass.",
                "عموماً فکر کی بات نہیں۔ کم پٹھوں والے لوگوں میں ایسا ہو سکتا ہے۔",
                "Aam taur par fikar ki baat nahi. Kam patthon wale logon mein aisa ho sakta hai.",
            ),
        },
        exclude=("clearance", "urine"),
    ),
    _test(
        "urea", "Blood Urea", ["blood urea", "serum urea", "urea"], "mg/dL",
        {"default": (15.0, 45.0)}, "kidney", (2, 400),
        "یوریا", "Urea",
        {
            "high": (
                "May mean the kidneys are under strain, or the body is short of water.",
                "ہو سکتا ہے گردوں پر دباؤ ہو یا جسم میں پانی کی کمی ہو۔ ڈاکٹر سے مشورہ کریں۔",
                "Ho sakta hai gurdon par dabao ho ya jism mein pani ki kami ho. Doctor se mashwara karein.",
            ),
        },
        exclude=("urine", "nitrogen", "bun"),
    ),
    _test(
        "egfr", "eGFR", ["estimated gfr", "egfr", "gfr"], "mL/min/1.73m²",
        {"default": (60.0, None)}, "kidney", (1, 200),
        "گردے کی فلٹریشن (eGFR)", "eGFR (gurde ki filtration)",
        {
            "low": (
                "The kidneys are filtering below the normal level.",
                "گردوں کی خون صاف کرنے کی صلاحیت نارمل سے کم ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Gurdon ki khoon saaf karne ki salahiyat normal se kam hai. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "alt", "ALT (SGPT)", ["alanine aminotransferase", "alanine transaminase", "sgpt", "alt"], "U/L",
        {"default": (7.0, 56.0)}, "liver", (1, 5000),
        "ALT (جگر)", "ALT (jigar)",
        {
            "high": (
                "May mean the liver is irritated or inflamed.",
                "ہو سکتا ہے جگر میں سوزش یا خرابی ہو۔ ڈاکٹر سے مشورہ کریں۔",
                "Ho sakta hai jigar mein soozish ya kharabi ho. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "ast", "AST (SGOT)", ["aspartate aminotransferase", "aspartate transaminase", "sgot", "ast"], "U/L",
        {"default": (10.0, 40.0)}, "liver", (1, 5000),
        "AST (جگر)", "AST (jigar)",
        {
            "high": (
                "May mean the liver or muscles are under strain.",
                "ہو سکتا ہے جگر یا پٹھوں پر دباؤ ہو۔ ڈاکٹر سے مشورہ کریں۔",
                "Ho sakta hai jigar ya patthon par dabao ho. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "alp", "Alkaline Phosphatase", ["alkaline phosphatase", "alp"], "U/L",
        {"default": (44.0, 147.0)}, "liver", (5, 3000),
        "الکلائن فاسفیٹیس", "ALP",
        {
            "high": (
                "May point to a liver or bone problem.",
                "ہو سکتا ہے جگر یا ہڈیوں کا مسئلہ ہو۔ ڈاکٹر سے مشورہ کریں۔",
                "Ho sakta hai jigar ya haddiyon ka masla ho. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "bilirubin", "Total Bilirubin", ["total bilirubin", "bilirubin total", "s. bilirubin", "bilirubin"], "mg/dL",
        {"default": (0.1, 1.2)}, "liver", (0.05, 50),
        "بلیروبن", "Bilirubin",
        {
            "high": (
                "Can turn the skin and eyes yellow. May point to a liver problem.",
                "اس سے جلد اور آنکھوں کا رنگ پیلا ہو سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Is se jild aur aankhon ka rang peela ho sakta hai. Doctor se mashwara karein.",
            ),
        },
        exclude=("direct", "indirect", "conjugated", "unconjugated"),
    ),
    _test(
        "albumin", "Albumin", ["serum albumin", "albumin"], "g/dL",
        {"default": (3.5, 5.0)}, "liver", (0.5, 8),
        "البیومن", "Albumin",
        {
            "low": (
                "May point to a liver or kidney problem, or poor nutrition.",
                "ہو سکتا ہے جگر یا گردے کا مسئلہ ہو، یا غذا کی کمی ہو۔ ڈاکٹر سے مشورہ کریں۔",
                "Ho sakta hai jigar ya gurde ka masla ho, ya ghiza ki kami ho. Doctor se mashwara karein.",
            ),
        },
        exclude=("globulin", "ratio", "urine"),
    ),
    _test(
        "glucose_fasting", "Fasting Glucose",
        ["fasting blood sugar", "fasting blood glucose", "fasting glucose", "glucose fasting", "glucose, fasting", "blood sugar fasting", "fbs", "fbg"],
        "mg/dL", {"default": (70.0, 100.0)}, "", (20, 900),
        "فاسٹنگ شوگر", "Fasting sugar",
        {
            "high": (
                "Blood sugar is high. Talk to your doctor about diet and medicine.",
                "خون میں شوگر زیادہ ہے۔ غذا اور دوا کے بارے میں ڈاکٹر سے مشورہ کریں۔",
                "Khoon mein sugar zyada hai. Ghiza aur dawa ke bare mein doctor se mashwara karein.",
            ),
            "low": (
                "Blood sugar is low. It can cause dizziness, sweating and weakness. Contact a doctor soon.",
                "خون میں شوگر کم ہے۔ چکر، پسینہ یا کمزوری ہو سکتی ہے۔ ڈاکٹر سے فوراً رابطہ کریں۔",
                "Khoon mein sugar kam hai. Chakkar, paseena ya kamzori ho sakti hai. Doctor se foran rabta karein.",
            ),
        },
    ),
    _test(
        "hba1c", "HbA1c", ["glycated hemoglobin", "glycosylated hemoglobin", "glycated haemoglobin", "hemoglobin a1c", "hba1c", "hb a1c", "a1c"], "%",
        {"default": (4.0, 5.6)}, "", (2, 20),
        "HbA1c (تین ماہ کی شوگر)", "HbA1c (teen mahine ki sugar)",
        {
            "high": (
                "Average sugar over the last three months has been high.",
                "پچھلے تین مہینوں کی اوسط شوگر زیادہ رہی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Pichle teen mahinon ki ausat sugar zyada rahi hai. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "hemoglobin", "Hemoglobin", ["haemoglobin", "hemoglobin", "hgb", "hb"], "g/dL",
        {"male": (13.5, 17.5), "female": (12.0, 15.5), "default": (12.0, 17.5)}, "", (2, 25),
        "ہیموگلوبن", "Hemoglobin",
        {
            "low": (
                "May mean anaemia, with tiredness and weakness.",
                "خون کی کمی ہو سکتی ہے۔ تھکن اور کمزوری ہو سکتی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Khoon ki kami ho sakti hai. Thakan aur kamzori ho sakti hai. Doctor se mashwara karein.",
            ),
            "high": (
                "The blood may be thicker than normal.",
                "خون گاڑھا ہو سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Khoon gaarha ho sakta hai. Doctor se mashwara karein.",
            ),
        },
        exclude=("corpuscular", "mch", "mean cell"),
    ),
    _test(
        "wbc", "White Blood Cells", ["total leucocyte count", "total leukocyte count", "white blood cells", "white blood cell", "wbc", "tlc"], "x10³/µL",
        {"default": (4.0, 11.0)}, "", (0.1, 300),
        "سفید خلیات (WBC)", "Safaid khaliyat (WBC)",
        {
            "high": (
                "May point to an infection or inflammation.",
                "جسم میں انفیکشن یا سوزش ہو سکتی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Jism mein infection ya soozish ho sakti hai. Doctor se mashwara karein.",
            ),
            "low": (
                "The body's defence against infection may be weaker.",
                "جسم کی بیماریوں سے لڑنے کی طاقت کم ہو سکتی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Jism ki bimariyon se larne ki taqat kam ho sakti hai. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "platelets", "Platelets", ["platelet count", "platelets", "plt"], "x10³/µL",
        {"default": (150.0, 450.0)}, "", (1, 2000),
        "پلیٹ لیٹس", "Platelets",
        {
            "low": (
                "Blood may clot poorly. Bruising and bleeding are more likely.",
                "خون جمنے میں مشکل ہو سکتی ہے، چوٹ یا خون بہنے کا خطرہ زیادہ ہے۔ ڈاکٹر سے جلد مشورہ کریں۔",
                "Khoon jamne mein mushkil ho sakti hai, chot ya khoon behne ka khatra zyada hai. Doctor se jald mashwara karein.",
            ),
            "high": (
                "Platelets are higher than normal.",
                "پلیٹ لیٹس زیادہ ہیں۔ ڈاکٹر سے مشورہ کریں۔",
                "Platelets zyada hain. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "sodium", "Sodium", ["serum sodium", "sodium"], "mmol/L",
        {"default": (135.0, 145.0)}, "", (90, 190),
        "سوڈیم", "Sodium",
        {
            "low": (
                "Low sodium can cause dizziness and confusion.",
                "جسم میں نمک کی مقدار کم ہے۔ چکر اور الجھن ہو سکتی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Jism mein namak ki miqdar kam hai. Chakkar aur uljhan ho sakti hai. Doctor se mashwara karein.",
            ),
            "high": (
                "High sodium can mean the body is short of water.",
                "جسم میں نمک کی مقدار زیادہ ہے، پانی کی کمی ہو سکتی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Jism mein namak ki miqdar zyada hai, pani ki kami ho sakti hai. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "potassium", "Potassium", ["serum potassium", "potassium"], "mmol/L",
        {"default": (3.5, 5.0)}, "kidney", (1, 10),
        "پوٹاشیم", "Potassium",
        {
            "high": (
                "High potassium can upset the heart rhythm. Contact a doctor today.",
                "پوٹاشیم زیادہ ہے۔ یہ دل کی دھڑکن پر اثر ڈال سکتا ہے۔ ڈاکٹر سے فوراً مشورہ کریں۔",
                "Potassium zyada hai. Yeh dil ki dhadkan par asar daal sakta hai. Doctor se foran mashwara karein.",
            ),
            "low": (
                "Low potassium can cause weakness and heart rhythm problems.",
                "پوٹاشیم کم ہے۔ کمزوری اور دل کی دھڑکن میں گڑبڑ ہو سکتی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Potassium kam hai. Kamzori aur dil ki dhadkan mein garbar ho sakti hai. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "calcium", "Calcium", ["serum calcium", "calcium"], "mg/dL",
        {"default": (8.5, 10.5)}, "", (3, 20),
        "کیلشیم", "Calcium",
        {
            "high": (
                "Calcium is higher than normal.",
                "کیلشیم زیادہ ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Calcium zyada hai. Doctor se mashwara karein.",
            ),
            "low": (
                "Low calcium can affect bones and muscles.",
                "کیلشیم کم ہے۔ ہڈیوں اور پٹھوں پر اثر پڑ سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Calcium kam hai. Haddiyon aur patthon par asar par sakta hai. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "cholesterol", "Total Cholesterol", ["total cholesterol", "cholesterol total", "serum cholesterol", "cholesterol"], "mg/dL",
        {"default": (None, 200.0)}, "", (50, 800),
        "کولیسٹرول", "Cholesterol",
        {
            "high": (
                "High cholesterol raises the risk of heart disease. Watch diet and exercise.",
                "کولیسٹرول زیادہ ہے۔ دل کی بیماری کا خطرہ بڑھ سکتا ہے۔ غذا اور ورزش پر توجہ دیں اور ڈاکٹر سے مشورہ کریں۔",
                "Cholesterol zyada hai. Dil ki bimari ka khatra barh sakta hai. Ghiza aur warzish par tawajjo dein aur doctor se mashwara karein.",
            ),
        },
        exclude=("hdl", "ldl", "ratio", "non", "vldl"),
    ),
    _test(
        "ldl", "LDL Cholesterol", ["ldl cholesterol", "ldl-c", "ldl"], "mg/dL",
        {"default": (None, 100.0)}, "", (10, 500),
        "LDL (خراب کولیسٹرول)", "LDL (kharab cholesterol)",
        {
            "high": (
                "The harmful type of cholesterol is high.",
                "خراب کولیسٹرول (LDL) زیادہ ہے۔ غذا میں چکنائی کم کریں اور ڈاکٹر سے مشورہ کریں۔",
                "Kharab cholesterol (LDL) zyada hai. Ghiza mein chiknai kam karein aur doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "hdl", "HDL Cholesterol", ["hdl cholesterol", "hdl-c", "hdl"], "mg/dL",
        {"male": (40.0, None), "female": (50.0, None), "default": (40.0, None)}, "", (5, 200),
        "HDL (اچھا کولیسٹرول)", "HDL (acha cholesterol)",
        {
            "low": (
                "The protective type of cholesterol is low. Exercise and healthy food help.",
                "اچھا کولیسٹرول (HDL) کم ہے۔ ورزش اور صحت مند غذا مدد کرتی ہے۔",
                "Acha cholesterol (HDL) kam hai. Warzish aur sehatmand ghiza madad karti hai.",
            ),
        },
        exclude=("non-hdl", "non hdl", "ratio", "vldl"),
    ),
    _test(
        "triglycerides", "Triglycerides", ["triglycerides", "triglyceride", "tg"], "mg/dL",
        {"default": (None, 150.0)}, "", (10, 3000),
        "ٹرائگلیسرائیڈ", "Triglycerides",
        {
            "high": (
                "Triglycerides are high. Cut down sweets and fried food.",
                "ٹرائگلیسرائیڈ زیادہ ہیں۔ میٹھا اور تلی ہوئی چیزیں کم کریں اور ڈاکٹر سے مشورہ کریں۔",
                "Triglyceride zyada hain. Meetha aur tali hui cheezein kam karein aur doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "uric_acid", "Uric Acid", ["serum uric acid", "uric acid"], "mg/dL",
        {"male": (3.4, 7.0), "female": (2.4, 6.0), "default": (2.4, 7.0)}, "kidney", (0.5, 20),
        "یورک ایسڈ", "Uric acid",
        {
            "high": (
                "High uric acid can cause joint pain and gout.",
                "یورک ایسڈ زیادہ ہے۔ جوڑوں کا درد یا گاؤٹ ہو سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Uric acid zyada hai. Jodon ka dard ya gout ho sakta hai. Doctor se mashwara karein.",
            ),
        },
    ),
    _test(
        "inr", "INR", ["international normalized ratio", "international normalised ratio", "inr"], "",
        {"default": (0.8, 1.2)}, "", (0.5, 15),
        "INR (خون پتلا ہونے کی جانچ)", "INR (khoon patla hone ki janch)",
        {
            "high": (
                "The blood is thinner than intended, so bleeding is more likely.",
                "خون زیادہ پتلا ہے، خون بہنے کا خطرہ ہو سکتا ہے۔ ڈاکٹر سے فوراً رابطہ کریں۔",
                "Khoon zyada patla hai, khoon behne ka khatra ho sakta hai. Doctor se foran rabta karein.",
            ),
            "low": (
                "The blood may clot more easily than intended.",
                "خون جمنے کا خطرہ ہو سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                "Khoon jamne ka khatra ho sakta hai. Doctor se mashwara karein.",
            ),
        },
    ),
]


def _extra(key, name, aliases, unit, ranges, organ, plausible, ur, ro, texts=None, exclude=()):
    return _test(key, name, aliases, unit, ranges, organ, plausible, ur, ro, texts or {}, exclude)


def _pair(high=None, low=None):
    out = {}
    if high:
        out["high"] = high
    if low:
        out["low"] = low
    return out


TESTS += [
    _extra("rbc", "Red Blood Cells", ["red blood cell count", "red blood cells", "red cell count", "rbc count", "rbc"], "x10⁶/µL",
           {"male": (4.5, 5.9), "female": (4.1, 5.1), "default": (4.1, 5.9)}, "", (1, 10), "سرخ خلیات (RBC)", "Surkh khaliyat (RBC)"),
    _extra("hct", "Hematocrit (PCV)", ["packed cell volume (pcv/hct)", "packed cell volume", "hematocrit", "haematocrit", "pcv", "hct"], "%",
           {"male": (40.0, 50.0), "female": (36.0, 46.0), "default": (36.0, 50.0)}, "", (10, 70), "ہیماٹوکرٹ (PCV)", "Hematocrit (PCV)"),
    _extra("mcv", "MCV", ["mean corpuscular volume (mcv)", "mean corpuscular volume", "mcv"], "fL", {"default": (80.0, 100.0)}, "", (40, 150),
           "MCV (خلیے کا سائز)", "MCV (khaliye ka size)"),
    _extra("mch", "MCH", ["mean corpuscular haemoglobin (mch)", "mean corpuscular hemoglobin (mch)", "mean corpuscular haemoglobin", "mean corpuscular hemoglobin", "mch"], "pg",
           {"default": (27.0, 32.0)}, "", (10, 50), "ایم سی ایچ (MCH)", "MCH"),
    _extra("mchc", "MCHC", ["mean corpuscular hb concentration (mchc)", "mean corpuscular hb concentration", "mean corpuscular haemoglobin concentration", "mchc"], "g/dL",
           {"default": (32.0, 36.0)}, "", (20, 45), "ایم سی ایچ سی (MCHC)", "MCHC"),
    _extra("neutrophils", "Neutrophils", ["neutrophils", "neutrophil"], "%", {"default": (40.0, 75.0)}, "", (0, 100), "نیوٹروفلز", "Neutrophils"),
    _extra("lymphocytes", "Lymphocytes", ["lymphocytes", "lymphocyte"], "%", {"default": (20.0, 45.0)}, "", (0, 100), "لمفوسائٹس", "Lymphocytes"),
    _extra("monocytes", "Monocytes", ["monocytes", "monocyte"], "%", {"default": (2.0, 10.0)}, "", (0, 100), "مونوسائٹس", "Monocytes"),
    _extra("eosinophils", "Eosinophils", ["eosinophils", "eosinophil"], "%", {"default": (1.0, 6.0)}, "", (0, 100), "ایوسینوفلز", "Eosinophils"),
    _extra("esr", "ESR", ["esr (westergren)", "erythrocyte sedimentation rate", "esr"], "mm/hr", {"default": (0.0, 15.0)}, "", (0, 150),
           "ESR (سوزش کی جانچ)", "ESR (soozish ki janch)",
           _pair(high=("Often rises with infection or inflammation.",
                       "انفیکشن یا سوزش میں یہ بڑھ سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                       "Infection ya soozish mein yeh barh sakta hai. Doctor se mashwara karein."))),
    _extra("crp", "C-Reactive Protein", ["c-reactive protein (crp)", "c-reactive protein", "c reactive protein", "crp"], "mg/L", {"default": (0.0, 6.0)}, "", (0, 600),
           "CRP (سوزش کی جانچ)", "CRP (soozish ki janch)",
           _pair(high=("High CRP points to infection or inflammation in the body.",
                       "CRP زیادہ ہو تو جسم میں انفیکشن یا سوزش ہو سکتی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                       "CRP zyada ho to jism mein infection ya soozish ho sakti hai. Doctor se mashwara karein."))),
    _extra("total_protein", "Total Protein", ["total protein", "serum protein"], "g/dL", {"default": (6.0, 8.3)}, "liver", (1, 15),
           "کل پروٹین", "Kul protein"),
    _extra("globulin", "Globulin", ["serum globulin", "globulin"], "g/dL", {"default": (2.0, 3.5)}, "liver", (0.5, 10), "گلوبیولن", "Globulin"),
    _extra("ggt", "Gamma GT", ["gamma glutamyl transferase", "gamma gt", "ggt"], "U/L", {"male": (9.0, 48.0), "female": (7.0, 32.0), "default": (7.0, 48.0)}, "liver", (1, 2000),
           "گیما GT (جگر)", "Gamma GT (jigar)",
           _pair(high=("Can be high with liver or bile duct problems.",
                       "جگر یا پت کی نالی کے مسئلے میں بڑھ سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                       "Jigar ya pitte ki nali ke masle mein barh sakta hai. Doctor se mashwara karein."))),
    _extra("bun", "Blood Urea Nitrogen", ["blood urea nitrogen (bun)", "blood urea nitrogen", "bun"], "mg/dL", {"default": (7.0, 20.0)}, "kidney", (1, 300),
           "بلڈ یوریا نائٹروجن", "Blood urea nitrogen"),
    _extra("chloride", "Chloride", ["serum chloride (cl)", "serum chloride", "chloride"], "mmol/L", {"default": (98.0, 107.0)}, "", (50, 150), "کلورائیڈ", "Chloride"),
    _extra("vldl", "VLDL Cholesterol", ["vldl cholesterol", "vldl"], "mg/dL", {"default": (5.0, 40.0)}, "", (1, 500), "VLDL کولیسٹرول", "VLDL cholesterol"),
    _extra("non_hdl", "Non-HDL Cholesterol", ["non-hdl cholesterol", "non hdl cholesterol", "non-hdl"], "mg/dL", {"default": (None, 130.0)}, "", (20, 600),
           "غیر HDL کولیسٹرول", "Non-HDL cholesterol"),
    _extra("tsh", "TSH", ["tsh (thyroid stimulating hormone)", "thyroid stimulating hormone", "tsh"], "µIU/mL", {"default": (0.4, 4.0)}, "", (0.01, 200),
           "TSH (تھائیرائیڈ)", "TSH (thyroid)",
           _pair(high=("May mean the thyroid is underactive. Tiredness and weight gain can follow.",
                       "تھائیرائیڈ سست ہو سکتا ہے۔ تھکن اور وزن بڑھ سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                       "Thyroid sust ho sakta hai. Thakan aur wazan barh sakta hai. Doctor se mashwara karein."),
                 low=("May mean the thyroid is overactive.",
                      "تھائیرائیڈ ضرورت سے زیادہ سرگرم ہو سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                      "Thyroid zaroorat se zyada active ho sakta hai. Doctor se mashwara karein."))),
    _extra("free_t4", "Free T4", ["free thyroxine (ft4)", "free thyroxine", "free t4", "ft4"], "ng/dL", {"default": (0.8, 1.8)}, "", (0.05, 10), "فری T4", "Free T4"),
    _extra("ferritin", "Ferritin", ["serum ferritin", "ferritin"], "ng/mL", {"male": (30.0, 400.0), "female": (13.0, 150.0), "default": (13.0, 400.0)}, "", (1, 3000),
           "فیریٹن (آئرن ذخیرہ)", "Ferritin (iron zakhira)",
           _pair(low=("Low iron stores. Common cause of tiredness and anaemia.",
                      "جسم میں آئرن کا ذخیرہ کم ہے۔ تھکن اور خون کی کمی کی عام وجہ ہے۔ ڈاکٹر سے مشورہ کریں۔",
                      "Jism mein iron ka zakhira kam hai. Thakan aur khoon ki kami ki aam wajah hai. Doctor se mashwara karein."))),
    _extra("iron", "Serum Iron", ["serum iron", "iron"], "µg/dL", {"default": (60.0, 170.0)}, "", (1, 1000), "سیرم آئرن", "Serum iron"),
    _extra("vitamin_d", "Vitamin D", ["vitamin d (25-oh)", "vitamin d, 25-hydroxy", "25-hydroxy vitamin d", "25-oh vitamin d", "vitamin d3", "vitamin d"], "ng/mL",
           {"default": (30.0, 100.0)}, "", (1, 300), "وٹامن ڈی", "Vitamin D",
           _pair(low=("Low vitamin D is very common. It can cause bone and muscle pain.",
                      "وٹامن ڈی کی کمی بہت عام ہے۔ ہڈیوں اور پٹھوں میں درد ہو سکتا ہے۔ ڈاکٹر سے مشورہ کریں۔",
                      "Vitamin D ki kami bohat aam hai. Haddiyon aur patthon mein dard ho sakta hai. Doctor se mashwara karein."))),
    _extra("vitamin_b12", "Vitamin B12", ["vitamin b12", "vitamin b-12", "vit b12", "b12"], "pg/mL", {"default": (200.0, 900.0)}, "", (10, 5000),
           "وٹامن B12", "Vitamin B12",
           _pair(low=("Low B12 can cause tiredness, tingling and anaemia.",
                      "B12 کم ہو تو تھکن، سنسناہٹ اور خون کی کمی ہو سکتی ہے۔ ڈاکٹر سے مشورہ کریں۔",
                      "B12 kam ho to thakan, sunsunahat aur khoon ki kami ho sakti hai. Doctor se mashwara karein."))),
    _extra("pt", "Prothrombin Time", ["prothrombin time (pt) - patient", "prothrombin time (pt)", "prothrombin time", "pt"], "sec", {"default": (11.0, 15.0)}, "", (5, 200),
           "پروتھرومبن ٹائم (PT)", "Prothrombin time (PT)", None, ("control", "inr", "ratio")),
    _extra("aptt", "APTT", ["activated partial thromboplastin time", "aptt", "ptt"], "sec", {"default": (25.0, 35.0)}, "", (10, 200),
           "APTT (خون جمنے کا وقت)", "APTT (khoon jamne ka waqt)"),
]

BY_KEY = {entry["key"]: entry for entry in TESTS}

WARFARIN_TARGET = (2.0, 3.0)
