#!/usr/bin/env python3
"""Static dev server for the Propagande Studio mirror.

Features the plain `http.server` lacks:
  * HTTP Range requests (so <video> seeking / streaming works)
  * permissive CORS headers (the WebGPU/worker code needs them)
  * POST endpoints are answered 204 instead of 501 (analytics pings)
"""
import http.server
import os
import re
import socketserver
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080


class Limited:
    def __init__(self, fh, n):
        self.fh, self.n = fh, n

    def read(self, amt=-1):
        if self.n <= 0:
            return b""
        if amt < 0 or amt > self.n:
            amt = self.n
        data = self.fh.read(amt)
        self.n -= len(data)
        return data

    def close(self):
        self.fh.close()

    def __getattr__(self, k):
        return getattr(self.fh, k)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def handle_one_request(self):
        # Browsers routinely abort in-flight video/range requests; ignore those.
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            self.close_connection = True

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Range, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, POST, OPTIONS")
        self.send_header("Access-Control-Expose-Headers", "Content-Range, Content-Length, Accept-Ranges")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_POST(self):
        self.send_response(204)
        self.end_headers()

    REDIRECT_BODY = b'<!DOCTYPE html><html><head><meta http-equiv="refresh" content="0; url=/"></head></html>'

    def send_redirect_like_live(self, with_body=True):
        # The real site's Nuxt middleware answers every unknown route with
        # `302 + Location: /` and exactly this meta-refresh body.
        body = self.REDIRECT_BODY
        self.send_response(302)
        self.send_header("Location", "/")
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not with_body:
            return None
        try:
            self.wfile.write(body)
        except (ConnectionResetError, BrokenPipeError):
            pass
        return None

    def do_GET(self):
        if self.redirect_if_missing():
            return
        super().do_GET()

    def do_HEAD(self):
        if self.redirect_if_missing(with_body=False):
            return
        super().do_HEAD()

    def redirect_if_missing(self, with_body=True):
        """True (and already answered) when the path is not a local file."""
        path = self.translate_path(self.path)
        if os.path.isdir(path) and os.path.exists(os.path.join(path, "index.html")):
            return False
        if os.path.isfile(path):
            return False
        self.send_redirect_like_live(with_body)
        return True

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            idx = os.path.join(path, "index.html")
            if os.path.exists(idx):
                path = idx
        if not os.path.isfile(path):
            self.send_redirect_like_live()
            return None
        ctype = self.guess_type(path)
        try:
            fh = open(path, "rb")
        except OSError:
            self.send_error(404)
            return None
        size = os.fstat(fh.fileno()).st_size
        rng = self.headers.get("Range")
        if rng:
            m = re.match(r"bytes=(\d*)-(\d*)$", rng.strip())
            if m:
                start = int(m.group(1)) if m.group(1) else 0
                end = int(m.group(2)) if m.group(2) else size - 1
                end = min(end, size - 1)
                if start > end or start >= size:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.end_headers()
                    fh.close()
                    return None
                self.send_response(206)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                self.send_header("Content-Length", str(end - start + 1))
                self.end_headers()
                fh.seek(start)
                return Limited(fh, end - start + 1)
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(size))
        self.end_headers()
        return fh


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    os.chdir(ROOT)
    with Server(("0.0.0.0", PORT), Handler) as httpd:
        print(f"Propagande Studio mirror → http://localhost:{PORT}/")
        httpd.serve_forever()
