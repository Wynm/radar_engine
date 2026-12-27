#!/usr/bin/env python3
"""
Gyurareru AI Job Vulnerability & Reskilling Engine
--------------------------------------------------
A standard-library-only Python MVP that quantifies job replacement risks 
by AI and generates actionable reskilling roadmaps.
"""

import argparse
import json
import sys

# Standard AI Risk Weights per Task Type (0.0 = Safe, 1.0 = Highly Replaceable)
TASK_RISK_WEIGHTS = {
    "data_entry": 0.95,
    "basic_copywriting": 0.90,
    "translation": 0.85,
    "customer_support": 0.80,
    "basic_coding": 0.75,
    "data_analysis": 0.70,
    "strategic_planning": 0.35,
    "complex_problem_solving": 0.25,
    "emotional_counseling": 0.15,
    "physical_craftsmanship": 0.10,
}

JOB_PRESETS = {
    "data_entry_clerk": {
        "title": "Data Entry Clerk",
        "tasks": ["data_entry", "customer_support"],
        "human_element": 0.10,
    },
    "junior_developer": {
        "title": "Junior Software Developer",
        "tasks": ["basic_coding", "data_analysis"],
        "human_element": 0.35,
    },
    "ai_strategy_consultant": {
        "title": "AI Strategy Consultant",
        "tasks": ["strategic_planning", "complex_problem_solving"],
        "human_element": 0.85,
    },
}

def calculate_gyurareru_risk(tasks, human_element_score):
    """Calculates percentage of job vulnerability to AI displacement."""
    if not tasks:
        return 50.0

    task_scores = [TASK_RISK_WEIGHTS.get(t.lower(), 0.50) for t in tasks]
    avg_task_risk = sum(task_scores) / len(task_scores)
    
    # Human element acts as a protective shield against displacement
    human_mitigation = max(0.0, min(1.0, human_element_score))
    
    # Formula combining task exposure and human-in-the-loop dependency
    raw_risk = (avg_task_risk * 0.75) + ((1.0 - human_mitigation) * 0.25)
    return round(min(99.9, max(0.1, raw_risk * 100)), 2)

def generate_reskilling_plan(risk_score, tasks):
    """Generates an immediate action plan to mitigate AI risk."""
    plan = []
    if risk_score >= 70.0:
        plan.append("CRITICAL RISK: Direct operational tasks are heavily automated.")
        plan.append("Immediate Action: Transition to AI orchestration and workflow management.")
        plan.append("Skill Priority: Master domain-specific prompt engineering and system integration.")
    elif risk_score >= 40.0:
        plan.append("MODERATE RISK: Tasks are partially vulnerable to AI efficiency gains.")
        plan.append("Immediate Action: Integrate AI tools to double personal productivity output.")
        plan.append("Skill Priority: Focus on high-level architecture and strategic oversight.")
    else:
        plan.append("LOW RISK: High human intuition or physical presence required.")
        plan.append("Immediate Action: Leverage AI for administrative automation.")
        plan.append("Skill Priority: Scalability and cross-functional leadership.")
    return plan

def analyze_job_profile(job_title, tasks, human_element):
    """Engine core execution pipeline."""
    risk_score = calculate_gyurareru_risk(tasks, human_element)
    plan = generate_reskilling_plan(risk_score, tasks)
    
    level = "HIGH" if risk_score >= 70.0 else ("MEDIUM" if risk_score >= 40.0 else "LOW")
    
    return {
        "job_title": job_title,
        "gyurareru_risk_index": risk_score,
        "threat_level": level,
        "evaluated_tasks": tasks,
        "reskilling_roadmap": plan
    }

def run_self_test():
    """Executes a non-destructive self-test suite without external dependencies."""
    print("[SELF-TEST] Initializing Gyurareru Risk Assessment Engine...")
    
    # Test 1: Validate High Risk Preset
    preset_high = JOB_PRESETS["data_entry_clerk"]
    res_high = analyze_job_profile(preset_high["title"], preset_high["tasks"], preset_high["human_element"])
    assert res_high["gyurareru_risk_index"] > 70.0, f"Failed: High risk expected, got {res_high['gyurareru_risk_index']}"
    assert res_high["threat_level"] == "HIGH", "Failed: Threat level classification mismatch"

    # Test 2: Validate Low Risk Preset
    preset_low = JOB_PRESETS["ai_strategy_consultant"]
    res_low = analyze_job_profile(preset_low["title"], preset_low["tasks"], preset_low["human_element"])
    assert res_low["gyurareru_risk_index"] < 50.0, f"Failed: Low risk expected, got {res_low['gyurareru_risk_index']}"
    assert res_low["threat_level"] == "LOW", "Failed: Threat level classification mismatch"

    # Test 3: Output JSON Integrity
    json_output = json.dumps(res_high)
    assert "gyurareru_risk_index" in json_output, "Failed: Invalid JSON payload structure"

    print("[SELF-TEST] ALL TESTS PASSED SUCCESSFULLY! Status: OK")
    return True

def main():
    parser = argparse.ArgumentParser(description="Gyurareru AI Risk & Reskilling Assessment Tool")
    parser.add_argument("--self-test", action="store_true", help="Run automated self-tests")
    parser.add_argument("--job", type=str, default="Junior Developer", help="Target Job Title")
    parser.add_argument("--tasks", nargs="+", default=["basic_coding", "data_analysis"], help="List of primary tasks")
    parser.add_argument("--human-score", type=float, default=0.35, help="Human intuition score (0.0 to 1.0)")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    result = analyze_job_profile(args.job, args.tasks, args.human_score)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
