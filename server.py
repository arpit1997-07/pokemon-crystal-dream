#!/usr/bin/env python3
"""
Zero-dependency Python HTTP server for Pokémon Crystal — Mt. Silver Dream Edition.
Serves web/ statically and exposes POST /api/reroll to compile a fresh randomized ROM.
"""

import http.server
import json
import mimetypes
import os
import socketserver
import subprocess
import sys
import threading
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
WEB_DIR = REPO_ROOT / "web"
GENERATE_SCRIPT = REPO_ROOT / "scripts" / "generate_seed.py"

REROLL_LOCK = threading.Lock()

mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("application/octet-stream", ".gbc")
mimetypes.add_type("application/javascript", ".js")


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


class DreamRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def end_headers(self):
        # Prevent stale ROM caching after rerolls
        if self.path.startswith("/rom/"):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        super().end_headers()

    def do_POST(self):
        if self.path == "/api/reroll":
            self._handle_reroll()
            return
        self.send_error(404, "Not Found")

    def _handle_reroll(self):
        with REROLL_LOCK:
            try:
                proc = subprocess.run(
                    [sys.executable, str(GENERATE_SCRIPT)],
                    cwd=str(REPO_ROOT),
                    capture_output=True,
                    text=True,
                    check=True,
                )
                # Log seed summary strictly to server stdout (never exposed to browser UI)
                print(proc.stdout, flush=True)

                payload = json.dumps({"status": "ok"}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            except subprocess.CalledProcessError as exc:
                print(f"[ERROR] ROM generation failed:\n{exc.stderr}", file=sys.stderr, flush=True)
                payload = json.dumps({"status": "error"}).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    host = "0.0.0.0"
    server = ThreadingHTTPServer((host, port), DreamRequestHandler)
    print(f"Serving Pokémon Crystal — Mt. Silver Dream Edition at http://localhost:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.", flush=True)
        server.server_close()


if __name__ == "__main__":
    main()