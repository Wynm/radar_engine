#!/usr/bin/env python3
"""
AgentDrive: Lightweight Virtual Persistent Filesystem Engine for AI Agents.
Provides isolated, safe virtual workspace, quota management, revision snapshotting,
and structured JSON API ready for LLM tool-calling integrations.
Zero external dependencies (Pure Python Standard Library).
"""

import sys
import os
import json
import time
import hashlib
from typing import Dict, Any, List, Optional


class AgentDrive:
    def __init__(self, workspace_name: str, max_storage_bytes: int = 5 * 1024 * 1024):
        self.workspace_name = workspace_name
        self.max_storage_bytes = max_storage_bytes
        self._files: Dict[str, Dict[str, Any]] = {}
        self._snapshots: Dict[str, Dict[str, Any]] = {}
        self._audit_log: List[Dict[str, Any]] = []

    def _log_action(self, action: str, path: str, status: str, details: str = ""):
        self._audit_log.append({
            "timestamp": time.time(),
            "action": action,
            "path": path,
            "status": status,
            "details": details
        })

    def _current_usage(self) -> int:
        return sum(len(f["content"].encode('utf-8')) for f in self._files.values())

    def write_file(self, path: str, content: str) -> Dict[str, Any]:
        """Tool endpoint for Agents: write or overwrite a file."""
        path = path.strip().lstrip("/")
        if not path:
            return {"success": False, "error": "Path cannot be empty"}

        content_bytes = content.encode('utf-8')
        projected_size = (self._current_usage() - 
                          len(self._files.get(path, {}).get("content", "").encode('utf-8')) + 
                          len(content_bytes))

        if projected_size > self.max_storage_bytes:
            self._log_action("WRITE", path, "REJECTED", "Quota exceeded")
            return {
                "success": False, 
                "error": f"Quota exceeded: Max {self.max_storage_bytes} bytes allowed."
            }

        file_hash = hashlib.sha256(content_bytes).hexdigest()
        prev_version = self._files.get(path, {}).get("version", 0)

        self._files[path] = {
            "content": content,
            "size": len(content_bytes),
            "hash": file_hash,
            "updated_at": time.time(),
            "version": prev_version + 1
        }
        self._log_action("WRITE", path, "SUCCESS", f"v{prev_version + 1}")
        return {"success": True, "path": path, "size": len(content_bytes), "version": prev_version + 1}

    def read_file(self, path: str) -> Dict[str, Any]:
        """Tool endpoint for Agents: read a file's content."""
        path = path.strip().lstrip("/")
        if path not in self._files:
            self._log_action("READ", path, "NOT_FOUND")
            return {"success": False, "error": f"File '{path}' does not exist"}

        self._log_action("READ", path, "SUCCESS")
        return {
            "success": True,
            "path": path,
            "content": self._files[path]["content"],
            "version": self._files[path]["version"]
        }

    def list_files(self, prefix: str = "") -> Dict[str, Any]:
        """Tool endpoint for Agents: list files matching a path prefix."""
        prefix = prefix.strip().lstrip("/")
        matched = []
        for path, meta in self._files.items():
            if not prefix or path.startswith(prefix):
                matched.append({
                    "path": path,
                    "size": meta["size"],
                    "version": meta["version"],
                    "hash": meta["hash"][:8]
                })
        self._log_action("LIST", prefix, "SUCCESS", f"Found {len(matched)}")
        return {"success": True, "files": matched, "count": len(matched)}

    def delete_file(self, path: str) -> Dict[str, Any]:
        """Tool endpoint for Agents: delete a virtual file."""
        path = path.strip().lstrip("/")
        if path not in self._files:
            return {"success": False, "error": f"File '{path}' does not exist"}
        del self._files[path]
        self._log_action("DELETE", path, "SUCCESS")
        return {"success": True, "path": path}

    def create_snapshot(self, tag: str) -> Dict[str, Any]:
        """Creates an immutable recovery point for agent state."""
        self._snapshots[tag] = {
            "created_at": time.time(),
            "state": {p: dict(m) for p, m in self._files.items()}
        }
        self._log_action("SNAPSHOT_CREATE", tag, "SUCCESS")
        return {"success": True, "tag": tag, "files_count": len(self._files)}

    def restore_snapshot(self, tag: str) -> Dict[str, Any]:
        """Rolls back the workspace to a prior state if the agent fails or hallucinates."""
        if tag not in self._snapshots:
            return {"success": False, "error": f"Snapshot '{tag}' not found"}
        self._files = {p: dict(m) for p, m in self._snapshots[tag]["state"].items()}
        self._log_action("SNAPSHOT_RESTORE", tag, "SUCCESS")
        return {"success": True, "restored_tag": tag, "files_count": len(self._files)}

    def get_status(self) -> Dict[str, Any]:
        return {
            "workspace": self.workspace_name,
            "total_files": len(self._files),
            "used_bytes": self._current_usage(),
            "max_bytes": self.max_storage_bytes,
            "snapshots_count": len(self._snapshots),
            "audit_events": len(self._audit_log)
        }


def run_self_test() -> bool:
    print("=== [AgentDrive] Running Internal Self-Test Suite ===")
    drive = AgentDrive(workspace_name="test_sandbox", max_storage_bytes=1024)

    # Test 1: Write File
    res1 = drive.write_file("agent_code/main.py", "print('Hello Agent Drive')")
    assert res1["success"] is True, "Failed to write file"
    assert res1["version"] == 1, "Initial version must be 1"

    # Test 2: Read File
    res2 = drive.read_file("agent_code/main.py")
    assert res2["success"] is True and "Hello Agent Drive" in res2["content"], "Failed to read content"

    # Test 3: Snapshot and Restore
    drive.create_snapshot("checkpoint-1")
    drive.write_file("temp.txt", "ephemeral junk")
    assert drive.read_file("temp.txt")["success"] is True
    
    restore_res = drive.restore_snapshot("checkpoint-1")
    assert restore_res["success"] is True, "Restore failed"
    assert drive.read_file("temp.txt")["success"] is False, "Rollback failed to purge temp file"

    # Test 4: Quota Protection
    large_payload = "X" * 2000
    res_quota = drive.write_file("oversized.dat", large_payload)
    assert res_quota["success"] is False and "Quota exceeded" in res_quota["error"], "Quota check failed"

    # Test 5: Listing & Status
    list_res = drive.list_files()
    assert list_res["count"] == 1, f"Expected 1 file, found {list_res['count']}"
    status = drive.get_status()
    assert status["total_files"] == 1 and status["audit_events"] > 0

    print("Status Summary:", json.dumps(status, indent=2))
    print("=== [AgentDrive] ALL SELF-TESTS PASSED (100% HEALTHY) ===")
    return True


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        success = run_self_test()
        sys.exit(0 if success else 1)

    print("AgentDrive Storage Engine active.")
    print("Use '--self-test' flag to run compliance and functionality tests.")
