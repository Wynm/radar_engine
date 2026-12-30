#!/usr/bin/env python3
"""
PalmAuth Micro-SaaS Engine
A pure Python (standard library only) biometric access control and attendance microservice.
Implements 512-byte palm template indexing, 1:1 verification, 1:N identification, and HTTP API.
"""

import argparse
import base64
import json
import math
import os
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Dict, List, Optional, Tuple


@dataclass
class BiometricRecord:
    user_id: str
    name: str
    enrolled_at: str
    template_b64: str


@dataclass
class AttendanceLog:
    log_id: str
    user_id: str
    timestamp: str
    similarity: float
    status: str


class PalmBiometricsEngine:
    """Core palm template engine handling 512-dimensional/byte biometric vectors."""

    VECTOR_SIZE = 512
    DEFAULT_THRESHOLD = 0.78  # Cosine similarity acceptance threshold

    def __init__(self):
        self.records: Dict[str, BiometricRecord] = {}
        self.attendance_logs: List[AttendanceLog] = []

    @staticmethod
    def decode_template(template_b64: str) -> List[float]:
        raw_bytes = base64.b64decode(template_b64)
        if len(raw_bytes) != PalmBiometricsEngine.VECTOR_SIZE:
            raise ValueError(
                f"Invalid template size: expected {PalmBiometricsEngine.VECTOR_SIZE} bytes, got {len(raw_bytes)}"
            )
        # Normalize 8-bit unsigned biometric points into [-1.0, 1.0] range
        return [(b / 127.5) - 1.0 for b in raw_bytes]

    @staticmethod
    def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return max(-1.0, min(1.0, dot_product / (norm_a * norm_b)))

    def enroll(self, user_id: str, name: str, template_b64: str) -> BiometricRecord:
        # Validate template formatting
        self.decode_template(template_b64)
        record = BiometricRecord(
            user_id=user_id,
            name=name,
            enrolled_at=datetime.now(timezone.utc).isoformat(),
            template_b64=template_b64,
        )
        self.records[user_id] = record
        return record

    def verify_1_to_1(
        self, user_id: str, probe_b64: str, threshold: float = DEFAULT_THRESHOLD
    ) -> Tuple[bool, float]:
        if user_id not in self.records:
            return False, 0.0
        target_vec = self.decode_template(self.records[user_id].template_b64)
        probe_vec = self.decode_template(probe_b64)
        score = self.cosine_similarity(target_vec, probe_vec)
        matched = score >= threshold
        self._record_log(user_id if matched else "UNKNOWN", score, "MATCHED" if matched else "REJECTED")
        return matched, score

    def identify_1_to_n(
        self, probe_b64: str, threshold: float = DEFAULT_THRESHOLD
    ) -> Tuple[Optional[BiometricRecord], float]:
        probe_vec = self.decode_template(probe_b64)
        best_record: Optional[BiometricRecord] = None
        best_score = -1.0

        for record in self.records.values():
            target_vec = self.decode_template(record.template_b64)
            score = self.cosine_similarity(target_vec, probe_vec)
            if score > best_score:
                best_score = score
                best_record = record

        if best_record and best_score >= threshold:
            self._record_log(best_record.user_id, best_score, "IDENTIFIED")
            return best_record, best_score

        self._record_log("UNKNOWN", max(0.0, best_score), "UNKNOWN_REJECTED")
        return None, best_score

    def _record_log(self, user_id: str, score: float, status: str):
        log_entry = AttendanceLog(
            log_id=f"LOG_{len(self.attendance_logs) + 1:06d}",
            user_id=user_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            similarity=round(score, 4),
            status=status,
        )
        self.attendance_logs.append(log_entry)


class PalmAuthHTTPHandler(BaseHTTPRequestHandler):
    engine = PalmBiometricsEngine()

    def _send_json(self, status_code: int, data: dict):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(length)

        try:
            payload = json.loads(post_data.decode("utf-8")) if post_data else {}
        except json.JSONDecodeError:
            self._send_json(400, {"success": False, "error": "Invalid JSON format"})
            return

        if self.path == "/api/enroll":
            try:
                record = self.engine.enroll(
                    user_id=payload["user_id"],
                    name=payload["name"],
                    template_b64=payload["template_b64"],
                )
                self._send_json(201, {"success": True, "data": asdict(record)})
            except Exception as e:
                self._send_json(400, {"success": False, "error": str(e)})

        elif self.path == "/api/verify":
            try:
                matched, score = self.engine.verify_1_to_1(
                    user_id=payload["user_id"],
                    probe_b64=payload["template_b64"],
                    threshold=float(payload.get("threshold", PalmBiometricsEngine.DEFAULT_THRESHOLD)),
                )
                self._send_json(200, {"success": True, "matched": matched, "score": round(score, 4)})
            except Exception as e:
                self._send_json(400, {"success": False, "error": str(e)})

        elif self.path == "/api/identify":
            try:
                record, score = self.engine.identify_1_to_n(
                    probe_b64=payload["template_b64"],
                    threshold=float(payload.get("threshold", PalmBiometricsEngine.DEFAULT_THRESHOLD)),
                )
                self._send_json(
                    200,
                    {
                        "success": True,
                        "identified": record is not None,
                        "user": asdict(record) if record else None,
                        "score": round(score, 4),
                    },
                )
            except Exception as e:
                self._send_json(400, {"success": False, "error": str(e)})

        else:
            self._send_json(404, {"success": False, "error": "Endpoint not found"})

    def do_GET(self):
        if self.path == "/api/attendance":
            logs = [asdict(l) for l in self.engine.attendance_logs[-50:]]
            self._send_json(200, {"success": True, "count": len(logs), "logs": logs})
        elif self.path == "/api/status":
            self._send_json(
                200,
                {
                    "service": "PalmAuth Micro-SaaS Engine",
                    "status": "active",
                    "registered_users": len(self.engine.records),
                    "total_logs": len(self.engine.attendance_logs),
                },
            )
        else:
            self._send_json(404, {"success": False, "error": "Endpoint not found"})


def run_self_test() -> bool:
    """Performs an isolated verification test using synthetic biometric palm data."""
    print("=" * 60)
    print("RUNNING SELF-TEST: PalmAuth Biometrics Micro-SaaS Engine")
    print("=" * 60)

    engine = PalmBiometricsEngine()

    # Generate synthetic 512-byte templates simulating genuine hand scans
    # Seed 1: User A
    user_a_raw = bytes([(i * 37 + 13) % 256 for i in range(512)])
    user_a_b64 = base64.b64encode(user_a_raw).decode("utf-8")

    # Seed 1 with slight noise: User A repeated scan (genuine attempt)
    user_a_scan2_raw = bytes([(b + ((i % 5) - 2)) % 256 for i, b in enumerate(user_a_raw)])
    user_a_scan2_b64 = base64.b64encode(user_a_scan2_raw).decode("utf-8")

    # Seed 2: Impostor User B
    user_b_raw = bytes([(i * 89 + 101) % 256 for i in range(512)])
    user_b_b64 = base64.b64encode(user_b_raw).decode("utf-8")

    tests_passed = 0
    total_tests = 4

    # 1. Enrollment test
    print("\n[Test 1] Enrolling Member (User ID: USR-001)...")
    record = engine.enroll(user_id="USR-001", name="Ahmed Al-Tamimi", template_b64=user_a_b64)
    if record.user_id == "USR-001" and len(engine.records) == 1:
        print("  -> PASS: User enrolled successfully.")
        tests_passed += 1
    else:
        print("  -> FAIL: Enrollment mismatch.")

    # 2. 1:1 Verification test (Genuine Match)
    print("\n[Test 2] 1:1 Verification with genuine noisy scan...")
    matched, score = engine.verify_1_to_1("USR-001", user_a_scan2_b64)
    print(f"  -> Similarity Score: {score:.4f} (Threshold: {PalmBiometricsEngine.DEFAULT_THRESHOLD})")
    if matched and score >= PalmBiometricsEngine.DEFAULT_THRESHOLD:
        print("  -> PASS: Authentic palm verified successfully.")
        tests_passed += 1
    else:
        print("  -> FAIL: False rejection occurred.")

    # 3. 1:1 Verification test (Impostor Detection)
    print("\n[Test 3] 1:1 Verification against impostor template...")
    imp_matched, imp_score = engine.verify_1_to_1("USR-001", user_b_b64)
    print(f"  -> Similarity Score: {imp_score:.4f}")
    if not imp_matched and imp_score < PalmBiometricsEngine.DEFAULT_THRESHOLD:
        print("  -> PASS: Impostor correctly rejected.")
        tests_passed += 1
    else:
        print("  -> FAIL: False acceptance occurred.")

    # 4. 1:N Touchless Access Identification
    print("\n[Test 4] 1:N Contactless Identification across database...")
    identified_record, id_score = engine.identify_1_to_n(user_a_scan2_b64)
    if identified_record and identified_record.user_id == "USR-001":
        print(f"  -> PASS: User correctly identified as {identified_record.name} (Score: {id_score:.4f}).")
        tests_passed += 1
    else:
        print("  -> FAIL: Identification failed.")

    print("\n" + "-" * 60)
    print(f"Self-Test Summary: {tests_passed}/{total_tests} Tests Passed.")
    print("Attendance Records Generated:", len(engine.attendance_logs))
    print("-" * 60)

    return tests_passed == total_tests


def main():
    parser = argparse.ArgumentParser(description="Palm Biometrics Micro-SaaS Server")
    parser.add_argument("--self-test", action="store_true", help="Run offline biometric engine self-test")
    parser.add_argument("--port", type=int, default=8080, help="Port to run the HTTP service on (default: 8080)")
    parser.add_argument("--serve", action="store_true", help="Start the biometric microservice HTTP server")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)
    elif args.serve:
        server_address = ("", args.port)
        httpd = HTTPServer(server_address, PalmAuthHTTPHandler)
        print(f"[+] PalmAuth Micro-SaaS API running on port {args.port}...")
        print("[+] Endpoints: POST /api/enroll, POST /api/verify, POST /api/identify, GET /api/attendance")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server gracefully.")
            httpd.server_close()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
