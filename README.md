# School Email Notifier

A lightweight Python tool that checks a Gmail inbox (including Spam) for school-related emails and sends an SMS alert to configured phone numbers. Runs automatically every day via GitHub Actions — no server required.

## How it works

```
GitHub Actions (daily cron)
  └─ Gmail IMAP ──► keyword filter ──► Twilio SMS ──► your phones
```

1. Connects to Gmail over IMAP using an App Password (no OAuth complexity).
2. Fetches emails from the past 24 hours across **Inbox** and **Spam**.
3. Matches subject lines against a configurable keyword list and sender domain list.
4. Sends a single batched SMS if any school-related emails are found.
5. Tracks processed email UIDs in GitHub Actions cache so the same email never triggers a duplicate alert.

## Project structure

```
├── main.py           # entry point — orchestrates the flow
├── gmail_client.py   # IMAP connection, folder traversal, email parsing
├── keywords.py       # keyword list and matching logic (edit this to tune alerts)
├── notifier.py       # Twilio SMS sender
├── state.py          # read/write processed-email UID state
├── requirements.txt
└── .github/
    └── workflows/
        └── check-school-email.yml   # daily GitHub Actions schedule
```

## Privacy design

| What | Where it lives | Public? |
|---|---|---|
| Gmail address & app password | GitHub Secrets | No — never exposed |
| Twilio credentials | GitHub Secrets | No — never exposed |
| Phone numbers | GitHub Secrets | No — never exposed |
| Processed email UIDs | Actions cache | No — never committed to git |
| Email content | Never leaves Gmail | — |

Credentials are passed to the workflow exclusively via [GitHub Encrypted Secrets](https://docs.github.com/en/actions/security-guides/encrypted-secrets).

## Setup

### 1. Google Cloud OAuth2 setup (one-time)

1. Go to [console.cloud.google.com](https://console.cloud.google.com) → create a new project.
2. **Enable the Gmail API**: APIs & Services → Enable APIs → search "Gmail API" → Enable.
3. **Configure the consent screen**: APIs & Services → OAuth consent screen → External → fill in app name and your email → Save. Click **Publish App** (no review required for personal use).
4. **Create credentials**: APIs & Services → Credentials → Create Credentials → OAuth client ID → Desktop app → Download `credentials.json`.
5. Place `credentials.json` in the project directory and run:
   ```bash
   python setup_auth.py
   ```
   A browser window opens — sign in and grant access. `token.json` is created.
6. Copy the full contents of `token.json` — you'll paste it as the `GMAIL_TOKEN_JSON` GitHub Secret.

### 2. Twilio

1. Sign up at [twilio.com](https://www.twilio.com) (free trial available).
2. Get your Account SID, Auth Token, and a Twilio phone number from the console.

### 3. GitHub Secrets

In your repo: **Settings → Secrets and variables → Actions → New repository secret**

| Secret | Value |
|---|---|
| `GMAIL_ADDRESS` | your Gmail address |
| `GMAIL_TOKEN_JSON` | full contents of `token.json` from the one-time auth step |
| `TWILIO_ACCOUNT_SID` | from Twilio console |
| `TWILIO_AUTH_TOKEN` | from Twilio console |
| `TWILIO_FROM_NUMBER` | your Twilio number, e.g. `+16175550000` |
| `NOTIFY_PHONE_NUMBERS` | comma-separated recipients, e.g. `+16175551111,+16175552222` |

### 4. Customize keywords

Edit `keywords.py`:
- Add your school's email domain to `SENDER_DOMAINS` — any email from that domain will always match.
- Add or remove entries in `SUBJECT_KEYWORDS` to tune alert sensitivity.

### 5. Local testing

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python setup_auth.py         # one-time: generates token.json
cp .env.example .env         # fill in credentials; paste token.json content into GMAIL_TOKEN_JSON
python main.py
```

### 6. Schedule

The workflow runs every day at **8 AM Eastern** by default. To change the time, edit the `cron` line in `.github/workflows/check-school-email.yml`.

You can also trigger a manual run anytime from the **Actions** tab in GitHub.

## Tech stack

- **Python 3.12** with stdlib `imaplib` / `email`
- **Twilio** Python SDK for SMS
- **GitHub Actions** for zero-infrastructure scheduling
