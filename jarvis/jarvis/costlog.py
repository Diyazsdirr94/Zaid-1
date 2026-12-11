"""Task 2: records tokens (and dollars, only if prices are configured) for every Claude call."""
import json
from datetime import datetime, timezone
from pathlib import Path


class CostLog:
    def __init__(self, path, prices=None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.prices = prices or {}

    def record(self, model, input_tokens, output_tokens, now=None):
        now = now or datetime.now(timezone.utc)
        pin, pout = self.prices.get("input"), self.prices.get("output")
        usd = None
        if pin is not None and pout is not None:
            usd = (input_tokens * pin + output_tokens * pout) / 1_000_000
        row = {"ts": now.isoformat(), "model": model, "in": input_tokens, "out": output_tokens, "usd": usd}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        return row

    def _rows(self):
        if not self.path.exists():
            return []
        return [json.loads(l) for l in self.path.read_text(encoding="utf-8").splitlines() if l.strip()]

    def totals(self, prefix):
        """Totals for rows whose timestamp starts with prefix, e.g. '2026-12-11' (day) or '2026-12' (month)."""
        rows = [r for r in self._rows() if r["ts"].startswith(prefix)]
        usd_known = [r["usd"] for r in rows if r["usd"] is not None]
        return {
            "calls": len(rows),
            "input_tokens": sum(r["in"] for r in rows),
            "output_tokens": sum(r["out"] for r in rows),
            "usd": round(sum(usd_known), 6) if usd_known else None,
        }
