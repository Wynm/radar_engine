#!/usr/bin/env python3
import sys
import json
import argparse
from typing import Dict, Any, List

class ProductStoryboardEngine:
    """محرّك تخطيط وبناء سيناريوهات بصرية (Storyboard & Prompt Pipeline) للمنتجات."""
    
    def __init__(self, raw_data: Dict[str, Any]):
        self.raw_data = raw_data
        self.validation_rules = [
            self._check_required_fields,
            self._prevent_false_claims
        ]

    def _check_required_fields(self) -> bool:
        required = ["product_name", "category", "key_features"]
        return all(field in self.raw_data for field in required)

    def _prevent_false_claims(self) -> bool:
        # منع استخدام كلمات تسويقية مضللة مطلقة مثل "أفضل في العالم" بدون إثبات
        description = self.raw_data.get("description", "").lower()
        forbidden_words = ["معجزة", "يشفي تماماً", "أفضل منتج في الكون"]
        for word in forbidden_words:
            if word in description:
                return False
        return True

    def validate_and_generate(self) -> Dict[str, Any]:
        # تطبيق قواعد الصرامة
        for rule in self.validation_rules:
            if not rule():
                raise ValueError("فشل المنتج في اجتياز قواعد التحقق والمصداقية!")

        # توليد خطة من 9 لقطات (Hero, Detail, Lifestyle, Exploded view...)
        product_name = self.raw_data["product_name"]
        shots_blueprint = [
            {"shot_number": 1, "type": "Hero Shot", "prompt": f"Professional studio lighting hero shot of {product_name}, minimalist background, 8k"},
            {"shot_number": 2, "type": "Detail Shot", "prompt": f"Macro close-up highlighting texture and material quality of {product_name}"},
            {"shot_number": 3, "type": "Lifestyle Shot", "prompt": f"{product_name} being used in a real-world modern living environment, natural lighting"},
            {"shot_number": 4, "type": "Exploded View", "prompt": f"Technical 3D exploded view diagram showing internal components of {product_name}"},
            {"shot_number": 5, "type": "Angle Shot", "prompt": f"Dynamic 45-degree angle perspective view of {product_name}"},
            {"shot_number": 6, "type": "Packaging Shot", "prompt": f"Premium retail product packaging layout for {product_name}"},
            {"shot_number": 7, "type": "Scale Reference", "prompt": f"{product_name} placed next to everyday objects for accurate size scaling"},
            {"shot_number": 8, "type": "Color/Variant View", "prompt": f"Grid display showcasing different color variants and finishes of {product_name}"},
            {"shot_number": 9, "type": "Action Shot", "prompt": f"High-speed motion action shot capturing {product_name} in active use"}
        ]

        return {
            "status": "SUCCESS",
            "product": product_name,
            "total_shots": len(shots_blueprint),
            "storyboard": shots_blueprint
        }

def run_self_test() -> bool:
    print("[*] جاري تشغيل الاختبار الذاتي (Self-Test) لمحرك السيناريوهات...")
    sample_product = {
        "product_name": "UltraSmart Watch X",
        "category": "Electronics",
        "key_features": ["OLED Display", "Water Resistant"],
        "description": "ساعة ذكية متطورة للاستخدام اليومي والرياضي."
    }
    
    try:
        engine = ProductStoryboardEngine(sample_product)
        result = engine.validate_and_generate()
        
        assert result["status"] == "SUCCESS", "الحالة ليست ناجحة"
        assert result["total_shots"] == 9, "عدد اللقطات يجب أن يكون 9"
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print("[+] اجتاز الاختبار الذاتي بنجاح تام!")
        return True
    except Exception as e:
        print(f"[-] فشل الاختبار الذاتي: {str(e)}")
        return False

def main():
    parser = argparse.ArgumentParser(description="محرك تخطيط سيناريوهات منتجات التجارة الإلكترونية")
    parser.add_argument("--self-test", action="store_true", help="تنفيذ الاختبار الذاتي للنظام")
    
    args = parser.parse_args()
    
    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("استخدم الوسيط `--self-test` لتنفيذ الاختبار الذاتي الفوري.")
        sys.exit(0)

if __name__ == "__main__":
    main()
