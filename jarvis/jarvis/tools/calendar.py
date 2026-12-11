"""Task 6: read-only Calendar tools, times in the configured timezone."""
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo


def events_for_day(service, day_offset, tz_name, max_results=10, now=None):
    tz = ZoneInfo(tz_name)
    now = now or datetime.now(tz)
    day = (now + timedelta(days=day_offset)).date()
    start = datetime.combine(day, time.min, tz)
    end = start + timedelta(days=1)
    resp = service.events().list(
        calendarId="primary", timeMin=start.isoformat(), timeMax=end.isoformat(),
        singleEvents=True, orderBy="startTime", maxResults=max_results,
    ).execute()
    out = []
    for e in resp.get("items", []):
        s = e.get("start", {})
        out.append({"title": e.get("summary", "(no title)"), "start": s.get("dateTime") or s.get("date"),
                    "location": e.get("location", "")})
    return out
