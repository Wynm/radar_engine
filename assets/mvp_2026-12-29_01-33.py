#!/usr/bin/env python3
"""
Agentic Commerce Checkout Simulator & Reliability Engine (Synthetic Shopper)
Zero-dependency Python MVP utilizing standard library only.
"""

import sys
import json
import time
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional

@dataclass
class SimulationStep:
    name: str
    status: str
    duration_ms: float
    error_message: Optional[str] = None
    response_data: Optional[Dict[str, Any]] = None

@dataclass
class SimulationReport:
    target_url: str
    scenario_name: str
    total_duration_ms: float
    all_succeeded: bool
    steps: List[SimulationStep]

class SyntheticShopper:
    def __init__(self, base_url: str, timeout: float = 5.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session_token: Optional[str] = None

    def _execute_request(self, endpoint: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json", "User-Agent": "SyntheticShopper-Monitor/1.0"}
        if self.session_token:
            headers["Authorization"] = f"Bearer {self.session_token}"

        data_bytes = json.dumps(payload).encode("utf-8") if payload else None
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST" if payload else "GET")

        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    def run_checkout_flow(self, item_id: str, coupon_code: Optional[str] = None) -> SimulationReport:
        steps: List[SimulationStep] = []
        flow_start = time.perf_counter()
        flow_success = True

        pipeline = [
            ("1. Browse Catalog", "/api/catalog", None),
            ("2. Add to Cart", "/api/cart/add", {"item_id": item_id, "quantity": 1}),
            ("3. Apply Discount", "/api/cart/coupon", {"code": coupon_code or "NONE"}),
            ("4. Process Payment", "/api/checkout/pay", {"method": "credit_card", "amount": 99.00}),
        ]

        for step_name, endpoint, payload in pipeline:
            start_t = time.perf_counter()
            try:
                res = self._execute_request(endpoint, payload)
                elapsed = (time.perf_counter() - start_t) * 1000.0

                if "session_id" in res:
                    self.session_token = res["session_id"]

                steps.append(SimulationStep(
                    name=step_name,
                    status="SUCCESS",
                    duration_ms=round(elapsed, 2),
                    response_data=res
                ))
            except Exception as ex:
                elapsed = (time.perf_counter() - start_t) * 1000.0
                steps.append(SimulationStep(
                    name=step_name,
                    status="FAILED",
                    duration_ms=round(elapsed, 2),
                    error_message=str(ex)
                ))
                flow_success = False
                break

        total_elapsed = (time.perf_counter() - flow_start) * 1000.0
        return SimulationReport(
            target_url=self.base_url,
            scenario_name="End-to-End Automated Purchasing Funnel",
            total_duration_ms=round(total_elapsed, 2),
            all_succeeded=flow_success,
            steps=steps
        )

class MockStoreHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Quiet logging

    def do_GET(self):
        if self.path == "/api/catalog":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            resp = {"status": "ok", "items": [{"id": "sku_99", "name": "AI Agent Subscription", "price": 99.00}]}
            self.wfile.write(json.dumps(resp).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode() if length > 0 else "{}"
        try:
            payload = json.loads(body)
        except Exception:
            payload = {}

        if self.path == "/api/cart/add":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "item_added", "session_id": "sess_tok_abc123"}).encode())

        elif self.path == "/api/cart/coupon":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            discount = 0.10 if payload.get("code") == "VIP_PROMO" else 0.0
            self.wfile.write(json.dumps({"status": "applied", "discount": discount}).encode())

        elif self.path == "/api/checkout/pay":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "paid", "transaction_id": "tx_987654"}).encode())
        else:
            self.send_response(404)
            self.end_headers()

def run_self_test() -> bool:
    print("[*] Starting Agentic Commerce Self-Test Engine...")
    server = HTTPServer(("127.0.0.1", 0), MockStoreHandler)
    port = server.server_port
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    base_url = f"http://127.0.0.1:{port}"
    print(f"[*] Ephemeral Mock Store online at {base_url}")

    shopper = SyntheticShopper(base_url)
    report = shopper.run_checkout_flow(item_id="sku_99", coupon_code="VIP_PROMO")

    server.shutdown()
    server.server_close()
    server_thread.join()

    print("\n--- SYNTHETIC SHOPPING AUDIT REPORT ---")
    for step in report.steps:
        status_symbol = "✓" if step.status == "SUCCESS" else "✗"
        print(f"[{status_symbol}] {step.name:<25} ({step.duration_ms} ms) -> {step.status}")
        if step.error_message:
            print(f"    Error: {step.error_message}")

    print(f"\nTotal Pipeline Latency: {report.total_duration_ms} ms")
    print(f"Pipeline Result: {'PASSED' if report.all_succeeded else 'FAILED'}")

    assert report.all_succeeded, "Self-test flow failed!"
    assert len(report.steps) == 4, f"Expected 4 steps, executed {len(report.steps)}"
    print("[+] All Self-Test Verifications Passed Successfully.\n")
    return True

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        try:
            success = run_self_test()
            sys.exit(0 if success else 1)
        except Exception as e:
            print(f"[!] Self-test failure: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Usage:")
        print("  python3 script.py --self-test            # Run simulated offline stress test")
        print("  python3 script.py <base_store_url>      # Run synthetic audit against real endpoints")
        if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
            target = sys.argv[1]
            shopper = SyntheticShopper(target)
            res = shopper.run_checkout_flow(item_id="prod_default")
            print(json.dumps(asdict(res), indent=2))
        else:
            sys.exit(0)
