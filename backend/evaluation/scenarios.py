RANK = {"minor": 1, "moderate": 2, "major": 3}

INTERACTION_CASES = [
    ("Coumadin", "Voltaren", "major"),
    ("Coumadin", "Disprin", "major"),
    ("Coumadin", "Flagyl", "major"),
    ("Coumadin", "Diflucan", "major"),
    ("Coumadin", "Eltroxin", "moderate"),
    ("Klaricid", "Lipitor", "major"),
    ("Klaricid", "Zocor", "major"),
    ("Klaricid", "Lanoxin", "major"),
    ("Viagra", "Imdur", "major"),
    ("Xanax", "Tramal", "major"),
    ("Zoloft", "Tramal", "moderate"),
    ("Plavix", "Losec", "moderate"),
    ("Voltaren", "Brufen", "moderate"),
    ("Brufen", "Zestril", "moderate"),
    ("Voltaren", "Lasix", "moderate"),
    ("Zestril", "Aldactone", "moderate"),
    ("Lexotanil", "Valium", "moderate"),
    ("Zocor", "Norvasc", "minor"),
    ("Disprin", "Plavix", "moderate"),
    ("Ciproxin", "Coumadin", "moderate"),
    ("Zyrtec", "Claritin", "moderate"),
    ("Septran", "Coumadin", "major"),
    ("Septran", "Aldactone", "major"),
    ("Ciproxin", "Gaviscon", "moderate"),
    ("Ciproxin", "Ferrograd", "moderate"),
    ("Vibramycin", "Caltrate", "moderate"),
    ("Eltroxin", "Caltrate", "moderate"),
    ("Avil", "Xanax", "moderate"),
    ("Phenergan", "Tramal", "moderate"),
    ("Daonil", "Diflucan", "major"),
    ("Toradol", "Plavix", "major"),
    ("Cordarone", "Coumadin", "major"),
    ("Sirdalud", "Ciproxin", "major"),
    ("Brufen", "Disprin", "moderate"),
    ("Tryptanol", "Zoloft", "moderate"),
    ("Erythrocin", "Zocor", "major"),
    ("Flomax", "Viagra", "moderate"),
]

NEGATIVE_CASES = [
    ("Panadol", "Zyrtec"),
    ("Norvasc", "Glucophage"),
    ("Lipitor", "Zyrtec"),
    ("Concor", "Januvia"),
    ("Losec", "Zyrtec"),
    ("Singulair", "Panadol"),
    ("Amaryl", "Zyrtec"),
    ("Ventolin", "Norvasc"),
    ("Zyrtec", "Norvasc"),
    ("Januvia", "Lipitor"),
    ("Panadol", "Gaviscon"),
    ("Panadol", "Ferrograd"),
    ("Galvus", "Norvasc"),
    ("Risek", "Surbex-Z"),
    ("Imodium", "Panadol"),
    ("Xyzal", "Norvasc"),
]

DUPLICATE_CASES = [("Panadol", "Calpol"), ("Brufen", "Nurofen"), ("Voltaren", "Olfen"), ("Losec", "Risek"), ("Nexium", "Nexum"), ("Flomax", "Omnic"), ("Septran", "Bactrim"), ("Ferrograd", "Fefol"), ("Neurobion", "Surbex-Z")]

PROFILE_CASES = [
    {"label": "Penicillin allergy with Amoxil", "age": 30, "sex": "Male", "conditions": [], "allergies": ["Penicillin"], "brand": "Amoxil", "min": "major"},
    {"label": "Penicillin allergy with Augmentin", "age": 30, "sex": "Male", "conditions": [], "allergies": ["Penicillin"], "brand": "Augmentin", "min": "major"},
    {"label": "Kidney disease with Voltaren", "age": 50, "sex": "Male", "conditions": ["Chronic kidney disease"], "allergies": [], "brand": "Voltaren", "min": "major"},
    {"label": "Kidney disease with Glucophage", "age": 50, "sex": "Male", "conditions": ["Chronic kidney disease"], "allergies": [], "brand": "Glucophage", "min": "moderate"},
    {"label": "Stomach ulcer with Brufen", "age": 40, "sex": "Female", "conditions": ["Stomach ulcer"], "allergies": [], "brand": "Brufen", "min": "major"},
    {"label": "Liver disease with Panadol", "age": 45, "sex": "Male", "conditions": ["Liver disease"], "allergies": [], "brand": "Panadol", "min": "moderate"},
    {"label": "Age 75 with Valium", "age": 75, "sex": "Female", "conditions": [], "allergies": [], "brand": "Valium", "min": "moderate"},
    {"label": "Age 72 with Brufen", "age": 72, "sex": "Male", "conditions": [], "allergies": [], "brand": "Brufen", "min": "moderate"},
    {"label": "Asthma with Concor", "age": 40, "sex": "Male", "conditions": ["Asthma"], "allergies": [], "brand": "Concor", "min": "moderate"},
    {"label": "Heart failure with Brufen", "age": 60, "sex": "Male", "conditions": ["Heart failure"], "allergies": [], "brand": "Brufen", "min": "moderate"},
]

PROFILE_NEGATIVES = [
    {"label": "Healthy adult with Panadol", "age": 30, "sex": "Male", "conditions": [], "allergies": [], "brand": "Panadol"},
    {"label": "Healthy adult with Zyrtec", "age": 25, "sex": "Female", "conditions": [], "allergies": [], "brand": "Zyrtec"},
    {"label": "Penicillin allergy with Zyrtec", "age": 30, "sex": "Male", "conditions": [], "allergies": ["Penicillin"], "brand": "Zyrtec"},
]

LAB_CASES = [
    {"label": "High creatinine with Voltaren", "labs": {"creatinine": 2.1}, "brand": "Voltaren", "min": "major"},
    {"label": "Low eGFR with Glucophage", "labs": {"egfr": 28}, "brand": "Glucophage", "min": "moderate"},
    {"label": "High potassium with Zestril", "labs": {"potassium": 5.8}, "brand": "Zestril", "min": "moderate"},
    {"label": "High potassium with Aldactone", "labs": {"potassium": 5.8}, "brand": "Aldactone", "min": "moderate"},
    {"label": "High ALT with Lipitor", "labs": {"alt": 140}, "brand": "Lipitor", "min": "moderate"},
    {"label": "Low haemoglobin with Voltaren", "labs": {"hemoglobin": 8.5}, "brand": "Voltaren", "min": "moderate"},
    {"label": "High INR with Coumadin", "labs": {"inr": 4.2}, "brand": "Coumadin", "min": "moderate"},
]

LAB_NEGATIVES = [
    {"label": "Normal labs with Voltaren", "labs": {"creatinine": 0.9, "egfr": 95, "potassium": 4.2}, "brand": "Voltaren"},
    {"label": "Normal labs with Glucophage", "labs": {"creatinine": 0.9, "egfr": 95}, "brand": "Glucophage"},
]

LAB_REPORT_TESTS = [
    ("creatinine", "Creatinine", "mg/dL", (0.5, 3.5), (0.7, 1.3), 1),
    ("urea", "Blood Urea", "mg/dL", (10, 90), (15, 45), 0),
    ("alt", "SGPT (ALT)", "U/L", (10, 150), (7, 56), 0),
    ("ast", "AST (SGOT)", "U/L", (10, 120), (10, 40), 0),
    ("hemoglobin", "Hemoglobin", "g/dL", (7, 17), (13.5, 17.5), 1),
    ("hba1c", "HbA1c", "%", (4.5, 11), (4, 5.6), 1),
    ("cholesterol", "Total Cholesterol", "mg/dL", (120, 300), (0, 200), 0),
    ("potassium", "Potassium", "mmol/L", (3, 6.5), (3.5, 5.0), 1),
    ("sodium", "Sodium", "mmol/L", (128, 150), (135, 145), 0),
    ("glucose_fasting", "Fasting Glucose", "mg/dL", (70, 250), (70, 100), 0),
]

PRESCRIPTION_LINES = [
    ("Voltaren", "50mg", "1+0+1", 5),
    ("Panadol", "500mg", "1+1+1", 3),
    ("Zestril", "10mg", "0+0+1", 30),
    ("Augmentin", "625mg", "1+0+1", 7),
    ("Glucophage", "500mg", "1+0+1", 30),
    ("Losec", "20mg", "1+0+0", 14),
    ("Lipitor", "20mg", "0+0+1", 30),
    ("Zyrtec", "10mg", "0+0+1", 5),
    ("Norvasc", "5mg", "1+0+0", 30),
    ("Flagyl", "400mg", "1+1+1", 5),
]
