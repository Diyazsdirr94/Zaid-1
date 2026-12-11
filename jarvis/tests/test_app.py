from fastapi.testclient import TestClient
from jarvis.app import create_app
from jarvis.config import load_config
from jarvis.costlog import CostLog

CFG = load_config()

class StubChat:
    def __init__(self): self.asked = []
    def ask(self, t): self.asked.append(t); return "claude says hi"

def client(tmp_path, chat=None):
    app = create_app(CFG, CostLog(tmp_path / "c.jsonl"), chat=chat, reminders_path=tmp_path / "r.json", token="tok")
    return TestClient(app, base_url="http://localhost")

def test_page_and_cost(tmp_path):
    c = client(tmp_path)
    assert "Jarvis" in c.get("/").text
    assert c.get("/api/cost").json()["today"]["calls"] == 0

def test_post_requires_token(tmp_path):
    assert client(tmp_path).post("/api/chat", json={"text": "hi"}).status_code == 403

def test_foreign_host_rejected(tmp_path):
    c = client(tmp_path)
    assert c.get("/", headers={"host": "evil.com"}).status_code == 400
    assert c.get("/", headers={"host": "192.168.1.5:8000"}).status_code == 400

def test_zero_token_path_skips_claude(tmp_path):
    chat = StubChat(); c = client(tmp_path, chat)
    r = c.post("/api/chat", json={"text": "what time is it"}, headers={"x-jarvis-token": "tok"}).json()
    assert r["tokens_used"] == 0 and chat.asked == []

def test_claude_used_only_when_needed_and_graceful_when_missing(tmp_path):
    chat = StubChat()
    r = client(tmp_path, chat).post("/api/chat", json={"text": "summarise my inbox"}, headers={"x-jarvis-token": "tok"}).json()
    assert r["reply"] == "claude says hi"
    r = client(tmp_path).post("/api/chat", json={"text": "summarise my inbox"}, headers={"x-jarvis-token": "tok"}).json()
    assert "isn't connected" in r["reply"]
