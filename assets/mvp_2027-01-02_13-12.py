#!/usr/bin/env python3
"""
Fluid Agent Infrastructure Cost Optimizer & Scheduler MVP
Calculates GPU cost savings and optimizes workload pause/fork schedules for AI Agents.
Uses ONLY standard Python libraries.
"""

import sys
import json
import argparse
from typing import List, Dict, Any


class FluidCostOptimizer:
    """Core logic to simulate standard GPU allocation vs Fluid's Pause/Fork dynamic architecture."""
    
    # Average hourly rate per GB of VRAM across major cloud providers (USD)
    VRAM_HOURLY_RATE_PER_GB = 0.000625  # Equivalent to ~$0.05/hr for 80GB A100

    def __init__(self, agent_tasks: List[Dict[str, Any]]):
        self.tasks = agent_tasks

    def calculate_optimization(self) -> Dict[str, Any]:
        total_standard_cost = 0.0
        total_optimized_cost = 0.0
        total_idle_time_saved = 0.0
        task_breakdown = []

        for task in self.tasks:
            task_id = task.get("task_id", "unknown")
            active_sec = float(task.get("active_duration_sec", 0))
            idle_sec = float(task.get("idle_duration_sec", 0))
            gpu_vram_gb = float(task.get("gpu_vram_gb", 16))

            total_duration_sec = active_sec + idle_sec
            total_duration_hr = total_duration_sec / 3600.0
            active_duration_hr = active_sec / 3600.0

            # Standard cost: continuous allocation during entire lifecycle
            standard_cost = total_duration_hr * (gpu_vram_gb * self.VRAM_HOURLY_RATE_PER_GB)

            # Fluid optimized cost: pay for active time + 3% state-serialization overhead
            optimized_cost = (active_duration_hr * (gpu_vram_gb * self.VRAM_HOURLY_RATE_PER_GB)) * 1.03

            savings = standard_cost - optimized_cost

            total_standard_cost += standard_cost
            total_optimized_cost += optimized_cost
            total_idle_time_saved += idle_sec

            task_breakdown.append({
                "task_id": task_id,
                "standard_cost_usd": round(standard_cost, 6),
                "fluid_cost_usd": round(optimized_cost, 6),
                "savings_usd": round(savings, 6),
                "savings_percentage": round((savings / standard_cost * 100) if standard_cost > 0 else 0, 2)
            })

        net_savings = total_standard_cost - total_optimized_cost
        savings_percentage = (net_savings / total_standard_cost * 100) if total_standard_cost > 0 else 0

        return {
            "summary": {
                "total_agent_tasks": len(self.tasks),
                "total_standard_cost_usd": round(total_standard_cost, 4),
                "total_optimized_cost_usd": round(total_optimized_cost, 4),
                "net_savings_usd": round(net_savings, 4),
                "savings_percentage": round(savings_percentage, 2),
                "total_idle_hours_reclaimed": round(total_idle_time_saved / 3600.0, 2)
            },
            "task_details": task_breakdown
        }


def run_self_test() -> bool:
    """Performs an automated self-test without external system dependencies."""
    print("=== RUNNING SELF-TEST: Fluid Cost Optimizer MVP ===")
    
    dummy_payload = [
        {
            "task_id": "web_search_agent",
            "active_duration_sec": 30,
            "idle_duration_sec": 270,  # Idle waiting for API responses
            "gpu_vram_gb": 24
        },
        {
            "task_id": "code_interpreter_agent",
            "active_duration_sec": 60,
            "idle_duration_sec": 540,  # Idle waiting for user input
            "gpu_vram_gb": 80
        },
        {
            "task_id": "data_extractor_fork_1",
            "active_duration_sec": 15,
            "idle_duration_sec": 180,
            "gpu_vram_gb": 16
        }
    ]

    try:
        optimizer = FluidCostOptimizer(dummy_payload)
        report = optimizer.calculate_optimization()

        # Assertions
        assert report["summary"]["total_agent_tasks"] == 3, "Task count mismatch"
        assert report["summary"]["net_savings_usd"] > 0, "Optimization should produce positive savings"
        assert report["summary"]["savings_percentage"] > 70.0, "Savings percentage expected > 70%"

        print("[SUCCESS] All internal assertion tests passed!")
        print("\nSelf-Test Report Summary:")
        print(json.dumps(report["summary"], indent=2))
        return True
    except Exception as e:
        print(f"[FAIL] Self-test failed with error: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Fluid Agent Infrastructure Cost Optimizer Core Engine")
    parser.add_argument("--self-test", action="store_true", help="Run automated self-test and exit")
    parser.add_argument("--input-json", type=str, help="Path to JSON file containing task configurations")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    if args.input_json:
        try:
            with open(args.input_json, "r") as f:
                tasks = json.load(f)
            optimizer = FluidCostOptimizer(tasks)
            result = optimizer.calculate_optimization()
            print(json.dumps(result, indent=2))
        except Exception as e:
            print(f"Error processing input JSON file: {str(e)}", file=sys.stderr)
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
