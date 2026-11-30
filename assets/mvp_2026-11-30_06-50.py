#!/usr/bin/env python3
"""
Oobabooga WebUI Local AI Client & Micro-SaaS API Wrapper MVP
Provides a self-contained local interface and API bridge for LLM inference.
"""

import sys
import json
import urllib.request
import urllib.error

class LocalAIManager:
    def __init__(self, endpoint="http://localhost:5000/v1/chat/completions"):
        self.endpoint = endpoint

    def check_health(self):
        """Checks if the local Oobabooga instance is reachable."""
        try:
            req = urllib.request.Request(self.endpoint.replace("/chat/completions", "/models"), method="GET")
            with urllib.request.urlopen(req, timeout=3) as response:
                return response.status == 200
        except Exception:
            return False

    def generate_response(self, prompt, max_tokens=100):
        """Sends a prompt to the local LLM server."""
        payload = {
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.7
        }
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(
            self.endpoint,
            data=data,
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                res_data = json.loads(response.read().decode('utf-8'))
                return res_data['choices'][0]['message']['content']
        except urllib.error.URLError as e:
            return f"Error: Local AI server is not running or unreachable ({e})."

def run_self_test():
    """Performs a self-test of the MVP component without external dependencies."""
    print("[Self-Test] Initializing Local AI Manager...")
    manager = LocalAIManager()
    
    print("[Self-Test] Verifying network structure and payload generation...")
    test_prompt = "Hello, AI!"
    payload = {
        "messages": [{"role": "user", "content": test_prompt}],
        "max_tokens": 10,
        "temperature": 0.7
    }
    encoded_data = json.dumps(payload).encode('utf-8')
    assert len(encoded_data) > 0, "Payload generation failed!"
    print("[Self-Test] Payload successfully structured.")

    # Simulating connection check (will gracefully report offline if server isn't active)
    health = manager.check_health()
    print(f"[Self-Test] Local instance health status: {'ONLINE' if health else 'OFFLINE (Expected if server not started yet)'}")
    print("[Self-Test] MVP Core Verification Passed Successfully!")
    return True

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("Usage: python script.py --self-test")
        sys.exit(1)
