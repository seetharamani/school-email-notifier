import os
import sys
from dotenv import load_dotenv

from gmail_client import GmailClient
from keywords import is_school_email
from notifier import SMSNotifier
import state


def main():
    load_dotenv()

    required = [
        "GMAIL_ADDRESS", "GMAIL_APP_PASSWORD",
        "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER",
        "NOTIFY_PHONE_NUMBERS",
    ]
    missing = [k for k in required if not os.environ.get(k)]
    if missing:
        print(f"Missing environment variables: {', '.join(missing)}")
        sys.exit(1)

    to_numbers = [n.strip() for n in os.environ["NOTIFY_PHONE_NUMBERS"].split(",") if n.strip()]

    gmail = GmailClient(
        email_address=os.environ["GMAIL_ADDRESS"],
        app_password=os.environ["GMAIL_APP_PASSWORD"],
    )
    notifier = SMSNotifier(
        account_sid=os.environ["TWILIO_ACCOUNT_SID"],
        auth_token=os.environ["TWILIO_AUTH_TOKEN"],
        from_number=os.environ["TWILIO_FROM_NUMBER"],
    )

    processed = state.load()

    print("Connecting to Gmail via IMAP...")
    gmail.connect()

    try:
        emails = gmail.fetch_recent_emails(since_days=1)
        print(f"Found {len(emails)} email(s) in the past 24 hours.")

        school_emails = []

        for em in emails:
            folder, uid = em["folder"], em["uid"]

            if state.is_seen(processed, folder, uid):
                continue

            state.mark_seen(processed, folder, uid)

            if is_school_email(em["sender"], em["subject"]):
                school_emails.append(em["subject"])
                print(f"  MATCH [{folder}] {em['subject'][:60]}")
            else:
                print(f"  skip  [{folder}] {em['subject'][:60]}")

        if school_emails:
            lines = [f"School email alert — {len(school_emails)} new message(s):"]
            for i, subj in enumerate(school_emails, 1):
                lines.append(f"{i}. {subj}")
            sms_body = "\n".join(lines)

            print(f"\nSending SMS to {len(to_numbers)} number(s)...")
            notifier.send(to_numbers, sms_body)
        else:
            print("\nNo new school-related emails. No SMS sent.")

    finally:
        gmail.disconnect()
        state.save(processed)
        print("Done.")


if __name__ == "__main__":
    main()
