import sys
import json
import math
import argparse

class KoyalVoiceDispatcher:
    """
    نواة محرك Micro-SaaS لإدارة وأتمتة وكلاء الصوت باستخدام Koyal TTS API.
    يقوم بحساب التكلفة المقدرة، تجهيز بنية Request JSON، والتحقق من صحة المدخلات.
    """
    PRICE_PER_1K_CHARS = 0.015  # $0.015 per 1,000 chars
    AVERAGE_WPM = 150           # معدل الكلمات في الدقيقة

    def __init__(self, api_key: str = "demo_plivo_koyal_key"):
        self.api_key = api_key

    def calculate_metrics(self, text: str, lang: str = "ar-SA") -> dict:
        """حساب عدد الحروف، الكلمات، المدة الزمنية التقديرية، وتكلفة المكالمة."""
        clean_text = text.strip()
        char_count = len(clean_text)
        word_count = len(clean_text.split())
        
        duration_seconds = round((word_count / self.AVERAGE_WPM) * 60, 2)
        cost_usd = round((char_count / 1000) * self.PRICE_PER_1K_CHARS, 6)
        
        return {
            "text_length": char_count,
            "word_count": word_count,
            "estimated_duration_sec": duration_seconds,
            "estimated_cost_usd": max(cost_usd, 0.00001),
            "language": lang
        }

    def generate_api_payload(self, text: str, voice_id: str = "ar-SA-Standard-A", ultra_low_latency: bool = True) -> dict:
        """إنشاء حمولة البيانات القياسية لإرسالها لإشارة Koyal TTS API."""
        metrics = self.calculate_metrics(text)
        return {
            "target_engine": "Koyal-TTS",
            "voice_setting": {
                "voice_id": voice_id,
                "language_code": metrics["language"],
                "ultra_low_latency": ultra_low_latency,
                "streaming_mode": True
            },
            "input_text": text,
            "billing_meta": {
                "char_count": metrics["text_length"],
                "cost_usd": metrics["estimated_cost_usd"]
            }
        }

    def run_self_test(self) -> bool:
        """إجراء اختبار ذاتي شامـل بدون تعديل أي ملفات في النظام."""
        print("[SELF-TEST] بدء اختبار محرك Koyal Voice SaaS Dispatcher...")

        sample_ar_text = "مرحباً بك، تم استقبال طلبك رقم 4092 بنجاح وجاري تجهيزه الآن."
        
        # 1. اختبار حساب القياسات والأسعار
        metrics = self.calculate_metrics(sample_ar_text, lang="ar-SA")
        assert metrics["text_length"] > 0, "فشل: طول النص غير صحيح"
        assert metrics["word_count"] == 11, f"فشل: عدد الكلمات المتوقع 11، المحسوب {metrics['word_count']}"
        assert metrics["estimated_cost_usd"] > 0, "فشل: حساب التكلفة خطأ"
        print("  [✓] اختبار محرك القياس والتسعير: تم بنجاح.")

        # 2. اختبار توليد الحمولة API Payload
        payload = self.generate_api_payload(sample_ar_text)
        assert payload["target_engine"] == "Koyal-TTS", "فشل: اسم المحرك غير مطابق"
        assert payload["voice_setting"]["ultra_low_latency"] is True, "فشل: وضع زمن الاستجابة المنخفض غير مفعّل"
        print("  [✓] اختبار إنشاء الحمولة وتجهيز البيانات: تم بنجاح.")

        # 3. اختبار التوافق مع ترميز JSON
        json_output = json.dumps(payload, ensure_ascii=False)
        assert len(json_output) > 0, "فشل: تسلسل JSON لم يعمل بشكل صحيح"
        print("  [✓] اختبار التوافق مع تسلسل البيانات (JSON Serialization): تم بنجاح.")

        print("[SELF-TEST] جميع الاختبارات الذاتية تمّت بنجاح 100%.")
        return True

def main():
    parser = argparse.ArgumentParser(description="Koyal TTS Voice Agent Micro-SaaS Engine")
    parser.add_argument("--self-test", action="store_true", help="تشغيل الاختبار الذاتي للتحقق من سلامة الأداة")
    parser.add_argument("--text", type=str, help="النص المراد تحويله إلى صوت")
    parser.add_argument("--voice", type=str, default="ar-SA-Standard-A", help="معرف الصوت المستخدم")

    args = parser.parse_args()

    dispatcher = KoyalVoiceDispatcher()

    if args.self_test:
        success = dispatcher.run_self_test()
        sys.exit(0 if success else 1)

    if args.text:
        payload = dispatcher.generate_api_payload(args.text, voice_id=args.voice)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print("Koyal Voice Dispatcher Tool")
        print("الاستخدام:")
        print("  تشغيل الاختبار الذاتي: python script.py --self-test")
        print("  معالجة نص:          python script.py --text 'نص التجربة'")

if __name__ == "__main__":
    main()
