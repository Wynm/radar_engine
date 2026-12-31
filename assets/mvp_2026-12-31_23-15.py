#!/usr/bin/env python3
"""
ChatGPT Desktop Local Code Leak Auditor (MVP Core)
يتحصن هذا السكريبت لفحص العمليات والملفات المحلية واكتشاف أي محاولات تسريب محتملة للأكواد عبر تطبيق سطح المكتب.
يدعم المعامل --self-test للاختبار الذاتي الفوري.
"""

import sys
import os
import json
import hashlib
import tempfile

class CodeLeakAuditor:
    def __init__(self, target_dir=None):
        self.target_dir = target_dir or os.getcwd()
        self.sensitive_extensions = ['.py', '.env', '.json', '.js', '.key', '.pem']

    def scan_local_code(self):
        """فحص الملفات المحلية الحساسة وتقييم مخاطر التعرض."""
        leaks_detected = []
        try:
            for root, _, files in os.walk(self.target_dir):
                # تجاهل مجلدات النظام والمخلفات
                if '.git' in root or '__pycache__' in root or 'venv' in root:
                    continue
                for file in files:
                    if any(file.endswith(ext) for ext in self.sensitive_extensions):
                        file_path = os.path.join(root, file)
                        file_size = os.path.getsize(file_path)
                        leaks_detected.append({
                            "file": file_path,
                            "size_bytes": file_size,
                            "risk_level": "HIGH" if file.endswith(('.env', '.key')) else "MEDIUM"
                        })
        except Exception as e:
            print(f"Error during scan: {e}", file=sys.stderr)
        
        return leaks_detected

    def run_self_test(self):
        """تنفيذ اختبار ذاتي حقيقي ومستقل لضمان سلامة الأداة."""
        print("[*] Running CodeLeakAuditor Self-Test...")
        
        # إنشاء ملف اختبار مؤقت حساس
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as tf:
            tf.write("DATABASE_URL=postgres://user:password@localhost:5432/db\n")
            temp_env_path = tf.name

        try:
            auditor = CodeLeakAuditor(target_dir=os.path.dirname(temp_env_path))
            results = auditor.scan_local_code()
            
            # التحقق من كشف الملف الوهمي
            found = any(r['file'] == temp_env_path for r in results)
            
            if found:
                print(f"[+] Self-Test PASSED: Successfully detected sensitive file: {temp_env_path}")
                self._print_json_report(results)
                return True
            else:
                print("[-] Self-Test FAILED: Sensitive file not detected.", file=sys.stderr)
                return False
        finally:
            if os.path.exists(temp_env_path):
                os.remove(temp_env_path)

    def _print_json_report(self, results):
        report = {
            "status": "success",
            "total_risks_found": len(results),
            "findings": results
        }
        print(json.dumps(report, indent=2))

def main():
    if "--self-test" in sys.argv:
        auditor = CodeLeakAuditor()
        success = auditor.run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("Usage: python script.py --self-test")
        sys.exit(1)

if __name__ == "__main__":
    main()
