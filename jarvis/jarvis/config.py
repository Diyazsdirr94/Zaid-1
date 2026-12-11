"""Loads settings from a JSON file. No secrets here: the API key lives in Windows Credential Manager."""
import json
from pathlib import Path

DEFAULTS = {
    "model": "claude-haiku-5-5",
    "escalation_model": "claude-sonnet-5-5",
    "max_tokens": 600,
    "history_turns": 6,
    "max_tool_rounds": 5,
    "timezone": "Asia/Kuching",
    "allowed_folders": [],
    "allowed_apps": {},
    "email": {"max_results": 10, "body_chars": 1500},
    "price_per_million_tokens_usd": {"input": None, "output": None},
    "data_dir": "data",
}


def load_config(path=None):
    cfg = json.loads(json.dumps(DEFAULTS))
    if path and Path(path).exists():
        user = json.loads(Path(path).read_text(encoding="utf-8"))
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    return cfg
