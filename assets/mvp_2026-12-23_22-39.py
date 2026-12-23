#!/usr/bin/env python3
"""
HN AI Sentiment & Trend Tracker (Micro-SaaS Engine)
Pure Python script using ONLY standard library modules.
"""

import argparse
import json
import re
import sys
import urllib.request
from datetime import datetime

# Lexicon for simple sentiment evaluation
POSITIVE_WORDS = {'great', 'awesome', 'good', 'fast', 'cheap', 'better', 'amazing', 'love', 'impressive', 'promising', 'superior', 'breakthrough', 'efficient', 'powerful'}
NEGATIVE_WORDS = {'bad', 'slow', 'expensive', 'overrated', 'buggy', 'fail', 'worst', 'censored', 'hype', 'broken', 'disappointing', 'terrible', 'costly', 'laggy'}

# AI Labs and Models tracking keywords
AI_LABS = {
    'OpenAI': [r'\bopenai\b', r'\bgpt-?4\b', r'\bchatgpt\b', r'\bo1\b', r'\bo3\b'],
    'Anthropic': [r'\banthropic\b', r'\bclaude\b'],
    'DeepSeek': [r'\bdeepseek\b', r'\br1\b', r'\bv3\b'],
    'Google/Gemini': [r'\bgemini\b', r'\bgoogle ai\b'],
    'Meta/Llama': [r'\bllama\b', r'\bmeta ai\b']
}

def fetch_json(url, timeout=5):
    """Fetch JSON payload using standard urllib."""
    req = urllib.request.Request(url, headers={'User-Agent': 'HNAISentimentTracker/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode('utf-8'))

def analyze_sentiment(text):
    """Calculates positive and negative sentiment scores from text."""
    if not text:
        return 0, 0, 'NEUTRAL'
    words = re.findall(r'\b\w+\b', text.lower())
    pos_score = sum(1 for w in words if w in POSITIVE_WORDS)
    neg_score = sum(1 for w in words if w in NEGATIVE_WORDS)
    
    net_score = pos_score - neg_score
    sentiment = 'NEUTRAL'
    if net_score > 0:
        sentiment = 'POSITIVE'
    elif net_score < 0:
        sentiment = 'NEGATIVE'
        
    return pos_score, neg_score, sentiment

def detect_labs(text):
    """Detects which AI labs/models are mentioned in the text."""
    detected = []
    for lab, patterns in AI_LABS.items():
        for pat in patterns:
            if re.search(pat, text, re.IGNORECASE):
                detected.append(lab)
                break
    return detected

def run_tracker(limit=15):
    """Fetches top Hacker News stories and performs AI sentiment analysis."""
    print(f"[*] Fetching top {limit} stories from Hacker News API...")
    try:
        top_ids = fetch_json("https://hacker-news.firebaseio.com/v0/topstories.json")[:limit]
    except Exception as e:
        print(f"[!] Error connecting to HN API: {e}")
        return {}, 0

    results = {lab: {'mentions': 0, 'pos': 0, 'neg': 0} for lab in AI_LABS}
    matched_stories = 0

    for item_id in top_ids:
        try:
            item = fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json")
            title = item.get('title', '')
            labs = detect_labs(title)
            if labs:
                matched_stories += 1
                pos, neg, _ = analyze_sentiment(title)
                for lab in labs:
                    results[lab]['mentions'] += 1
                    results[lab]['pos'] += pos
                    results[lab]['neg'] += neg
        except Exception:
            continue

    return results, matched_stories

def self_test():
    """Runs isolated unit and API integration self-tests."""
    print("[*] Starting Self-Test...")
    
    # Test 1: Pattern & Sentiment Engine Test
    sample_text = "DeepSeek R1 is fast and amazing, but GPT-4 is expensive and slow."
    pos, neg, sentiment = analyze_sentiment(sample_text)
    detected = detect_labs(sample_text)
    
    assert 'DeepSeek' in detected, "Self-Test Failed: Entity detection (DeepSeek)"
    assert 'OpenAI' in detected, "Self-Test Failed: Entity detection (OpenAI)"
    assert pos >= 2, "Self-Test Failed: Positive score calculation"
    assert neg >= 2, "Self-Test Failed: Negative score calculation"
    
    # Test 2: Basic API Connectivity
    api_status = False
    try:
        data = fetch_json("https://hacker-news.firebaseio.com/v0/maxitem.json", timeout=3)
        if isinstance(data, int):
            api_status = True
    except Exception as e:
        print(f"[!] Live API check skipped/failed: {e}")

    print("--- Self-Test Diagnostics ---")
    print(f"Sample Input    : '{sample_text}'")
    print(f"Detected Entities: {detected}")
    print(f"Sentiment Score  : Positives={pos}, Negatives={neg} -> Overall={sentiment}")
    print(f"HN API Status    : {'REACHABLE' if api_status else 'UNREACHABLE'}")
    print("[SELF-TEST PASSED] All core logic verified successfully.")

def main():
    parser = argparse.ArgumentParser(description="HN AI Sentiment & Trend Tracker MVP")
    parser.add_argument("--self-test", action="store_true", help="Execute self-test logic and exit")
    parser.add_argument("--limit", type=int, default=20, help="Number of HN top stories to scan")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        sys.exit(0)

    print("=========================================")
    print("      HN AI LABS SENTIMENT TRACKER       ")
    print("=========================================")
    results, total_matched = run_tracker(limit=args.limit)

    print(f"\nReport Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total AI-related Stories Found: {total_matched}\n")
    print(f"{'AI Lab / Entity':<18} | {'Mentions':<10} | {'Net Sentiment Score':<20}")
    print("-" * 55)
    
    for lab, stats in results.items():
        net_score = stats['pos'] - stats['neg']
        print(f"{lab:<18} | {stats['mentions']:<10} | {net_score:+d}")

if __name__ == '__main__':
    main()
