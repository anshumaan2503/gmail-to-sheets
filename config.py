from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CREDENTIALS_DIR = BASE_DIR / "credentials"
CREDENTIALS_FILE = CREDENTIALS_DIR / "credentials.json"
TOKEN_FILE = CREDENTIALS_DIR / "token.json"
STATE_FILE = BASE_DIR / "state.json"

GMAIL_USER_ID = "me"
GMAIL_QUERY = "is:unread in:inbox newer_than:1d"


SPREADSHEET_ID = "1yBafwewVO2tRA1eyx1h9WyJxlQU_ll0vl1xaXhuCwbU"

SHEET_NAME = ""
APPEND_RANGE = "A:D"
HEADERS = ["From", "Subject", "Date", "Content"]

SUBJECT_KEYWORD = ""

