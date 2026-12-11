"""Starts Jarvis: python main.py  ->  open http://127.0.0.1:8765"""
import os, subprocess, sys
from pathlib import Path
import keyring, uvicorn
from jarvis.app import create_app
from jarvis.chat import Chat, Tool
from jarvis.config import load_config
from jarvis.costlog import CostLog
from jarvis.tools import gmail, calendar
from jarvis.tools.files import Files
from jarvis import google_auth

HERE = Path(__file__).parent
cfg = load_config(os.environ.get("JARVIS_CONFIG", HERE / "config.json"))
data = Path(cfg["data_dir"])
costlog = CostLog(data / "usage.jsonl", cfg["price_per_million_tokens_usd"])

EMPTY = {"type": "object", "properties": {}}
tools, files = [], Files(cfg["allowed_folders"])
tools += [
    Tool("list_folder", "List files in an allowed folder.", {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
         lambda path: files.list_dir(path), untrusted_source="files"),
    Tool("read_file", "Read a text file from an allowed folder.", {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
         lambda path: files.read_text(path), untrusted_source="files"),
]
gm, cal = google_auth.load_services()
if gm:
    e = cfg["email"]
    tools.append(Tool("read_inbox", "Recent inbox emails (trimmed).", {"type": "object", "properties": {"query": {"type": "string"}}},
                      lambda query="in:inbox newer_than:2d": gmail.list_inbox(gm, query, e["max_results"], e["body_chars"]), untrusted_source="gmail"))
    tools.append(Tool("calendar_day", "Events for a day; 0=today, 1=tomorrow.", {"type": "object", "properties": {"day_offset": {"type": "integer"}}, "required": ["day_offset"]},
                      lambda day_offset: calendar.events_for_day(cal, day_offset, cfg["timezone"]), untrusted_source="calendar"))

chat = None
key = keyring.get_password("jarvis", "anthropic_api_key")
if key:
    import anthropic
    chat = Chat(anthropic.Anthropic(api_key=key), cfg, tools, costlog, confirm=None)  # Stage 1: no write tools, nothing can be approved

app = create_app(cfg, costlog, chat=chat, reminders_path=data / "reminders.json",
                 launcher=lambda cmd: subprocess.Popen([cmd]))
if __name__ == "__main__":
    print("Jarvis running at http://127.0.0.1:8765  (Claude brain:", "connected" if chat else "NOT connected", "| Google:", "connected" if gm else "not signed in", ")")
    uvicorn.run(app, host="127.0.0.1", port=8765)
