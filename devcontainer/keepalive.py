#!/usr/bin/env python3
"""
G2Ray Keep-Alive Server
=======================
Exposes two HTTP endpoints on port 8080:

  GET /wake    → activates the service for 15 minutes (resets the timer on
                 every hit, so repeated pings extend the window)
  GET /status  → returns JSON status (awake / idle + remaining time)

GitHub Codespaces goes to sleep when forwarded ports see no traffic.
By forwarding port 8080 and hitting /wake, you generate just enough
port activity to keep the Codespace alive for the next 15 minutes.
"""

import http.server
import threading
import time
import json
import os
from datetime import datetime

# ─── tuneable constants ────────────────────────────────────────────────────────
WAKE_DURATION   = int(os.environ.get("WAKE_DURATION_SECONDS", 15 * 60))   # 15 min
SELF_PING_INTERVAL = 20   # seconds between internal pings while awake
PORT            = int(os.environ.get("KEEPALIVE_PORT", 8080))
# ──────────────────────────────────────────────────────────────────────────────

_lock       = threading.Lock()
_wake_until = 0.0          # epoch; 0 means "idle / not yet woken"
_pinger_running = False


# ─── background pinger ────────────────────────────────────────────────────────
def _pinger():
    """
    While the service is 'awake', make a tiny synthetic write every
    SELF_PING_INTERVAL seconds so the OS / Codespace runtime sees continuous
    activity on the process.  When the window expires the thread exits and
    the Codespace is free to sleep.
    """
    global _pinger_running
    while True:
        with _lock:
            remaining = _wake_until - time.time()
            if remaining <= 0:
                _pinger_running = False
                break
        # lightweight activity: flush a message to stdout
        ts = datetime.now().strftime("%H:%M:%S")
        print(f"[keepalive] ⏳  {ts}  active – {int(remaining)}s remaining",
              flush=True)
        time.sleep(SELF_PING_INTERVAL)


def _ensure_pinger():
    global _pinger_running
    if not _pinger_running:
        _pinger_running = True
        t = threading.Thread(target=_pinger, daemon=True)
        t.start()


# ─── HTTP handler ─────────────────────────────────────────────────────────────
class Handler(http.server.BaseHTTPRequestHandler):

    # silence the default per-request log line (we do our own)
    def log_message(self, fmt, *args):
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin",  "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        global _wake_until

        path = self.path.split("?")[0].rstrip("/") or "/"

        # ── /wake ──────────────────────────────────────────────────────────────
        if path in ("/wake", "/"):
            with _lock:
                _wake_until = time.time() + WAKE_DURATION
                _ensure_pinger()
                remaining = int(_wake_until - time.time())

            wake_until_iso = datetime.fromtimestamp(_wake_until).isoformat()
            body = json.dumps({
                "status":      "awake",
                "message":     f"✅  Service is active for the next "
                               f"{remaining // 60}m {remaining % 60}s",
                "wake_until":  wake_until_iso,
                "remaining_seconds": remaining,
                "timestamp":   datetime.now().isoformat(),
            }, indent=2).encode()

            print(f"[keepalive] 🔔  /wake  – active until {wake_until_iso}",
                  flush=True)

            self.send_response(200)
            self.send_header("Content-Type",   "application/json")
            self.send_header("Content-Length", str(len(body)))
            self._cors()
            self.end_headers()
            self.wfile.write(body)

        # ── /status ────────────────────────────────────────────────────────────
        elif path == "/status":
            with _lock:
                remaining = max(0, int(_wake_until - time.time()))
                is_awake  = remaining > 0

            body = json.dumps({
                "status":            "awake" if is_awake else "idle",
                "remaining_seconds": remaining,
                "remaining":         f"{remaining // 60}m {remaining % 60}s",
                "wake_until": (
                    datetime.fromtimestamp(_wake_until).isoformat()
                    if is_awake else None
                ),
                "timestamp": datetime.now().isoformat(),
            }, indent=2).encode()

            self.send_response(200)
            self.send_header("Content-Type",   "application/json")
            self.send_header("Content-Length", str(len(body)))
            self._cors()
            self.end_headers()
            self.wfile.write(body)

        # ── /health  (simple liveness probe) ──────────────────────────────────
        elif path == "/health":
            body = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type",   "application/json")
            self.send_header("Content-Length", str(len(body)))
            self._cors()
            self.end_headers()
            self.wfile.write(body)

        else:
            self.send_response(404)
            self.end_headers()


# ─── entry point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"""
╔════════════════════════════════════════════════════╗
║           🔆  G2Ray Keep-Alive Server              ║
╠════════════════════════════════════════════════════╣
║  Port    : {PORT:<41}║
║  /wake   → keeps service alive for {WAKE_DURATION // 60} minutes       ║
║  /status → JSON status (awake / idle + remaining)  ║
║  /health → simple liveness probe                   ║
╚════════════════════════════════════════════════════╝
""", flush=True)
    server.serve_forever()
