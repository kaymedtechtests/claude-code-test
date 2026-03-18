"""Minimal HTTP server that serves index.html and proxies chat to n8n webhook."""

import http.server
import urllib.request
import urllib.parse
import os

# Load .env file if present (stdlib only, no dotenv dependency)
_env_path = os.path.join(os.path.dirname(__file__) or ".", ".env")
if os.path.isfile(_env_path):
    with open(_env_path) as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _v = _line.split("=", 1)
                os.environ.setdefault(_k.strip(), _v.strip())

N8N_WEBHOOK = os.environ.get("N8N_WEBHOOK_URL", "")
PORT = 8000

if not N8N_WEBHOOK:
    print("ERROR: N8N_WEBHOOK_URL not set. Create a .env file (see .env.example).")
    exit(1)


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/chat":
            self.handle_chat(parsed)
        elif parsed.path == "/":
            self.path = "/index.html"
            super().do_GET()
        else:
            super().do_GET()

    def handle_chat(self, parsed):
        params = urllib.parse.parse_qs(parsed.query)
        message = params.get("message", [""])[0]
        print(f"[chat] user message: {message}")

        try:
            url = f"{N8N_WEBHOOK}?message={urllib.parse.quote(message)}"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = resp.read().decode("utf-8")
            print(f"[chat] n8n response: {body[:500]}")

            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(body.encode("utf-8"))

        except Exception as e:
            print(f"[chat] error: {e}")
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Error contacting n8n: {e}".encode("utf-8"))

    def log_message(self, format, *args):
        print(f"[http] {args[0]}")


if __name__ == "__main__":
    print(f"Serving on http://localhost:{PORT}")
    http.server.HTTPServer(("", PORT), Handler).serve_forever()
