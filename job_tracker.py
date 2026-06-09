"""Keyword-based classification and company name extraction for job application emails."""

import re

APPLIED_KEYWORDS = [
    "thank you for applying",
    "thanks for applying",
    "application received",
    "we received your application",
    "application has been received",
    "successfully applied",
    "your application to",
    "application submitted",
    "application confirmation",
    "you have applied",
]

REJECTED_KEYWORDS = [
    "moving forward with other",
    "not moving forward",
    "decided to move forward with other",
    "not selected",
    "chosen to move forward with other",
    "unfortunately",
    "we regret",
    "position has been filled",
    "no longer considering",
    "won't be moving forward",
    "unable to move forward",
    "not be moving forward",
    "other candidates whose",
]

INTERVIEW_KEYWORDS = [
    "interview",
    "schedule a call",
    "next steps",
    "we'd like to speak",
    "we would like to speak",
    "phone screen",
    "technical screen",
    "move you forward",
    "moving you forward",
    "excited to move",
    "schedule time with",
    "recruiter would like",
    "hiring manager",
]

_ATS_DOMAINS = [
    "greenhouse.io", "lever.co", "myworkday.com", "icims.com",
    "taleo.net", "bamboohr.com", "smartrecruiters.com", "jobvite.com",
    "ashbyhq.com", "workable.com", "recruitee.com", "jazz.co",
    "breezy.hr", "pinpointhq.com", "rippling.com",
]

_JOB_SENDER_DOMAINS = ["linkedin.com", "indeed.com", "glassdoor.com"] + _ATS_DOMAINS


def is_job_email(sender: str, subject: str, body: str = "") -> bool:
    if any(d in sender.lower() for d in _JOB_SENDER_DOMAINS):
        return True
    return classify(subject, body) is not None


def classify(subject: str, body: str = "") -> str | None:
    """Returns 'interview', 'rejected', 'applied', or None."""
    text = (subject + " " + body[:500]).lower()
    if any(kw in text for kw in INTERVIEW_KEYWORDS):
        return "interview"
    if any(kw in text for kw in REJECTED_KEYWORDS):
        return "rejected"
    if any(kw in text for kw in APPLIED_KEYWORDS):
        return "applied"
    return None


def extract_company(sender: str, subject: str) -> str:
    sender_lower = sender.lower()

    # LinkedIn: "Your application was sent to Stripe"
    if "linkedin.com" in sender_lower:
        m = re.search(r"sent to (.+?)(?:\s*[-–(|]|$)", subject, re.IGNORECASE)
        if m:
            return m.group(1).strip()

    domain_match = re.search(r"@([\w.-]+)", sender)
    if domain_match:
        domain = domain_match.group(1).lower()

        if any(ats in domain for ats in _ATS_DOMAINS):
            for pat in [
                r"\bat\s+([A-Z][A-Za-z0-9\s&.,']+?)(?:\s*[-–(|]|$)",
                r"^([A-Z][A-Za-z0-9\s&.,']+?)\s*[-–|]",
            ]:
                m = re.search(pat, subject)
                if m:
                    return m.group(1).strip()

        _skip = {"mail", "email", "jobs", "careers", "recruiting", "hr",
                 "noreply", "no-reply", "notifications", "auto", "talent"}
        for part in domain.split("."):
            if part not in _skip and len(part) > 2:
                return part.title()

    return "Unknown"
