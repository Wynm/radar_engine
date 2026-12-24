#!/usr/bin/env python3
"""
AlmaLite - AI Agent Orchestration & Human-in-the-Loop Gateway
Zero-dependency Python MVP for managing AI agent task execution with human approval queues.
"""

import argparse
import json
import sqlite3
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse


class AgentDatabase:

    def __init__(self, db_path=":memory:"):
        self.db_path = db_path
        self._conn = (
            sqlite3.connect(self.db_path, check_same_thread=False)
            if self.db_path == ":memory:"
            else None
        )
        self._init_db()

    def get_connection(self):
        if self._conn:
            return self._conn
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self.get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    agent_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    status TEXT DEFAULT 'PENDING_APPROVAL',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )
            conn.commit()

    def create_task(self, agent_id, action, payload):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tasks (agent_id, action, payload) VALUES (?, ?, ?)",
                (agent_id, action, json.dumps(payload)),
            )
            conn.commit()
            return cursor.lastrowid

    def update_task_status(self, task_id, status):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE tasks SET status = ? WHERE id = ?", (status, task_id)
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_task(self, task_id):
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

    def list_pending_tasks(self):
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM tasks WHERE status = 'PENDING_APPROVAL'"
            )
            return [dict(row) for row in cursor.fetchall()]


class RequestHandler(BaseHTTPRequestHandler):

    db = None  # Injected before running server

    def _send_response(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def log_message(self, format, *args):
        # Suppress standard logging during tests
        pass

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"

        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            self._send_response(400, {"error": "Invalid JSON"})
            return

        if parsed.path == "/api/task/submit":
            agent_id = payload.get("agent_id", "unknown_agent")
            action = payload.get("action", "default_action")
            data = payload.get("data", {})
            task_id = self.db.create_task(agent_id, action, data)
            self._send_response(
                201,
                {
                    "status": "QUEUED",
                    "task_id": task_id,
                    "message": "Task queued for human approval.",
                },
            )

        elif parsed.path == "/api/task/approve":
            task_id = payload.get("task_id")
            if task_id and self.db.update_task_status(task_id, "APPROVED"):
                self._send_response(
                    200, {"status": "APPROVED", "task_id": task_id}
                )
            else:
                self._send_response(
                    404, {"error": "Task not found or update failed"}
                )

        elif parsed.path == "/api/task/reject":
            task_id = payload.get("task_id")
            if task_id and self.db.update_task_status(task_id, "REJECTED"):
                self._send_response(
                    200, {"status": "REJECTED", "task_id": task_id}
                )
            else:
                self._send_response(
                    404, {"error": "Task not found or update failed"}
                )
        else:
            self._send_response(404, {"error": "Endpoint not found"})

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/tasks/pending":
            tasks = self.db.list_pending_tasks()
            self._send_response(200, {"pending_tasks": tasks})
        elif parsed.path.startswith("/api/task/"):
            try:
                task_id = int(parsed.path.split("/")[-1])
                task = self.db.get_task(task_id)
                if task:
                    self._send_response(200, {"task": task})
                else:
                    self._send_response(404, {"error": "Task not found"})
            except ValueError:
                self._send_response(400, {"error": "Invalid Task ID"})
        else:
            self._send_response(404, {"error": "Endpoint not found"})


def run_self_test():
    """Executes end-to-end self test without modifying host filesystem."""
    print("[+] Starting AlmaLite Self-Test...")
    db = AgentDatabase(":memory:")

    RequestHandler.db = db
    server = HTTPServer(("127.0.0.1", 0), RequestHandler)
    port = server.server_port

    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()

    import urllib.request

    base_url = f"http://127.0.0.1:{port}"

    try:
        # Test 1: Submit Task
        req_data = json.dumps(
            {
                "agent_id": "Claude-Code-01",
                "action": "DEPLOY_PRODUCTION",
                "data": {"server": "prod-east"},
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            f"{base_url}/api/task/submit",
            data=req_data,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 201
            res_json = json.loads(resp.read().decode())
            task_id = res_json["task_id"]
            assert res_json["status"] == "QUEUED"
            print(f"  [x] Task creation passed. Task ID: {task_id}")

        # Test 2: List Pending Tasks
        with urllib.request.urlopen(f"{base_url}/api/tasks/pending") as resp:
            assert resp.status == 200
            res_json = json.loads(resp.read().decode())
            assert len(res_json["pending_tasks"]) == 1
            print("  [x] Pending tasks retrieval passed.")

        # Test 3: Approve Task
        approve_data = json.dumps({"task_id": task_id}).encode("utf-8")
        req = urllib.request.Request(
            f"{base_url}/api/task/approve",
            data=approve_data,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            res_json = json.loads(resp.read().decode())
            assert res_json["status"] == "APPROVED"
            print("  [x] Human approval flow passed.")

        # Test 4: Verify Status
        with urllib.request.urlopen(f"{base_url}/api/task/{task_id}") as resp:
            assert resp.status == 200
            res_json = json.loads(resp.read().decode())
            assert res_json["task"]["status"] == "APPROVED"
            print("  [x] Final state validation passed.")

        print("\n[SUCCESS] Self-test completed successfully!")

    finally:
        server.shutdown()
        server.server_close()


def main():
    parser = argparse.ArgumentParser(
        description="AlmaLite AI Agent Gateway CLI"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run internal integration test suite",
    )
    parser.add_argument("--port", type=int, default=8080, help="Port to run server on")
    parser.add_argument(
        "--db", type=str, default="agents.db", help="SQLite database path"
    )
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        sys.exit(0)

    db = AgentDatabase(args.db)
    RequestHandler.db = db
    server = HTTPServer(("0.0.0.0", args.port), RequestHandler)
    print(f"[*] AlmaLite Agent Harness running on http://0.0.0.0:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Shutting down server.")
        server.server_close()


if __name__ == "__main__":
    main()
