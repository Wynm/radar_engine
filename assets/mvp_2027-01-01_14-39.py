#!/usr/bin/env python3
"""
Localhost Dynamic Subdomain Manager & Micro-SaaS Core MVP
Author: Senior AI Developer
Description: Generates dynamic local subdomains and routes them locally using standard libraries only.
Supports --self-test mode for instant verification.
"""

import sys
import http.server
import socketserver
import threading
import urllib.request
import json
import time

PORT = 8080
DEFAULT_SUBDOMAIN = "app"

class SubdomainHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        host = self.headers.get("Host", "localhost")
        subdomain = host.split(".")[0] if "." in host else "localhost"
        
        self.send_response(200)
        self.send_header("Content-type", "application/json; charset=utf-8")
        self.end_headers()
        
        response_data = {
            "status": "success",
            "message": "Localhost subdomains routing operational!",
            "detected_host": host,
            "parsed_subdomain": subdomain,
            "target_resolution": "127.0.0.1 (Automatic via .localhost TLD)"
        }
        self.wfile.write(json.dumps(response_data, indent=2).encode("utf-8"))
        
    def log_message(self, format, *args):
        # Suppress standard server logs for cleaner output
        return

def run_server(port=PORT):
    handler = SubdomainHandler
    httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    return httpd

def self_test():
    print("[*] Running Self-Test for Localhost Subdomain MVP...")
    server = run_server(PORT)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    time.sleep(0.5) # Wait for server to start
    
    try:
        # Test request using standard .localhost TLD resolving to 127.0.0.1
        test_url = f"http://mytestapp.localhost:{PORT}/"
        req = urllib.request.Request(test_url, headers={"Host": f"mytestapp.localhost:{PORT}"})
        
        with urllib.request.urlopen(req, timeout=3) as response:
            body = response.read().decode("utf-8")
            data = json.loads(body)
            
            print(f"[*] Request URL: {test_url}")
            print(f"[*] Response Received: {data}")
            
            if data.get("parsed_subdomain") == "mytestapp":
                print("\n[SUCCESS] SELF-TEST PASSED: Subdomain correctly parsed and routed locally without /etc/hosts modification!")
                sys.exit(0)
            else:
                print("\n[FAILURE] SELF-TEST FAILED: Subdomain mismatch.")
                sys.exit(1)
    except Exception as e:
        print(f"\n[FAILURE] SELF-TEST ERROR: {e}")
        sys.exit(1)
    finally:
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        self_test()
    else:
        print(f"Starting Localhost Subdomain Server on http://{DEFAULT_SUBDOMAIN}.localhost:{PORT}")
        print("Run with '--self-test' to execute automated verification.")
        server = run_server(PORT)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")
            server.server_close()
