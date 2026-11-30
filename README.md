# ScamSaathi

A WhatsApp scam checker for Indian families. Anyone forwards a doubtful SMS, WhatsApp message,
link or screenshot to the ScamSaathi number and gets a risk level, the reason and what to do next,
in English, Hindi or Marathi.

Adult children can protect their parents: when a parent forwards something dangerous, the child
gets a WhatsApp alert and sees it on a family dashboard, so they can call before money is lost.

```
Parent forwards message ─► WhatsApp Cloud API ─► FastAPI webhook
                                                   │
                     rules (free) ─► link checks ─►├─► verdict reply to parent (en / hi / mr)
                     Gemini only if uncertain      │
                     or for screenshots            └─► alert to child (WhatsApp + dashboard)
```

## What's in this repo

| Path | What |
|---|---|
| `backend/app/detection/` | Scam engine: 17 Indian scam patterns, link checks (shorteners, fake bank domains, risky endings, look-alike letters), optional Gemini second opinion |
| `backend/app/messages.py` | Every bot reply in English, Hindi and Marathi |
| `backend/app/whatsapp/` | Webhook (signature check, retry de-duplication) and Cloud API client |
| `backend/app/services.py` | Families, invites, checks, alerts, daily AI limits, data retention |
| `backend/app/api/dashboard.py` | JSON API for the family dashboard |
| `backend/tests/` | 41 tests: detection, redaction, webhook security, full family flows |
| `web/` | Family dashboard: React + TypeScript PWA |

## Design decisions

- **Rules first, AI second.** Most scams match known patterns, so most checks cost ₹0. Gemini runs only for
  screenshots and uncertain scores, with a daily cap per user.
- **The AI can raise the risk but never lower a HIGH.** It can only pick from fixed reason codes, so the reply
  text is always our own reviewed wording and a forwarded message can't inject instructions into the reply.
- **There is no "safe" verdict.** Low risk says "no known scam signs found".
- **Privacy by default.** Children see only the verdict. A parent must send `SHARE MESSAGES` before a masked
  snippet (phone numbers, OTPs, Aadhaar, PAN, UPI IDs and account numbers removed) is shown. Snippets are cleared
  after 30 days. A parent can leave at any time with `STOP SHARING`.
- **Login without SMS cost.** The child sends `DASHBOARD` to the bot and gets a one-time link (15 minutes). The
  token sits in the URL fragment so it never reaches server logs, and is exchanged for an HttpOnly cookie.
- **Alerts respect WhatsApp rules.** Free-form text inside the 24-hour window, an approved template outside it.

## Run locally

Backend (Python 3.11+):

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env            # defaults work for local dev (SQLite, WhatsApp off, no AI)
.venv/bin/uvicorn app.main:app --reload --port 8000
.venv/bin/pytest                # 41 tests
```

Dashboard (Node 22+):

```bash
cd web
npm install
npm run dev                     # http://localhost:5173, proxies /api to :8000
```

On the login page, click **Load demo family** to create a guardian with two parents and a week of checks.

Try the bot without WhatsApp:

```bash
curl -X POST localhost:8000/api/dev/simulate -H 'Content-Type: application/json' \
  -H 'X-Requested-With: scamsaathi' \
  -d '{"phone":"919800000002","text":"Your electricity will be cut tonight. Call 9876543210"}'
```

## Bot commands

| Send | Does |
|---|---|
| any message, link or screenshot | Checks it |
| `FAMILY` | Sets up family protection and sends a dashboard link |
| `DASHBOARD` | Sends a one-time dashboard login link |
| `JOIN ABC123` | Joins a family as a protected member |
| `SHARE MESSAGES` / `HIDE MESSAGES` | Lets the family see masked message text, or not |
| `STOP SHARING` | Leaves the family |
| `ENGLISH` / `HINDI` / `MARATHI` | Changes language |

## Deploy (about ₹300–600 a month at 1,000 users)

1. **Database:** create a free Neon Postgres project and set `DATABASE_URL=postgresql+psycopg://...`.
2. **WhatsApp:** create a Meta app with the WhatsApp product, add a phone number, and set `WA_TOKEN`,
   `WA_PHONE_NUMBER_ID`, `WA_APP_SECRET` and `WA_VERIFY_TOKEN`. Point the webhook to `https://<host>/webhooks/whatsapp`
   and subscribe to `messages`. Get a utility template named `family_scam_alert` approved with three body
   parameters: member, scam type, link.
3. **AI (optional):** set `GEMINI_API_KEY`.
4. **Run:** `docker build --build-arg VITE_BOT_NUMBER=91XXXXXXXXXX -t scamsaathi .` and deploy to Cloud Run with
   `ENV=prod`, a random `SECRET_KEY` and `INTERNAL_TOKEN`, `min-instances=0`.
5. **Daily cleanup:** a Cloud Scheduler job that POSTs to `/internal/cleanup` with header `X-Internal-Token`.
6. Set a billing alert at ₹800.

In production the app refuses to start with example secrets, SQLite, or half-filled WhatsApp settings.

## Before launch

- [ ] Native speakers review the Hindi and Marathi text in `backend/app/messages.py`
- [ ] Add Alembic migrations before the first schema change
- [ ] Payments: Razorpay UPI AutoPay for the family plan (`users.plan`)
- [ ] Rate limit per phone number
- [ ] Privacy policy and terms page (required by Meta)
- [ ] Collect real scam samples (with consent) to grow the test set

## Disclaimer

ScamSaathi gives guidance, not a guarantee. If money is lost, call the national cyber crime helpline **1930**
or report at **cybercrime.gov.in**.
