import base64
from bs4 import BeautifulSoup


def _decode(data: str) -> str:
    if not data:
        return ""
    return base64.urlsafe_b64decode(data.encode("utf-8")).decode("utf-8", errors="ignore")


def _html_to_text(html: str) -> str:
    if not html:
        return ""
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join([line for line in lines if line])


def extract_plain_text(payload: dict) -> str:
    if not payload:
        return ""

    body = payload.get("body", {})
    data = body.get("data")
    if data:
        return _decode(data)

    parts = payload.get("parts", [])

    
    for part in parts:
        mime = part.get("mimeType", "")
        if mime == "text/plain":
            return _decode(part.get("body", {}).get("data", ""))


    for part in parts:
        mime = part.get("mimeType", "")
        if mime == "text/html":
            html = _decode(part.get("body", {}).get("data", ""))
            return _html_to_text(html)

    
    for part in parts:
        if part.get("parts"):
            text = extract_plain_text(part)
            if text:
                return text

    return ""
