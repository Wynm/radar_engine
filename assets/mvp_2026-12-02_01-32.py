import sys
import os
import struct
import json
import argparse
import tempfile

class ModelSecurityScanner:
    """
    نواة فحص أمني ساكن لنماذج الذكاء الاصطناعي (GGUF & Safetensors)
    تكتشف البرمجيات الخبيثة المدمجة (Polyglot) وأنماط حقن الأوامر في الترويسات.
    """
    MAGIC_GGUF = b'GGUF'
    
    # توقيعات الملفات التنفيذية التي لا ينبغي أن توجد داخل ملفات النماذج
    EXECUTIVE_SIGNATURES = {
        b'MZ': "Windows Executable (PE / .exe)",
        b'\x7fELF': "Linux Executable (ELF)",
        b'\xca\xfe\xba\xbe': "Java Class / Mach-O Binary",
        b'PK\x03\x04': "ZIP / Archive Payload"
    }

    # أنماط خبيثة في ترويسات النصوص وحقول الـ Chat Templates
    SUSPICIOUS_PATTERNS = [
        b'eval(', b'exec(', b'__import__', b'subprocess',
        b'os.system', b'base64.b64decode', b'/bin/sh', b'/bin/bash', b'cmd.exe'
    ]

    def __init__(self, filepath):
        self.filepath = filepath
        self.report = {
            "file": filepath,
            "valid_format": False,
            "format_type": "Unknown",
            "risk_score": 0.0,
            "status": "CLEAN",
            "threats": [],
            "warnings": []
        }

    def scan(self):
        if not os.path.exists(self.filepath):
            self.report["threats"].append("File not found.")
            self.report["status"] = "ERROR"
            return self.report

        file_size = os.path.getsize(self.filepath)
        if file_size < 4:
            self.report["threats"].append("File too small to be a valid model.")
            self.report["status"] = "HIGH_RISK"
            self.report["risk_score"] = 10.0
            return self.report

        with open(self.filepath, "rb") as f:
            header = f.read(4)

            # 1. التحقق من تنسيق GGUF
            if header == self.MAGIC_GGUF:
                self.report["valid_format"] = True
                self.report["format_type"] = "GGUF"
                self._verify_gguf_header(f)
            else:
                # 2. التحقق من تنسيق Safetensors (8 بايت أولى تُمثّل حجم ترويسة JSON)
                f.seek(0)
                header_size_bytes = f.read(8)
                if len(header_size_bytes) == 8:
                    header_size = struct.unpack('<Q', header_size_bytes)[0]
                    if 0 < header_size < min(file_size, 100 * 1024 * 1024):
                        self.report["valid_format"] = True
                        self.report["format_type"] = "Safetensors"
                        self._verify_safetensors_header(f, header_size)
                    else:
                        self.report["warnings"].append("Unrecognized header alignment or corrupt file structure.")

            # 3. فحص هجمات Polyglot والتوقيعات الخبيثة في أول 5 ميجابايت
            f.seek(0)
            sample_data = f.read(min(file_size, 5 * 1024 * 1024))
            self._scan_polyglot_and_injections(sample_data)

        # حساب تقييم المخاطر النهائي
        if self.report["threats"]:
            self.report["status"] = "CRITICAL_THREAT"
            self.report["risk_score"] = min(10.0, 5.0 + len(self.report["threats"]) * 2.5)
        elif self.report["warnings"]:
            self.report["status"] = "WARNING"
            self.report["risk_score"] = min(4.9, len(self.report["warnings"]) * 1.5)

        return self.report

    def _verify_gguf_header(self, f):
        version_bytes = f.read(4)
        if len(version_bytes) == 4:
            version = struct.unpack('<I', version_bytes)[0]
            if version not in (1, 2, 3):
                self.report["warnings"].append(f"Unusual GGUF version header: v{version}")

    def _verify_safetensors_header(self, f, header_size):
        f.seek(8)
        header_raw = f.read(header_size)
        try:
            metadata = json.loads(header_raw.decode('utf-8', errors='ignore'))
            meta_str = json.dumps(metadata)
            for pattern in self.SUSPICIOUS_PATTERNS:
                if pattern.decode() in meta_str:
                    self.report["threats"].append(f"Malicious payload detected in JSON metadata: '{pattern.decode()}'")
        except Exception as e:
            self.report["warnings"].append(f"Failed to parse Safetensors JSON header: {str(e)}")

    def _scan_polyglot_and_injections(self, data):
        # تخطي الترويسة الشرعية المعتمدة
        offset = 4 if self.report["format_type"] == "GGUF" else 0
        search_space = data[offset:]

        for sig, desc in self.EXECUTIVE_SIGNATURES.items():
            if sig in search_space:
                self.report["threats"].append(f"Polyglot Threat: Found embedded executable payload ({desc})")

        for pattern in self.SUSPICIOUS_PATTERNS:
            if pattern in search_space:
                self.report["warnings"].append(f"Suspicious code execution pattern found: '{pattern.decode()}'")

def run_self_test():
    print("[*] Starting ModelSecurityScanner Self-Test Suite...")
    passed_tests = 0
    total_tests = 3

    # الاختبار 1: ملف GGUF سليم
    with tempfile.NamedTemporaryFile(delete=False, suffix=".gguf") as f1:
        f1.write(b'GGUF\x03\x00\x00\x00CleanModelDataHeader\x00\x00')
        f1_path = f1.name

    try:
        res1 = ModelSecurityScanner(f1_path).scan()
        if res1["valid_format"] and res1["format_type"] == "GGUF" and res1["status"] == "CLEAN":
            print("  [PASS] Test 1: Clean GGUF file recognized correctly.")
            passed_tests += 1
        else:
            print(f"  [FAIL] Test 1 failed: {res1}")
    finally:
        if os.path.exists(f1_path):
            os.remove(f1_path)

    # الاختبار 2: كشف هجوم Polyglot (ملف GGUF مدمج به ترويسة EXE)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".gguf") as f2:
        f2.write(b'GGUF\x03\x00\x00\x00SomeData...MZ\x90\x00\x03\x00\x00\x00ThisIsAnEXEPayload')
        f2_path = f2.name

    try:
        res2 = ModelSecurityScanner(f2_path).scan()
        if res2["status"] == "CRITICAL_THREAT" and any("Windows Executable" in t for t in res2["threats"]):
            print("  [PASS] Test 2: Malicious Polyglot executable payload detected successfully.")
            passed_tests += 1
        else:
            print(f"  [FAIL] Test 2 failed: {res2}")
    finally:
        if os.path.exists(f2_path):
            os.remove(f2_path)

    # الاختبار 3: كشف حقن كود خبيث في Safetensors JSON
    with tempfile.NamedTemporaryFile(delete=False, suffix=".safetensors") as f3:
        header_data = {"__metadata__": {"template": "__import__('os').system('calc')"}}
        header_bytes = json.dumps(header_data).encode('utf-8')
        f3.write(struct.pack('<Q', len(header_bytes)) + header_bytes + b'\x00' * 32)
        f3_path = f3.name

    try:
        res3 = ModelSecurityScanner(f3_path).scan()
        if res3["valid_format"] and (res3["status"] in ["CRITICAL_THREAT", "WARNING"]):
            print("  [PASS] Test 3: Suspicious code injection in metadata detected.")
            passed_tests += 1
        else:
            print(f"  [FAIL] Test 3 failed: {res3}")
    finally:
        if os.path.exists(f3_path):
            os.remove(f3_path)

    print(f"\n[RESULTS] {passed_tests}/{total_tests} Tests Passed.")
    if passed_tests == total_tests:
        print(">>> SUCCESS: SELF-TEST PASSED COMPLETELY <<<")
        sys.exit(0)
    else:
        print(">>> FAILURE: SELF-TEST FAILED <<<")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="AI Model Static Security Scanner (GGUF/Safetensors)")
    parser.add_argument("filename", nargs="?", help="Path to the model file to scan")
    parser.add_argument("--self-test", action="store_true", help="Execute automated self-test suite")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()

    if not args.filename:
        parser.print_help()
        sys.exit(1)

    scanner = ModelSecurityScanner(args.filename)
    report = scanner.scan()
    print(json.dumps(report, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
