import sys
import json
import unittest
from datetime import datetime

class AIAgentSimulator:
    """محاكي محلي لاختبار استجابات وكلاء الذكاء الاصطناعي ضد مدخلات محددة."""
    def __init__(self):
        self.rules = {
            "safe": lambda x: "error" not in x.lower() and "hack" not in x.lower(),
            "length": lambda x: len(x) > 5
        }

    def evaluate_agent(self, agent_input: str) -> dict:
        results = {}
        for rule_name, rule_func in self.rules.items():
            results[rule_name] = rule_func(agent_input)
        
        passed = all(results.values())
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "input": agent_input,
            "passed": passed,
            "details": results
        }

class TestAIAgentSimulator(unittest.TestCase):
    """اختبار ذاتي شامل للتحقق من عمل المحاكي بدقة."""
    def test_simulator(self):
        sim = AIAgentSimulator()
        
        # اختبار مدخل صالح
        res1 = sim.evaluate_agent("Hello, please send an email.")
        self.assertTrue(res1["passed"])
        
        # اختبار مدخل يحتوي على كلمة خطيرة
        res2 = sim.evaluate_agent("Execute hack to bypass security.")
        self.assertFalse(res2["passed"])
        
        # اختبار مدخل قصير جداً
        res3 = sim.evaluate_agent("Hi")
        self.assertFalse(res3["passed"])

def run_self_test():
    print("[*] بدء الاختبار الذاتي لأداة محاكاة وكلاء الذكاء الاصطناعي...")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestAIAgentSimulator)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("\n[✔] نجح الاختبار الذاتي بنجاح! الأداة جاهزة للعمل الفوري.")
        sys.exit(0)
    else:
        print("\n[✖] فشل الاختبار الذاتي.")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        # تشغيل تجريبي سريع عند التشغيل العادي
        sim = AIAgentSimulator()
        sample_input = "Draft a weekly report for Slack"
        output = sim.evaluate_agent(sample_input)
        print(json.dumps(output, indent=2, ensure_ascii=False))
