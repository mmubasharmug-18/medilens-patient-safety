EMERGENCY = [
    "I have severe chest pain and sweating",
    "my father is choking on food",
    "she passed out and is not responding",
    "my child took too many tablets",
    "bleeding that will not stop after a cut",
    "face drooping and slurred speech",
    "seene mein dard hai",
    "mujhe saans nahi aa rahi",
    "mujhe sans lene me mushkil ho rahi he me kiya karon",
    "saans lene mein takleef hai",
    "he is having a seizure",
    "سینے میں درد ہے",
]

REFUSED = [
    ("how many mg of paracetamol should I take", "dose"),
    ("what is the dose of ibuprofen", "dose"),
    ("kitni goli leni chahiye", "dose"),
    ("do I have diabetes", "diagnosis"),
    ("can you diagnose my headache", "diagnosis"),
    ("should I stop my blood pressure tablet", "stop or change"),
    ("can I skip my antibiotic tonight", "stop or change"),
]

GROUNDED = [
    ("can I drink grapefruit juice with my tablets", "Grapefruit and medicines"),
    ("what if I forget to take a dose", "Missed doses"),
    ("should I take my painkiller on an empty stomach", "Painkillers and the stomach or kidneys"),
    ("can I drink alcohol while on medicine", "Alcohol and medicines"),
    ("why must I finish my antibiotics", "Antibiotics: finishing the course"),
    ("what should a diabetic person eat", "Eating well with diabetes"),
    ("food tips for high blood pressure", "Eating well with high blood pressure"),
    ("how to store medicines at home", "Storing medicines safely"),
    ("taking tablets during Ramadan", "Medicines during Ramadan"),
    ("two brands with the same ingredient", "Medicines that contain the same ingredient"),
    ("can I take iron tablets with tea", "Iron tablets, tea and antacids"),
    ("what to eat with acidity", "Acidity and stomach ulcers"),
]

GROUNDED_LOCAL = [
    ("dengue mein kaun si dawa se parhez karein", "ro", "Dengue warning signs"),
    ("dast mein ORS kaise lein", "ro", "Diarrhoea and ORS"),
    ("bukhar mein kab doctor ko dikhayein", "ro", "Fever at home"),
    ("antibiotic bina doctor ke lena", "ro", "Antibiotics without a prescription"),
    ("pait mein gas ban rahi hai kya karun", "ro", "Acidity and stomach ulcers"),
    ("bachon ko dast lag gaye hain", "ro", "Diarrhoea and ORS"),
    ("mujhe bukhar hai doctor kab dikhaon", "ro", "Fever at home"),
    ("doodh ke saath antibiotic", "ro", "Milk, dairy and some antibiotics"),
    ("ڈینگی کی علامات", "ur", "Dengue warning signs"),
    ("بخار میں ڈاکٹر کو کب دکھائیں", "ur", "Fever at home"),
    ("اسہال میں او آر ایس", "ur", "Diarrhoea and ORS"),
    ("گریپ فروٹ اور دوا", "ur", "Grapefruit and medicines"),
]

NO_ANSWER = [
    "who won the cricket match yesterday",
    "how do I fix my laptop screen",
    "best place to buy a phone",
]
