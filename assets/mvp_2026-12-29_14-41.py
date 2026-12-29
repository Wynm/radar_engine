#!/usr/bin/env python3
"""
GFlow4AI Micro-SaaS Gateway & Queue Automation Engine
Standard library only - No external dependencies required.
"""

import argparse
import json
import sys
import time
import uuid
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError

# In-Memory Queue and Job Store
JOBS_DB = {}
JOB_QUEUE = []
DB_LOCK = threading.Lock()

class GFlowJobProcessor(threading.Thread):
    """Background worker to process AI media generation queue."""
    def __init__(self):
        super().__init__()
        self.daemon = True
        self.running = True

    def run(self):
        while self.running:
            job_id = None
            with DB_LOCK:
                if JOB_QUEUE:
                    job_id = JOB_QUEUE.pop(0)
                    JOBS_DB[job_id]["status"] = "processing"
            
            if job_id:
                # Simulate AI generation latency (GFlow workflow)
                time.sleep(0.5)
                with DB_LOCK:
                    JOBS_DB[job_id]["status"] = "completed"
                    JOBS_DB[job_id]["result_url"] = f"https://gflow.local/output/{job_id}.png"
                    JOBS_DB[job_id]["completed_at"] = time.time()
            else:
                time.sleep(0.1)

class GFlowRequestHandler(BaseHTTPRequestHandler):
    """REST API and MCP Bridge Handler."""
    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/v1/jobs":
            with DB_LOCK:
                return self._send_json({"jobs": list(JOBS_DB.values())})
        elif self.path.startswith("/api/v1/jobs/"):
            job_id = self.path.split("/")[-1]
            with DB_LOCK:
                job = JOBS_DB.get(job_id)
                if job:
                    return self._send_json(job)
                return self._send_json({"error": "Job not found"}, status=404)
        elif self.path == "/health":
            return self._send_json({"status": "healthy", "service": "gflow4ai-bridge"})
        else:
            return self._send_json({"error": "Endpoint not found"}, status=404)

    def do_POST(self):
        if self.path == "/api/v1/generate":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode("utf-8")) if post_data else {}
            except json.JSONDecodeError:
                return self._send_json({"error": "Invalid JSON"}, status=400)

            prompt = payload.get("prompt")
            media_type = payload.get("type", "image")

            if not prompt:
                return self._send_json({"error": "Missing required field 'prompt'"}, status=400)

            job_id = str(uuid.uuid4())
            job_data = {
                "id": job_id,
                "prompt": prompt,
                "type": media_type,
                "status": "queued",
                "created_at": time.time(),
                "result_url": None
            }

            with DB_LOCK:
                JOBS_DB[job_id] = job_data
                JOB_QUEUE.append(job_id)

            return self._send_json({"message": "Job queued successfully", "job": job_data}, status=202)
        else:
            return self._send_json({"error": "Endpoint not found"}, status=404)

    def log_message(self, format, *args):
        # Suppress standard logging during self-tests to keep output clean
        pass

def run_server(host="127.0.0.1", port=8901):
    server = HTTPServer((host, port), GFlowRequestHandler)
    processor = GFlowJobProcessor()
    processor.start()
    return server

def execute_self_test(port=8901):
    """Executes clean end-to-end self test without modifying system files."""
    print("[+] Starting Self-Test for GFlow4AI Automation Engine...")
    server = run_server("127.0.0.1", port)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()

    base_url = f"http://127.0.0.1:{port}"
    try:
        # 1. Health check
        req = Request(f"{base_url}/health")
        with urlopen(req) as resp:
            health_data = json.loads(resp.read().decode())
            assert health_data.get("status") == "healthy", "Health check failed"
            print("  [✓] Health check endpoint OK")

        # 2. Queue AI Generation Job
        prompt_payload = json.dumps({
            "prompt": "Cyberpunk city with glowing neon lights, photorealistic",
            "type": "image"
        }).encode()

        gen_req = Request(f"{base_url}/api/v1/generate", data=prompt_payload, headers={"Content-Type": "application/json"})
        with urlopen(gen_req) as resp:
            gen_res = json.loads(resp.read().decode())
            job_id = gen_res["job"]["id"]
            assert gen_res["job"]["status"] == "queued", "Job queuing failed"
            print(f"  [✓] Job created and queued successfully (ID: {job_id})")

        # 3. Poll for completion
        completed = False
        for _ in range(20):
            time.sleep(0.1)
            poll_req = Request(f"{base_url}/api/v1/jobs/{job_id}")
            with urlopen(poll_req) as resp:
                status_res = json.loads(resp.read().decode())
                if status_res["status"] == "completed":
                    completed = True
                    assert status_res["result_url"] is not None
                    print(f"  [✓] Job processed by queue worker: {status_res['result_url']}")
                    break

        assert completed, "Job processing timed out"
        print("\n[SUCCESS] SELF-TEST PASSED: GFlow4AI engine operational.")

    finally:
        server.shutdown()
        server.server_close()

def main():
    parser = argparse.ArgumentParser(description="GFlow4AI Media Queue Engine")
    parser.add_argument("--self-test", action="store_true", help="Run automated self-test and exit")
    parser.add_argument("--port", type=int, default=8901, help="Port to run server on")
    args = parser.parse_args()

    if args.self_test:
        execute_self_test(port=args.port)
        sys.exit(0)

    print(f"Starting GFlow4AI Engine Server on http://127.0.0.1:{args.port}")
    server = run_server("127.0.0.1", args.port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.shutdown()

if __name__ == "__main__":
    main()
