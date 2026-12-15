import argparse
import json
import re
import sys


class PaperEvaluatorEngine:
    """المحرك الأساسي لتقييم الأوراق العلمية وحساب احتمالية القبول (Micro-SaaS Core)."""

    REQUIRED_SECTIONS = [
        "abstract",
        "introduction",
        "methodology",
        "results",
        "conclusion",
        "references",
    ]
    ACADEMIC_KEYWORDS = [
        "proposed",
        "novel",
        "state-of-the-art",
        "baseline",
        "evaluation",
        "framework",
        "performance",
        "ablation",
        "empirical",
        "dataset",
    ]

    def __init__(self, text: str):
        self.text = text
        self.words = re.findall(r"\b\w+\b", text.lower())

    def analyze(self) -> dict:
        word_count = len(self.words)
        unique_words = len(set(self.words))
        vocab_richness = round(
            (unique_words / word_count) if word_count > 0 else 0, 2
        )

        text_lower = self.text.lower()
        found_sections = [
            sec for sec in self.REQUIRED_SECTIONS if sec in text_lower
        ]
        missing_sections = [
            sec for sec in self.REQUIRED_SECTIONS if sec not in text_lower
        ]

        kw_hits = sum(1 for w in self.words if w in self.ACADEMIC_KEYWORDS)
        kw_density = round(
            (kw_hits / word_count * 100) if word_count > 0 else 0, 2
        )

        # حساب النقاط (Score Calculation out of 100)
        score = 0

        # 1. اكتمال الهيكلية (حتى 40 نقطة)
        score += int((len(found_sections) / len(self.REQUIRED_SECTIONS)) * 40)

        # 2. طول النص المقبول (حتى 20 نقطة)
        if word_count >= 100:
            score += 20
        elif word_count > 30:
            score += 10

        # 3. غناء المفردات (حتى 20 نقطة)
        if vocab_richness >= 0.4:
            score += 20
        elif vocab_richness >= 0.25:
            score += 10

        # 4. كثافة المصطلحات الأكاديمية (حتى 20 نقطة)
        if kw_density >= 1.5:
            score += 20
        elif kw_density >= 0.5:
            score += 10

        acceptance_prob = min(95.0, round(score * 0.95, 1))

        return {
            "metrics": {
                "word_count": word_count,
                "vocabulary_richness": vocab_richness,
                "academic_keyword_density_pct": kw_density,
            },
            "structure_analysis": {
                "sections_found": found_sections,
                "missing_sections": missing_sections,
            },
            "evaluation": {
                "score_out_of_100": score,
                "acceptance_probability_pct": acceptance_prob,
                "status": (
                    "High Chance of Acceptance"
                    if score >= 75
                    else (
                        "Moderate Chance - Needs Revision"
                        if score >= 50
                        else "High Risk of Rejection"
                    )
                ),
            },
        }


def run_self_test():
    """تنفيذ اختبار ذاتي تلقائي للتحقق من سلامة المحرك."""
    mock_paper = """
    Abstract
    This paper presents a novel framework for automated paper evaluation. Our proposed baseline achieves state-of-the-art performance.
    Introduction
    In recent years, evaluation models have evolved. We introduce an empirical dataset for benchmarking.
    Methodology
    Our method utilizes statistical metrics and natural language processing.
    Results
    Experimental evaluation demonstrates superior performance compared to baseline models. Ablation study confirms framework validity.
    Conclusion
    We successfully demonstrated the efficiency of our proposed approach.
    References
    1. Author et al., 2024. Academic Journal of AI.
    """

    evaluator = PaperEvaluatorEngine(mock_paper)
    result = evaluator.analyze()

    assert (
        result["evaluation"]["score_out_of_100"] > 60
    ), "Test Failed: Score calculation lower than expected."
    assert (
        len(result["structure_analysis"]["missing_sections"]) == 0
    ), "Test Failed: Structure detection error."
    assert (
        result["evaluation"]["acceptance_probability_pct"] > 50.0
    ), "Test Failed: Probability calculation error."

    print("=== P-ACCEPT SELF-TEST RESULT ===")
    print(json.dumps(result, indent=2))
    print("\n[PASSED] Self-test executed successfully. All assertions met.")


def main():
    parser = argparse.ArgumentParser(
        description="P-Accept Paper Scoring Engine (Micro-SaaS Core)"
    )
    parser.add_argument(
        "--self-test", action="store_true", help="Run self test logic"
    )
    parser.add_argument(
        "--text", type=str, help="Direct paper text input to evaluate"
    )

    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        sys.exit(0)

    if args.text:
        evaluator = PaperEvaluatorEngine(args.text)
        print(json.dumps(evaluator.analyze(), indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
