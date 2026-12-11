"""Task 5: read-only Gmail tools with strict trimming to save tokens."""
import base64


def _header(msg, name):
    for h in msg.get("payload", {}).get("headers", []):
        if h["name"].lower() == name.lower():
            return h["value"]
    return ""


def _body_text(payload):
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"] + "==").decode("utf-8", "replace")
    for part in payload.get("parts", []) or []:
        t = _body_text(part)
        if t:
            return t
    return ""


def list_inbox(service, query="in:inbox newer_than:2d", max_results=10, body_chars=1500):
    """Returns at most max_results emails; body cut to body_chars; attachments ignored."""
    resp = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    out = []
    for ref in (resp.get("messages") or [])[:max_results]:
        m = service.users().messages().get(userId="me", id=ref["id"], format="full").execute()
        body = _body_text(m.get("payload", {})) or m.get("snippet", "")
        out.append({
            "from": _header(m, "From"), "subject": _header(m, "Subject"), "date": _header(m, "Date"),
            "body": body[:body_chars],
        })
    return out
