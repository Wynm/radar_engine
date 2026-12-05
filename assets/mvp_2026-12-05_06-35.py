import sys
import json
import re
import argparse
from datetime import datetime
from math import ceil

class ContentToVideoEngine:
    """
    محرك أتمتة تحويل النصوص إلى سيناريوهات فيديو ومشاهد مرئية (Storyboard Generator)
    يعتمد كلياً على المكتبات القياسية لبناء نواة خدمة Micro-SaaS لإنتاج الفيديو.
    """

    KEYWORD_VISUAL_MAP = {
        "AI": "Futuristic digital brain with glowing circuits and data overlay",
        "Artificial Intelligence": "High-tech robotic interface with automated data streams",
        "Business": "Modern corporate office team reviewing growth charts",
        "Video": "Professional camera setup shooting high-definition content",
        "Cost": "Financial metrics and digital currency symbols rising",
        "Growth": "Upward trending green stock chart overlaying city skyline",
        "Engagement": "Social media icons and likes exploding on mobile screen",
        "Automated": "Automated assembly line or high-speed data processing",
    }

    DEFAULT_BROLL = "Abstract modern tech background with subtle motion"

    def __init__(self, words_per_second: float = 2.3):
        self.words_per_second = words_per_second

    def _clean_text(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _split_into_sentences(self, text: str) -> list:
        # تقسيم النص إلى جمل رئيسية بناءً على العلامات
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _suggest_broll(self, sentence: str) -> str:
        for key, prompt in self.KEYWORD_VISUAL_MAP.items():
            if re.search(r'\b' + re.escape(key) + r'\b', sentence, re.IGNORECASE):
                return prompt
        return self.DEFAULT_BROLL

    def generate_storyboard(self, raw_text: str, target_platform: str = "Shorts") -> dict:
        cleaned = self._clean_text(raw_text)
        sentences = self._split_into_sentences(cleaned)

        storyboard = []
        total_duration = 0.0

        for idx, sentence in enumerate(sentences, start=1):
            word_count = len(sentence.split())
            duration = round(max(2.0, word_count / self.words_per_second), 2)
            total_duration += duration

            b_roll = self._suggest_broll(sentence)

            storyboard.append({
                "scene_id": idx,
                "duration_seconds": duration,
                "voiceover_text": sentence,
                "subtitles": sentence.upper() if target_platform == "Shorts" else sentence,
                "b_roll_visual_prompt": b_roll,
                "transition": "Cut" if idx == 1 else "Cross Dissolve"
            })

        return {
            "metadata": {
                "generated_at": datetime.utcnow().isoformat() + "Z",
                "platform_target": target_platform,
                "total_scenes": len(storyboard),
                "estimated_total_duration_sec": round(total_duration, 2),
                "words_processed": len(cleaned.split())
            },
            "storyboard": storyboard
        }


def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي للتأكد من سلامة عمل المحرك"""
    print("=== STARTING SELF-TEST: AI Content-to-Video Engine ===")

    sample_article = (
        "Artificial Intelligence is revolutionizing video content creation. "
        "Businesses can now convert long blog posts into engaging short videos within minutes. "
        "Automated tools generate subtitles, voiceovers, and visual media seamlessly. "
        "This dramatically reduces production costs and increases social media engagement."
    )

    try:
        engine = ContentToVideoEngine()
        result = engine.generate_storyboard(sample_article, target_platform="Shorts/Reels")

        # التحقق من صحة المخرجات
        assert "metadata" in result, "Missing metadata in output"
        assert "storyboard" in result, "Missing storyboard in output"
        assert len(result["storyboard"]) == 4, f"Expected 4 scenes, got {len(result['storyboard'])}"
        assert result["metadata"]["words_processed"] > 0, "Failed to count words"

        print("[SUCCESS] Engine initialized correctly.")
        print(f"[SUCCESS] Processed {len(result['storyboard'])} scenes successfully.")
        print(f"[SUCCESS] Total Estimated Duration: {result['metadata']['estimated_total_duration_sec']}s")
        print("\nGenerated Storyboard Payload (JSON):")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print("\n=== SELF-TEST PASSED SUCCESSFULLY ===")
        return 0
    except Exception as e:
        print(f"[ERROR] Self-test failed: {str(e)}", file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(description="AI Content-to-Video Storyboard Generator MVP")
    parser.add_argument("--self-test", action="store_true", help="Run internal validation test suite")
    parser.add_argument("--text", type=str, help="Input text/article to convert into video storyboard")

    args = parser.parse_args()

    if args.self_test:
        sys.exit(run_self_test())

    if args.text:
        engine = ContentToVideoEngine()
        result = engine.generate_storyboard(args.text)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("Usage: python script.py --text 'Your article content here' or run with --self-test")


if __name__ == "__main__":
    main()
