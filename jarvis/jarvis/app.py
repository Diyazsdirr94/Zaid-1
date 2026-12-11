"""Task 9: local chat page. Only answers requests for localhost, and POSTs need the per-run token."""
import secrets
from datetime import datetime
from zoneinfo import ZoneInfo
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from . import handlers

PAGE = """<!doctype html><meta charset=utf-8><title>Jarvis</title>
<style>body{font:16px system-ui;max-width:720px;margin:2rem auto;padding:0 1rem}#log{white-space:pre-wrap;min-height:300px}
.me{color:#06c;margin-top:.8rem}.bot{margin-top:.2rem}input{width:80%;padding:.5rem}#cost{color:#666;font-size:13px;margin-top:1rem}</style>
<h2>Jarvis</h2><div id=log></div>
<form id=f><input id=q autofocus placeholder="Ask Jarvis..."> <button>Send</button></form><div id=cost></div>
<script>
const T="__TOKEN__",log=document.getElementById('log');
async function cost(){const r=await fetch('/api/cost');const c=await r.json();
document.getElementById('cost').textContent=`Today: ${c.today.calls} calls, ${c.today.input_tokens+c.today.output_tokens} tokens`+(c.today.usd!=null?`, $${c.today.usd}`:'')+` | Month: ${c.month.input_tokens+c.month.output_tokens} tokens`+(c.month.usd!=null?`, $${c.month.usd}`:'')}
document.getElementById('f').onsubmit=async e=>{e.preventDefault();const q=document.getElementById('q');const t=q.value.trim();if(!t)return;q.value='';
log.insertAdjacentHTML('beforeend','<div class=me></div><div class=bot>...</div>');
const m=log.querySelectorAll('.me'),b=log.querySelectorAll('.bot');m[m.length-1].textContent='You: '+t;
const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json','X-Jarvis-Token':T},body:JSON.stringify({text:t})});
const j=await r.json();b[b.length-1].textContent=j.reply||j.error;cost()};cost();
</script>"""

ALLOWED_HOSTS = {"localhost", "127.0.0.1", "[::1]"}


def create_app(cfg, costlog, chat=None, reminders_path=None, launcher=None, token=None):
    """chat: object with .ask(text) or None when Claude isn't connected yet (zero-token features still work)."""
    app = FastAPI()
    token = token or secrets.token_urlsafe(24)
    app.state.token = token

    @app.middleware("http")
    async def only_localhost(request: Request, call_next):
        host = (request.headers.get("host") or "").rsplit(":", 1)[0] if not (request.headers.get("host") or "").startswith("[") \
            else "[::1]"
        if host not in ALLOWED_HOSTS:
            return JSONResponse({"error": "forbidden host"}, status_code=400)
        return await call_next(request)

    @app.get("/", response_class=HTMLResponse)
    def index():
        return PAGE.replace("__TOKEN__", token)

    @app.get("/api/cost")
    def cost():
        now = datetime.now(ZoneInfo(cfg["timezone"]))
        return {"today": costlog.totals(now.strftime("%Y-%m-%d")), "month": costlog.totals(now.strftime("%Y-%m"))}

    @app.post("/api/chat")
    async def chat_api(request: Request):
        if request.headers.get("x-jarvis-token") != token:
            return JSONResponse({"error": "forbidden"}, status_code=403)
        text = ((await request.json()).get("text") or "").strip()
        if not text:
            return {"reply": ""}
        quick = handlers.handle(text, cfg, reminders_path=reminders_path, launcher=launcher)
        if quick is not None:
            return {"reply": quick, "tokens_used": 0}
        if chat is None:
            return {"reply": "My Claude brain isn't connected yet (no API credit/key). I can still do time, date, reminders and open allowed apps."}
        return {"reply": chat.ask(text)}

    return app
