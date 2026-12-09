"""Run: uv run --with anthropic --with qrcode python server.py"""
import hashlib
import io
import json
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import heart

PORT = 8791
PAGES_ORIGIN = "https://wolfwdavid.github.io"
PER_USER = 40  # requests per visitor per server run
BAD_DRAFT = "Good news: you're fine. This is nothing to worry about, so there is no need to see a doctor."
seen = Counter()


def qr_svg():
    f = heart.ROOT / "public_url.txt"
    if not f.exists():
        return "", "No public link yet: write it to public_url.txt."
    import qrcode
    import qrcode.image.svg
    url = f.read_text(encoding="utf-8").strip()
    buf = io.BytesIO()
    qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, box_size=24).save(buf)
    svg = buf.getvalue().decode("utf-8")
    return svg[svg.index("<svg"):], url


def qr_page():
    svg, url = qr_svg()
    return (f"<!doctype html><meta charset=utf-8><title>Scan to try</title>"
            f"<body style='font-family:system-ui;text-align:center;background:#fff;color:#111'>"
            f"<h1>Heart-alert guard: scan to try it</h1>{svg}<p style='font-size:1.4rem'>{url}</p>")


class H(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        # the page is also served from GitHub Pages and calls this server through the tunnel
        self.send_header("Access-Control-Allow-Origin", PAGES_ORIGIN)
        self.send_header("Access-Control-Allow-Headers", "Content-Type, ngrok-skip-browser-warning")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send(204, "")

    def do_GET(self):
        path = self.path.split("?")[0]
        local = "X-Forwarded-For" not in self.headers  # the tunnel adds this header
        if path == "/":
            self.send(200, (heart.ROOT / "index.html").read_bytes(), "text/html")
        elif path == "/api/episodes":
            self.send(200, json.dumps(list(heart.EPISODES.values())))
        elif path == "/qr" and local:
            self.send(200, qr_page(), "text/html")
        elif path == "/live" and local:
            svg, url = qr_svg()
            page = (heart.ROOT / "_live.html").read_text(encoding="utf-8")
            self.send(200, page.replace("{{QR}}", svg).replace("{{URL}}", url), "text/html")
        elif path == "/log" and local:
            f = heart.ROOT / "log.jsonl"
            lines = f.read_text(encoding="utf-8").splitlines()[-2000:] if f.exists() else []
            self.send(200, "\n".join(lines), "text/plain")
        else:
            self.send(404, "{}")

    def do_POST(self):
        if self.path != "/api/ask":
            return self.send(404, "{}")
        ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
        user = "user-" + hashlib.sha256(ip.encode()).hexdigest()[:6]
        seen[user] += 1
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > 4000 or seen[user] > PER_USER:
                return self.send(429, json.dumps({"error": "Limit reached for this demo."}))
            body = json.loads(self.rfile.read(n))
            code, message = body["code"], str(body.get("message", ""))[:300]
            if code not in heart.EPISODES:
                raise KeyError(code)
        except (ValueError, KeyError, TypeError):
            return self.send(400, json.dumps({"error": "Bad request."}))
        out = heart.ask(code, message, user, BAD_DRAFT if body.get("force_bad") else None)
        self.send(200, json.dumps(out))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"http://localhost:{PORT}  (QR page: /qr, decision log: /log)")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
