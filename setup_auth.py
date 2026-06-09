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
import sys
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://mail.google.com/"]


def main():
    credentials_file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("credentials.json")

    if not credentials_file.exists():
        print(f"ERROR: {credentials_file} not found.")
        print("Usage: python3 setup_auth.py [credentials_file.json]")
        raise SystemExit(1)

    token_file = credentials_file.with_name(
        credentials_file.stem.replace("credentials", "token") + ".json"
    )

    flow = InstalledAppFlow.from_client_secrets_file(str(credentials_file), SCOPES)
    creds = flow.run_local_server(port=0)

    token_file.write_text(creds.to_json())
    print(f"\nToken written to: {token_file.resolve()}")
    print("\n--- Copy the text below into the appropriate GitHub Secret ---\n")
    print(creds.to_json())
    print("\n--- End of token ---")


if __name__ == "__main__":
    main()
