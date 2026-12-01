<div align="center">

<img src="web/public/icon.svg" alt="ScamSaathi logo" width="96" height="96">

# ScamSaathi

**A WhatsApp scam checker for Indian families.**
Forward a doubtful message, link or screenshot and get a clear answer in seconds,
in English, Hindi or Marathi. Children get an alert when their parents receive something dangerous.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React_18-20232A?logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![WhatsApp Cloud API](https://img.shields.io/badge/WhatsApp_Cloud_API-25D366?logo=whatsapp&logoColor=white)
![Tests](https://img.shields.io/badge/tests-46_passing-brightgreen)

[How it works](#how-it-works) · [What it catches](#what-it-catches) · [Design decisions](#design-decisions) ·
[Run locally](#run-locally) · [Deploy](#deploy) · [Privacy policy](https://shashank-1112.github.io/ScamSaathi/privacy.html)

</div>

---

## Why

Fake electricity bills, KYC updates, "digital arrest" calls and courier scams reach millions of Indian phones every
day, and older parents are the easiest targets. They already live on WhatsApp, so ScamSaathi meets them there: no app
to install, no account to create. Just forward the message.

## What it looks like

Real replies from the bot on WhatsApp. A parent forwards a suspicious message and gets a verdict, the reasons and
what to do, in their own language:

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/whatsapp-phishing-check.jpg" alt="ScamSaathi flags a fake 'pay this fine' message with a shortened link as high-risk phishing" width="300"><br>
      <sub><b>Phishing caught:</b> shortened link + payment demand + deadline</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/whatsapp-hindi-check.jpg" alt="ScamSaathi replies in Hindi that a fake electricity disconnection message is high risk" width="300"><br>
      <sub><b>हिंदी में जवाब:</b> fake electricity disconnection scam</sub>
    </td>
  </tr>
</table>

At the same moment, their son or daughter gets this on WhatsApp, and the alert shows up on the family dashboard:

> 🚨 **ScamSaathi alert**
> Papa just received a high-risk message: Fake KYC update.
>
> Please call them before they reply, click or pay.

## How it works

```mermaid
flowchart LR
    P([Parent forwards<br/>message / link / screenshot]) --> W[WhatsApp<br/>Cloud API]
    W -->|signed webhook| API[FastAPI backend]
    API --> R{Rules engine<br/>17 scam patterns<br/>+ link checks}
    R -->|clear verdict| V[Verdict]
    R -->|uncertain or screenshot| G[Gemini<br/>second opinion]
    G --> V
    V -->|en / hi / mr| P2([Reply to parent])
    V -->|high risk| A([WhatsApp alert<br/>+ dashboard for child])
```

1. **Rules first.** Each message is matched against known Indian scam patterns in three languages and every link is
   checked: URL shorteners, fake bank domains (`sbi-kyc-update.xyz`), risky endings (`.top`, `.xyz`), raw IP
   addresses, look-alike letters, hidden redirect targets.
2. **AI only when needed.** Screenshots and borderline scores go to Gemini, capped per user per day. Most checks
   never call the AI, so they cost nothing.
3. **Reply and alert.** The parent gets a verdict with reasons and next steps. If the parent is in a family, the
   guardian gets a WhatsApp alert and a dashboard entry.

## What it catches

| | | |
|---|---|---|
| ⚡ Fake electricity bill | 🏦 Fake KYC update | 👮 Fake police / digital arrest |
| 🔢 OTP theft | 💸 UPI fraud | 🎁 Fake lottery or prize |
| 💼 Fake job or task scam | 📈 Fake investment | 📦 Fake courier or parcel |
| 🆘 Fake relative asking for money | 🔒 Blackmail | 📱 Fake loan app |
| ⭐ Fake reward points | 🧾 Fake tax refund | 🚦 Fake traffic challan |
| 🖥️ Screen-sharing app traps | 🔗 Suspicious links of any kind | |

## Features

- **Works inside WhatsApp.** Text, links and screenshots, with no app to install.
- **English, हिंदी, मराठी.** Language is detected from the first message and can be changed any time.
- **Family protection.** A guardian invites parents with a 6-character code. High-risk checks alert the guardian
  instantly, and the alert level can be set to high or medium.
- **Family dashboard.** A React PWA with an overview, an alert inbox, per-member history and settings, installable on
  a phone's home screen.
- **Private by default.** Guardians see only the verdict unless the parent opts in to sharing masked text.

## Design decisions

- **The AI can raise the risk but never lower a HIGH.** It may only pick from fixed reason codes, so every reply uses
  our own reviewed wording, and a forwarded message can't inject instructions into what the bot says.
- **There is no "safe" verdict.** A low score says *"no known scam signs found"*, never *"this is safe"*.
- **Masking before storage.** Phone numbers, OTPs, Aadhaar, PAN, UPI IDs and account numbers are removed before a
  snippet is saved. Snippets are deleted after 30 days, and a parent controls sharing with `SHARE MESSAGES` and
  `STOP SHARING`.
- **Passwordless login at no SMS cost.** The guardian sends `DASHBOARD` and gets a one-time link valid for 15 minutes.
  The token travels in the URL fragment, so it never reaches server logs, and is swapped for an HttpOnly cookie.
- **Webhook hardening.** Every request's `X-Hub-Signature-256` is verified, and WhatsApp's retries are de-duplicated
  so a message is never processed twice.
- **Plays by WhatsApp's rules.** Alerts are sent as free text inside the 24-hour customer-service window and as an
  approved template outside it.
- **Fails safe in production.** The app refuses to start with example secrets, SQLite, or half-filled WhatsApp
  settings.

## Bot commands

| Send | What happens |
|---|---|
| any message, link or screenshot | Checks it |
| `FAMILY` | Sets up family protection and sends a dashboard link |
| `DASHBOARD` | Sends a one-time dashboard login link |
| `JOIN ABC123` | Joins a family as a protected member |
| `SHARE MESSAGES` / `HIDE MESSAGES` | Lets the family see masked message text, or not |
| `STOP SHARING` | Leaves the family |
| `ENGLISH` / `HINDI` / `MARATHI` | Changes language |

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| Messaging | WhatsApp Cloud API | Where the users already are |
| Backend | Python, FastAPI, SQLAlchemy | Fast to build, typed, easy to test |
| Database | SQLite locally, Postgres (Neon) in production | Zero setup in dev, free tier in prod |
| AI | Google Gemini 2.5 Flash-Lite (optional) | Cheap, reads screenshots, used sparingly |
| Dashboard | React 18, TypeScript, Vite, PWA | Installable without an app store |
| Hosting | Docker on Google Cloud Run | Scales to zero, so idle costs nothing |

## Project structure

```
backend/
  app/
    detection/      scam patterns, link checks, Gemini second opinion
    whatsapp/       webhook (signature check, de-duplication) and Cloud API client
    api/            dashboard JSON API, dev helpers
    services.py     families, invites, checks, alerts, AI limits, data retention
    messages.py     every bot reply in English, Hindi and Marathi
    redact.py       masks personal data before anything is stored
  tests/            46 tests: detection, redaction, webhook security, family flows
web/                family dashboard (React + TypeScript PWA)
docs/               privacy policy, served with GitHub Pages
```

## Run locally

**Backend** (Python 3.11+):

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env            # defaults work for local dev: SQLite, WhatsApp off, no AI
.venv/bin/uvicorn app.main:app --reload --port 8000
.venv/bin/pytest                # 46 tests
```

**Dashboard** (Node 22+):

```bash
cd web
npm install
npm run dev                     # http://localhost:5173, proxies /api to :8000
```

On the login page, click **Load demo family** to get a guardian with two parents and a week of checks.

**Try the bot without WhatsApp:**

```bash
curl -X POST localhost:8000/api/dev/simulate -H 'Content-Type: application/json' \
  -H 'X-Requested-With: scamsaathi' \
  -d '{"phone":"919800000002","text":"Your electricity will be cut tonight. Call 9876543210"}'
```

The response lists every message the bot would send, including alerts to the guardian.

### Test on real WhatsApp

1. Create a Meta app with the **WhatsApp** use case. Meta gives you a free test number that can message up to five
   verified phones.
2. Fill `WA_TOKEN`, `WA_PHONE_NUMBER_ID`, `WA_APP_SECRET`, `WA_BOT_NUMBER`, a random `WA_VERIFY_TOKEN`, and set
   `WA_ENABLED=true` in `backend/.env`.
3. Expose the backend with a tunnel, e.g. `ngrok http 8000`, and set the webhook to
   `https://<tunnel>/webhooks/whatsapp`, subscribed to `messages`.

Gotchas that cost time:
- The app must be **published** (Live mode). Unpublished apps receive only dashboard test webhooks, not real
  messages, even from admins.
- The app must be **subscribed to the WhatsApp Business Account**. If messages never arrive, call
  `POST /{waba-id}/subscribed_apps` with your token.
- Temporary access tokens expire within hours. Use a **system user** token for anything long-running.

## Deploy

Runs for roughly ₹300–600 a month at 1,000 users.

1. **Database:** create a free Neon Postgres project and set `DATABASE_URL=postgresql+psycopg://...`.
2. **WhatsApp:** add a real phone number to the Meta app and set the `WA_*` variables. Point the webhook to
   `https://<host>/webhooks/whatsapp` and subscribe to `messages`. Get a utility template named `family_scam_alert`
   approved, with three body parameters: member, scam type, link.
3. **AI (optional):** set `GEMINI_API_KEY`.
4. **Run:** `docker build --build-arg VITE_BOT_NUMBER=91XXXXXXXXXX -t scamsaathi .` and deploy to Cloud Run with
   `ENV=prod`, a random `SECRET_KEY` and `INTERNAL_TOKEN`, and `min-instances=0`.
5. **Daily cleanup:** a Cloud Scheduler job that POSTs to `/internal/cleanup` with the `X-Internal-Token` header.
6. Set a billing alert at ₹800.

## Roadmap

- [x] Rules engine with 17 Indian scam patterns and link checks
- [x] Family protection, alerts and dashboard
- [x] English, Hindi and Marathi
- [x] Tested end to end on real WhatsApp
- [x] Privacy policy
- [ ] `DELETE MY DATA` command
- [ ] Production deploy with a real WhatsApp number
- [ ] Native speakers review the Hindi and Marathi text
- [ ] Alembic migrations before the first schema change
- [ ] Rate limiting per phone number
- [ ] Family plan payments through Razorpay UPI AutoPay
- [ ] Grow the test set with real scam samples (with consent)

## Disclaimer

ScamSaathi gives guidance, not a guarantee. If you have lost money, call the national cyber crime helpline
**1930** at once or report at **[cybercrime.gov.in](https://cybercrime.gov.in)**.
