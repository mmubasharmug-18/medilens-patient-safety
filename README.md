<div align="center">

# MEDILENS

### Offline Patient Safety Dashboard

Checks medicines and lab results for risks, and explains them in plain English, Urdu or Roman Urdu.

![React](https://img.shields.io/badge/React_19-Frontend-149ECA?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square)
![SQLite](https://img.shields.io/badge/SQLite-Database-0F80CC?style=flat-square)
![NetworkX](https://img.shields.io/badge/NetworkX-Graph-4B5563?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square)
![Offline](https://img.shields.io/badge/Works-Offline-16A34A?style=flat-square)

By **Muhammad Mubashar**

</div>

![MEDILENS overview dashboard](docs/screenshots/overview.png)

> **Disclaimer:** MEDILENS is a safety helper for learning and research. It does not diagnose, prescribe, or replace a doctor or pharmacist.

## Table of Contents

1. [Overview](#overview)
2. [Screenshots](#screenshots)
3. [Features](#features)
4. [Technology Stack](#technology-stack)
5. [How It Works](#how-it-works)
6. [Quick Start with Docker](#quick-start-with-docker)
7. [Run Without Docker](#run-without-docker)
8. [Using the App](#using-the-app)
9. [Health Assistant](#health-assistant)
10. [Folder Structure](#folder-structure)
11. [API Reference](#api-reference)
12. [Testing](#testing)
13. [Privacy and Security](#privacy-and-security)
14. [Limitations](#limitations)
15. [Roadmap](#roadmap)

## Overview

Many people take several medicines at once, often under different brand names. Two brands can hide the same ingredient, and some combinations are harmful. Lab results make this harder to judge.

MEDILENS runs on one computer and checks a patient's medicines by ingredient. It finds unsafe combinations, duplicates, allergy and condition problems, and links them to lab results and organ load. Every warning comes with a short reason in simple words. No cloud service and no online API are used, so health data never leaves the computer.

## Screenshots

**Overview dashboard.** Safety score, alerts by severity, organ load, and today's doses.

![Overview dashboard](docs/screenshots/overview.png)

**Home page.** Public page with features, benefits, steps, and sign up.

![Home page](docs/screenshots/landing.png)

## Features

| Area | What it does |
| --- | --- |
| Medicine check | Matches brands to ingredients and finds interactions and duplicates |
| Profile checks | Allergy, condition and age rules for each person |
| Interaction Graph | Shows how a patient's medicines connect (NetworkX) |
| Lab Reports | Reads a photo or PDF, supports 48 tests, shows gauges and trends |
| Prescription reader | Reads medicines from a prescription photo and asks you to confirm |
| Organ Stress Meter | Body picture with live kidney, liver and stomach load |
| Safety Score | One score out of 100, with the reason behind it |
| Check Before You Buy | Verdict, reasons, organ change and safer options for a new medicine |
| Pill identifier | MobileNet (ONNX) model plus printed text reading |
| Reminders | Dose tick list, pop-up reminders, Ramadan mode (Iftar and Suhoor) |
| Family profiles | One profile for each person in the family |
| Health Assistant | Local chatbot that answers only from a checked knowledge base |
| PDF health report | One readable file with medicines, alerts, organ load, labs and suggestions |
| Accounts | Sign in, two roles (user and admin), lock after 5 wrong passwords, reset codes |
| Admin Panel | Users, activity log, security events, drug data check, knowledge base, backup |
| Languages and themes | English, Urdu, Roman Urdu. Light and Dark theme |

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | React 19, Vite, Tailwind CSS, Framer Motion, Recharts |
| Backend | FastAPI, Python |
| Database | SQLite |
| Graph | NetworkX |
| Reading photos | Tesseract OCR |
| Pill model | MobileNet exported to ONNX |
| Assistant | BM25 search, optional local model (GGUF or Ollama) |
| Reports | ReportLab |
| Deployment | Docker Compose, nginx |

## How It Works

```mermaid
flowchart LR
    U["User"] --> UI["React frontend"]
    UI --> API["FastAPI backend"]
    API --> DB[("SQLite")]
    API --> RULES["Interaction and profile rules"]
    API --> GRAPH["NetworkX graph"]
    API --> OCR["Tesseract OCR"]
    API --> PILL["Pill model (ONNX)"]
    API --> KB["Assistant knowledge base"]
    RULES --> SCORE["Alerts, organ load, safety score"]
    OCR --> SCORE
    SCORE --> UI
```

1. The user adds medicines, lab results or a prescription photo.
2. Brands are matched to ingredients in the local drug database.
3. The rules engine looks for interactions, duplicates, allergy, condition and age problems.
4. Alerts and lab values are combined into organ load and one safety score.
5. The dashboard shows each warning with a plain reason and a confidence level. When the app is not sure, it asks the user to confirm.

## Quick Start with Docker

1. Install Docker Desktop and start it.
2. Open a terminal in the project folder and run:

```
docker compose up -d --build
```

3. Create the first admin account (one time):

```
docker compose exec backend python -m app.create_admin
```

4. Open http://localhost:8080 and sign in. Other people use **Create account** on the same page.
5. To look around first, press **Try the demo account** on the sign in page.

The first build needs internet once to download packages. After that the app runs offline.

Useful commands:

```
docker compose run --rm backend pytest
docker compose exec backend python -m app.seed
docker compose down
```

Forgot a password? Run `docker compose exec backend python -m app.reset_password`.

## Run Without Docker

Backend:

```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python -m app.seed
uvicorn app.main:app --reload
```

Frontend, in a second terminal:

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API docs are at http://localhost:8000/docs.

Photo and PDF reading needs [Tesseract](https://github.com/tesseract-ocr/tesseract) installed on your computer. Docker installs it for you.

## Using the App

1. **Create an account.** Usernames must be unique. Passwords need 8 or more characters with a capital letter, a small letter, a digit and a special character.
2. **Add medicines** by brand or ingredient, on the Medicines page or from a prescription photo.
3. **Upload lab reports** on the Labs page and confirm the values.
4. **Read the Overview.** See the safety score, alerts by severity and today's doses.
5. **Open Organs** to see which organ carries the most load and why.
6. **Check a new medicine** on the Check page before you buy it.
7. **Download your report** in Settings, My data, Download PDF report.

## Health Assistant

The assistant answers in English, Urdu or Roman Urdu, only from a checked knowledge base of 36 short documents. It shows sources and a confidence level, gives emergency numbers, and refuses to give doses or a diagnosis. Search uses BM25, so it works without any download.

For written answers, add a small GGUF model to `backend/models/` or run Ollama. Steps are in [docs/ASSISTANT_MODEL.md](docs/ASSISTANT_MODEL.md). Voice typing and read-aloud work in Chrome and Edge.

## Folder Structure

```
medilens/
  docker-compose.yml
  docker-compose.dev.yml
  backend/
    app/
      main.py, config.py, db.py, schema.sql, seed.py
      routers/         API routes
      services/        interactions, labs, organs, score, assistant, report, auth
    data/seed/         drugs, brands, interaction rules, lab rules, demo patient
    ml/                pill model training
    evaluation/        test scenarios and results script
    tests/
  frontend/
    public/anatomy/    body image
    src/
      pages/           Landing, Login, Overview, Medicines, Graph, Labs, Organs,
                       Check, Reminders, Assistant, Settings, Admin
      components/      cards, charts, body map
      lib/             API calls, theme, language
  docs/                results, assistant model, pill model, demo and GitHub guide
```

## API Reference

Interactive docs are at http://localhost:8000/docs. Main routes:

| Route | Purpose |
| --- | --- |
| `POST /api/auth/register`, `/login`, `/logout` | Account and sign in |
| `GET /api/auth/username-available` | Live unique username check |
| `GET /api/overview` | Summary, safety score, alerts, doses |
| `GET, POST, PUT, DELETE /api/medicines` | Manage medicines |
| `GET /api/graph` | Interaction graph |
| `GET /api/labs`, `POST /api/labs/parse` | Lab results and report reading |
| `GET /api/organs` | Kidney, liver and stomach load |
| `GET /api/check` | Check a medicine before buying |
| `POST /api/prescription/read` | Read a prescription photo |
| `POST /api/pills/identify` | Identify a pill |
| `GET /api/reminders` | Today's doses |
| `POST /api/assistant/ask` | Ask the Health Assistant |
| `GET /api/account/export/pdf` | Download the PDF health report |
| `/api/admin/...` | Admin only |

All routes except register, login and reset need a signed-in user, and each user sees only their own data. The full route list is in [docs/NOTES.md](docs/NOTES.md).

## Testing

```
cd backend
pytest
python -m evaluation.run
```

The tests cover the drug database, brand matching, interactions, duplicates, allergy and condition rules, labs, organ load, the safety score, the prescription reader, the report, accounts, and the API routes. `evaluation.run` writes [docs/RESULTS.md](docs/RESULTS.md).

## Privacy and Security

- All data stays on the computer. Nothing is sent to the internet.
- Passwords use Argon2 hashing. Sessions are server side in an HttpOnly cookie.
- An account locks after 5 wrong passwords. Requests are rate limited.
- Every sign in, upload, check and admin action is written to an audit log. When an admin opens a user's data, the user sees it in My Account.
- Built for one laptop or one local network. It is not hardened for the public internet (no HTTPS, no email reset).

## Limitations

- The drug data is a starter set written from general drug knowledge. It must be checked against a public dataset before real patient use.
- Urdu and Roman Urdu texts need a review by a doctor or pharmacist.
- Lab ranges are common adult ranges. Results are a guide, not a diagnosis.
- The pill model is not in the download. Train it with [docs/PILL_MODEL.md](docs/PILL_MODEL.md). Without it, the pill button reads printed text only.
- The PDF report is in English only.
- Scanned photos with poor quality may need manual confirmation.

## Roadmap

| Area | Idea |
| --- | --- |
| Drug data | Verify all pairs against a public dataset |
| Language | Urdu text in the PDF report |
| Pill identifier | Train on more pill photos |
| Security | HTTPS and email reset for network use |
| Assistant | Review of Urdu answers by medical staff |

---

**MEDILENS** by Muhammad Mubashar. 2026.
