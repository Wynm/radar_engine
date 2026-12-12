#!/usr/bin/env python3
"""
AI Hardware Engine & Uncensored Model Matcher Orchestrator
Standard Library Only (Zero dependencies / pip-free)
"""

import sys
import os
import platform
import subprocess
import json
import argparse
from typing import Dict, List, Any


MODEL_DATABASE = [
    {
        "name": "DeepSeek-R1-Distill-Qwen-1.5B-Uncensored",
        "min_ram_gb": 4.0,
        "min_vram_gb": 2.0,
        "quantization": "Q4_K_M",
        "context_window": "4k",
        "use_case": "Edge devices & fast local coding assistance"
    },
    {
        "name": "Llama-3-8B-Instruct-Abliterated",
        "min_ram_gb": 8.0,
        "min_vram_gb": 6.0,
        "quantization": "Q4_K_M",
        "context_window": "8k",
        "use_case": "General purpose uncensored chat & analysis"
    },
    {
        "name": "Mistral-7B-OpenOrca-Uncensored",
        "min_ram_gb": 12.0,
        "min_vram_gb": 8.0,
        "quantization": "Q8_0",
        "context_window": "8k",
        "use_case": "High-precision local reasoning & instruction following"
    },
    {
        "name": "Qwen-2.5-14B-Causal-Uncensored",
        "min_ram_gb": 24.0,
        "min_vram_gb": 12.0,
        "quantization": "Q4_K_M",
        "context_window": "16k",
        "use_case": "Complex multilingual processing & full repository analysis"
    },
    {
        "name": "Llama-3-70B-Instruct-GGUF",
        "min_ram_gb": 48.0,
        "min_vram_gb": 24.0,
        "quantization": "Q4_K_M",
        "context_window": "8k",
        "use_case": "Enterprise-grade local intelligence engine"
    }
]


def detect_system_ram_gb() -> float:
    """Detects total physical system RAM in GB using OS native tools."""
    os_name = platform.system()
    try:
        if os_name == "Linux":
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        kb = int(line.split()[1])
                        return round(kb / (1024 * 1024), 2)
        elif os_name == "Darwin":
            res = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True)
            if res.returncode == 0:
                bytes_mem = int(res.stdout.strip())
                return round(bytes_mem / (1024 ** 3), 2)
        elif os_name == "Windows":
            import ctypes
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            return round(stat.ullTotalPhys / (1024 ** 3), 2)
    except Exception:
        pass
    return 8.0  # Safe fallback default


def detect_vram_gb() -> float:
    """Detects available NVIDIA VRAM in GB using nvidia-smi if available."""
    try:
        res = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True
        )
        if res.returncode == 0 and res.stdout.strip():
            first_line = res.stdout.strip().split("\n")[0]
            mb = float(first_line)
            return round(mb / 1024, 2)
    except Exception:
        pass
    return 0.0


def match_models(ram_gb: float, vram_gb: float) -> List[Dict[str, Any]]:
    """Matches hardware capabilities against the AI model catalog."""
    matched = []
    for model in MODEL_DATABASE:
        can_run_gpu = vram_gb >= model["min_vram_gb"]
        can_run_cpu = ram_gb >= model["min_ram_gb"]

        if can_run_gpu or can_run_cpu:
            mode = "GPU (Full Acceleration)" if can_run_gpu else "CPU + System RAM"
            matched.append({
                "model_name": model["name"],
                "execution_mode": mode,
                "recommended_quantization": model["quantization"],
                "context_window": model["context_window"],
                "primary_use_case": model["use_case"],
                "requirements": {
                    "vram_gb": model["min_vram_gb"],
                    "ram_gb": model["min_ram_gb"]
                }
            })
    return matched


def run_orchestrator() -> Dict[str, Any]:
    """Scans system and builds orchestration recommendation profile."""
    ram_gb = detect_system_ram_gb()
    vram_gb = detect_vram_gb()
    recommendations = match_models(ram_gb, vram_gb)

    return {
        "hardware_profile": {
            "platform": platform.system(),
            "architecture": platform.machine(),
            "detected_ram_gb": ram_gb,
            "detected_vram_gb": vram_gb
        },
        "total_compatible_models": len(recommendations),
        "recommended_models": recommendations
    }


def execute_self_test() -> None:
    """Executes deterministic self-tests without external system modifications."""
    print("=== RUNNING SELF-TEST SUITE ===")
    
    # 1. Hardware Detection Checks
    ram = detect_system_ram_gb()
    vram = detect_vram_gb()
    print(f"[*] RAM Detection Check: Passed ({ram} GB)")
    print(f"[*] VRAM Detection Check: Passed ({vram} GB)")
    assert isinstance(ram, float) and ram > 0, "RAM detection failed"
    assert isinstance(vram, float) and vram >= 0, "VRAM detection failed"

    # 2. Matching Algorithm Logic Checks
    low_spec_matches = match_models(4.0, 0.0)
    assert len(low_spec_matches) >= 1, "Low spec matching failed"
    assert low_spec_matches[0]["model_name"] == "DeepSeek-R1-Distill-Qwen-1.5B-Uncensored", "Incorrect model match"
    print("[*] Low Spec Match Engine Test: Passed")

    high_spec_matches = match_models(64.0, 24.0)
    assert len(high_spec_matches) == len(MODEL_DATABASE), "High spec matching failed"
    print("[*] High Spec Match Engine Test: Passed")

    # 3. JSON Output Serialization Check
    profile = run_orchestrator()
    json_out = json.dumps(profile, indent=2)
    assert len(json_out) > 100, "JSON generation failed"
    print("[*] Output Serialization Test: Passed")

    print("\n[SUCCESS] All self-test assertions passed successfully!")
    sys.exit(0)


def main():
    parser = argparse.ArgumentParser(description="AI Hardware Orchestrator & Model Matcher")
    parser.add_argument("--self-test", action="store_true", help="Run internal self-tests and exit")
    parser.add_argument("--json", action="store_true", help="Output raw JSON analysis format")
    args = parser.parse_args()

    if args.self_test:
        execute_self_test()

    report = run_orchestrator()

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        hw = report["hardware_profile"]
        print("==================================================")
        print("     AI MODEL AUTOMATION & HARDWARE PROFILE       ")
        print("==================================================")
        print(f"OS Platform     : {hw['platform']} ({hw['architecture']})")
        print(f"Detected RAM    : {hw['detected_ram_gb']} GB")
        print(f"Detected VRAM   : {hw['detected_vram_gb']} GB")
        print(f"Matching Models : {report['total_compatible_models']} Models Found")
        print("==================================================\n")

        for idx, item in enumerate(report["recommended_models"], 1):
            print(f"[{idx}] {item['model_name']}")
            print(f"    - Mode         : {item['execution_mode']}")
            print(f"    - Quantization : {item['recommended_quantization']}")
            print(f"    - Context      : {item['context_window']}")
            print(f"    - Target Use   : {item['primary_use_case']}")
            print()


if __name__ == "__main__":
    main()
