#!/usr/bin/env python3
"""
AI Relay & API Price/Latency Radar - النواة البرمجية لمحرك رادار ومقارنة خدمات الذكاء الاصطناعي
Micro-SaaS Core: يقيس استقرار ومعدل استجابة وتكلفة مزودي واجهات الذكاء الاصطناعي.
يعتمد بالكامل على المكتبات القياسية لـ Python بدون الحاجة لأي مكتبات خارجية (pip).
"""

import sys
import json
import time
import argparse
import http.server
import socketserver
import threading
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from typing import List, Dict, Any, Optional

class AIRelayBenchmark:
    """محرك فحص ومقارنة عروض وأسعار موفري خدمات الذكاء الاصطناعي"""

    def __init__(self, providers: List[Dict[str, Any]]):
        self.providers = providers

    def ping_provider(self, provider: Dict[str, Any], timeout: float = 3.0) -> Dict[str, Any]:
        """فحص استجابة المزود ومعدل التأخير (Latency) وحالة التوفر"""
        endpoint = provider.get("health_endpoint") or provider.get("base_url")
        headers = {"User-Agent": "AIRelay-Radar-Bot/1.0"}
        
        start_time = time.perf_counter()
        is_healthy = False
        status_code = 0
        error_msg = None

        try:
            req = Request(endpoint, headers=headers, method="GET")
            with urlopen(req, timeout=timeout) as response:
                status_code = response.getcode()
                if 200 <= status_code < 400:
                    is_healthy = True
        except HTTPError as e:
            status_code = e.code
            # بعض المزودين يعيدون 401 أو 404 لنقطة الفحص ولكنهم متاحون
            is_healthy = status_code in [401, 403, 404]
        except URLError as e:
            error_msg = str(e.reason)
        except Exception as e:
            error_msg = str(e)

        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

        # حساب مؤشر الفعالية: تكلفة المليون رمز مقسومة على سرعة الاستجابة
        cost_per_m = provider.get("price_per_1m_tokens", 1.0)
        value_score = round(1000 / (cost_per_m * max(latency_ms, 10.0)), 3) if is_healthy else 0.0

        return {
            "name": provider.get("name"),
            "model": provider.get("model"),
            "cost_per_1m": cost_per_m,
            "status": "ONLINE" if is_healthy else "OFFLINE",
            "status_code": status_code,
            "latency_ms": latency_ms if is_healthy else None,
            "value_score": value_score,
            "error": error_msg
        }

    def run_benchmark(self) -> List[Dict[str, Any]]:
        """تشغيل المقارنة لكافة المزودين وفرزهم حسب الأفضل جودة وتكلفة"""
        results = [self.ping_provider(p) for p in self.providers]
        # الترتيب: الأونلاين أولاً، ثم الأعلى في مؤشر القيمة (أرخص وأسرع)
        results.sort(key=lambda x: (x["status"] == "ONLINE", x["value_score"]), reverse=True)
        return results

    @staticmethod
    def render_cli_table(results: List[Dict[str, Any]]) -> str:
        """رسم جدول نصي أنيق لمخرجات الرادار"""
        header = f"{'Provider':<20} | {'Model':<12} | {'Cost/1M ($)':<12} | {'Status':<8} | {'Latency':<10} | {'Score':<8}"
        separator = "-" * len(header)
        rows = [header, separator]
        for r in results:
            lat = f"{r['latency_ms']} ms" if r['latency_ms'] is not None else "N/A"
            rows.append(
                f"{r['name']:<20} | {r['model']:<12} | {r['cost_per_1m']:<12.3f} | "
                f"{r['status']:<8} | {lat:<10} | {r['value_score']:<8}"
            )
        return "\n".join(rows)


def run_mock_server(port: int = 8999):
    """خادم محلي وهمي لمحاكاة مزود ذكاء اصطناعي أثناء الاختبار الذاتي"""
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status": "ready", "model": "mock-llm-v1"}')

        def log_message(self, format, *args):
            pass  # منع طباعة سجلات الخادم في المخرجات

    server = socketserver.TCPServer(("127.0.0.1", port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def execute_self_test() -> bool:
    """إجراء اختبار ذاتي تلقائي للتحقق من سلامة كافة وظائف الأداة"""
    print("[*] بدء الاختبار الذاتي (Self-Test Mode)...")
    test_port = 8999
    server = None
    try:
        # 1. إطلاق خادم محاكاة مؤقت
        server = run_mock_server(port=test_port)
        
        # 2. تجهيز بيانات اختبار
        mock_providers = [
            {
                "name": "Local-Fast-Relay",
                "model": "gpt-4o-mini",
                "price_per_1m_tokens": 0.15,
                "health_endpoint": f"http://127.0.0.1:{test_port}/health"
            },
            {
                "name": "Local-Premium-Relay",
                "model": "claude-3-sonnet",
                "price_per_1m_tokens": 3.00,
                "health_endpoint": f"http://127.0.0.1:{test_port}/health"
            },
            {
                "name": "Dead-Relay-Endpoint",
                "model": "deepseek-r1",
                "price_per_1m_tokens": 0.05,
                "health_endpoint": "http://127.0.0.1:9998/nonexistent"
            }
        ]

        # 3. تشغيل الفحص
        radar = AIRelayBenchmark(mock_providers)
        results = radar.run_benchmark()

        # 4. التحقق من النتائج
        assert len(results) == 3, "فشل: عدد المزودين المفحوصين غير مطابق."
        assert results[0]["status"] == "ONLINE", "فشل: المزود النشط تم اعتباره غير متصل."
        assert results[-1]["status"] == "OFFLINE", "فشل: المزود المتعطل تم اعتباره متصلاً."
        assert results[0]["value_score"] > 0, "فشل: مؤشر الفعالية يجب أن يكون أكبر من 0."

        # عرض التقرير الناتج
        print("\n[+] تقرير نتائج الاختبار الذاتي:")
        print(AIRelayBenchmark.render_cli_table(results))
        print("\n[SUCCESS] الاختبار الذاتي اكتمل بنجاح تام وبدون أي أخطاء.")
        return True

    except Exception as e:
        print(f"\n[FAIL] فشل الاختبار الذاتي: {e}")
        return False
    finally:
        if server:
            server.shutdown()


def main():
    parser = argparse.ArgumentParser(description="AI Relay Radar & Price/Performance Monitor")
    parser.add_argument("--self-test", action="store_true", help="تنفيذ فحص ذاتي للنظام للتأكد من الجاهزية")
    parser.add_argument("--json", action="store_true", help="طباعة النتائج بتنسيق JSON")
    args = parser.parse_args()

    if args.self_test:
        success = execute_self_test()
        sys.exit(0 if success else 1)

    # قائمة افتراضية لمزودين ونقاط فحص حقيقية وشائعة
    sample_providers = [
        {
            "name": "OpenAI Direct",
            "model": "gpt-4o",
            "price_per_1m_tokens": 5.00,
            "health_endpoint": "https://status.openai.com"
        },
        {
            "name": "DeepSeek Official",
            "model": "deepseek-chat",
            "price_per_1m_tokens": 0.28,
            "health_endpoint": "https://status.deepseek.com"
        },
        {
            "name": "Groq Cloud Fast",
            "model": "llama-3-70b",
            "price_per_1m_tokens": 0.59,
            "health_endpoint": "https://api.groq.com/openai/v1/models"
        }
    ]

    print("[*] جاري فحص مزودي خدمات الذكاء الاصطناعي...")
    radar = AIRelayBenchmark(sample_providers)
    results = radar.run_benchmark()

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print("\n" + radar.render_cli_table(results))


if __name__ == "__main__":
    main()
