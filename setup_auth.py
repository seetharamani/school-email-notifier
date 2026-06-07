"""
Run this ONCE locally to authorize access to your Gmail account.

Prerequisites:
  1. Create a Google Cloud project and enable the Gmail API
  2. Create OAuth2 credentials (type: Desktop app) and download credentials.json
  3. Place credentials.json in this directory
  4. Run: python setup_auth.py

This opens a browser, you sign in, and it writes token.json.
Paste the contents of token.json into the GitHub Secret GMAIL_TOKEN_JSON.
"""

import json
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://mail.google.com/"]
CREDENTIALS_FILE = Path("credentials.json")
TOKEN_FILE = Path("token.json")


def main():
    if not CREDENTIALS_FILE.exists():
        print("ERROR: credentials.json not found.")
        print("Download it from: Google Cloud Console → APIs & Services → Credentials")
        raise SystemExit(1)

    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
    creds = flow.run_local_server(port=0)

    TOKEN_FILE.write_text(creds.to_json())
    print(f"\ntoken.json written to: {TOKEN_FILE.resolve()}")
    print("\n--- Copy the text below into GitHub Secret: GMAIL_TOKEN_JSON ---\n")
    print(creds.to_json())
    print("\n--- End of token ---")
    print("\nDone. credentials.json is no longer needed by the app (keep it private).")


if __name__ == "__main__":
    main()
