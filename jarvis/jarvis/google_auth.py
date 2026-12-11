"""Google sign-in (read-only scopes). Token is stored in Windows Credential Manager, not in a file."""
import json
import keyring

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly", "https://www.googleapis.com/auth/calendar.readonly"]


def login(client_secret_path):
    """One-time browser sign-in. Run via google_login.py."""
    from google_auth_oauthlib.flow import InstalledAppFlow
    creds = InstalledAppFlow.from_client_secrets_file(client_secret_path, SCOPES).run_local_server(port=0)
    keyring.set_password("jarvis", "google_token", creds.to_json())


def load_services():
    """Returns (gmail, calendar) or (None, None) if not signed in / token expired."""
    raw = keyring.get_password("jarvis", "google_token")
    if not raw:
        return None, None
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    creds = Credentials.from_authorized_user_info(json.loads(raw), SCOPES)
    try:
        if not creds.valid:
            creds.refresh(Request())
            keyring.set_password("jarvis", "google_token", creds.to_json())
    except Exception:
        return None, None  # e.g. 7-day Testing-mode expiry: sign in again
    return build("gmail", "v1", credentials=creds), build("calendar", "v3", credentials=creds)
