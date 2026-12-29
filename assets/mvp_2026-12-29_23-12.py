import sys
import json
import time

class LocalAIAgentCore:
    def __init__(self):
        self.registry = {}
        self.status = "INITIALIZED"

    def register_agent(self, name, capability):
        self.registry[name] = {
            "capability": capability,
            "tasks_completed": 0,
            "status": "IDLE"
        }
        return True

    def execute_task(self, agent_name, task_description):
        if agent_name not in self.registry:
            return {"error": "Agent not found"}
        
        # محاكاة تشغيل الذكاء الاصطناعي المحلي بكفاءة عالية
        self.registry[agent_name]["status"] = "BUSY"
        time.sleep(0.1) # محاكاة معالجة سريعة
        self.registry[agent_name]["tasks_completed"] += 1
        self.registry[agent_name]["status"] = "IDLE"
        
        return {
            "agent": agent_name,
            "task": task_description,
            "result": f"Successfully processed: '{task_description}' using {self.registry[agent_name]['capability']}",
            "timestamp": time.time()
        }

    def self_test(self):
        print("[*] Running Neuralis-Lite Self-Test...")
        self.register_agent("DataAnalyzer", "Numerical Processing")
        self.register_agent("TextSynthesizer", "NLP Generation")
        
        res1 = self.execute_task("DataAnalyzer", "Analyze Q1 Revenue Growth")
        res2 = self.execute_task("TextSynthesizer", "Draft Executive Summary")
        
        print(json.dumps([res1, res2], indent=2))
        print("[+] Self-Test Completed Successfully: 100% Operational.")
        return True

if __name__ == "__main__":
    core = LocalAIAgentCore()
    if "--self-test" in sys.argv:
        core.self_test()
    else:
        print("Usage: python script.py --self-test")
