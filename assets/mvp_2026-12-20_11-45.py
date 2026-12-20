#!/usr/bin/env python3
"""
Perch-Inspired AI Agent Quick-Access & Context Analyzer (MVP)
This script simulates a lightweight context and command dispatcher for AI coding agents,
optimized for fast local execution without external dependencies.
"""

import sys
import json
import time
import urllib.request
import urllib.error

class PerchContextEngine:
    def __init__(self):
        self.history = []

    def process_command(self, command: str) -> dict:
        """Processes a quick developer command and generates mock contextual insights."""
        start_time = time.time()
        
        # Simulate local parsing and heuristic analysis
        is_ai_agent_cmd = command.startswith("ai:")
        cleaned_cmd = command[3:].strip() if is_ai_agent_cmd else command
        
        response = {
            "original_command": command,
            "action_type": "AI_AGENT_DELEGATION" if is_ai_agent_cmd else "LOCAL_EXECUTION",
            "payload": cleaned_cmd,
            "status": "SUCCESS",
            "latency_ms": round((time.time() - start_time) * 1000, 2)
        }
        
        self.history.append(response)
        return response

    def self_test(self) -> bool:
        """Executes a comprehensive self-test suite to ensure reliability."""
        print("[-] Running Perch MVP Self-Test...")
        try:
            # Test 1: Local execution command
            res1 = self.process_command("git status")
            assert res1["status"] == "SUCCESS", "Test 1 failed: Status mismatch"
            assert res1["action_type"] == "LOCAL_EXECUTION", "Test 1 failed: Action type mismatch"

            # Test 2: AI agent delegation command
            res2 = self.process_command("ai: refactor this function")
            assert res2["action_type"] == "AI_AGENT_DELEGATION", "Test 2 failed: Delegation failed"
            assert res2["payload"] == "refactor this function", "Test 2 failed: Payload parsing error"

            # Test 3: History tracking
            assert len(self.history) == 2, "Test 3 failed: History tracking incomplete"

            print("[+] All Self-Tests Passed Successfully!")
            return True
        except AssertionError as e:
            print(f"[!] Self-Test Failed: {e}")
            return False

def main():
    engine = PerchContextEngine()
    
    # Check for --self-test argument
    if "--self-test" in sys.argv:
        success = engine.self_test()
        sys.exit(0 if success else 1)
    
    # Default interactive or single-run behavior if no args
    print("Perch MVP Engine Initialized. Use '--self-test' to run verification tests.")
    sample_cmd = "ai: optimize database queries"
    result = engine.process_command(sample_cmd)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
