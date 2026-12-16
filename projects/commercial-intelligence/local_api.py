"""Manual, loopback-only adapter for n8n. It cannot send or accept business records."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pipeline import run
from efficiency import build_report
from session_workflow import build_session_demo
from operational_quality import build_consultative_demo

LOCK = threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/run" or self.headers.get("Host") not in {"127.0.0.1:8766", "localhost:8766"}:
            self.send_error(404); return
        # Browser origins are rejected; server-to-server n8n requests have no Origin.
        if self.headers.get("Origin") or not self.headers.get("Content-Type", "").startswith("application/json"):
            self.send_error(403); return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_error(400); return
        if length > 128 or length < 1:
            self.send_error(400); return
        try:
            body = json.loads(self.rfile.read(length))
            if body != {"dataset": "synthetic-v1"}:
                self.send_error(400); return
        except (ValueError, UnicodeError):
            self.send_error(400); return
        if not LOCK.acquire(blocking=False):
            self.send_error(409); return
        try:
            result = json.dumps({"ok": True, "metrics": run(), "efficiency": build_report(), "session": build_session_demo(), "consultative": build_consultative_demo()}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(result)))
            self.end_headers(); self.wfile.write(result)
        finally:
            LOCK.release()

if __name__ == "__main__":
    print("Synthetic adapter: http://127.0.0.1:8766; stop with Ctrl+C", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8766), Handler).serve_forever()
