#!/usr/bin/env python3
"""Preview the built site. Serves site/dist with clean-URL directory indexes."""
import http.server, os, socketserver, sys
from pathlib import Path

DIST = Path(__file__).resolve().parent / "dist.nosync"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", 8765))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(DIST), **kw)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    if not DIST.exists():
        sys.exit("No dist/ — run: python3 site/build.py")
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), Handler) as httpd:
        print(f"serving {DIST} at http://127.0.0.1:{PORT}/")
        httpd.serve_forever()
