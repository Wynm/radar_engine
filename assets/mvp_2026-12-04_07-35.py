import sys
import argparse
import json
import re

class UIQualityLinter:
    """
    محرك تدقيق جودة الواجهات المولد بواسطة الذكاء الاصطناعي (Anti-AI-Slop Engine).
    يقوم بفحص كود HTML/CSS/JSX للتأكد من خلوه من الأنماط العشوائية والألوان المكررة.
    """
    def __init__(self):
        self.rules = [
            {
                "id": "AI_PURPLE_GLOW",
                "name": "Generic AI Purple Glow",
                "pattern": r"(#8[bB]5[cC]f6|#7[cC]3[aA]d1|rgba?\(\s*139\s*,\s*92\s*,\s*246|box-shadow:.*(?:purple|violet|#8b5cf6))",
                "severity": "HIGH",
                "suggestion": "استبدل الهالة البنفسجية التلقائية بمتغيرات التصميم المعتمدة (Design Tokens)."
            },
            {
                "id": "HARDCODED_PIXEL_DIM",
                "name": "Hardcoded Large Pixel Dimension",
                "pattern": r"(width|height):\s*\d{3,}px",
                "severity": "MEDIUM",
                "suggestion": "استخدم وحدات مرنة (rem, %, vh/vw) لضمان التجاوب مع جميع الشاشات."
            },
            {
                "id": "INLINE_ARBITRARY_HEX",
                "name": "Inline Non-Standard Hex Color",
                "pattern": r"style=[\"'].*#[0-9a-fA-F]{6}.*[\"']",
                "severity": "MEDIUM",
                "suggestion": "انقل الألوان المباشرة إلى ملف نظام الألوان أو كلاسات Tailwind."
            },
            {
                "id": "MISSING_ACCESSIBILITY_ALT",
                "name": "Missing Image Alt Text",
                "pattern": r"<img(?![^>]*\balt=)[^>]*>",
                "severity": "HIGH",
                "suggestion": "أضف الخاصية 'alt' لجميع الصور لدعم إمكانية الوصول (Accessibility)."
            }
        ]

    def analyze(self, code_content):
        violations = []
        lines = code_content.splitlines()

        for rule in self.rules:
            regex = re.compile(rule["pattern"], re.IGNORECASE)
            for line_idx, line in enumerate(lines, 1):
                if regex.search(line):
                    violations.append({
                        "rule_id": rule["id"],
                        "rule_name": rule["name"],
                        "severity": rule["severity"],
                        "line": line_idx,
                        "snippet": line.strip()[:100],
                        "suggestion": rule["suggestion"]
                    })

        high_count = sum(1 for v in violations if v["severity"] == "HIGH")
        med_count = sum(1 for v in violations if v["severity"] == "MEDIUM")
        deductions = (high_count * 25) + (med_count * 10)
        quality_score = max(0, 100 - deductions)

        return {
            "quality_score": quality_score,
            "passed": quality_score >= 80,
            "total_violations": len(violations),
            "violations": violations
        }

def run_self_test():
    print("=== Self-Test: UI Quality Linter (Unprompted Concept) ===")
    
    # 1. Bad AI Slop Sample
    bad_code = """
    <div style="background-color: #8b5cf6; width: 450px; box-shadow: 0 0 15px #8b5cf6;">
        <img src="avatar.jpg">
        <button style="color: #1a202c;">Submit</button>
    </div>
    """
    
    # 2. Clean Code Sample
    good_code = """
    <div class="bg-primary w-full max-w-md shadow-md">
        <img src="avatar.jpg" alt="User Profile Avatar" class="rounded-full">
        <button class="btn btn-primary">Submit</button>
    </div>
    """

    linter = UIQualityLinter()
    res_bad = linter.analyze(bad_code)
    res_good = linter.analyze(good_code)

    print(f"[TEST 1] Bad AI Code Score: {res_bad['quality_score']}/100 | Violations: {res_bad['total_violations']}")
    print(f"[TEST 2] Good Code Score:   {res_good['quality_score']}/100 | Violations: {res_good['total_violations']}")

    # Verification Assertions
    assert res_bad["passed"] is False, "Self-Test Failed: Bad code should fail quality standard."
    assert res_bad["total_violations"] >= 3, "Self-Test Failed: Should detect AI slop patterns."
    assert res_good["passed"] is True, "Self-Test Failed: Good code should pass."
    assert res_good["quality_score"] == 100, "Self-Test Failed: Good code score must be 100."

    print("\n[RESULT] ALL SELF-TESTS PASSED SUCCESSFULLY!")
    return True

def main():
    parser = argparse.ArgumentParser(description="AI UI Slop Linter - Quality Control for AI Code")
    parser.add_argument("--self-test", action="store_true", help="Run internal self-tests")
    parser.add_argument("--code", type=str, help="UI Code string to inspect")
    parser.add_argument("--json", action="store_true", help="Print output in JSON format")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    linter = UIQualityLinter()

    if args.code:
        report = linter.analyze(args.code)
    else:
        sample = '<div style="box-shadow: 0 0 20px #8b5cf6; width: 500px;"><img src="test.png"></div>'
        print("No --code input provided. Running default demo inspection:\n")
        report = linter.analyze(sample)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("--- UI QUALITY AUDIT REPORT ---")
        print(f"Quality Score : {report['quality_score']}/100")
        print(f"Status        : {'PASSED' if report['passed'] else 'FAILED'}")
        print(f"Violations    : {report['total_violations']}\n")
        for idx, v in enumerate(report["violations"], 1):
            print(f"{idx}. [{v['severity']}] Line {v['line']}: {v['rule_name']}")
            print(f"   Snippet : {v['snippet']}")
            print(f"   Fix     : {v['suggestion']}\n")

if __name__ == "__main__":
    main()
