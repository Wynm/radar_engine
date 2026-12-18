#!/usr/bin/env python3
"""
AI API Gateway Price Analyzer & Arbitrage MVP
---------------------------------------------
أداة ذكية لتحليل ومقارنة أسعار وسطاء ومزودي واجهات برمجة التطبيقات للذكاء الاصطناعي.
تعمل بالمكتبات القياسية فقط وتتضمن اختباراً ذاتياً (--self-test).
"""

import sys
import json
import urllib.request
import urllib.error

# قاعدة بيانات مصغرة تحاكي المستودع المستهدف (Curated Directory)
MOCK_GATEWAY_DATA = [
    {"name": "OpenAI Direct", "provider": "OpenAI", "cost_per_1m_tokens": 5.00, "reliability": 99.9, "latency_ms": 200},
    {"name": "AI-Reseller-Alpha", "provider": "Reseller", "cost_per_1m_tokens": 3.80, "reliability": 98.5, "latency_ms": 350},
    {"name": "Claude Relay Hub", "provider": "Anthropic", "cost_per_1m_tokens": 4.50, "reliability": 99.5, "latency_ms": 250},
    {"name": "Budget-AI-Gateway", "provider": "Reseller", "cost_per_1m_tokens": 2.90, "reliability": 95.0, "latency_ms": 600},
    {"name": "Enterprise-Proxy", "provider": "Reseller", "cost_per_1m_tokens": 4.10, "reliability": 99.8, "latency_ms": 180}
]

def analyze_best_value(data, max_latency=400, min_reliability=98.0):
    """فلترة وإيجاد أفضل مزود بناءً على السعر، الاعتمادية، وزمن الاستجابة."""
    filtered = []
    for item in data:
        if item["reliability"] >= min_reliability and item["latency_ms"] <= max_latency:
            filtered.append(item)
    
    # ترتيب حسب الأرخص سعراً
    sorted_gateways = sorted(filtered, key=lambda x: x["cost_per_1m_tokens"])
    return sorted_gateways

def run_self_test():
    """تنفيذ اختبار ذاتي شامل للتحقق من سلامة خوارزمية التحليل."""
    print("[*] Starting Self-Test for AI-API-Gateway Analyzer...")
    
    results = analyze_best_value(MOCK_GATEWAY_DATA)
    
    assert isinstance(results, list), "Output should be a list"
    assert len(results) > 0, "Filtered results should not be empty"
    
    # التحقق من أن الأول هو الأرخص ضمن الشروط
    cheapest = results[0]
    for r in results:
        assert cheapest["cost_per_1m_tokens"] <= r["cost_per_1m_tokens"], "Sorting error: cheapest is not first"
    
    print(f"[+] Self-Test Passed Successfully! Recommended Best Gateway: {cheapest['name']} at ${cheapest['cost_per_1m_tokens']}/1M tokens.")
    return True

def main():
    if "--self-test" in sys.argv:
        success = run_self_test()
        sys.exit(0 if success else 1)
    
    print("=== AI API Gateway Arbitrage Engine ===")
    print("Analyzing available gateways...")
    
    best_options = analyze_best_value(MOCK_GATEWAY_DATA)
    
    output = {
        "status": "success",
        "total_analyzed": len(MOCK_GATEWAY_DATA),
        "recommended_top_3": best_options[:3]
    }
    
    print(json.dumps(output, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
