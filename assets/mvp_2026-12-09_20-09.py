import argparse
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen

# In-Memory Cache representing the 64MB memory caching strategy of fastsh
COMMAND_CACHE = {}
CACHE_LOCK = threading.Lock()


class FastSHDaemonHandler(BaseHTTPRequestHandler):
    """Persistent HTTP Daemon handling agent shell commands with in-memory caching."""

    def log_message(self, format, *args):
        # Silence default standard HTTP logs for clean execution output
        return

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")

        try:
            data = json.loads(body)
            command = data.get("command", "").strip()
            bypass_cache = data.get("bypass_cache", False)

            if not command:
                self._send_json({"error": "Empty command payload"}, 400)
                return

            # Generate SHA256 key for command caching
            cmd_key = hashlib.sha256(command.encode()).hexdigest()

            # 1. Check Cache Layer
            with CACHE_LOCK:
                if not bypass_cache and cmd_key in COMMAND_CACHE:
                    response_data = COMMAND_CACHE[cmd_key].copy()
                    response_data["cached"] = True
                    self._send_json(response_data, 200)
                    return

            # 2. Fast Execution (Simulated persistent process handler)
            start_time = time.time()
            proc = subprocess.run(
                command, shell=True, capture_output=True, text=True
            )
            elapsed = time.time() - start_time

            result = {
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "returncode": proc.returncode,
                "execution_time_sec": round(elapsed, 5),
                "cached": False,
            }

            # Cache successful executions
            if proc.returncode == 0:
                with CACHE_LOCK:
                    COMMAND_CACHE[cmd_key] = result

            self._send_json(result, 200)

        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))


def run_daemon_server(host="127.0.0.1", port=8999):
    server = HTTPServer((host, port), FastSHDaemonHandler)
    server.serve_forever()


def execute_self_test(port=8999):
    """Executes a non-destructive self-test verifying persistent command execution & caching."""
    print("[SELF-TEST] Launching FastSH Python Daemon...")

    # Start server in background thread
    daemon_thread = threading.Thread(
        target=run_daemon_server, args=("127.0.0.1", port), daemon=True
    )
    daemon_thread.start()
    time.sleep(0.5)

    test_url = f"http://127.0.0.1:{port}"
    cmd = (
        "echo 'FASTSH_ENGINE_ACTIVE'"
        if os.name != "nt"
        else "cmd /c echo FASTSH_ENGINE_ACTIVE"
    )
    payload = json.dumps({"command": cmd}).encode("utf-8")

    # Run 1: Uncached Cold Execution
    req1 = Request(
        test_url, data=payload, headers={"Content-Type": "application/json"}
    )
    with urlopen(req1) as resp1:
        res1 = json.loads(resp1.read().decode())

    # Run 2: Cached Hot Execution
    req2 = Request(
        test_url, data=payload, headers={"Content-Type": "application/json"}
    )
    with urlopen(req2) as resp2:
        res2 = json.loads(resp2.read().decode())

    print(
        f"-> First Execution (Cold): Time={res1['execution_time_sec']}s, Cached={res1['cached']}"
    )
    print(
        f"-> Second Execution (Hot) : Time={res2['execution_time_sec']}s, Cached={res2['cached']}"
    )

    # Verification checks
    assert "FASTSH_ENGINE_ACTIVE" in res1["stdout"]
    assert res1["cached"] is False
    assert res2["cached"] is True
    print(
        "[SELF-TEST RESULT] SUCCESS: FastSH engine daemon & cache verified operational!"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="FastSH Engine MVP - Command Accelerator Daemon for AI Agents"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run non-destructive self-test verification",
    )
    parser.add_argument(
        "--port", type=int, default=8999, help="Daemon listen port"
    )

    args = parser.parse_args()

    if args.self_test:
        try:
            execute_self_test(args.port)
            sys.exit(0)
        except Exception as err:
            print(f"[SELF-TEST RESULT] FAILED: {err}")
            sys.exit(1)
    else:
        print(f"Running FastSH Daemon on http://127.0.0.1:{args.port}")
        run_daemon_server(port=args.port)
