"""One-time Google OAuth setup for the dedicated demo/test account (run manually).

    uv run setup_auth.py            # sign in (browser) and save token.json, then verify
    uv run setup_auth.py --verify   # read-only check of an existing token

The MCP server never runs this file and never opens a browser. Secrets stay in
GOOGLE_PRIVATE_DIR (default C:\\google_secrets), outside the repository.
Nothing secret is printed: only the account address, the granted scopes and
pass/fail results of read-only API calls. Do not screenshot this output.
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",    # search_emails, read_email
    "https://www.googleapis.com/auth/gmail.compose",     # create_draft (server exposes no send)
    "https://www.googleapis.com/auth/calendar.events",   # list_events, create_event
    "https://www.googleapis.com/auth/calendar.freebusy", # find_free_slots, validate_plan
]
TOKEN = "token.json"


def private_dir() -> Path:
    path = Path(os.environ.get("GOOGLE_PRIVATE_DIR", r"C:\google_secrets")).expanduser()
    if not path.is_dir():
        sys.exit(f"GOOGLE_PRIVATE_DIR is not an existing folder: {path}")
    return path


def client_file(folder: Path) -> Path:
    found = sorted(folder.glob("client_secret*.json"))
    if len(found) != 1:
        sys.exit(f"Expected exactly one client_secret*.json in {folder}, found {len(found)}.")
    return found[0]


def authorize(folder: Path) -> None:
    token_path = folder / TOKEN
    if token_path.exists():
        sys.exit(f"{TOKEN} already exists - not overwritten. Use --verify, or move it away manually.")
    flow = InstalledAppFlow.from_client_secrets_file(str(client_file(folder)), SCOPES)
    creds = flow.run_local_server(
        port=0,
        open_browser=False,  # the default browser profile may be a personal account
        prompt="consent select_account",  # always choose the account explicitly
        authorization_prompt_message=(
            "Copy this link into the browser profile of the DEDICATED test account "
            "and choose that account:\n\n{url}\n"),
        success_message="Authorization finished. You can close this tab and return to Claude Code.",
    )
    token_path.write_text(creds.to_json(), encoding="utf-8")
    print(f"Saved {TOKEN} in GOOGLE_PRIVATE_DIR (outside the repository).")


def check(name: str, call) -> bool:
    try:
        call()
        print(f"  [OK]   {name}")
        return True
    except Exception as exc:  # report the type only, never response bodies
        print(f"  [FAIL] {name}: {type(exc).__name__}")
        return False


def mask(address: str) -> str:
    user, _, domain = address.partition("@")
    return f"{user[:2]}***@{domain}"


def verify(folder: Path, masked: bool = False) -> int:
    token_path = folder / TOKEN
    if not token_path.exists():
        sys.exit(f"No {TOKEN} in GOOGLE_PRIVATE_DIR. Run without --verify first.")
    creds = Credentials.from_authorized_user_file(str(token_path))
    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())
    granted = set(creds.scopes or [])
    gmail = build("gmail", "v1", credentials=creds, cache_discovery=False)
    cal = build("calendar", "v3", credentials=creds, cache_discovery=False)
    account = gmail.users().getProfile(userId="me").execute()["emailAddress"]
    print(f"Authorized Google account: {mask(account) if masked else account}")
    print("Confirm this is the DEDICATED test account before any write is enabled.\n")
    print("Scopes:")
    for scope in SCOPES:
        print(f"  [{'OK' if scope in granted else 'MISSING'}] {scope.rsplit('/', 1)[-1]}")
    for extra in sorted(granted - set(SCOPES)):
        print(f"  [EXTRA] {extra.rsplit('/', 1)[-1]}  <- not requested; investigate")
    now = datetime.now(timezone.utc)
    print("\nRead-only API checks (no content is printed, nothing is written):")
    results = [
        check("Gmail messages.list (gmail.readonly)",
              lambda: gmail.users().messages().list(userId="me", maxResults=1).execute()),
        check("Gmail drafts.list (drafts access)",
              lambda: gmail.users().drafts().list(userId="me", maxResults=1).execute()),
        check("Calendar events.list (calendar.events)",
              lambda: cal.events().list(calendarId="primary", maxResults=1,
                                        timeMin=now.isoformat()).execute()),
        check("Calendar freebusy.query (calendar.freebusy)",
              lambda: cal.freebusy().query(body={
                  "timeMin": now.isoformat(), "timeMax": (now + timedelta(days=1)).isoformat(),
                  "items": [{"id": "primary"}]}).execute()),
    ]
    ok = all(results) and granted >= set(SCOPES)
    print("\nRESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--verify", action="store_true", help="read-only check of the saved token")
    parser.add_argument("--mask", action="store_true", help="mask the account address in the output")
    args = parser.parse_args()
    folder = private_dir()
    if not args.verify:
        authorize(folder)
    return verify(folder, args.mask)


if __name__ == "__main__":
    sys.exit(main())
