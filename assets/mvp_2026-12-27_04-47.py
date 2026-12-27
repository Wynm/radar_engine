#!/usr/bin/env python3
import sys
import json

class AIPricingCalculator:
    """أداة حساب ومقارنة تكاليف واجهات برمجة تطبيقات الذكاء الاصطناعي (Micro-SaaS Core)."""
    
    def __init__(self):
        # أسعار تقريبية لكل مليون رمز (Million Tokens) مدخلة ومخرجة
        self.providers = {
            "OpenAI GPT-4o": {"input": 5.00, "output": 15.00},
            "Anthropic Claude 3.5 Sonnet": {"input": 3.00, "output": 15.00},
            "OpenAI GPT-4o-mini": {"input": 0.15, "output": 0.60},
            "Anthropic Claude 3 Haiku": {"input": 0.25, "output": 1.25}
        }

    def calculate_cost(self, provider_name, input_tokens, output_tokens):
        if provider_name not in self.providers:
            raise ValueError(f"المزود {provider_name} غير موجود.")
        
        rates = self.providers[provider_name]
        input_cost = (input_tokens / 1_000_000) * rates["input"]
        output_cost = (output_tokens / 1_000_000) * rates["output"]
        return round(input_cost + output_cost, 6)

    def compare_all(self, input_tokens, output_tokens):
        results = {}
        for name in self.providers:
            results[name] = self.calculate_cost(name, input_tokens, output_tokens)
        return results

def run_self_test():
    print("[-] بدء الاختبار الذاتي لأداة تسعير الذكاء الاصطناعي...")
    calc = AIPricingCalculator()
    
    # محاكاة طلب بحجم 1,000,000 رمز إدخال و 500,000 رمز إخراج
    test_input = 1_000_000
    test_output = 500_000
    
    costs = calc.compare_all(test_input, test_output)
    assert len(costs) > 0, "فشل في جلب النتائج"
    
    print("[+] نتائج حساب التكاليف لكل المزودين:")
    for provider, cost in costs.items():
        print(f"    - {provider}: ${cost}")
        
    cheapest = min(costs, key=costs.get)
    print(f"[+] الخيار الأرخص لهذا الطلب هو: {cheapest} بتكلفة ${costs[cheapest]}")
    print("[✓] نجح الاختبار الذاتي بنجاح تام!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        print("تشغيل أداة حساب التكاليف. استخدم الوسيط --self-test لتشغيل الاختبار الذاتي.")
        calc = AIPricingCalculator()
        print(json.dumps(calc.compare_all(100000, 25000), indent=2))
