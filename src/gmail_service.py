import base64
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from config import CREDENTIALS_FILE, TOKEN_FILE, GMAIL_USER_ID, GMAIL_QUERY


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/spreadsheets",
]


def get_gmail_service():
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)

        TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_FILE.write_text(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def fetch_unread_emails(service, max_results=10):
    res = service.users().messages().list(
        userId=GMAIL_USER_ID,
        q=GMAIL_QUERY,
        maxResults=max_results
    ).execute()

    return res.get("messages", [])


def get_email_detail(service, message_id):
    msg = service.users().messages().get(
        userId=GMAIL_USER_ID,
        id=message_id,
        format="full"
    ).execute()

    headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}

    return {
        "id": msg.get("id"),
        "threadId": msg.get("threadId"),
        "from": headers.get("From", ""),
        "subject": headers.get("Subject", ""),
        "date": headers.get("Date", ""),
        "payload": msg.get("payload", {}),
    }


def mark_as_read(service, message_id):
    service.users().messages().modify(
        userId=GMAIL_USER_ID,
        id=message_id,
        body={"removeLabelIds": ["UNREAD"]}
    ).execute()


def _decode_base64url(data):
    if not data:
        return ""
    return base64.urlsafe_b64decode(data.encode("utf-8")).decode("utf-8", errors="ignore")
