"""Vercel serverless function that proxies chat messages to n8n webhook."""

from http.server import BaseHTTPRequestHandler
import urllib.request
import urllib.parse
import os


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        message = params.get("message", [""])[0]

        webhook_url = os.environ.get("N8N_WEBHOOK_URL")
        if not webhook_url:
            self.send_response(500)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"N8N_WEBHOOK_URL not configured")
            return

        try:
            url = f"{webhook_url}?message={urllib.parse.quote(message)}"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = resp.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

        except Exception as e:
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Error contacting n8n: {e}".encode("utf-8"))
