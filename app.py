"""Shows Junior's world in your browser. It runs your jr.py without changing it."""
import json
import queue
import runpy
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FOLDER = Path(__file__).parent
inbox, outbox = queue.Queue(), queue.Queue()
lock = threading.Lock()


def fake_input(prompt=""):
    outbox.put(None)          # None means "Junior is done, waiting for you"
    return inbox.get()


def fake_print(*parts, **kwargs):
    outbox.put(" ".join(str(p) for p in parts))


def run_junior():
    try:
        runpy.run_path(str(FOLDER / "jr.py"),
                       init_globals={"input": fake_input, "print": fake_print})
    finally:
        outbox.put(None)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        page = (FOLDER / "index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        # Only accept requests from this page, not from other websites
        local = self.headers.get("Host", "").startswith(("127.0.0.1", "localhost"))
        if not local or self.headers.get("Content-Type") != "application/json":
            self.send_error(403)
            return
        length = int(self.headers["Content-Length"])
        message = json.loads(self.rfile.read(length))["message"]
        if message.strip().lower() == "bye":
            message = "thanks, see you"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        with lock:
            inbox.put(message)
            while (line := outbox.get()) is not None:
                self.wfile.write((json.dumps(line) + "\n").encode())
                self.wfile.flush()

    def log_message(self, *args):
        pass


threading.Thread(target=run_junior, daemon=True).start()
while (line := outbox.get()) is not None:   # wait until Junior is ready
    print(line)

server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
print("Open http://127.0.0.1:8765  (press Ctrl+C here to stop)")
webbrowser.open("http://127.0.0.1:8765")
server.serve_forever()
