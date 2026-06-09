"""
Edit SUBJECT_KEYWORDS and SENDER_DOMAINS to match your kids' school.

- SUBJECT_KEYWORDS: matched case-insensitively against the email subject line
- SENDER_DOMAINS:   matched against the sender's email address (e.g. "@pischools.org")
"""

SUBJECT_KEYWORDS = [
    "school",
    "homework",
    "grade",
    "grades",
    "report card",
    "lunch menu",
    "dismissal",
    "early dismissal",
    "field trip",
    "pta",
    "pto",
    "newsletter",
    "attendance",
    "absence",
    "tardy",
    "cafeteria",
    "curriculum",
    "semester",
    "parent teacher",
    "conference",
    "school closure",
    "snow day",
    "registration",
    "enrollment",
    "teacher",
    "principal",
    "classroom",
    "assignment",
    "permission slip",
    "syllabus",
    "back to school",
    "school event",
    "spirit day",
    "fundraiser",
]

# Add your school's email domain(s) via the SENDER_DOMAINS environment variable
# (comma-separated, e.g. "@pischools.org,@k12.ca.us")
# Any email from these domains will always match regardless of subject line.
import os as _os
SENDER_DOMAINS = [
    d.strip() for d in _os.environ.get("SENDER_DOMAINS", "").split(",") if d.strip()
]


def is_school_email(sender: str, subject: str) -> bool:
    sender_lower = sender.lower()
    subject_lower = subject.lower()

    if any(domain.lower() in sender_lower for domain in SENDER_DOMAINS):
        return True

    return any(kw in subject_lower for kw in SUBJECT_KEYWORDS)
