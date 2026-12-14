#!/usr/bin/env python3
"""
AI Slop & Authenticity Risk Auditor (Micro-SaaS Core)
Analyzes video scripts and marketing copy to detect repetitive AI-generated patterns,
clichés, lexical uniformity, and engagement fatigue risks based on Gen-Z audience shifts.

Standard Library only: No external dependencies required.
"""

import sys
import re
import math
import json
import argparse
from collections import Counter
from statistics import mean, pstdev

# Known statistical markers of generic AI-generated copy ("AI Slop")
AI_CLICHE_PHRASES = [
    "delve into", "testament to", "tapestry of", "beacon of", "revolutionize",
    "game-changer", "dive deep", "in conclusion", "it is important to remember",
    "furthermore", "moreover", "navigating the", "unleash", "foster a",
    "ever-evolving", "at the forefront", "a plethora of", "shed light on",
    "harness the power", "vibrant landscape", "it's no secret that",
    "in today's fast-paced world", "a testament", "vital role"
]

AI_OVERUSED_WORDS = [
    "delve", "tapestry", "seamlessly", "crucial", "multifaceted", "pivotal",
    "groundbreaking", "paramount", "transformative", "meticulous", "elevate",
    "realm", "beacon", "catalyst", "holistic", "intertwined"
]

class ScriptAuditor:
    """Core analytical engine for measuring human authenticity and AI fatigue."""

    def __init__(self, text: str):
        self.raw_text = text.strip()
        self.clean_text = self._sanitize(self.raw_text)
        self.words = self._tokenize(self.clean_text)
        self.sentences = self._split_sentences(self.raw_text)

    @staticmethod
    def _sanitize(text: str) -> str:
        return re.sub(r'[\r\n\t]+', ' ', text)

    @staticmethod
    def _tokenize(text: str) -> list:
        return re.findall(r'\b[a-zA-Z0-9_\'-]+\b', text.lower())

    @staticmethod
    def _split_sentences(text: str) -> list:
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 3]

    def calculate_metrics(self) -> dict:
        total_words = len(self.words)
        if total_words == 0:
            return {"error": "Text is too short to analyze."}

        # 1. Cliche and Filler Detection
        lower_raw = self.raw_text.lower()
        phrase_hits = [p for p in AI_CLICHE_PHRASES if p in lower_raw]
        word_hits = [w for w in self.words if w in AI_OVERUSED_WORDS]
        cliche_count = len(phrase_hits) + len(word_hits)
        cliche_density = (cliche_count / total_words) * 100

        # 2. Burstiness / Sentence Length Variance (AI tends to have uniform sentence lengths)
        sentence_lengths = [len(self._tokenize(s)) for s in self.sentences]
        if len(sentence_lengths) > 1:
            avg_sent_len = mean(sentence_lengths)
            sent_std_dev = pstdev(sentence_lengths)
            # Burstiness ratio: higher variance implies natural human cadence
            burstiness = sent_std_dev / (avg_sent_len + 1e-5)
        else:
            avg_sent_len = float(total_words)
            sent_std_dev = 0.0
            burstiness = 0.5

        # 3. Lexical Diversity (Type-Token Ratio)
        unique_words = set(self.words)
        ttr = len(unique_words) / total_words

        # 4. Authenticity Scoring Model (0 - 100)
        # Deduct for clichés, penalize low sentence variation, reward high lexical diversity
        penalty_cliches = min(cliche_density * 18.0, 50.0)
        penalty_burstiness = max(0.0, (0.45 - burstiness) * 50.0) if burstiness < 0.45 else 0.0
        bonus_ttr = min(max((ttr - 0.4) * 40.0, 0.0), 20.0)

        raw_score = 100.0 - penalty_cliches - penalty_burstiness + bonus_ttr
        authenticity_score = round(max(5.0, min(98.0, raw_score)), 1)

        # Risk Classification
        if authenticity_score >= 80.0:
            risk_level = "LOW (High Human Engagement)"
        elif authenticity_score >= 55.0:
            risk_level = "MODERATE (AI-influenced, Polish Recommended)"
        else:
            risk_level = "HIGH (Generic AI Slop Risk - High Drop-off Rate)"

        return {
            "total_words": total_words,
            "total_sentences": len(self.sentences),
            "cliche_count": cliche_count,
            "cliche_phrases_found": phrase_hits,
            "overused_words_found": list(set(word_hits)),
            "lexical_diversity_ttr": round(ttr, 3),
            "sentence_length_variance": round(sent_std_dev, 2),
            "burstiness_index": round(burstiness, 3),
            "authenticity_score": authenticity_score,
            "audience_fatigue_risk": risk_level,
            "recommendations": self._generate_tips(authenticity_score, phrase_hits, burstiness)
        }

    @staticmethod
    def _generate_tips(score: float, phrases: list, burstiness: float) -> list:
        tips = []
        if phrases:
            tips.append(f"Remove robotic clichés: {', '.join(phrases[:3])}.")
        if burstiness < 0.4:
            tips.append("Vary your sentence structure: mix short punchy hooks with descriptive lines.")
        if score < 70:
            tips.append("Inject personal anecdotes, specific data points, or raw opinions to defeat the AI tone.")
        if not tips:
            tips.append("Script shows natural human cadence and distinct voice. Ready for recording.")
        return tips

def run_self_test() -> bool:
    """Executes a deterministic self-test verifying analysis logic without external I/O."""
    ai_script = (
        "In today's fast-paced world, it is important to remember that AI is a game-changer. "
        "Delve into the vibrant landscape of innovation as we revolutionize technology. "
        "This is a testament to progress and multifaceted solutions. In conclusion, unleash potential."
    )
    human_script = (
        "Look, most short-form video advice is complete garbage. "
        "I spent $4,200 testing vertical ads last month. You know what worked? "
        "Raw phone footage shot in my car. No fancy lighting, just ruthless clarity."
    )

    ai_audit = ScriptAuditor(ai_script).calculate_metrics()
    human_audit = ScriptAuditor(human_script).calculate_metrics()

    # Integrity assertions
    assert "authenticity_score" in ai_audit, "Missing score in AI audit"
    assert "authenticity_score" in human_audit, "Missing score in Human audit"
    assert ai_audit["authenticity_score"] < human_audit["authenticity_score"], (
        f"AI score ({ai_audit['authenticity_score']}) should be lower than human ({human_audit['authenticity_score']})"
    )
    assert len(ai_audit["cliche_phrases_found"]) >= 2, "Failed to capture expected AI clichés"
    assert human_audit["cliche_count"] == 0, "False positive detected on human script"

    print("[SELF-TEST] SUCCESS: Analytical engine passed all integrity checks.")
    print(f"[SELF-TEST] AI Slop Sample Score: {ai_audit['authenticity_score']}/100 -> {ai_audit['audience_fatigue_risk']}")
    print(f"[SELF-TEST] Human Sample Score : {human_audit['authenticity_score']}/100 -> {human_audit['audience_fatigue_risk']}")
    return True

def main():
    parser = argparse.ArgumentParser(description="Script Authenticity & AI Fatigue Auditor (Micro-SaaS Core)")
    parser.add_argument("--text", type=str, help="Raw script text to evaluate")
    parser.add_argument("--json", action="store_true", help="Output results in clean JSON format")
    parser.add_argument("--self-test", action="store_true", help="Run automated self-tests and validation")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    if not args.text:
        # Default fallback sample if no input provided
        sample = (
            "Delve into this game-changer tool that will revolutionize your workflow. "
            "It is a true testament to modern innovation."
        )
        print("No input provided. Auditing default sample text...\n")
        auditor = ScriptAuditor(sample)
    else:
        auditor = ScriptAuditor(args.text)

    results = auditor.calculate_metrics()

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("=" * 60)
        print("          AUDIENCE ENGAGEMENT & AI SLOP AUDIT REPORT          ")
        print("=" * 60)
        print(f"Human Authenticity Score : {results['authenticity_score']} / 100")
        print(f"Fatigue Risk Level       : {results['audience_fatigue_risk']}")
        print(f"Total Words Analyzed     : {results['total_words']}")
        print(f"Lexical Diversity (TTR)  : {results['lexical_diversity_ttr']}")
        print(f"Cadence Burstiness       : {results['burstiness_index']}")
        print(f"Flagged AI Markers       : {results['cliche_count']}")
        if results['cliche_phrases_found']:
            print(f" - Clichés Found         : {', '.join(results['cliche_phrases_found'])}")
        if results['overused_words_found']:
            print(f" - Overused AI Words     : {', '.join(results['overused_words_found'])}")
        print("\nActionable Recommendations:")
        for idx, tip in enumerate(results['recommendations'], 1):
            print(f"  {idx}. {tip}")
        print("=" * 60)

if __name__ == "__main__":
    main()
