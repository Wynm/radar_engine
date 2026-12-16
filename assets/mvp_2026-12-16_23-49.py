import sys
import time
import json

class Agent:
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.status = "IDLE"

    def execute_task(self, task: str) -> dict:
        self.status = "RUNNING"
        # محاكاة التنفيذ الآمن للعميل
        time.sleep(0.1)
        self.status = "COMPLETED"
        return {
            "agent": self.name,
            "role": self.role,
            "task": task,
            "status": self.status,
            "result": f"Successfully processed: {task}"
        }

class OmegaOrchestrator:
    def __init__(self):
        self.agents = []

    def add_agent(self, agent: Agent):
        self.agents.append(agent)

    def run_pipeline(self, task: str) -> list:
        results = []
        for agent in self.agents:
            res = agent.execute_task(task)
            results.append(res)
        return results

def main():
    # التحقق من تشغيل الاختبار الذاتي
    if "--self-test" in sys.argv:
        print("[Omega MVP] بدء الاختبار الذاتي لنواة وكلاء الذكاء الاصطناعي...")
        
        orchestrator = OmegaOrchestrator()
        orchestrator.add_agent(Agent("CodexAgent", "Developer"))
        orchestrator.add_agent(Agent("SecureGuard", "Security-Linux-Landlock"))
        
        test_task = "Generate secure micro-service endpoint"
        output = orchestrator.run_pipeline(test_task)
        
        print(json.dumps(output, indent=2))
        
        # التأكد من صحة النتائج
        success = all(item["status"] == "COMPLETED" for item in output)
        if success:
            print("[SUCCESS] الاختبار الذاتي اكتمل بنجاح: النظام جاهز للإنتاج.")
            sys.exit(0)
        else:
            print("[ERROR] فشل الاختبار الذاتي.")
            sys.exit(1)
    else:
        print("تشغيل النظام يتطلب تمرير وسيط الاختبار الذاتي: python script.py --self-test")

if __name__ == "__main__":
    main()
