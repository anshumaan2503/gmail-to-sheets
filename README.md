## 👤 Author
**Name:** Anshuman Tiwari  
**Project:** Gmail → Google Sheets Automation (Python)
**Email:** anshumaaan.tiwari@gmail.com


# Gmail → Google Sheets Automation (Python)

This project reads **unread emails from Gmail Inbox**, extracts required fields, appends them into a **Google Sheet**, avoids duplicates, and marks processed emails as **read**.

---

## 🏗 High-Level Architecture Diagram
![Architecture Diagram](proof/architecture_diagram.png)


        +--------------------+
        |      Gmail Inbox   |
        |  (Unread emails)   |
        +---------+----------+
                  |
                  | Gmail API (OAuth)
                  v
        +--------------------+
        |   Python Script    |
        |  (main.py)         |
        |--------------------|
        | gmail_service.py   |
        | email_parser.py    |
        | state_manager.py   |
        | sheets_service.py  |
        +----+----------+----+
             |          |
             |          | state.json
             |          | (processed IDs)
             v          v
   +----------------+   +------------------+
   | Google Sheets  |   | Duplicate Check  |
   | (Append rows)  |   | Skip processed   |
   +----------------+   +------------------+


## 🧩 Design Explanation (Why this design)

### 1) Modular file structure
The project is split into separate modules to keep the code clean and interview-ready:

- `gmail_service.py`  
  Handles Gmail OAuth, fetching unread emails, reading full email details, and marking emails as read.

- `sheets_service.py`  
  Handles Google Sheets OAuth and appending rows into the sheet. Also ensures headers exist only once.

- `email_parser.py`  
  Extracts email body safely and converts HTML emails to plain text when needed.

- `state_manager.py` + `state.json`  
  Stores processed Gmail `messageId` values to prevent duplicates even if the script is run multiple times.

- `main.py`  
  Orchestrates the entire flow end-to-end.

This separation improves maintainability and makes debugging easier.

---

### 2) Why Gmail Query is used
Unread emails are fetched using a Gmail query like:

- `is:unread in:inbox newer_than:1d`

This ensures:
- Only unread emails are processed
- Old emails are not fetched repeatedly
- The script remains fast and avoids unnecessary API usage

---

### 3) Why state.json is used (duplicate prevention)
Gmail messages have a unique `messageId`.  
After inserting an email into the sheet, the script stores its `messageId` in `state.json`.

This prevents duplicates even if:
- The script is run again
- Gmail returns old message IDs
- Emails remain unread due to unexpected failures

This is a simple and effective persistence approach without needing a database.

---

### 4) Why emails are marked as read
After a successful insert into Sheets, the same emails are marked as READ in Gmail.

This ensures:
- Inbox stays clean
- Already processed emails won’t be processed again
- The automation behaves like a real workflow tool, not just a data dump script

---

### 5) Reliability considerations
- Google Sheets has a 50,000 character limit per cell → email content is capped safely
- Retry logic is added for API calls to handle temporary failures
- Logs include timestamps to make debugging easier

-----


## ✅ Features
- Reads emails from **Inbox + Unread only**
- Filters emails to avoid flooding:
    - `newer_than:1d` (only unread emails from last 24 hours)
- Extracts and writes these columns:
    - From
    - Subject
    - Date
    - Content (plain text)
- Appends rows to Google Sheets
- Prevents duplicates using Gmail **messageId** stored in `state.json`
- Marks processed emails as **READ**

---

## 📁 Project Structure
gmail-to-sheets/
├── src/
│ ├── gmail_service.py
│ ├── sheets_service.py
│ ├── email_parser.py
│ ├── state_manager.py
│ └── main.py
├── credentials/
│ └── credentials.json (NOT committed)
├── proof/
├── .gitignore
├── requirements.txt
├── config.py
└── README.md


---

## ⚙️ Setup

###  Create Virtual Environment (recommended)
```bash
python -m venv .venv
```
Activate (Windows PowerShell):
.venv\Scripts\activate

### Install Dependencies
```
pip install -r requirements.txt
```
---
## Google OAuth Setup (Gmail + Sheets)
### Create Google Cloud Project
Google Cloud Console → Create a new project.
### Enable APIs
Enable these:
- Gmail API
- Google Sheets API

### OAuth Consent Screen
APIs & Services → OAuth consent screen:
- User type: External
- Fill app name + email 
- Add your Gmail as a Test user

### Create OAuth Client
APIs & Services → Credentials → Create Credentials → OAuth client ID:
- Application type: Desktop App
- Download JSON file

Place the downloaded file here:
```credentials/credentials.json```
---
## 📄 Google Sheet Setup
Create a Google Sheet and copy the spreadsheet ID from the URL.
Example:

``https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit#gid=0
``

Add it in config.py:
``SPREADSHEET_ID = "YOUR_SPREADSHEET_ID"
``
---
## ▶️ Run Project
From project root:
``python -m src.main``

On the first run:
- Browser opens for OAuth login
- Token is generated automatically at:
``credentials/token.json
``
---

## 🔑 OAuth Flow Used (How Authentication Works)
- This project uses Google OAuth 2.0 Desktop Application flow.
- On the first run, the script opens a browser window asking the user to sign in with Google and grant permissions.
- After successful login, Google provides an access token and refresh token.
- The token is saved locally in:
  - credentials/token.json
- On future runs, the script reuses the saved token and refreshes it automatically when expired, so the user does not need to login again.

Scopes used:
- Gmail Read/Modify (to read unread emails and mark them as read)
- Google Sheets (to append rows into the spreadsheet)

---
## 💾 State Persistence Method
To prevent inserting the same email multiple times, this project stores processed Gmail message IDs in:
- state.json

Workflow:
- Fetch unread emails from Gmail
- For each email, check if messageId is already present in state.json
- If already present → skip it (duplicate prevention)
- If not present → insert into Google Sheets and then add the ID into state.json
- This makes the script safe to run multiple times without duplicating old emails.
---
## ⚠️ Challenge Faced + Solution

Challenge: Google Sheets API error due to cell content limit (50,000 characters per cell).
Some emails contained very long content (newsletters / HTML converted text), causing the append request to fail.

Solution: Email body content is capped before inserting into Sheets:
- If content length exceeds ~49,000 characters, it is truncated.
This prevents the API from failing and ensures the automation keeps working.
---
## 🚧 Limitations
- The script only stores plain text content. If the email is fully HTML and has no plain-text part, extracted text may be incomplete.
- Large inboxes with many unread emails can still generate many rows over time (controlled using newer_than:1d filter).
- Currently designed for a single Gmail account + single spreadsheet configured in config.py.
- Attachments are not saved, only email text data is stored.


## 🧠 How Duplicate Prevention Works
- Every Gmail email has a unique messageId
- After inserting an email into Sheets, its messageId is stored in:
``state.json
``
- Next time the script runs, already processed IDs are skipped
---

## ✅ Data Limits
Google Sheets has a limit of 50,000 characters per cell.
Email body content is automatically capped to avoid API failure.
---

## 🔒 Security 
These files must NEVER be committed to Git:
- credentials/credentials.json
- credentials/token.json
- This is already handled using .gitignore.
---

## ✅ Proof Folder Checklist (/proof)
Stored the screenshots / recordings inside the proof/ folder.

### Screenshots
- OAuth Consent Screen configured (Testing + Test user added)
- OAuth Client created (Desktop App)
- Terminal run showing Inserted X new emails.
- Google Sheet showing inserted rows 
- Gmail inbox showing those emails were marked as Read
---
## 🎥 Demo Video (Screen Recording)
The demo video file was larger than GitHub’s 100MB upload limit, so I uploaded it to Google Drive instead.

Drive Link: https://drive.google.com/file/d/1yJTDW3RcpnghQYcU5EdLX5zN5Xdhex41/view


## Summary
This automation:
- Reads unread inbox emails (last 24 hours)
- Extracts key fields (From, Subject, Date, Content)
- Appends rows to Google Sheets
- Prevents duplicates using saved messageId
- Marks processed emails as read
---

## ⭐ Bonus (Optional Enhancements Implemented)
- ✅ Subject-based filtering using `SUBJECT_KEYWORD`
- ✅ HTML → plain text conversion (fallback when plain text is missing)
- ✅ Logging with timestamps
- ✅ Retry logic for API failures

## 🐳 Run with Docker (Bonus)

### Build image
```
docker build -t gmail-to-sheets .

```
Run container:
```
docker run --rm -it `
  -v "${PWD}\credentials:/app/credentials" `
  -v "${PWD}\state.json:/app/state.json" `
  gmail-to-sheets
```

