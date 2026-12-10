"""
Ram Assistant Bot — local health page (sirf PC/polling mode)

127.0.0.1:8000 par chhota stdlib http.server (koi extra dependency nahi):
  GET /health -> JSON {"ok": true, "bot": "ram-assistant", "skills": N,
                      "notes": N, "uptime": seconds}
  GET /       -> simple status HTML page (running, skills list,
                 notes count, uptime, kaise use karein)

Ye server SIRF local/polling mode me chalta hai — jab bot.py ko
--local flag se chalao ya LOCAL_HEALTH=1 env var set ho. Render
webhook mode me nahi chalta (Render $PORT use karta hai, wahan
render_app.py ka / health endpoint hi kaafi hai).
"""

import html
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_START = time.time()


class HealthServer:
    def __init__(self, host="127.0.0.1", port=8000, skills_fn=None, notes_fn=None):
        self.host = host
        self.port = port
        self._skills_fn = skills_fn or (lambda: 0)
        self._notes_fn = notes_fn or (lambda: 0)
        self.httpd = None
        self.thread = None

    def uptime(self):
        return int(time.time() - _START)

    def _health_payload(self):
        return {
            "ok": True,
            "bot": "ram-assistant",
            "skills": self._skills_fn(),
            "notes": self._notes_fn(),
            "uptime": self.uptime(),
        }

    def _index_html(self):
        payload = self._health_payload()
        # Skills ki list alag se nikalo (skills_fn sirf count deta hai).
        skill_names = []
        try:
            import skillkit

            skill_names = [s["name"] for s in skillkit.load_skills()]
        except Exception:
            skill_names = []
        skills_html = "".join(
            f"<li>{html.escape(name)}</li>" for name in skill_names
        ) or "<li>Abhi koi skill nahi — /sikhao se sikhao</li>"
        return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Ram Assistant Bot — Status</title>
<style>body{{font-family:sans-serif;max-width:640px;margin:40px auto;padding:0 16px}}
h1{{color:#1a7f37}} .ok{{color:#1a7f37;font-weight:bold}}</style>
</head><body>
<h1>🤖 Ram Assistant Bot</h1>
<p class="ok">● Running</p>
<p>Uptime: {payload["uptime"]} seconds &nbsp;|&nbsp; Skills: {payload["skills"]} &nbsp;|&nbsp; Notes: {payload["notes"]}</p>
<h2>Skills</h2>
<ul>{skills_html}</ul>
<h2>Kaise use karein</h2>
<ul>
<li>Telegram par bot ko message bhejo — mobile ya computer, dono se chalta hai.</li>
<li><b>/skills</b> — seekhi hui skills ki list</li>
<li><b>/skill &lt;naam&gt;</b> — ek skill dekho</li>
<li><b>/sikhao &lt;naam&gt; | &lt;instructions&gt;</b> — nayi skill sikhao</li>
<li><b>/yaad &lt;text&gt;</b> — note save karo, <b>/notes</b> — notes dekho</li>
<li><b>/status</b> — sab kaam ka current status</li>
</ul>
<p>Health JSON: <a href="/health">/health</a></p>
</body></html>"""

    def _make_handler(self):
        server = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):  # console spam band
                pass

            def do_GET(self):
                if self.path == "/health":
                    body = json.dumps(server._health_payload()).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif self.path in ("/", "/index.html"):
                    body = server._index_html().encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_response(404)
                    self.end_headers()

        return Handler

    def start(self):
        self.httpd = ThreadingHTTPServer((self.host, self.port), self._make_handler())
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        print(f"[health] http://{self.host}:{self.port}/health", flush=True)
        return self

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None
