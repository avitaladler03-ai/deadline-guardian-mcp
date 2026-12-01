"""Load Google credentials for the MCP server - never from the repository.

The token lives in GOOGLE_PRIVATE_DIR (default C:\\google_secrets) and is created once,
manually, by setup_auth.py. This module never opens a browser and never prints secrets.
Diagnostics go to stderr only: stdout is the MCP stdio channel.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

DEFAULT_PRIVATE_DIR = r"C:\google_secrets"
TOKEN_FILE = "token.json"
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",     # search_emails, read_email, draft dedupe
    "https://www.googleapis.com/auth/gmail.compose",      # create_draft (no send tool exists)
    "https://www.googleapis.com/auth/calendar.events",    # list_events, create_event
    "https://www.googleapis.com/auth/calendar.freebusy",  # find_free_slots, validate_plan
]


class CredentialsError(RuntimeError):
    """token.json is missing, invalid or cannot be refreshed (message contains no secrets)."""


def private_dir() -> Path:
    path = Path(os.environ.get("GOOGLE_PRIVATE_DIR", DEFAULT_PRIVATE_DIR)).expanduser()
    if path.is_file():
        raise CredentialsError("GOOGLE_PRIVATE_DIR must point to a folder, not to a file.")
    return path


def load_credentials() -> Credentials:
    token_path = private_dir() / TOKEN_FILE
    if not token_path.exists():
        raise CredentialsError(
            f"{TOKEN_FILE} not found in GOOGLE_PRIVATE_DIR. Run 'uv run setup_auth.py' once.")
    try:
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    except (ValueError, KeyError) as exc:
        raise CredentialsError(f"{TOKEN_FILE} is not a valid token file.") from exc
    if creds.valid:
        return creds
    if creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception as exc:  # invalid_grant, network errors, ...
            raise CredentialsError(
                f"Could not refresh {TOKEN_FILE} ({type(exc).__name__}). "
                "Run 'uv run setup_auth.py' again (Testing-mode tokens expire after 7 days).") from exc
        token_path.write_text(creds.to_json(), encoding="utf-8")  # private folder only
        return creds
    raise CredentialsError(f"{TOKEN_FILE} has no refresh token. Run 'uv run setup_auth.py' again.")


@lru_cache(maxsize=1)
def gmail_service():
    return build("gmail", "v1", credentials=load_credentials(), cache_discovery=False)


@lru_cache(maxsize=1)
def calendar_service():
    return build("calendar", "v3", credentials=load_credentials(), cache_discovery=False)
