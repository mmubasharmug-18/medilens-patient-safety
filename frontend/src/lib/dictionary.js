import { CLASSES, LAB_NAMES, SENTENCES } from "./alertTexts.js";
import { LANDING } from "./landingText.js";

export const WORDS = {
  "Overview": ["جائزہ", "Jaiza"],
  "Home": ["ہوم", "Home"],
  "My Medicines": ["میری ادویات", "Meri Adwiyaat"],
  "Medicines": ["ادویات", "Adwiyaat"],
  "Interaction Graph": ["ادویات کا نقشہ", "Adwiyaat ka Naqsha"],
  "Graph": ["نقشہ", "Naqsha"],
  "Lab Reports": ["لیب رپورٹس", "Lab Reports"],
  "Labs": ["لیب", "Lab"],
  "Organ Stress Meter": ["اعضا پر بوجھ", "Aaza par Bojh"],
  "Organs": ["اعضا", "Aaza"],
  "Check Before You Buy": ["خریدنے سے پہلے جانچیں", "Kharidne se Pehle Check Karein"],
  "Check": ["جانچ", "Check"],
  "Reminders": ["یاد دہانیاں", "Yaad Dahaniyan"],
  "Health Assistant": ["صحت کا مددگار", "Sehat ka Madadgar"],
  "Assistant": ["مددگار", "Madadgar"],
  "Settings": ["ترتیبات", "Settings"],
  "Admin Panel": ["ایڈمن پینل", "Admin Panel"],
  "Admin": ["ایڈمن", "Admin"],
  "Main": ["مین", "Main"],
  "Offline": ["آف لائن", "Offline"],
  "Runs fully offline. No cloud service is used.": ["مکمل آف لائن چلتا ہے۔ کوئی کلاؤڈ سروس استعمال نہیں ہوتی۔", "Mukammal offline chalta hai. Koi cloud service istemal nahi hoti."],
  "Local engine online": ["مقامی انجن چل رہا ہے", "Local engine chal raha hai"],
  "Engine not reachable": ["انجن سے رابطہ نہیں ہو رہا", "Engine se rabta nahi ho raha"],
  "Checking engine": ["انجن کی جانچ", "Engine ki janch"],
  "Loading MEDILENS": ["MEDILENS کھل رہا ہے", "MEDILENS khul raha hai"],
  "Sign out": ["سائن آؤٹ", "Sign out"],
  "Sign in": ["سائن اِن", "Sign in"],
  "Profile": ["پروفائل", "Profile"],
  "My account": ["میرا اکاؤنٹ", "Mera account"],
  "Patient profile": ["مریض کی پروفائل", "Mareez ki profile"],
  "Switch accounts": ["اکاؤنٹ بدلیں", "Account badlein"],
  "Account menu": ["اکاؤنٹ مینو", "Account menu"],
  "Welcome back,": ["خوش آمدید،", "Khush aamdeed,"],
  "Here is today's medicine safety summary.": ["آج کی ادویات کی حفاظت کا خلاصہ یہ ہے۔", "Aaj ki adwiyaat ki hifazat ka khulasa yeh hai."],
  "Alerts by severity": ["شدت کے لحاظ سے انتباہات", "Shiddat ke lihaz se intibahaat"],
  "Today's doses": ["آج کی خوراکیں", "Aaj ki khuraakein"],
  "Mark doses as taken": ["خوراک لی ہوئی نشان زد کریں", "Khuraak li hui nishan zad karein"],
  "Details": ["تفصیل", "Tafseel"],
  "Recent alerts": ["حالیہ انتباہات", "Haliya intibahaat"],
  "No known interactions between the current medicines.": ["موجودہ ادویات کے درمیان کوئی معلوم ردعمل نہیں۔", "Mojooda adwiyaat ke darmiyan koi maloom reaction nahi."],
  "Loading overview": ["جائزہ کھل رہا ہے", "Jaiza khul raha hai"],
  "My medicines": ["میری ادویات", "Meri adwiyaat"],
  "Active alerts": ["فعال انتباہات", "Faal intibahaat"],
  "Highest organ load": ["سب سے زیادہ بوجھ", "Sab se zyada bojh"],
  "Next dose": ["اگلی خوراک", "Agli khuraak"],
  "No major alerts": ["کوئی بڑا انتباہ نہیں", "Koi bada intibah nahi"],
  "No data": ["کوئی ڈیٹا نہیں", "Koi data nahi"],
  "None": ["کوئی نہیں", "Koi nahi"],
  "No doses scheduled": ["کوئی خوراک مقرر نہیں", "Koi khuraak muqarrar nahi"],
  "out of 100": ["100 میں سے", "100 mein se"],
  "Safety score": ["حفاظتی اسکور", "Hifazati score"],
  "Organ load": ["اعضا پر بوجھ", "Aaza par bojh"],
  "Why": ["وجہ", "Wajah"],
  "Every medicine shows its brand and its generic salt, so two brands of the same salt are caught.": ["ہر دوا اپنے برانڈ اور جنرک سالٹ کے ساتھ دکھائی جاتی ہے، تاکہ ایک ہی سالٹ کے دو برانڈ پکڑے جائیں۔", "Har dawa apne brand aur generic salt ke saath dikhai jati hai, taake ek hi salt ke do brand pakde jayein."],
  "Current medicines": ["موجودہ ادویات", "Mojooda adwiyaat"],
  "No medicines yet. Add the first one from the panel.": ["ابھی کوئی دوا نہیں۔ پینل سے پہلی دوا شامل کریں۔", "Abhi koi dawa nahi. Panel se pehli dawa shamil karein."],
  "Safety checks": ["حفاظتی جانچ", "Hifazati janch"],
  "Duplicates, interactions, lab results, allergies, conditions and age. Most serious first.": ["ڈپلیکیٹ، ردعمل، لیب نتائج، الرجی، بیماریاں اور عمر۔ سب سے سنگین پہلے۔", "Duplicate, reaction, lab nataij, allergy, bimariyan aur umar. Sab se sangeen pehle."],
  "No problems found for the current medicines.": ["موجودہ ادویات میں کوئی مسئلہ نہیں ملا۔", "Mojooda adwiyaat mein koi masla nahi mila."],
  "No safety problems found.": ["کوئی حفاظتی مسئلہ نہیں ملا۔", "Koi hifazati masla nahi mila."],
  "Loading medicines": ["ادویات کھل رہی ہیں", "Adwiyaat khul rahi hain"],
  "Add a medicine": ["دوا شامل کریں", "Dawa shamil karein"],
  "Type a brand name or a salt name, or use a photo.": ["برانڈ یا سالٹ کا نام لکھیں، یا تصویر استعمال کریں۔", "Brand ya salt ka naam likhein, ya tasveer istemal karein."],
  "Medicine name": ["دوا کا نام", "Dawa ka naam"],
  "For example Panadol or ibuprofen": ["مثلاً Panadol یا ibuprofen", "Masalan Panadol ya ibuprofen"],
  "Searching": ["تلاش جاری ہے", "Talash jari hai"],
  "No match in the local drug database.": ["مقامی ڈیٹا بیس میں کوئی مماثلت نہیں ملی۔", "Local database mein koi mutabiqat nahi mili."],
  "No exact match. Did you mean one of these?": ["بالکل مماثلت نہیں ملی۔ کیا آپ کا مطلب ان میں سے کوئی ہے؟", "Bilkul mutabiqat nahi mili. Kya aap ka matlab inmein se koi hai?"],
  "Dose": ["خوراک", "Khuraak"],
  "How often": ["کتنی بار", "Kitni baar"],
  "Dose times": ["خوراک کے اوقات", "Khuraak ke auqaat"],
  "Adding": ["شامل ہو رہی ہے", "Shamil ho rahi hai"],
  "Add medicine": ["دوا شامل کریں", "Dawa shamil karein"],
  "Pill photo": ["گولی کی تصویر", "Goli ki tasveer"],
  "Identify a pill": ["گولی پہچانیں", "Goli pehchanein"],
  "Prescription photo": ["نسخے کی تصویر", "Nuskhe ki tasveer"],
  "Read medicines from a photo": ["تصویر سے ادویات پڑھیں", "Tasveer se adwiyaat parhein"],
  "Reading the photo": ["تصویر پڑھی جا رہی ہے", "Tasveer parhi ja rahi hai"],
  "Model guesses": ["ماڈل کا اندازہ", "Model ka andaza"],
  "Use this": ["یہ استعمال کریں", "Yeh istemal karein"],
  "Read from the photo": ["تصویر سے پڑھا گیا", "Tasveer se parha gaya"],
  "Found in the prescription": ["نسخے میں ملا", "Nuskhe mein mila"],
  "All medicines from this prescription are added.": ["اس نسخے کی تمام دوائیں شامل ہو گئیں۔", "Is nuskhe ki tamam dawaiyan shamil ho gayin."],
  "Please confirm.": ["براہ کرم تصدیق کریں۔", "Barah-e-karam tasdeeq karein."],
  "Please confirm": ["براہ کرم تصدیق کریں", "Barah-e-karam tasdeeq karein"],
  "Not sure about this result. Please confirm before adding.": ["اس نتیجے کا یقین نہیں۔ شامل کرنے سے پہلے تصدیق کریں۔", "Is nateeje ka yaqeen nahi. Shamil karne se pehle tasdeeq karein."],
  "Choose a photo": ["تصویر چنیں", "Tasveer chunein"],
  "Lines that could not be matched": ["وہ سطریں جو ملائی نہ جا سکیں", "Woh satrein jo milai na ja sakein"],
  "High confidence": ["اعلیٰ یقین", "Ala yaqeen"],
  "Medium confidence": ["درمیانہ یقین", "Darmiyana yaqeen"],
  "Low confidence": ["کم یقین", "Kam yaqeen"],
  "High": ["زیادہ", "Zyada"],
  "Medium": ["درمیانہ", "Darmiyana"],
  "Low": ["کم", "Kam"],
  "Normal": ["نارمل", "Normal"],
  "Major": ["بڑا", "Bada"],
  "Moderate": ["درمیانہ", "Darmiyana"],
  "Minor": ["معمولی", "Maamooli"],
  "Serious": ["سنگین", "Sangeen"],
  "Drug interaction": ["دواؤں کا ردعمل", "Dawaon ka reaction"],
  "Duplicate medicine": ["دہری دوا", "Dohri dawa"],
  "Lab result": ["لیب نتیجہ", "Lab nateeja"],
  "Condition": ["بیماری", "Bimari"],
  "What to do:": ["کیا کریں:", "Kya karein:"],
  "No alerts": ["کوئی انتباہ نہیں", "Koi intibah nahi"],
  "Also sold as:": ["دوسرے نام:", "Doosre naam:"],
  "Edit": ["ترمیم", "Tarmeem"],
  "Remove": ["ہٹائیں", "Hatayein"],
  "Keep": ["رکھیں", "Rakhein"],
  "Save changes": ["تبدیلیاں محفوظ کریں", "Tabdeeliyan mehfooz karein"],
  "Saving": ["محفوظ ہو رہا ہے", "Mehfooz ho raha hai"],
  "Saved": ["محفوظ ہو گیا", "Mehfooz ho gaya"],
  "Removing": ["ہٹایا جا رہا ہے", "Hataya ja raha hai"],
  "Yes, remove": ["ہاں، ہٹا دیں", "Haan, hata dein"],
  "Cancel": ["منسوخ", "Cancel"],
  "Close": ["بند کریں", "Band karein"],
  "Try again": ["دوبارہ کوشش کریں", "Dobara koshish karein"],
  "Each circle is a medicine. A line means the two clash. Thicker and redder means more serious.": ["ہر دائرہ ایک دوا ہے۔ لائن کا مطلب ہے دونوں میں ٹکراؤ ہے۔ موٹی اور سرخ لائن زیادہ سنگین ہے۔", "Har daira aik dawa hai. Line ka matlab hai dono mein takrao hai. Moti aur surkh line zyada sangeen hai."],
  "Medicine network": ["ادویات کا جال", "Adwiyaat ka jaal"],
  "Select a line to see why two medicines clash, or select a medicine to see everything connected to it.": ["کوئی لائن چنیں تاکہ معلوم ہو دو ادویات میں ٹکراؤ کیوں ہے، یا کوئی دوا چنیں۔", "Koi line chunein taake maloom ho do adwiyaat mein takrao kyun hai, ya koi dawa chunein."],
  "No known interactions between these medicines.": ["ان ادویات کے درمیان کوئی معلوم ردعمل نہیں۔", "In adwiyaat ke darmiyan koi maloom reaction nahi."],
  "No interactions with the other medicines.": ["دوسری ادویات کے ساتھ کوئی ردعمل نہیں۔", "Doosri adwiyaat ke saath koi reaction nahi."],
  "Add at least two medicines to see how they connect.": ["کم از کم دو ادویات شامل کریں تاکہ ان کا تعلق دکھایا جا سکے۔", "Kam az kam do adwiyaat shamil karein taake un ka talluq dikhaya ja sake."],
  "Most connected:": ["سب سے زیادہ جڑی ہوئی:", "Sab se zyada juri hui:"],
  "Clear selection": ["انتخاب صاف کریں", "Intikhab saaf karein"],
  "All connections": ["تمام تعلقات", "Tamam talluqaat"],
  "Warnings from the patient profile and lab results": ["مریض کی پروفائل اور لیب نتائج سے انتباہات", "Mareez ki profile aur lab nataij se intibahaat"],
  "Allergies, conditions and age": ["الرجی، بیماریاں اور عمر", "Allergy, bimariyan aur umar"],
  "Loading graph": ["نقشہ کھل رہا ہے", "Naqsha khul raha hai"],
  "Upload a report, see what is high or low, and read it in simple Urdu.": ["رپورٹ اپ لوڈ کریں، دیکھیں کیا زیادہ یا کم ہے، اور آسان اردو میں پڑھیں۔", "Report upload karein, dekhein kya zyada ya kam hai, aur aasan Urdu mein parhein."],
  "Add a report": ["رپورٹ شامل کریں", "Report shamil karein"],
  "A photo or a PDF. It is read on this computer only.": ["تصویر یا PDF۔ یہ صرف اسی کمپیوٹر پر پڑھی جاتی ہے۔", "Tasveer ya PDF. Yeh sirf isi computer par parhi jati hai."],
  "Choose or drop a report here": ["رپورٹ یہاں چنیں یا ڈالیں", "Report yahan chunein ya daalein"],
  "Choose a lab report": ["لیب رپورٹ چنیں", "Lab report chunein"],
  "Reading the report": ["رپورٹ پڑھی جا رہی ہے", "Report parhi ja rahi hai"],
  "Enter values by hand": ["قدریں ہاتھ سے لکھیں", "Qadrein haath se likhein"],
  "Check what was read": ["جو پڑھا گیا اسے جانچیں", "Jo parha gaya usay janchein"],
  "Report date": ["رپورٹ کی تاریخ", "Report ki tareekh"],
  "Some values are marked Please confirm. Check them against the report before saving.": ["کچھ قدروں پر تصدیق کا نشان ہے۔ محفوظ کرنے سے پہلے رپورٹ سے ملا لیں۔", "Kuch qadron par tasdeeq ka nishan hai. Mehfooz karne se pehle report se mila lein."],
  "Search a test by name to add it": ["ٹیسٹ کا نام تلاش کر کے شامل کریں", "Test ka naam talash kar ke shamil karein"],
  "Search a test to add": ["شامل کرنے کے لیے ٹیسٹ تلاش کریں", "Shamil karne ke liye test talash karein"],
  "No test with this name in the list.": ["فہرست میں اس نام کا کوئی ٹیسٹ نہیں۔", "Fehrist mein is naam ka koi test nahi."],
  "Test not in the list? Add it yourself": ["ٹیسٹ فہرست میں نہیں؟ خود شامل کریں", "Test fehrist mein nahi? Khud shamil karein"],
  "Test name": ["ٹیسٹ کا نام", "Test ka naam"],
  "For example Vitamin K2": ["مثلاً Vitamin K2", "Masalan Vitamin K2"],
  "Result": ["نتیجہ", "Nateeja"],
  "Unit": ["اکائی", "Ikai"],
  "Reference minimum": ["حوالہ کم از کم", "Hawala kam az kam"],
  "Reference maximum": ["حوالہ زیادہ سے زیادہ", "Hawala zyada se zyada"],
  "Add to the list": ["فہرست میں شامل کریں", "Fehrist mein shamil karein"],
  "Save results": ["نتائج محفوظ کریں", "Nataij mehfooz karein"],
  "Other": ["دیگر", "Deegar"],
  "High and low values": ["زیادہ اور کم قدریں", "Zyada aur kam qadrein"],
  "No lab results yet. Add a report to see them here.": ["ابھی کوئی لیب نتیجہ نہیں۔ رپورٹ شامل کریں۔", "Abhi koi lab nateeja nahi. Report shamil karein."],
  "All results": ["تمام نتائج", "Tamam nataij"],
  "Lab and medicine warnings": ["لیب اور ادویات کے انتباہات", "Lab aur adwiyaat ke intibahaat"],
  "Medicines that do not suit your latest lab results.": ["وہ ادویات جو آپ کے تازہ لیب نتائج کے مطابق نہیں۔", "Woh adwiyaat jo aap ke taza lab nataij ke mutabiq nahi."],
  "No lab and medicine clashes found.": ["لیب اور ادویات میں کوئی ٹکراؤ نہیں ملا۔", "Lab aur adwiyaat mein koi takrao nahi mila."],
  "Loading lab reports": ["لیب رپورٹس کھل رہی ہیں", "Lab reports khul rahi hain"],
  "Type the test name.": ["ٹیسٹ کا نام لکھیں۔", "Test ka naam likhein."],
  "Type the result as a number.": ["نتیجہ عدد میں لکھیں۔", "Nateeja adad mein likhein."],
  "Type both the minimum and the maximum of the reference range.": ["حوالہ حد کی کم از کم اور زیادہ سے زیادہ دونوں قدریں لکھیں۔", "Hawala had ki kam az kam aur zyada se zyada dono qadrein likhein."],
  "The minimum must be smaller than the maximum.": ["کم از کم قدر زیادہ سے زیادہ سے چھوٹی ہونی چاہیے۔", "Kam az kam qadar zyada se zyada se chhoti honi chahiye."],
  "This test is already in the list.": ["یہ ٹیسٹ پہلے سے فہرست میں ہے۔", "Yeh test pehle se fehrist mein hai."],
  "No lab values were found. Try a clearer photo, or add the tests by hand below.": ["کوئی لیب قدر نہیں ملی۔ صاف تصویر آزمائیں، یا نیچے ہاتھ سے ٹیسٹ شامل کریں۔", "Koi lab qadar nahi mili. Saaf tasveer azmayein, ya neeche haath se test shamil karein."],
  "Results saved. Warnings and the safety score were updated.": ["نتائج محفوظ ہو گئے۔ انتباہات اور حفاظتی اسکور اپ ڈیٹ ہو گئے۔", "Nataij mehfooz ho gaye. Intibahaat aur hifazati score update ho gaye."],
  "Tap a dot on the body to see why that organ is under load. The dots and bars move when you add a medicine.": ["جسم پر کسی نقطے کو دبائیں تاکہ دیکھیں اس عضو پر بوجھ کیوں ہے۔ دوا شامل کرنے پر نقطے اور بار بدل جاتے ہیں۔", "Jism par kisi nuqte ko dabayein taake dekhein us uzv par bojh kyun hai. Dawa shamil karne par nuqte aur bar badal jate hain."],
  "A guide, not a diagnosis. Under 35 is low, 35 to 64 is moderate, 65 and above is high. The number on each dot is how many things add load.": ["یہ رہنمائی ہے، تشخیص نہیں۔ 35 سے کم کم، 35 سے 64 درمیانہ، 65 اور اس سے اوپر زیادہ ہے۔ ہر نقطے پر عدد بتاتا ہے کتنی چیزیں بوجھ بڑھا رہی ہیں۔", "Yeh rehnumai hai, tashkhees nahi. 35 se kam, kam; 35 se 64 darmiyana; 65 aur us se upar zyada hai. Har nuqte par adad batata hai kitni cheezein bojh barha rahi hain."],
  "All organs": ["تمام اعضا", "Tamam aaza"],
  "What adds load": ["بوجھ کیا بڑھاتا ہے", "Bojh kya barhata hai"],
  "Nothing is adding load right now.": ["اس وقت کوئی چیز بوجھ نہیں بڑھا رہی۔", "Is waqt koi cheez bojh nahi barha rahi."],
  "Loading organ load": ["اعضا کا بوجھ کھل رہا ہے", "Aaza ka bojh khul raha hai"],
  "Age": ["عمر", "Umar"],
  "Sex": ["جنس", "Jins"],
  "Male": ["مرد", "Mard"],
  "Female": ["عورت", "Aurat"],
  "Name": ["نام", "Naam"],
  "Type or photograph a medicine before you buy it. Nothing is added to the list until you add it yourself.": ["خریدنے سے پہلے دوا لکھیں یا اس کی تصویر لیں۔ جب تک آپ خود شامل نہ کریں، کچھ فہرست میں شامل نہیں ہوتا۔", "Kharidne se pehle dawa likhein ya us ki tasveer lein. Jab tak aap khud shamil na karein, kuch fehrist mein shamil nahi hota."],
  "Which medicine?": ["کون سی دوا؟", "Kaun si dawa?"],
  "For example Brufen or Augmentin": ["مثلاً Brufen یا Augmentin", "Masalan Brufen ya Augmentin"],
  "Checking medicine": ["دوا کی جانچ", "Dawa ki janch"],
  "The check looks at your current medicines, lab results, allergies, conditions and age. You get a clear answer, the reasons, and how much your safety score and organ load would change.": ["جانچ آپ کی موجودہ ادویات، لیب نتائج، الرجی، بیماریوں اور عمر کو دیکھتی ہے۔ آپ کو واضح جواب، وجوہات اور اسکور میں تبدیلی ملتی ہے۔", "Janch aap ki mojooda adwiyaat, lab nataij, allergy, bimariyon aur umar ko dekhti hai. Aap ko wazeh jawab, wajuhaat aur score mein tabdeeli milti hai."],
  "Ask your doctor about these": ["ان کے بارے میں اپنے ڈاکٹر سے پوچھیں", "Un ke bare mein apne doctor se poochein"],
  "Go to My Medicines to add it": ["شامل کرنے کے لیے میری ادویات میں جائیں", "Shamil karne ke liye Meri Adwiyaat mein jayein"],
  "This is a safety helper, not medical advice.": ["یہ حفاظتی مددگار ہے، طبی مشورہ نہیں۔", "Yeh hifazati madadgar hai, tibbi mashwara nahi."],
  "Reminders could not be loaded.": ["یاد دہانیاں نہیں کھل سکیں۔", "Yaad dahaniyan nahi khul sakein."],
  "Today's reminders": ["آج کی یاد دہانیاں", "Aaj ki yaad dahaniyan"],
  "Also show on screen outside the app": ["ایپ سے باہر بھی اسکرین پر دکھائیں", "App se bahar bhi screen par dikhayein"],
  "No dose times are set. Add dose times when adding a medicine.": ["کوئی خوراک کا وقت مقرر نہیں۔ دوا شامل کرتے وقت وقت لکھیں۔", "Koi khuraak ka waqt muqarrar nahi. Dawa shamil karte waqt waqt likhein."],
  "Ramadan mode": ["رمضان موڈ", "Ramzan mode"],
  "Moves every dose between Iftar and Suhoor. Your saved dose times are not changed.": ["ہر خوراک کو افطار اور سحری کے درمیان کر دیتا ہے۔ آپ کے محفوظ اوقات نہیں بدلتے۔", "Har khuraak ko iftar aur sehri ke darmiyan kar deta hai. Aap ke mehfooz auqaat nahi badalte."],
  "Suhoor": ["سحری", "Sehri"],
  "Iftar": ["افطار", "Iftar"],
  "Morning": ["صبح", "Subah"],
  "Afternoon": ["دوپہر", "Dopehar"],
  "Evening": ["شام", "Shaam"],
  "Night": ["رات", "Raat"],
  "Mark": ["نشان لگائیں", "Nishan lagayein"],
  "Unmark": ["نشان ہٹائیں", "Nishan hatayein"],
  "Time for your medicine": ["دوا کا وقت ہو گیا", "Dawa ka waqt ho gaya"],
  "Mark as taken": ["لی ہوئی نشان زد کریں", "Li hui nishan zad karein"],
  "Dismiss": ["بند کریں", "Band karein"],
  "Profiles": ["پروفائلز", "Profiles"],
  "Selected": ["منتخب", "Muntakhab"],
  "Switch": ["بدلیں", "Badlein"],
  "Add a profile": ["پروفائل شامل کریں", "Profile shamil karein"],
  "Add profile": ["پروفائل شامل کریں", "Profile shamil karein"],
  "Conditions, separated by commas": ["بیماریاں، کاما سے الگ کریں", "Bimariyan, comma se alag karein"],
  "Allergies, separated by commas": ["الرجی، کاما سے الگ کریں", "Allergy, comma se alag karein"],
  "Asthma, High blood pressure": ["دمہ، ہائی بلڈ پریشر", "Dama, High blood pressure"],
  "Penicillin": ["پینسلین", "Penicillin"],
  "Doses taken today": ["آج لی گئی خوراکیں", "Aaj li gayi khuraakein"],
  "The local engine is not reachable": ["مقامی انجن سے رابطہ نہیں ہو رہا", "Local engine se rabta nahi ho raha"],
  "Start the project with docker compose up and try again.": ["docker compose up سے پراجیکٹ چلائیں اور دوبارہ کوشش کریں۔", "docker compose up se project chalayein aur dobara koshish karein."],
  "Ask about food, medicine habits and first aid. Answers come only from the local knowledge base, with sources.": ["کھانے، دوا کی عادات اور ابتدائی طبی امداد کے بارے میں پوچھیں۔ جوابات صرف مقامی معلومات سے ملتے ہیں، حوالوں کے ساتھ۔", "Khane, dawa ki aadaat aur ibtidai tibbi imdad ke bare mein poochein. Jawabat sirf local maloomat se milte hain, hawalon ke saath."],
  "Your chats": ["آپ کی چیٹس", "Aap ki chats"],
  "Your chats are saved here with a heading taken from your first question.": ["آپ کی چیٹس یہاں پہلے سوال کے عنوان کے ساتھ محفوظ ہوتی ہیں۔", "Aap ki chats yahan pehle sawal ke unwan ke saath mehfooz hoti hain."],
  "Use my profile": ["میری پروفائل استعمال کریں", "Meri profile istemal karein"],
  "New chat": ["نئی چیٹ", "Nayi chat"],
  "Try one of these": ["ان میں سے کوئی آزمائیں", "Inmein se koi azmayein"],
  "The assistant does not diagnose, does not give medicine doses and never tells you to stop or change a prescribed medicine. In an emergency call 1122.": ["مددگار تشخیص نہیں کرتا، دوا کی خوراک نہیں بتاتا اور تجویز کردہ دوا بند یا تبدیل کرنے کو نہیں کہتا۔ ایمرجنسی میں 1122 پر کال کریں۔", "Madadgar tashkhees nahi karta, dawa ki khuraak nahi batata aur tajweez kardah dawa band ya tabdeel karne ko nahi kehta. Emergency mein 1122 par call karein."],
  "Ask": ["پوچھیں", "Poochein"],
  "Type your question": ["اپنا سوال لکھیں", "Apna sawal likhein"],
  "Speak your question": ["اپنا سوال بولیں", "Apna sawal bolein"],
  "Type with your voice": ["آواز سے لکھیں", "Awaz se likhein"],
  "Stop voice typing": ["آواز سے لکھنا بند کریں", "Awaz se likhna band karein"],
  "Listening... speak now": ["سن رہا ہے... اب بولیں", "Sun raha hai... ab bolein"],
  "Listen": ["سنیں", "Sunein"],
  "Stop": ["روکیں", "Rokein"],
  "Edit this question": ["یہ سوال بدلیں", "Yeh sawal badlein"],
  "Edit your question": ["اپنا سوال بدلیں", "Apna sawal badlein"],
  "Your question": ["آپ کا سوال", "Aap ka sawal"],
  "Send again": ["دوبارہ بھیجیں", "Dobara bhejein"],
  "General information only. It does not replace a doctor or pharmacist.": ["صرف عمومی معلومات۔ یہ ڈاکٹر یا فارماسسٹ کا متبادل نہیں۔", "Sirf umoomi maloomat. Yeh doctor ya pharmacist ka mutabadil nahi."],
  "This may be an emergency. Call 1122 now or go to the nearest emergency room.": ["یہ ایمرجنسی ہو سکتی ہے۔ ابھی 1122 پر کال کریں یا قریبی ایمرجنسی روم جائیں۔", "Yeh emergency ho sakti hai. Abhi 1122 par call karein ya qareebi emergency room jayein."],
  "No confident answer": ["پُراعتماد جواب نہیں", "Puraetemad jawab nahi"],
  "Searching the knowledge base and writing the reply.": ["معلومات میں تلاش اور جواب لکھا جا رہا ہے۔", "Maloomat mein talash aur jawab likha ja raha hai."],
  "Voice typing works in Google Chrome and Microsoft Edge.": ["آواز سے لکھنا Google Chrome اور Microsoft Edge میں کام کرتا ہے۔", "Awaz se likhna Google Chrome aur Microsoft Edge mein kaam karta hai."],
  "What will be here": ["یہاں کیا ہوگا", "Yahan kya hoga"],
  "Privacy": ["رازداری", "Raazdari"],
  "Security": ["سیکیورٹی", "Security"],
  "Change password": ["پاس ورڈ بدلیں", "Password badlein"],
  "Current password": ["موجودہ پاس ورڈ", "Mojooda password"],
  "New password": ["نیا پاس ورڈ", "Naya password"],
  "Repeat new password": ["نیا پاس ورڈ دوبارہ لکھیں", "Naya password dobara likhein"],
  "At least 10 characters.": ["کم از کم 10 حروف۔", "Kam az kam 10 huroof."],
  "Signed-in devices": ["سائن اِن ڈیوائسز", "Sign in devices"],
  "This device": ["یہ ڈیوائس", "Yeh device"],
  "Sign out of all devices": ["تمام ڈیوائسز سے سائن آؤٹ", "Tamam devices se sign out"],
  "Personalise assistant answers": ["مددگار کے جوابات ذاتی بنائیں", "Madadgar ke jawabat zaati banayein"],
  "My data": ["میرا ڈیٹا", "Mera data"],
  "Export my data": ["میرا ڈیٹا ایکسپورٹ کریں", "Mera data export karein"],
  "Delete my account": ["میرا اکاؤنٹ حذف کریں", "Mera account hazf karein"],
  "Delete everything": ["سب کچھ حذف کریں", "Sab kuch hazf karein"],
  "My activity": ["میری سرگرمی", "Meri sargarmi"],
  "The latest things done with this account.": ["اس اکاؤنٹ سے ہونے والے تازہ کام۔", "Is account se hone wale taza kaam."],
  "Nothing yet.": ["ابھی کچھ نہیں۔", "Abhi kuch nahi."],
  "Demo account": ["ڈیمو اکاؤنٹ", "Demo account"],
  "Save name": ["نام محفوظ کریں", "Naam mehfooz karein"],
  "Type your password to confirm": ["تصدیق کے لیے پاس ورڈ لکھیں", "Tasdeeq ke liye password likhein"],
  "Username": ["صارف نام", "Username"],
  "Password": ["پاس ورڈ", "Password"],
  "Your name": ["آپ کا نام", "Aap ka naam"],
  "Create account": ["اکاؤنٹ بنائیں", "Account banayein"],
  "Create your account": ["اپنا اکاؤنٹ بنائیں", "Apna account banayein"],
  "Forgot password": ["پاس ورڈ بھول گئے", "Password bhool gaye"],
  "Reset your password": ["پاس ورڈ ری سیٹ کریں", "Password reset karein"],
  "Set new password": ["نیا پاس ورڈ لگائیں", "Naya password lagayein"],
  "Try the demo account": ["ڈیمو اکاؤنٹ آزمائیں", "Demo account azmayein"],
  "Know your medicines.": ["اپنی ادویات کو جانیں۔", "Apni adwiyaat ko jaanein."],
  "Stay safe.": ["محفوظ رہیں۔", "Mehfooz rahein."],
  "Catches unsafe medicine mixes": ["غیر محفوظ ادویات کا امتزاج پکڑتا ہے", "Ghair mehfooz adwiyaat ka imtezaj pakadta hai"],
  "Reads your reports": ["آپ کی رپورٹس پڑھتا ہے", "Aap ki reports parhta hai"],
  "Private and offline": ["نجی اور آف لائن", "Nijji aur offline"],
  "Welcome back. Enter your details to continue.": ["خوش آمدید۔ جاری رکھنے کے لیے تفصیلات لکھیں۔", "Khush aamdeed. Jaari rakhne ke liye tafseelat likhein."],
  "Signing in": ["سائن اِن ہو رہا ہے", "Sign in ho raha hai"],
  "Creating account": ["اکاؤنٹ بن رہا ہے", "Account ban raha hai"],
  "Language": ["زبان", "Zaban"],
  "Theme": ["تھیم", "Theme"],
  "Appearance": ["ظاہری شکل", "Zahiri shakal"],
  "Dark Glass": ["گہرا شیشہ", "Dark Glass"],
  "Light Purple Glass": ["ہلکا جامنی شیشہ", "Light Purple Glass"],
  "Soft Skeuomorphic": ["نرم انداز", "Soft Skeuomorphic"],
  "Change photo": ["تصویر بدلیں", "Tasveer badlein"],
  "Upload photo": ["تصویر اپ لوڈ کریں", "Tasveer upload karein"],
  "Remove photo": ["تصویر ہٹائیں", "Tasveer hatayein"],
  "People and accounts": ["افراد اور اکاؤنٹس", "Afraad aur accounts"],
  "Profile and photo": ["پروفائل اور تصویر", "Profile aur tasveer"],
  "Choose the language of the whole app.": ["پوری ایپ کی زبان چنیں۔", "Poori app ki zaban chunein."],
  "Choose how the app looks.": ["ایپ کی شکل چنیں۔", "App ki shakal chunein."],
  "Settings and account": ["ترتیبات اور اکاؤنٹ", "Settings aur account"],

  "Generic:": ["جنرک:", "Generic:"],
  "Medicine": ["دوا", "Dawa"],
  "Existing condition": ["موجودہ بیماری", "Mojooda bimari"],
  "Kidney": ["گردے", "Gurde"],
  "Liver": ["جگر", "Jigar"],
  "Stomach": ["معدہ", "Meda"],
  "Good": ["اچھا", "Achha"],
  "High risk": ["زیادہ خطرہ", "Zyada khatra"],
  "Needs attention": ["توجہ درکار", "Tawajjo darkar"],
  "No change": ["کوئی تبدیلی نہیں", "Koi tabdeeli nahi"],
  "Tablet": ["گولی", "Goli"],
  "Capsule": ["کیپسول", "Capsule"],
  "Syrup": ["شربت", "Sharbat"],
  "Powder": ["پاؤڈر", "Powder"],
  "Injection": ["انجیکشن", "Injection"],
  "Inhaler": ["انہیلر", "Inhaler"],
  "Once daily": ["دن میں ایک بار", "Din mein aik baar"],
  "Twice daily": ["دن میں دو بار", "Din mein do baar"],
  "Three times daily": ["دن میں تین بار", "Din mein teen baar"],
  "Four times daily": ["دن میں چار بار", "Din mein chaar baar"],
  "When needed": ["ضرورت پر", "Zaroorat par"],
  "tomorrow": ["کل", "Kal"],
  "now": ["ابھی", "Abhi"],
    "Do not buy yet": ["ابھی نہ خریدیں", "Abhi na kharidein"],
  "Ask your pharmacist first": ["پہلے فارماسسٹ سے پوچھیں", "Pehle pharmacist se poochein"],
  "Small concerns only": ["صرف معمولی خدشات", "Sirf maamooli khadshaat"],
  "No problems found": ["کوئی مسئلہ نہیں ملا", "Koi masla nahi mila"],
  "This medicine has a serious problem with your health profile. Ask your doctor or pharmacist before you buy it.": ["اس دوا میں آپ کی صحت کی پروفائل کے ساتھ سنگین مسئلہ ہے۔ خریدنے سے پہلے ڈاکٹر یا فارماسسٹ سے پوچھیں۔", "Is dawa mein aap ki sehat ki profile ke saath sangeen masla hai. Kharidne se pehle doctor ya pharmacist se poochein."],
  "This medicine may cause a problem. A pharmacist can tell you if it is safe for you.": ["یہ دوا مسئلہ پیدا کر سکتی ہے۔ فارماسسٹ بتا سکتا ہے کہ یہ آپ کے لیے محفوظ ہے یا نہیں۔", "Yeh dawa masla paida kar sakti hai. Pharmacist bata sakta hai ke yeh aap ke liye mehfooz hai ya nahi."],
  "Only minor notes were found. Read them before you buy.": ["صرف معمولی نکات ملے ہیں۔ خریدنے سے پہلے انہیں پڑھ لیں۔", "Sirf maamooli nukat mile hain. Kharidne se pehle unhein parh lein."],
  "No known problem in the local database. This does not prove it is safe, so still follow your doctor's advice.": ["مقامی ڈیٹا بیس میں کوئی معلوم مسئلہ نہیں۔ اس سے یہ ثابت نہیں ہوتا کہ دوا محفوظ ہے، اس لیے ڈاکٹر کے مشورے پر عمل کریں۔", "Local database mein koi maloom masla nahi. Is se yeh sabit nahi hota ke dawa mehfooz hai, is liye doctor ke mashwaray par amal karein."],
  "Do not take it. Ask the doctor for a different medicine.": ["نہ لیں۔ ڈاکٹر سے دوسری دوا کے بارے میں پوچھیں۔", "Na lein. Doctor se doosri dawa ke bare mein poochein."],
  "Use only one of them. Ask the pharmacist which one to keep.": ["ان میں سے صرف ایک استعمال کریں۔ فارماسسٹ سے پوچھیں کون سی رکھنی ہے۔", "Un mein se sirf aik istemal karein. Pharmacist se poochein kaun si rakhni hai."],
  "Updated": ["اپ ڈیٹ ہو گیا", "Update ho gaya"],
  "One profile for each person. Every check, lab result and reminder follows the selected profile.": ["ہر فرد کے لیے ایک پروفائل۔ ہر جانچ، لیب نتیجہ اور یاد دہانی منتخب پروفائل کے مطابق ہوتی ہے۔", "Har fard ke liye aik profile. Har janch, lab nateeja aur yaad dahani muntakhab profile ke mutabiq hoti hai."],
  "Every dose for the selected profile. Add, edit or switch profiles in Settings.": ["منتخب پروفائل کی ہر خوراک۔ پروفائل شامل کرنے، بدلنے یا تبدیل کرنے کے لیے ترتیبات کھولیں۔", "Muntakhab profile ki har khuraak. Profile shamil karne, badalne ya tabdeel karne ke liye Settings kholein."],
    "Changed profile picture": ["پروفائل کی تصویر بدلی", "Profile ki tasveer badli"],
  "Added a medicine": ["دوا شامل کی", "Dawa shamil ki"],
  "Removed a medicine": ["دوا ہٹائی", "Dawa hatayi"],
  "Edited a medicine": ["دوا میں ترمیم کی", "Dawa mein tarmeem ki"],
  "Ran Check Before You Buy": ["خریدنے سے پہلے جانچ چلائی", "Kharidne se pehle janch chalayi"],
  "Uploaded a lab report": ["لیب رپورٹ اپ لوڈ کی", "Lab report upload ki"],
  "Saved lab results": ["لیب نتائج محفوظ کیے", "Lab nataij mehfooz kiye"],
  "Deleted a lab result": ["لیب نتیجہ حذف کیا", "Lab nateeja hazf kiya"],
  "Read a prescription photo": ["نسخے کی تصویر پڑھی", "Nuskhe ki tasveer parhi"],
  "Identified a pill photo": ["گولی کی تصویر پہچانی", "Goli ki tasveer pehchani"],
  "Added a profile": ["پروفائل شامل کی", "Profile shamil ki"],
  "Edited a profile": ["پروفائل میں ترمیم کی", "Profile mein tarmeem ki"],
  "Deleted a profile": ["پروفائل حذف کی", "Profile hazf ki"],
  "Asked the Health Assistant": ["صحت کے مددگار سے سوال پوچھا", "Sehat ke madadgar se sawal poocha"],
  "Cleared assistant history": ["مددگار کی ہسٹری صاف کی", "Madadgar ki history saaf ki"],
  "Created the account": ["اکاؤنٹ بنایا", "Account banaya"],
  "Changed name": ["نام بدلا", "Naam badla"],
  "Changed password": ["پاس ورڈ بدلا", "Password badla"],
  "Exported my data": ["میرا ڈیٹا ایکسپورٹ کیا", "Mera data export kiya"],
  "Changed assistant setting": ["مددگار کی ترتیب بدلی", "Madadgar ki tarteeb badli"],
  "Signed out of all devices": ["تمام ڈیوائسز سے سائن آؤٹ کیا", "Tamam devices se sign out kiya"],
  "No admin has opened your data.": ["کسی ایڈمن نے آپ کا ڈیٹا نہیں کھولا۔", "Kisi admin ne aap ka data nahi khola."],
  "Times an admin opened my data": ["ایڈمن نے میرا ڈیٹا کتنی بار کھولا", "Admin ne mera data kitni baar khola"],
  "When on, the Health Assistant may use the medicines, allergies and conditions of the profile you choose. When off, it answers in general terms.": ["آن ہو تو صحت کا مددگار آپ کی چنی ہوئی پروفائل کی ادویات، الرجی اور بیماریاں استعمال کر سکتا ہے۔ آف ہو تو عمومی جواب دیتا ہے۔", "On ho to sehat ka madadgar aap ki chuni hui profile ki adwiyaat, allergy aur bimariyan istemal kar sakta hai. Off ho to umoomi jawab deta hai."],
  "Your password is stored only as a hash. An admin can reset or disable your account but can never read your password. Admins can open your profiles to give support, and every time they do it appears below.": ["آپ کا پاس ورڈ صرف ہیش کی شکل میں محفوظ ہوتا ہے۔ ایڈمن آپ کا اکاؤنٹ ری سیٹ یا بند کر سکتا ہے مگر آپ کا پاس ورڈ کبھی نہیں پڑھ سکتا۔ ایڈمن مدد کے لیے آپ کی پروفائلز کھول سکتے ہیں اور ہر بار نیچے درج ہوتا ہے۔", "Aap ka password sirf hash ki shakal mein mehfooz hota hai. Admin aap ka account reset ya band kar sakta hai magar aap ka password kabhi nahi parh sakta. Admin madad ke liye aap ki profiles khol sakte hain aur har baar neeche darj hota hai."],
  "Take a copy of everything, or remove the account and all its data from this computer.": ["ہر چیز کی کاپی لیں، یا اکاؤنٹ اور اس کا سارا ڈیٹا اس کمپیوٹر سے ہٹا دیں۔", "Har cheez ki copy lein, ya account aur us ka saara data is computer se hata dein."],
  "This cannot be undone. All profiles, medicines, lab results and chats are deleted.": ["یہ عمل واپس نہیں ہو سکتا۔ تمام پروفائلز، ادویات، لیب نتائج اور چیٹس حذف ہو جائیں گی۔", "Yeh amal wapas nahi ho sakta. Tamam profiles, adwiyaat, lab nataij aur chats hazf ho jayengi."],
  "Account details could not be loaded.": ["اکاؤنٹ کی تفصیل نہیں کھل سکی۔", "Account ki tafseel nahi khul saki."],
  "The two new passwords do not match": ["دونوں نئے پاس ورڈ مختلف ہیں", "Dono naye password mukhtalif hain"],
  "Password changed. Other devices were signed out.": ["پاس ورڈ بدل گیا۔ دوسری ڈیوائسز سائن آؤٹ ہو گئیں۔", "Password badal gaya. Doosri devices sign out ho gayin."],
  "Your file was downloaded.": ["آپ کی فائل ڈاؤن لوڈ ہو گئی۔", "Aap ki file download ho gayi."],
  "This is the shared demo account with sample data. Its password and photo cannot be changed and the account cannot be deleted here. Create your own account to keep your real information.": ["یہ نمونے کے ڈیٹا والا مشترکہ ڈیمو اکاؤنٹ ہے۔ اس کا پاس ورڈ اور تصویر نہیں بدلی جا سکتی اور اکاؤنٹ یہاں حذف نہیں ہو سکتا۔ اپنی اصل معلومات رکھنے کے لیے اپنا اکاؤنٹ بنائیں۔", "Yeh namoone ke data wala mushtarka demo account hai. Is ka password aur tasveer nahi badli ja sakti aur account yahan hazf nahi ho sakta. Apni asal maloomat rakhne ke liye apna account banayein."],
  "Voice typing uses your browser's speech service, so it needs internet. To speak Urdu, choose اردو or Roman Urdu in Settings first (English listens for English). Spoken Urdu is typed in Urdu script. Urdu answers are read with an Urdu voice on this computer if there is one, otherwise with the offline voice built into the server.": ["آواز سے لکھنا آپ کے براؤزر کی آواز کی سروس استعمال کرتا ہے، اس لیے انٹرنیٹ چاہیے۔ اردو بولنے کے لیے پہلے ترتیبات میں اردو یا Roman Urdu چنیں (انگریزی میں انگریزی سنی جاتی ہے)۔ بولی گئی اردو اردو رسم الخط میں لکھی جاتی ہے۔ اردو جوابات اس کمپیوٹر پر اردو آواز سے پڑھے جاتے ہیں اگر موجود ہو، ورنہ سرور کی آف لائن آواز سے۔", "Awaz se likhna aap ke browser ki awaz ki service istemal karta hai, is liye internet chahiye. Urdu bolne ke liye pehle Settings mein Urdu ya Roman Urdu chunein (English mein English suni jati hai). Boli gayi Urdu Urdu rasm-ul-khat mein likhi jati hai. Urdu jawabat is computer par Urdu awaz se parhe jate hain agar mojood ho, warna server ki offline awaz se."],
  "No language model installed. Answers show the matching passages from the knowledge base.": ["کوئی لینگویج ماڈل نصب نہیں۔ جوابات میں معلومات سے ملتے جلتے حصے دکھائے جاتے ہیں۔", "Koi language model install nahi. Jawabat mein maloomat se milte julte hisse dikhaye jate hain."],
  "% above or below normal": ["% نارمل سے اوپر یا نیچے", "% normal se upar ya neeche"],
  "Allergy": ["الرجی", "Allergy"],
  "Voice reply: On": ["آواز میں جواب: آن", "Awaz mein jawab: On"],
  "Voice reply: Off": ["آواز میں جواب: آف", "Awaz mein jawab: Off"],
};

export const PATTERNS = [
  [/^(\d+) of (\d+) doses taken$/, (m) => ({ ur: `${m[2]} میں سے ${m[1]} خوراکیں لی گئیں`, ro: `${m[2]} mein se ${m[1]} khuraakein li gayin` })],
  [/^(\d+) medicines?, (\d+) alerts?(?:, (\d+) major)?$/, (m) => ({
    ur: `${m[1]} ادویات، ${m[2]} انتباہات${m[3] ? `، ${m[3]} بڑے` : ""}`,
    ro: `${m[1]} adwiyaat, ${m[2]} intibahaat${m[3] ? `, ${m[3]} bade` : ""}`,
  })],
  [/^(\d+) years?, (Male|Female)$/, (m) => ({ ur: `${m[1]} سال، ${m[2] === "Male" ? "مرد" : "عورت"}`, ro: `${m[1]} saal, ${m[2] === "Male" ? "mard" : "aurat"}` })],
  [/^(\d+) in total$/, (m) => ({ ur: `کل ${m[1]}`, ro: `Kul ${m[1]}` })],
  [/^Pop-up reminders (on|off)$/, (m) => ({ ur: `پاپ اپ یاد دہانیاں ${m[1] === "on" ? "آن" : "آف"}`, ro: `Pop-up yaad dahaniyan ${m[1] === "on" ? "on" : "off"}` })],
  [/^(\d+) outside the normal range$/, (m) => ({ ur: `${m[1]} نارمل حد سے باہر`, ro: `${m[1]} normal had se bahar` })],
  [/^(High|Moderate|Low) load, (\d+) percent$/, (m) => ({ ur: `${{ High: "زیادہ", Moderate: "درمیانہ", Low: "کم" }[m[1]]} بوجھ، ${m[2]} فیصد`, ro: `${{ High: "Zyada", Moderate: "Darmiyana", Low: "Kam" }[m[1]]} bojh, ${m[2]} faisad` })],
  [/^Normal (.+) to (.+)$/, (m) => ({ ur: `نارمل ${m[1]} سے ${m[2]}`, ro: `Normal ${m[1]} se ${m[2]}` })],
  [/^Confidence: (High|Medium|Low)$/, (m) => ({ ur: `یقین: ${{ High: "اعلیٰ", Medium: "درمیانہ", Low: "کم" }[m[1]]}`, ro: `Yaqeen: ${{ High: "Ala", Medium: "Darmiyana", Low: "Kam" }[m[1]]}` })],
  [/^(\d+) alerts?$/, (m) => ({ ur: `${m[1]} انتباہات`, ro: `${m[1]} intibahaat` })],
];

const SEV = { Serious: ["سنگین", "Sangeen"], Moderate: ["درمیانہ", "Darmiyana"], Minor: ["معمولی", "Maamooli"] };
const ORGAN = { kidney: ["گردے", "Gurde"], liver: ["جگر", "Jigar"], stomach: ["معدہ", "Meda"] };
const FREQ = {
  "once daily": ["دن میں ایک بار", "din mein aik baar"],
  "twice daily": ["دن میں دو بار", "din mein do baar"],
  "three times daily": ["دن میں تین بار", "din mein teen baar"],
  "four times daily": ["دن میں چار بار", "din mein chaar baar"],
  "when needed": ["ضرورت پر", "zaroorat par"],
};
const FORM = { Tablet: ["گولی", "Goli"], Capsule: ["کیپسول", "Capsule"], Syrup: ["شربت", "Sharbat"], Powder: ["پاؤڈر", "Powder"], Injection: ["انجیکشن", "Injection"], Inhaler: ["انہیلر", "Inhaler"] };
const LEVEL = { low: ["کم", "kam"], high: ["زیادہ", "zyada"] };

const firstOf = (text, sep) => {
  const cut = text.indexOf(sep);
  return cut === -1 ? text : text.slice(0, cut + sep.length - 1);
};

export const EXTRA = {};
const FIRST = {};
for (const [en, ur, ro] of SENTENCES) {
  EXTRA[en] = [ur, ro];
  const cutEn = en.indexOf(". ");
  const enFirst = cutEn === -1 ? en : en.slice(0, cutEn + 1);
  const cutUr = ur.indexOf("۔ ");
  const cutRo = ro.indexOf(". ");
  FIRST[enFirst] = [cutUr === -1 ? ur : ur.slice(0, cutUr + 1), cutRo === -1 ? ro : ro.slice(0, cutRo + 1)];
}
for (const [en, ur, ro] of CLASSES) EXTRA[en] = [ur, ro];
for (const [en, ur, ro] of LANDING) EXTRA[en] = [ur, ro];
for (const [en, pair] of Object.entries(LAB_NAMES)) if (!EXTRA[en]) EXTRA[en] = pair;

const labNames = Object.keys(LAB_NAMES).sort((a, b) => b.length - a.length);
const escape = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const LAB_CONTEXT = new RegExp(`^(${labNames.map(escape).join("|")}) ([\\d.,]+) (.+) \\((low|high)\\)$`);
const LAB_SOURCE = new RegExp(`^(${labNames.map(escape).join("|")}) (low|high)$`);

const pick = (pair, lang) => pair[lang === "ur" ? 0 : 1];
const both = (fn) => ({ ur: fn("ur"), ro: fn("ro").replace(/،/g, ",") });

const listJoin = (names, lang) => {
  const and = lang === "ur" ? "اور" : "aur";
  if (names.length < 2) return names.join("");
  return `${names.slice(0, -1).join("، ")} ${and} ${names[names.length - 1]}`;
};

PATTERNS.push(
  [/^(\d+) different salts?$/, (m) => ({ ur: `${m[1]} مختلف سالٹ`, ro: `${m[1]} mukhtalif salt` })],
  [/^(\d+) major, needs attention$/, (m) => ({ ur: `${m[1]} بڑا، توجہ درکار`, ro: `${m[1]} bada, tawajjo darkar` })],
  [/^(Kidney|Liver|Stomach), (\d+)%$/, (m) => both((l) => `${pick(ORGAN[m[1].toLowerCase()], l)}، ${m[2]}%`)],
  [/^(.+?)(?: \+(\d+) more)?, (tomorrow|now|in \d+ min|in \d+ h(?: \d+ min)?)$/, (m) => {
    const when = (l) => {
      if (m[3] === "tomorrow") return l === "ur" ? "کل" : "kal";
      if (m[3] === "now") return l === "ur" ? "ابھی" : "abhi";
      const h = m[3].match(/in (\d+) h/);
      const mi = m[3].match(/(\d+) min/);
      const parts = [];
      if (h) parts.push(l === "ur" ? `${h[1]} گھنٹے` : `${h[1]} ghante`);
      if (mi) parts.push(l === "ur" ? `${mi[1]} منٹ` : `${mi[1]} minute`);
      return l === "ur" ? `${parts.join(" ")} میں` : `${parts.join(" ")} mein`;
    };
    return both((l) => `${m[1]}${m[2] ? (l === "ur" ? ` اور ${m[2]} مزید` : ` aur ${m[2]} mazeed`) : ""}، ${when(l)}`);
  }],
  [/^View all (\d+)$/, (m) => ({ ur: `تمام ${m[1]} دیکھیں`, ro: `Tamam ${m[1]} dekhein` })],
  [/^Local database: (\d+) salts, (\d+) brands, (\d+) known interactions\. MEDILENS is a safety helper\. It does not replace a doctor or pharmacist\.$/, (m) => ({
    ur: `مقامی ڈیٹا بیس: ${m[1]} سالٹ، ${m[2]} برانڈ، ${m[3]} معلوم ردعمل۔ MEDILENS ایک حفاظتی مددگار ہے۔ یہ ڈاکٹر یا فارماسسٹ کا متبادل نہیں۔`,
    ro: `Local database: ${m[1]} salt, ${m[2]} brand, ${m[3]} maloom reaction. MEDILENS aik hifazati madadgar hai. Yeh doctor ya pharmacist ka mutabadil nahi.`,
  })],
  [/^Allergy: (.+)$/, (m) => ({ ur: `الرجی: ${m[1]}`, ro: `Allergy: ${m[1]}` })],
  [/^Age (\d+)$/, (m) => ({ ur: `عمر ${m[1]}`, ro: `Umar ${m[1]}` })],
  [/^(Serious|Moderate|Minor): (\d+)$/, (m) => both((l) => `${pick(SEV[m[1]], l)}: ${m[2]}`)],
  [/^Most connected: (.+)$/, (m) => ({ ur: `سب سے زیادہ جڑی ہوئی: ${m[1]}`, ro: `Sab se zyada juri hui: ${m[1]}` })],
  [/^(.+), (once daily|twice daily|three times daily|four times daily|when needed)$/i, (m) => both((l) => `${m[1]}، ${pick(FREQ[m[2].toLowerCase()], l)}`)],
  [/^(.+), (Tablet|Capsule|Syrup|Powder|Injection|Inhaler)$/, (m) => both((l) => `${m[1]}، ${pick(FORM[m[2]], l)}`)],
  [/^(.+) (\d+(?:\.\d+)?) ?(.*), contains (.+)$/, (m) => ({ ur: `${m[1]} ${m[2]} ${m[3]}، اس میں ${m[4]} ہے`, ro: `${m[1]} ${m[2]} ${m[3]}, is mein ${m[4]} hai` })],
  [/^(\d+)% to (\d+)%$/, (m) => ({ ur: `${m[1]}% سے ${m[2]}%`, ro: `${m[1]}% se ${m[2]}%` })],
  [LAB_CONTEXT, (m) => both((l) => `${pick(LAB_NAMES[m[1]], l)} ${m[2]} ${m[3]} (${pick(LEVEL[m[4]], l)})`)],
  [LAB_SOURCE, (m) => both((l) => `${pick(LAB_NAMES[m[1]], l)} ${pick(LEVEL[m[2]], l)}`)],
  [/^(\d+) of (\d+) results are outside the normal range\.(?: \((.+)\))?$/, (m) => ({
    ur: `${m[2]} میں سے ${m[1]} نتائج نارمل حد سے باہر ہیں۔${m[3] ? ` (${m[3]})` : ""}`,
    ro: `${m[2]} mein se ${m[1]} nataij normal had se bahar hain.${m[3] ? ` (${m[3]})` : ""}`,
  })],
  [/^Report date (.+)$/, (m) => ({ ur: `رپورٹ کی تاریخ ${m[1]}`, ro: `Report ki tareekh ${m[1]}` })],
  [/^Since (.+)$/, (m) => ({ ur: `${m[1]} سے`, ro: `${m[1]} se` })],
  [/^Local model ready \((.+)\): (.+)$/, (m) => ({ ur: `مقامی ماڈل تیار ہے (${m[1]}): ${m[2]}`, ro: `Local model tayyar hai (${m[1]}): ${m[2]}` })],
  [/^(.+) · (\d+) questions?$/, (m) => ({ ur: `${m[1]} · ${m[2]} سوال`, ro: `${m[1]} · ${m[2]} sawal` })],
  [/^(.+) is already in the list, and this adds it again\. Both contain (.+), so taking them together gives a double dose by mistake\.$/, (m) => ({
    ur: `${m[1]} پہلے ہی فہرست میں ہے اور یہ اسے دوبارہ شامل کرتا ہے۔ دونوں میں ${m[2]} ہے، اس لیے ساتھ لینے سے غلطی سے دہری خوراک ہو جاتی ہے۔`,
    ro: `${m[1]} pehle hi fehrist mein hai aur yeh isay dobara shamil karta hai. Dono mein ${m[2]} hai, is liye saath lene se ghalti se dohri khuraak ho jati hai.`,
  })],
  [/^Do not take (.+) twice\. Keep one entry, or ask the pharmacist\.$/, (m) => ({
    ur: `${m[1]} دو بار نہ لیں۔ ایک اندراج رکھیں یا فارماسسٹ سے پوچھیں۔`,
    ro: `${m[1]} do baar na lein. Aik indraj rakhein ya pharmacist se poochein.`,
  })],
  [/^(.+) all contain (.+)\. Taking them together gives a double dose by mistake\.$/, (m) => ({
    ur: `${m[1].replace(/, /g, "، ").replace(/ and /g, " اور ")} سب میں ${m[2]} ہے۔ ساتھ لینے سے غلطی سے دہری خوراک ہو جاتی ہے۔`,
    ro: `${m[1].replace(/ and /g, " aur ")} sab mein ${m[2]} hai. Saath lene se ghalti se dohri khuraak ho jati hai.`,
  })],
  [/^The patient is allergic to (.+)\. (.+) is related to it and can cause a serious allergic reaction\.$/, (m) => ({
    ur: `مریض کو ${m[1]} سے الرجی ہے۔ ${m[2]} اس سے تعلق رکھتی ہے اور سنگین الرجی کا ردعمل پیدا کر سکتی ہے۔`,
    ro: `Mareez ko ${m[1]} se allergy hai. ${m[2]} us se talluq rakhti hai aur sangeen allergy ka reaction paida kar sakti hai.`,
  })],
  [/^Biggest concern: (.+?): (.+)$/, (m) => {
    let rest = m[2];
    let load = null;
    let more = null;
    const loadMatch = rest.match(/ ((?:Kidney|Liver|Stomach)(?: and (?:kidney|liver|stomach))*) load is high\.$/);
    if (loadMatch) {
      load = loadMatch[1];
      rest = rest.slice(0, loadMatch.index);
    }
    const moreMatch = rest.match(/ (\d+) more (serious warning|warning)s?\.$/);
    if (moreMatch) {
      more = moreMatch;
      rest = rest.slice(0, moreMatch.index);
    }
    const sentence = FIRST[rest] || EXTRA[rest];
    if (!sentence) return null;
    return both((l) => {
      const body = pick(sentence, l);
      const names = (load ? load.toLowerCase().split(" and ") : []).map((k) => pick(ORGAN[k], l));
      const parts = [`${l === "ur" ? "سب سے بڑا خدشہ" : "Sab se bada khadsha"}: ${m[1]}: ${body}`];
      if (more) {
        const serious = more[2] === "serious warning";
        parts.push(l === "ur" ? `${more[1]} مزید ${serious ? "سنگین " : ""}انتباہات۔` : `${more[1]} mazeed ${serious ? "sangeen " : ""}intibahaat.`);
      }
      if (names.length) parts.push(l === "ur" ? `${listJoin(names, l)} پر بوجھ زیادہ ہے۔` : `${listJoin(names, l)} par bojh zyada hai.`);
      return parts.join(" ");
    });
  }],
  [/^(\d+) more (serious warning|warning)s?\.$/, (m) => {
    const serious = m[2] === "serious warning";
    return { ur: `${m[1]} مزید ${serious ? "سنگین " : ""}انتباہات۔`, ro: `${m[1]} mazeed ${serious ? "sangeen " : ""}intibahaat.` };
  }],
  [/^(Kidney|Liver|Stomach)(?: and (?:kidney|liver|stomach))* load is high\.$/, (m) => {
    const keys = m[0].replace(/ load is high\.$/, "").toLowerCase().split(" and ");
    return both((l) => {
      const names = keys.map((k) => pick(ORGAN[k], l));
      return l === "ur" ? `${listJoin(names, l)} پر بوجھ زیادہ ہے۔` : `${listJoin(names, l)} par bojh zyada hai.`;
    });
  }],
  [/^(.+) load, (\d+) percent$/, (m) => ({ ur: `${m[1]} بوجھ، ${m[2]} فیصد`, ro: `${m[1]} bojh, ${m[2]} faisad` })]
);
