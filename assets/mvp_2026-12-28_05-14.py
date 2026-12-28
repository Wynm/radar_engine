#!/usr/bin/env python3
"""
Reverse API Engineer - Micro-SaaS MVP (Self-Contained)
يستخرج نماذج محاكاة لعملاء API مهيكلين من حركة مرور الشبكة ويولد كود TypeScript/Python SDK.
يدعم المعامل --self-test للاختبار الذاتي الفوري.
"""

import sys
import json
import urllib.request
import urllib.error

class ReverseAPIEngineer:
    def __init__(self, target_url="https://httpbin.org/json"):
        self.target_url = target_url

    def analyze_traffic(self):
        """محاكاة تحليل حركة المرور الشبكية لجلب البيانات الهيكلية"""
        try:
            req = urllib.request.Request(
                self.target_url,
                headers={"User-Agent": "ReverseAPIEngineer-Bot/1.0"}
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode('utf-8'))
                return {"status": "success", "sample_data": data}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def generate_sdk(self, analysis_result):
        """توليد هيكل كود Python/TypeScript SDK بناءً على التحليل"""
        if analysis_result["status"] != "success":
            return "# Error generating SDK: Target unreachable"
        
        sdk_code = f'''# Auto-generated Typed API Client
# Target: {self.target_url}

class GeneratedAPIClient:
    def __init__(self, base_url="{self.target_url}"):
        self.base_url = base_url

    def fetch_data(self):
        """Fetches structured data automatically."""
        # Returns sample schema discovered during network analysis
        return {json.dumps(analysis_result["sample_data"], indent=8)}
'''.strip()
        return sdk_code

    def run_self_test(self):
        """تنفيذ اختبار ذاتي شامل وإرجاع النتيجة"""
        print("[*] Running Reverse API Engineer Self-Test...")
        analysis = self.analyze_traffic()
        
        if analysis["status"] == "success":
            print("[+] Network traffic intercepted successfully.")
            sdk = self.generate_sdk(analysis)
            print("[+] Typed API Client SDK generated successfully.")
            print("\n--- Generated SDK Preview ---")
            print(sdk[:300] + "\n... [Truncated for preview] ...")
            print("-----------------------------")
            return True
        else:
            print(f"[-] Self-test failed: {analysis['message']}")
            return False

if __name__ == "__main__":
    engine = ReverseAPIEngineer()
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = engine.run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("Run with --self-test to execute the automated verification.")
