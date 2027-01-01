#!/usr/bin/env python3
"""
Zero-Lockin AI Gateway & Unified Router (Micro-SaaS Kernel)
A zero-dependency HTTP Proxy & Router for LLM calls with automatic failover,
latency tracking, and provider abstraction to avoid vendor lock-in.

Standard Library Only (Python 3.8+)
Usage:
    python ai_gateway.py --port 8080
    python ai_gateway.py --self-test
"""

import argparse
import json
import logging
import sys
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

# Configure Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# Provider Registry (Simulated or Real Endpoints)
PROVIDERS = [
    {
        "name": "Primary-LLM-Provider",
        "url": "https://api.openai.com/v1/chat/completions",
        "active": True,
        "priority": 1,
        "is_mock": True, # Set to True for standard fallback testing without API keys
        "simulate_failure": False
    },
    {
        "name": "Secondary-LLM-Provider",
        "url": "https://api.anthropic.com/v1/messages",
        "active": True,
        "priority": 2,
        "is_mock": True,
        "simulate_failure": False
    },
    {
        "name": "Local-Fallback-Ollama",
        "url": "http://localhost:11434/api/generate",
        "active": True,
        "priority": 3,
        "is_mock": True,
        "simulate_failure": False
    }
]

class AIGatewayRouter:
    """Core routing logic managing provider health and fallback chains."""
    
    def __init__(self, providers):
        self.providers = sorted(providers, key=lambda x: x["priority"])
        self.stats = {"total_requests": 0, "successful_fallbacks": 0, "failures": 0}

    def execute_chat_completion(self, payload):
        self.stats["total_requests"] += 1
        errors = []

        for provider in self.providers:
            if not provider.get("active", True):
                continue
            
            start_time = time.time()
            logging.info(f"Attempting request via [{provider['name']}]...")

            try:
                # Handle Mock / Offline Fallback execution safely
                if provider.get("is_mock"):
                    if provider.get("simulate_failure"):
                        raise Exception(f"Simulated network outage for {provider['name']}")
                    
                    latency = round((time.time() - start_time) * 1000, 2)
                    response_data = {
                        "id": f"gw-{int(time.time())}",
                        "provider_used": provider["name"],
                        "latency_ms": latency,
                        "choices": [{
                            "message": {
                                "role": "assistant",
                                "content": f"[Response generated via {provider['name']} - Anti-Lockin Gateway]"
                            }
                        }]
                    }
                    return response_data, 200

                # Real HTTP Forwarding (Used when actual API keys/endpoints are supplied)
                headers = {"Content-Type": "application/json"}
                req = Request(provider["url"], data=json.dumps(payload).encode('utf-8'), headers=headers)
                
                with urlopen(req, timeout=5) as resp:
                    res_body = json.loads(resp.read().decode('utf-8'))
                    res_body["provider_used"] = provider["name"]
                    return res_body, resp.status

            except Exception as e:
                logging.warning(f"Provider [{provider['name']}] failed: {str(e)}")
                errors.append({"provider": provider["name"], "error": str(e)})
                self.stats["successful_fallbacks"] += 1

        self.stats["failures"] += 1
        return {
            "error": "All LLM providers in the fallback pipeline failed.",
            "details": errors
        }, 502

# Server Handler
class GatewayHTTPRequestHandler(BaseHTTPRequestHandler):
    router = AIGatewayRouter(PROVIDERS)

    def log_message(self, format, *args):
        return  # Suppress default HTTP server noise

    def do_GET(self):
        if self.path == "/health":
            self._send_json({"status": "ok", "stats": self.router.stats}, 200)
        else:
            self._send_json({"error": "Endpoint not found. Use POST /v1/chat/completions"}, 404)

    def do_POST(self):
        if self.path == "/v1/chat/completions":
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            try:
                payload = json.loads(body) if body else {}
            except json.JSONDecodeError:
                self._send_json({"error": "Invalid JSON body"}, 400)
                return

            response_data, status_code = self.router.execute_chat_completion(payload)
            self._send_json(response_data, status_code)
        else:
            self._send_json({"error": "Invalid route"}, 404)

    def _send_json(self, data, status):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode('utf-8'))

# Self-Test Automation
def run_self_test(port=8999):
    logging.info("=== STARTING SELF-TEST ROUTINE ===")
    
    # Configure mock behavior for test
    PROVIDERS[0]["simulate_failure"] = True  # Primary fails
    PROVIDERS[1]["simulate_failure"] = False # Secondary succeeds

    test_server = HTTPServer(('127.0.0.1', port), GatewayHTTPRequestHandler)
    server_thread = threading.Thread(target=test_server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    time.sleep(0.5)

    try:
        url = f"http://127.0.0.1:{port}/v1/chat/completions"
        payload = json.dumps({"messages": [{"role": "user", "content": "Hello AI"}]}).encode('utf-8')
        req = Request(url, data=payload, headers={"Content-Type": "application/json"})
        
        logging.info("Sending request to Gateway...")
        with urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            logging.info(f"Response Received: Status {resp.status}")
            logging.info(f"Active Provider Used: '{data.get('provider_used')}'")
            
            # Assertions
            assert resp.status == 200, "HTTP Status should be 200"
            assert data.get("provider_used") == "Secondary-LLM-Provider", "Failed over to secondary provider correctly"
            assert "Anti-Lockin" in data["choices"][0]["message"]["content"]
            
            print("\n" + "="*50)
            print("SELF-TEST RESULT: SUCCESS (PASS)")
            print(f"Fallback Verified: Primary failed -> Routed cleanly to {data['provider_used']}")
            print("="*50 + "\n")
    except Exception as e:
        print(f"\nSELF-TEST RESULT: FAILED - {str(e)}\n")
        sys.exit(1)
    finally:
        test_server.shutdown()

def main():
    parser = argparse.ArgumentParser(description="Zero-Lockin AI Gateway & Fallback Router")
    parser.add_argument("--port", type=int, default=8080, help="Port to run the gateway server")
    parser.add_argument("--self-test", action="store_true", help="Execute automated self-test suite and exit")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
    else:
        server = HTTPServer(('0.0.0.0', args.port), GatewayHTTPRequestHandler)
        logging.info(f"AI Gateway running on http://0.0.0.0:{args.port}")
        logging.info("Endpoint: POST /v1/chat/completions")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            logging.info("Shutting down Gateway...")
            server.server_close()

if __name__ == "__main__":
    main()
