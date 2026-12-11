"""Task 4: things Jarvis does with plain code, costing zero tokens. Return None if not handled."""
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


def _now(cfg, now):
    return now or datetime.now(ZoneInfo(cfg["timezone"]))


def parse_reminder(text, now):
    """'remind me at 5pm to call Ali' / 'remind me in 30 minutes to stretch' -> (due datetime, message) or None."""
    m = re.match(r"\s*remind me in (\d+)\s*(minute|minutes|min|hour|hours|hr)\s+to\s+(.+)", text, re.I)
    if m:
        n = int(m.group(1))
        delta = timedelta(hours=n) if m.group(2).lower().startswith(("hour", "hr")) else timedelta(minutes=n)
        return now + delta, m.group(3).strip()
    m = re.match(r"\s*remind me at (\d{1,2})(?::(\d{2}))?\s*(am|pm)?\s+to\s+(.+)", text, re.I)
    if m:
        h, mi, ap = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower()
        if ap == "pm" and h < 12:
            h += 12
        if ap == "am" and h == 12:
            h = 0
        if h > 23 or mi > 59:
            return None
        due = now.replace(hour=h, minute=mi, second=0, microsecond=0)
        if due <= now:
            due += timedelta(days=1)
        return due, m.group(4).strip()
    return None


def handle(text, cfg, now=None, reminders_path=None, launcher=None):
    """Returns a reply string if handled without Claude, else None."""
    now = _now(cfg, now)
    t = text.strip().lower().rstrip("?!. ")
    if t in ("what time is it", "time", "what's the time", "whats the time", "current time"):
        return now.strftime("It's %I:%M %p.")
    if t in ("what's the date", "whats the date", "what date is it", "date", "what day is it", "what is today's date"):
        return now.strftime("Today is %A, %d %B %Y.")
    r = parse_reminder(text, now)
    if r:
        due, msg = r
        if reminders_path:
            p = Path(reminders_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            items = json.loads(p.read_text()) if p.exists() else []
            items.append({"due": due.isoformat(), "message": msg, "done": False})
            p.write_text(json.dumps(items, indent=2))
        return f"Okay, I'll remind you at {due.strftime('%I:%M %p on %a %d %b')}: {msg}"
    m = re.match(r"\s*open\s+(.+)", text, re.I)
    if m:
        name = m.group(1).strip().lower()
        apps = {k.lower(): v for k, v in cfg["allowed_apps"].items()}
        if name in apps:
            if launcher:
                launcher(apps[name])
            return f"Opening {name}."
        return None  # not on the allow-list: let Claude explain instead of launching anything
    return None
