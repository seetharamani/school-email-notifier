import os
import sys
from datetime import date
from dotenv import load_dotenv

from gmail_client import GmailClient
from keywords import is_school_email
from notifier import Notifier
import state
import job_tracker
import job_state


def run_school_check(gmail: GmailClient, notifier: Notifier, force_notify: bool = False):
    processed = state.load()
    gmail.connect()
    try:
        emails = gmail.fetch_recent_emails(since_days=1)
        print(f"[School] {len(emails)} email(s) in the past 24 hours.")

        matches = []
        for em in emails:
            folder, uid = em["folder"], em["uid"]
            if state.is_seen(processed, folder, uid):
                continue
            state.mark_seen(processed, folder, uid)
            if is_school_email(em["sender"], em["subject"]):
                matches.append(em["subject"])
                print(f"  MATCH [{folder}] {em['subject'][:60]}")
            else:
                print(f"  skip  [{folder}] {em['subject'][:60]}")

        if matches:
            body = "\n".join(f"{i}. {s}" for i, s in enumerate(matches, 1))
            notifier.send(
                title=f"School email — {len(matches)} new message(s)",
                message=body,
                priority=4,
            )
        elif force_notify:
            notifier.send(
                title="School Email Check",
                message="No new school emails in the past 24 hours.",
                priority=2,
            )
    finally:
        gmail.disconnect()
        state.save(processed)


def run_job_check(gmail: GmailClient, notifier: Notifier, force_notify: bool = False):
    js = job_state.load()
    gmail.connect()
    today = str(date.today())

    try:
        emails = gmail.fetch_recent_emails(since_days=1)
        print(f"[Jobs] {len(emails)} email(s) in the past 24 hours.")

        new_applied = []
        new_interviews = []
        new_rejections = []

        for em in emails:
            folder, uid = em["folder"], em["uid"]
            if job_state.is_seen(js, folder, uid):
                continue
            job_state.mark_seen(js, folder, uid)

            if not job_tracker.is_job_email(em["sender"], em["subject"], em["body"]):
                print(f"  skip  [{folder}] {em['subject'][:60]}")
                continue

            status = job_tracker.classify(em["subject"], em["body"])
            if not status:
                continue

            company = job_tracker.extract_company(em["sender"], em["subject"])
            job_state.update_company(js, company, status, today)
            print(f"  {status.upper():8} [{folder}] {company} — {em['subject'][:50]}")

            if status == "interview":
                new_interviews.append(company)
            elif status == "rejected":
                new_rejections.append(company)
            elif status == "applied":
                new_applied.append(company)

        # Immediate high-priority alert for interviews
        if new_interviews:
            notifier.send(
                title="Interview alert!",
                message="\n".join(f"- {c}" for c in new_interviews),
                priority=5,
            )

        # Single daily summary combining applied + rejected (or full summary on manual run)
        summary = job_state.get_summary(js)
        if new_applied or new_rejections or force_notify:
            lines = []
            if new_applied:
                lines.append(f"Applied ({len(new_applied)}):")
                lines.extend(f"  - {c}" for c in new_applied)
            if new_rejections:
                lines.append(f"Rejected ({len(new_rejections)}):")
                lines.extend(f"  - {c}" for c in new_rejections)
            if not new_applied and not new_rejections:
                lines.append("No new activity since last run.")
            lines.append("")
            lines.append(f"Total: {len(summary['applied'])} applied | "
                         f"{len(summary['interviews'])} interviewing | "
                         f"{len(summary['rejected'])} rejected")
            if summary["interviews"]:
                lines.append(f"Interviewing: {', '.join(summary['interviews'])}")
            notifier.send(
                title="Job Update",
                message="\n".join(lines),
                priority=3,
            )

        summary = job_state.get_summary(js)
        print(f"\n[Jobs] Totals: {len(summary['applied'])} applied | "
              f"{len(summary['interviews'])} interviewing | {len(summary['rejected'])} rejected")
        if summary["interviews"]:
            print(f"  Interviewing: {', '.join(summary['interviews'])}")
        if summary["rejected"]:
            print(f"  Rejected:     {', '.join(summary['rejected'])}")

    finally:
        gmail.disconnect()
        job_state.save(js)


def main():
    load_dotenv()

    missing = [k for k in ["NTFY_TOPIC", "NOTIFY_PHONE_NUMBERS"] if not os.environ.get(k)]
    if missing:
        # NOTIFY_PHONE_NUMBERS no longer required with ntfy — only NTFY_TOPIC is
        pass

    ntfy_topic = os.environ.get("NTFY_TOPIC")
    if not ntfy_topic:
        print("Missing required environment variable: NTFY_TOPIC")
        sys.exit(1)

    notifier = Notifier(topic=ntfy_topic)
    force_notify = os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
    if force_notify:
        print("Manual run detected — notifications will always be sent.")

    if os.environ.get("GMAIL_ADDRESS") and os.environ.get("GMAIL_TOKEN_JSON"):
        print("\n=== School Email Check ===")
        school_gmail = GmailClient(
            email_address=os.environ["GMAIL_ADDRESS"],
            token_json=os.environ["GMAIL_TOKEN_JSON"],
        )
        run_school_check(school_gmail, notifier, force_notify)

    if os.environ.get("JOB_GMAIL_ADDRESS") and os.environ.get("JOB_GMAIL_TOKEN_JSON"):
        print("\n=== Job Application Check ===")
        job_gmail = GmailClient(
            email_address=os.environ["JOB_GMAIL_ADDRESS"],
            token_json=os.environ["JOB_GMAIL_TOKEN_JSON"],
        )
        run_job_check(job_gmail, notifier, force_notify)

    print("\nDone.")


if __name__ == "__main__":
    main()
