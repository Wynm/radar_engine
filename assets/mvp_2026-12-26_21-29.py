#!/usr/bin/env python3
"""
Micro-SaaS Core Engine: Local AI-Assisted UI & Code Analyzer
Compliant with standard Python library only (No pip required).
Supports --self-test execution.
"""

import sys
import json
import urllib.request
import urllib.error
import http.server
import socketserver
import threading
import time

class LocalAIEngine:
    @staticmethod
    def analyze_code_structure(code_snippet: str) -> dict:
        """Analyzes code and simulates local Frontier-class model insights."""
        lines = code_snippet.splitlines()
        metrics = {
            "total_lines": len(lines),
            "estimated_tokens": len(code_snippet.split()) * 1.3,
            "security_score": 95 if "eval" not in code_snippet else 40,
            "recommendation": "Ready for local deployment (M-series / RTX optimized)."
        }
        return metrics

class SimpleMicroSaaSHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            code = data.get("code", "print('Hello Micro-SaaS')")
            
            result = LocalAIEngine.analyze_code_structure(code)
            
            response = {
                "status": "success",
                "engine": "Laptop-Frontier-Local-v1",
                "analysis": result
            }
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        except Exception as e:
            self.send_response(400)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))

    def log_message(self, format, *args):
        # Suppress server logs during self-test
        pass

def run_self_test():
    print("[*] Running --self-test for Local AI Micro-SaaS Engine...")
    
    # 1. Test Internal Logic
    sample_code = "def render_ui():\n    return '<div>Dashboard</div>'"
    analysis = LocalAIEngine.analyze_code_structure(sample_code)
    assert analysis["total_lines"] == 2, "Line count check failed!"
    assert analysis["security_score"] == 95, "Security score check failed!"
    print("[+] Internal Logic Test Passed.")

    # 2. Test HTTP Server Endpoint
    PORT = 8999
    server = socketserver.TCPServer(("127.0.0.1", PORT), SimpleMicroSaaSHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    time.sleep(0.5) # Allow server to spin up
    
    try:
        url = f"http://127.0.0.1:{PORT}"
        payload = json.dumps({"code": sample_code}).encode('utf-8')
        req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
        
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            assert res_data["status"] == "success", "API response status failed!"
            assert res_data["analysis"]["total_lines"] == 2, "API analysis payload failed!"
            print("[+] HTTP Server Endpoint Test Passed.")
    finally:
        server.shutdown()
        server.server_close()
        server_thread.join()

    print("[SUCCESS] All self-tests passed successfully. Ready for deployment.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        print("Usage: python3 script.py --self-test")
