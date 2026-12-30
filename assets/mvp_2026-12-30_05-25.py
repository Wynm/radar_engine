import sys
import json
import urllib.request
import urllib.error
from html.parser import HTMLParser

class SimpleHTMLTextExtractor(HTMLParser):
    """مستخرج نصوص HTML خفيف جداً يعتمد على المكتبات القياسية فقط."""
    def __init__(self):
        super().__init__()
        self.text_chunks = []
        self.in_script = False

    def handle_starttag(self, tag, attrs):
        if tag in ['script', 'style']:
            self.in_script = True

    def handle_endtag(self, tag):
        if tag in ['script', 'style']:
            self.in_script = False

    def handle_data(self, data):
        if not self.in_script:
            cleaned = data.strip()
            if cleaned:
                self.text_chunks.append(cleaned)

    def get_text(self):
        return " ".join(self.text_chunks)

def crawl_target(url):
    """محاكاة لوظيفة متصفح وكلاء الذكاء الاصطناعي في جلب وتحليل محتوى الصفحات."""
    headers = {'User-Agent': 'StintBrowser-Agent-Simulator/1.0'}
    req = urllib.request.Request(url, headers=headers)
    
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            html_content = response.read().decode('utf-8', errors='ignore')
            parser = SimpleHTMLTextExtractor()
            parser.feed(html_content)
            extracted_text = parser.get_text()
            
            return {
                "status": "success",
                "url": url,
                "length": len(extracted_text),
                "snippet": extracted_text[:200] + ("..." if len(extracted_text) > 200 else "")
            }
    except urllib.error.URLError as e:
        return {
            "status": "error",
            "url": url,
            "reason": str(e.reason) if hasattr(e, 'reason') else str(e)
        }
    except Exception as e:
        return {
            "status": "error",
            "url": url,
            "reason": str(e)
        }

def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي للتحقق من سلامة وعمل النواة البرمجية دون الحاجة لتثبيت أي مكتبات خارجية."""
    print("[*] Starting StintBrowser Core Self-Test...")
    
    # اختبار استهداف موقع تجريبي محلي آمن أو موقع متاح عامة
    test_url = "https://www.example.com"
    result = crawl_target(test_url)
    
    print(f"[*] Crawl Result: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result["status"] == "success" and result["length"] > 0:
        print("[SUCCESS] Self-test passed successfully! The crawling core is fully operational.")
        sys.exit(0)
    else:
        print("[FAILURE] Self-test encountered an issue or network restriction.")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        print("Usage: python script.py --self-test")
