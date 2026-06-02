import imaplib
import email
import ssl
from email.header import decode_header
from datetime import datetime, timedelta


GMAIL_IMAP_HOST = "imap.gmail.com"
GMAIL_IMAP_PORT = 993
FOLDERS_TO_CHECK = ["INBOX", "[Gmail]/Spam"]


class GmailClient:
    def __init__(self, email_address: str, app_password: str):
        self.email_address = email_address
        self.app_password = app_password
        self._conn: imaplib.IMAP4_SSL | None = None

    def connect(self):
        context = ssl.create_default_context()
        self._conn = imaplib.IMAP4_SSL(GMAIL_IMAP_HOST, GMAIL_IMAP_PORT, ssl_context=context)
        self._conn.login(self.email_address, self.app_password)

    def disconnect(self):
        if self._conn:
            try:
                self._conn.logout()
            except Exception:
                pass
            self._conn = None

    def fetch_recent_emails(self, since_days: int = 1) -> list[dict]:
        since_date = (datetime.now() - timedelta(days=since_days)).strftime("%d-%b-%Y")
        results = []

        for folder in FOLDERS_TO_CHECK:
            try:
                status, _ = self._conn.select(folder, readonly=True)
                if status != "OK":
                    print(f"  Could not open folder: {folder}")
                    continue

                status, data = self._conn.uid("SEARCH", None, f'SINCE "{since_date}"')
                if status != "OK" or not data[0]:
                    continue

                uid_list = data[0].split()
                for uid in uid_list:
                    parsed = self._fetch_email(uid, folder)
                    if parsed:
                        results.append(parsed)
            except Exception as exc:
                print(f"  Error reading {folder}: {exc}")

        return results

    def _fetch_email(self, uid: bytes, folder: str) -> dict | None:
        try:
            status, data = self._conn.uid("FETCH", uid, "(RFC822)")
            if status != "OK":
                return None
            msg = email.message_from_bytes(data[0][1])
            return {
                "uid": uid.decode(),
                "folder": folder,
                "subject": self._decode_str(msg.get("Subject", "(no subject)")),
                "sender": self._decode_str(msg.get("From", "")),
                "date": msg.get("Date", ""),
                "body": self._extract_body(msg),
            }
        except Exception:
            return None

    def _decode_str(self, value: str) -> str:
        parts = decode_header(value or "")
        out = []
        for chunk, charset in parts:
            if isinstance(chunk, bytes):
                out.append(chunk.decode(charset or "utf-8", errors="replace"))
            else:
                out.append(chunk)
        return " ".join(out).strip()

    def _extract_body(self, msg: email.message.Message) -> str:
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain" and not part.get("Content-Disposition"):
                    payload = part.get_payload(decode=True)
                    if payload:
                        return payload.decode(
                            part.get_content_charset() or "utf-8", errors="replace"
                        )[:2000]
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                return payload.decode(
                    msg.get_content_charset() or "utf-8", errors="replace"
                )[:2000]
        return ""
