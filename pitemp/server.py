"""Tiny web server for the Pi temperature monitor. Standard library only.

    python3 -m pitemp.server            # http://localhost:8003
    python3 -m pitemp.server --demo     # fake data, for trying on a Mac
"""
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .sensors import get_sensors

PAGE = Path(__file__).with_name("index.html")


def make_handler(sensors):
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype):
            data = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/api/stats":
                with lock:
                    stats = sensors.read()
                self._send(200, json.dumps(stats), "application/json")
            else:
                self._send(404, "Not found", "text/plain")

        def log_message(self, *args):  # keep the terminal quiet
            pass

    return Handler


def main(argv=None):
    p = argparse.ArgumentParser(description="Pi CPU temperature monitor")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8003)
    p.add_argument("--demo", action="store_true", help="use fake readings")
    args = p.parse_args(argv)

    sensors = get_sensors(force_demo=args.demo)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(sensors))
    mode = "DEMO data" if sensors.demo else "live Pi sensors"
    print(f"Pi temp monitor on http://{args.host}:{args.port} ({mode})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
