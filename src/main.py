from config import SPREADSHEET_ID, APPEND_RANGE, HEADERS, SUBJECT_KEYWORD
from src.gmail_service import (
    get_gmail_service,
    fetch_unread_emails,
    get_email_detail,
    mark_as_read,
)
from src.sheets_service import get_sheets_service, append_rows, ensure_headers
from src.email_parser import extract_plain_text
from src.state_manager import load_state, save_state, is_processed, mark_processed
from src.logger import log
from src.retry import retry


def main():
    gmail = get_gmail_service()
    sheets = get_sheets_service()

    state = load_state()

    messages = fetch_unread_emails(gmail, max_results=20)
    if not messages:
        log("No unread emails.")
        return

    rows = []
    to_mark_read = []

    for m in messages:
        msg_id = m["id"]

        if is_processed(state, msg_id):
            continue

        detail = get_email_detail(gmail, msg_id)

        if SUBJECT_KEYWORD and SUBJECT_KEYWORD.lower() not in detail["subject"].lower():
            continue

        content = extract_plain_text(detail["payload"]).strip()
        if len(content) > 49000:
            content = content[:49000]

        row = [
            detail["from"],
            detail["subject"],
            detail["date"],
            content,
        ]

        rows.append(row)
        to_mark_read.append(msg_id)
        mark_processed(state, msg_id)

    if rows:
        retry(lambda: ensure_headers(sheets, SPREADSHEET_ID, HEADERS))
        retry(lambda: append_rows(sheets, SPREADSHEET_ID, APPEND_RANGE, rows))

        for msg_id in to_mark_read:
            retry(lambda mid=msg_id: mark_as_read(gmail, mid))

        save_state(state)
        log(f"Inserted {len(rows)} new emails.")
    else:
        log("No new emails to insert.")


if __name__ == "__main__":
    main()
