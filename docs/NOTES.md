# MEDILENS full notes

By Muhammad Mubashar.

Demo video: add your link here after recording.

An offline patient safety dashboard. It checks a patient's medicines for unsafe combinations and shows the result in a clean glass style dashboard. Everything runs on one laptop. No cloud service, no online API.

MEDILENS is a safety helper. It does not diagnose, prescribe, or replace a doctor or pharmacist.

## Status

Phases 1 to 4 (the safety engine and dashboard) and the version 2 additions are built: sign in, user panel, admin panel and the Health Assistant.

Version 3 changes the look only. The backend is the same as version 2. New in version 3: a public home page (features, benefits, how it works, questions) that opens first, a redesigned sign in and sign up page, a new clean Light and Dark theme, and an anatomy body figure on the Organ Stress Meter page.

| Item | Status |
| --- | --- |
| Drug database: salts, brands, interactions | Done |
| FastAPI backend with SQLite | Done |
| React, Tailwind, Framer Motion, local fonts | Done |
| Clean clinical UI with Light and Dark themes (version 3) | Done |
| Overview page | Done |
| Docker setup | Done |
| My Medicines page: add, remove, brand to generic matching | Done |
| Duplicate detection (two brands, same salt) | Done |
| Interaction engine plus allergy, condition and age checks | Done |
| Interaction Graph page (NetworkX on the backend) | Done |
| Lab Reports page: photo or PDF upload, 48 tests, charts, Urdu and Roman Urdu | Done |
| Lab and medicine warnings (for example high creatinine with diclofenac) | Done |
| Prescription photo reader | Done |
| Organ Stress Meter: body map with live kidney, liver and stomach dots, plus bars | Done |
| Final Safety Score out of 100 with a reason | Done |
| Pill identifier (MobileNet, ONNX) | Code done, model must be trained, see docs/PILL_MODEL.md |
| Check Before You Buy: verdict, reasons, score and organ change, safer options | Done |
| Family profiles: one profile per person (added in Settings) | Done |
| Dose reminders: tick doses, pop-up reminders while the app is open, with an on and off switch | Done |
| Edit a medicine (dose, how often, times) and edit a profile | Done |
| Ramadan mode: doses move between Iftar and Suhoor | Done |
| Sign in and sign out, two roles (user and admin), each user sees only their own data | Done |
| Account lock after 5 wrong passwords, rate limiting, one-time reset codes from an admin | Done |
| My Account: profile, password, sessions, privacy switch, export and delete my data | Done |
| Admin Panel: dashboard, users, activity log with CSV, logins, security events, drug data check, knowledge base, backup and restore | Done |
| Health Assistant: local chatbot that answers only from a knowledge base, shows sources and confidence, gives emergency numbers, refuses doses and diagnosis | Done |
| Audit log: every sign-in, upload, check and admin action is recorded | Done |
| Test results report (docs/RESULTS.md) | Done |
| Demo video and GitHub guide (docs/DEMO_AND_GITHUB.md) | Guide done, video to be recorded |

## Run with Docker (easiest)

1. Install Docker Desktop and start it.
2. Open a terminal in this folder.
3. Run:

```
docker compose up --build
```

4. Create the first admin account (one time). In a second terminal run:

```
docker compose exec backend python -m app.create_admin
```

   It asks for a username, a name and a password of at least 8 characters.
If you forget a password (including the admin one), run `docker compose exec backend python -m app.reset_password`. It asks for the username and a new password. Other users can ask an admin for a reset code instead.
5. Open http://localhost:8080 and sign in. Other people use Create account on the same page. An admin can also make users in Admin Panel, Users.

   A separate **demo account** (username `demo`, one click on the sign in page with Try the demo account) holds the sample patient. No other account gets sample data: a new account starts with one empty profile made from the age and sex entered at sign up. The demo password is `Demo-Account-2026`. To change it set `MEDILENS_DEMO_PASSWORD`, and to turn the demo account off set `MEDILENS_DEMO=off` in `docker-compose.yml`.
6. To stop, press Ctrl + C. To start again later, run `docker compose up`.

The first build needs the internet once to download packages, including the Tesseract text reader. After that the app runs with the internet off.

Useful commands:

```
docker compose run --rm backend pytest
docker compose exec backend python -m app.seed
docker compose down -v
```

The first runs the tests, the second rebuilds the database from the seed files, the third stops everything and deletes the saved database.

## Health Assistant model (optional)

The assistant works without a model: it shows the best matching passages from the knowledge base, in English, Urdu or Roman Urdu. To get written answers, download a small GGUF model file and put it in `backend/models/`, then run `docker compose restart backend`. If you use Ollama, nothing needs to be copied: MEDILENS finds the Qwen model in Ollama by itself. Full steps are in `docs/ASSISTANT_MODEL.md`. Any `*.gguf` file is used, and a file with `qwen` in its name is preferred. The model only rewrites the passages. Its answer is dropped if it adds a medicine amount that is not in the sources or tells the user to stop a medicine. In Admin Panel, System you can see whether the model loaded.

### Voice and language in the Health Assistant

- The answer language follows the button you pick: English, Urdu or Roman Urdu. Auto (the default) follows how you type: Urdu script gets an Urdu answer, Roman Urdu gets a Roman Urdu answer, anything else gets English.
- Tap the pencil next to any question you sent to edit it. Send it again and the new answer replaces the old one and everything after it.
- Tap the microphone and speak. Your words appear in the box. Check them, fix any mistake, then press Ask. Choose Urdu or Roman Urdu before speaking Urdu. Spoken Urdu is typed in Urdu script.
- Answers are shown as text and also read aloud. The Voice reply: On/Off button turns the voice off and the choice is remembered. Each answer also has a Listen or Stop button.
- Voice typing works in Google Chrome and Microsoft Edge. The browser sends the audio to its own speech service, so it needs internet.
- The voice always reads the same words that are shown on screen. English and Roman Urdu answers are read with an English voice (Roman Urdu is written with English letters, so a Pakistani or Indian English voice reads it best). Urdu answers are read with an Urdu voice on the computer if there is one (Windows Settings, Time and language, Speech, or Microsoft Edge's online Urdu voices), otherwise with the offline eSpeak NG voice built into the backend image. The offline Urdu voice sounds robotic. Set `MEDILENS_TTS_ONLINE=on` and `pip install gTTS` in the backend to use Google's Urdu voice when there is internet.
- English answers are written by the local model from the best two passages. Urdu and Roman Urdu answers show the checked passage text itself, because a 4B model writes wrong or odd Urdu (for example "repair date" instead of expiry date). This is also instant and the voice reads exactly what you see. To let the model write Urdu or Roman Urdu anyway, set `MEDILENS_LLM_LANGUAGES=en,ur,ro` for the backend in `docker-compose.yml`.
- An answer that starts with Yes or Haan is not used, because the model must not say a medicine is safe. The passages are shown instead.
- Answers are faster because Ollama keeps the model loaded for 30 minutes, loads it when the Assistant page opens, and gets only the two best passages in English.
- A misspelt word such as haedache or migrane still finds the right passage.
- If the first search finds nothing for an Urdu or Roman Urdu question and Ollama is running, the model translates the question to English and the search runs once more.
- Roman Urdu spellings are matched loosely (saans, sans, saas and so on). Add more words in `backend/app/services/lexicon.py`.
- In Admin Panel, Users, the Reset code button opens a box with the code and a Copy button.
- After sign in or sign out the app always opens the Home page.

## Run for development with Docker

```
docker compose -f docker-compose.dev.yml up
```

Open http://localhost:5173. Changes in the code reload by themselves.

## Run without Docker (VS Code)

Backend, in one terminal:

```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python -m app.seed
uvicorn app.main:app --reload
```

On Mac or Linux, use `source .venv/bin/activate` instead of the activate line above.

Frontend, in a second terminal:

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The API docs are at http://localhost:8000/docs.

Photo and PDF reading needs Tesseract on your computer. Docker installs it for you. Without Docker, install it from https://github.com/tesseract-ocr/tesseract (on Windows use the UB Mannheim installer and tick it to be added to PATH).

## Tests

```
cd backend
pytest
```

To make the test results report again:

```
cd backend
python -m evaluation.run
```

This writes docs/RESULTS.md. It checks 21 known drug interactions, 10 safe pairs, duplicates, allergy and condition rules, lab and medicine warnings, the lab report reader and the prescription reader on made-up images, and the speed.

The tests check the database size, known interactions, brand to salt matching, duplicates, allergy, condition and age rules, adding and removing medicines, the graph, the overview numbers, lab reading and classification, Urdu text for every test, lab and medicine warnings, organ load, the safety score, the prescription reader, the pill pipeline and the API routes. Tests for the API routes are skipped when FastAPI is not installed.

## Folder structure

```
medilens/
  docker-compose.yml
  docker-compose.dev.yml
  backend/
    Dockerfile
    requirements.txt
    app/
      main.py            API start
      config.py          paths and version
      db.py              SQLite connection
      schema.sql         tables
      seed.py            builds the database from the seed files
      routers/           health, auth, account, admin, assistant, overview, drugs, medicines,
                         graph, labs, organs, scan, check, family
      create_admin.py    makes the first admin from the terminal
      services/          interactions, safety checks, medicines, graph, overview, drug search,
                         labs, lab catalog, ocr, prescription, pills, organs, score,
                         check, family, reminders, security, auth, account, admin,
                         assistant, retrieval, llm, sample
    data/seed/           salts, brands, interaction rules, profile rules, lab rules, demo patient
    ml/                  train_pill_model.py
    evaluation/          test scenarios and the script that writes docs/RESULTS.md
    models/              put pill_mobilenet.onnx and pill_labels.json here
    tests/
  frontend/
    Dockerfile
    nginx.conf
    src/
      pages/             Landing (home), Login (sign in and sign up), Overview, Medicines, Graph, Lab Reports, Organs, Check, Reminders, Settings,
                         Login, Account, Assistant, Admin (and admin/ tabs)
      components/        cards, score ring, donut, menus, theme switcher
      lib/               API calls, theme, dose helpers
      index.css          the Light and Dark themes and card styles
```

## API

| Route | What it returns |
| --- | --- |
| GET /api/health | Engine status |
| GET /api/overview | Patient summary, safety score, alerts, doses |
| GET /api/drugs/search?q=panadol | Brands and salts that match |
| GET /api/drugs/match?q=panadoll | Same as search, and suggests close spellings when nothing matches |
| GET /api/drugs/stats | Number of salts, brands and interactions |
| GET /api/medicines | Medicines with brand, salt, other brands, duplicates and alerts |
| POST /api/medicines | Adds a medicine and returns the new warnings |
| DELETE /api/medicines/{id} | Removes a medicine |
| GET /api/graph | Nodes and edges for the Interaction Graph |
| GET /api/labs | Saved lab results with status, gauge and Urdu text |
| GET /api/labs/catalog | The 48 supported tests |
| POST /api/labs/parse | Reads a lab report photo or PDF, returns rows to confirm |
| POST /api/labs | Saves confirmed lab results |
| DELETE /api/labs/{test} | Deletes one lab result |
| GET /api/organs | Kidney, liver and stomach load with reasons |
| POST /api/prescription/read | Reads medicines from a prescription photo |
| GET /api/pills/status | Whether the pill model and text reader are ready |
| POST /api/pills/identify | Identifies a pill from a photo |
| GET /api/check?brand_id=1 | Checks a medicine before buying, changes nothing |
| GET /api/patients | All profiles |
| POST /api/patients | Adds a profile |
| DELETE /api/patients/{id} | Deletes a profile (the last one cannot be deleted) |
| GET /api/reminders | Today's doses, taken or not, with Ramadan times if on |
| POST /api/reminders/taken | Marks a dose as taken or not taken |
| PUT /api/medicines/{id} | Edits the dose, how often and the dose times of a medicine |
| PUT /api/patients/{id} | Edits a profile, its conditions and allergies |
| PUT /api/reminders/settings | Turns Ramadan mode on or off and sets Suhoor and Iftar times |

Version 2 routes (all except register, login and reset need a signed-in user):

| Route | What it does |
| --- | --- |
| POST /api/auth/register, /login, /logout, /reset | Create account, sign in, sign out, use a reset code |
| GET /api/auth/me | Who is signed in |
| GET, PUT /api/account, POST /api/account/password | Profile, settings, change password |
| GET, PUT, DELETE /api/account/avatar | Profile picture |
| POST /api/account/sessions/end-all, GET /api/account/export, DELETE /api/account | Sign out everywhere, export my data, delete my account |
| POST /api/assistant/ask, GET /api/assistant/status | Health Assistant (language en, ur or ro, optional session_id) |
| GET /api/assistant/sessions, GET, PUT, DELETE /api/assistant/sessions/{id} | Saved chats, each with a heading from its first question |
| GET /api/account/export, GET /api/account/export/pdf | Download all your data as JSON, or a readable PDF health report with medicines, alerts, organ load, lab results and suggestions |
| GET /api/auth/config, POST /api/auth/demo | Is the demo account on, and one click demo sign in |
| /api/admin/... | Admin only: dashboard, users, activity, logins, security, drugs, knowledge, system |

Every route that works on one person takes `patient_id` (default 1) and only works for profiles the signed-in user owns.

## Body image

The Organ Stress Meter uses the picture in `frontend/public/anatomy/body.png`. It is an AI generated anatomy illustration made by the author for this project. If the file is missing, a drawn figure is shown instead. To move the dots, open the Organs page with `?grid` at the end of the address and change the numbers in `frontend/src/lib/bodyPhoto.js`.

## Themes

There are two themes, Light and Dark. Change them in Settings. Light is the default.

## Good to know

- The drug data is a starter set written from public drug knowledge: about 74 salts, 105 brands and 350 interaction pairs. Brand names, strengths and interaction rules must be checked against a public dataset before this is used on real patients. This check has not been done yet because the build had no internet access. Do it before the final report if you can.
- The app starts with one demo patient. Add more people in Settings, under People and accounts. The switch accounts selector at the top right switches between them. Theme, language (English, Urdu, Roman Urdu) and the profile photo are also changed in Settings only.
- The Reminders page has a switch to turn pop-up reminders off. The choice is saved in the browser. Reminders show a pop-up only while the app is open in the browser, because the app is fully offline and has no server to send a message when it is closed.
- Ramadan mode moves the shown dose times between Iftar and Suhoor. It does not change the saved times. Medicines such as warfarin and metformin show a warning to ask the doctor first.
- The database rebuilds itself when the app is updated to a new version. This resets all data, including accounts, so after updating to version 2 create the first admin again. Admins can make a backup in Admin Panel, System.
- Sign-in uses a server-side session in an HttpOnly cookie, Argon2 password hashing and a lock after 5 wrong passwords. This is made for one laptop or one local network. It is not hardened for the public internet (no HTTPS, no email reset).
- Admins can open a user's profile to help them. Every such view is written to the security log and the user sees it in My Account, Privacy. Passwords are never shown.
- The Health Assistant gives general information only. It searches with keywords (BM25), not embeddings, so it is fast and needs no extra download. The answer language is chosen with the buttons on the page (an Urdu question is answered in Urdu automatically). Each knowledge document has English, Urdu and Roman Urdu text, so these answers work even without a model. Every chat is saved under a heading taken from its first question, and you can rename or delete chats. The starter knowledge base has 36 short documents with sources and licences. Have a doctor or pharmacist read the Urdu and Roman Urdu text before real use. Review them and add your own in Admin Panel, Knowledge base.
- The drug data follows medicines commonly used in Pakistan: about 134 ingredients, 170 brands (for example Panadol, Brufen, Augmentin, Septran, Risek, Nexum, Velosef, Daonil, Galvus, Gaviscon, Surbex-Z, Avil), and about 740 checked pairs. The brand list and pairs were written from general drug knowledge, not copied from a database, so they must be checked.
- Interaction pairs can be marked as verified in Admin Panel, Drug data, with the public source you checked. Check about 20 pairs for your report.
- The safety score uses the alerts and the organ load. Every alert shows a reason and a confidence level. When the reader is not sure about a value, a medicine or a pill, it asks you to confirm instead of guessing. After changing the seed files, run the rebuild command above to reload the database.
- The pill model is not part of the download. Train it with docs/PILL_MODEL.md. Without it the pill button reads printed text only.
- Lab ranges are common adult ranges. A range printed on the report is used first. Lab and organ results are a guide and not a diagnosis.
- Fonts (Plus Jakarta Sans and Noto Nastaliq Urdu) come from npm packages and are bundled into the app, so no font is loaded from the internet.
