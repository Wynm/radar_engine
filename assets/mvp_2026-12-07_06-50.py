import sys
import json
import argparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

class GameAnythingEngine:
    """
    نواة محرك محاكاة وتطوير الألعاب التفاعلية المعتمدة على النصوص
    Text-to-Interactive Game Core Engine
    """

    @staticmethod
    def parse_text_to_game(text: str) -> dict:
        """تحويل النص التعليمي/التدريبي إلى هيكل لعبة تفاعلية وبناء سيناريوهات Decision-Nodes"""
        lines = [line.strip() for line in text.strip().split("\n") if line.strip()]
        title = lines[0] if lines else "Interactive Scenario"
        
        nodes = []
        current_node = None

        for line in lines[1:]:
            if line.startswith("# ") or line.startswith("Q:"):
                if current_node:
                    nodes.append(current_node)
                current_node = {
                    "id": f"node_{len(nodes) + 1}",
                    "prompt": line.lstrip("# Q:").strip(),
                    "options": []
                }
            elif line.startswith("- ") and current_node:
                parts = line[2:].split("|")
                opt_text = parts[0].strip()
                is_correct = parts[1].strip().lower() == "true" if len(parts) > 1 else False
                feedback = parts[2].strip() if len(parts) > 2 else ("إجابة صحيحة!" if is_correct else "حاول مرة أخرى.")
                
                current_node["options"].append({
                    "text": opt_text,
                    "correct": is_correct,
                    "feedback": feedback
                })

        if current_node:
            nodes.append(current_node)

        # حالة احتياطية للنصوص العادية التي لا تحتوي على تنسيق محدد
        if not nodes:
            nodes.append({
                "id": "node_1",
                "prompt": f"بناءً على النص المرفق: {text[:80]}...",
                "options": [
                    {"text": "فهمت المحتوى وأريد الاستمرار", "correct": True, "feedback": "ممتاز! تم الانتقال للمرحلة التالية."},
                    {"text": "أحتاج لمراجعة المحتوى مجدداً", "correct": False, "feedback": "يرجى إعادة قراءة النص."}
                ]
            })

        return {
            "title": title,
            "engine_version": "1.0-micro-saas",
            "total_nodes": len(nodes),
            "game_tree": nodes
        }


class MicroSaaSHandler(BaseHTTPRequestHandler):
    """خادم ويب خفيف لاستعراض وتحويل النصوص إلى ألعاب عبر API واجهة مستخدم"""

    def do_GET(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == "/":
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            html_page = """<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <title>Game-Anything Generator</title>
    <style>
        body { font-family: system-ui, sans-serif; background: #f4f6f8; padding: 20px; }
        .card { background: white; max-width: 650px; margin: 0 auto; padding: 25px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
        textarea { width: 100%; height: 140px; padding: 10px; margin: 10px 0; border: 1px solid #ccc; border-radius: 4px; }
        button { background: #2563eb; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; }
        button:hover { background: #1d4ed8; }
    </style>
</head>
<body>
    <div class="card">
        <h2>محول النصوص إلى ألعاب تفاعلية (Game-Anything Engine)</h2>
        <p>أدخل النص أو المنهج التدريبي لتحويله فوراً إلى محرك لعبة تفاعلية:</p>
        <form action="/generate" method="post">
            <textarea name="content" placeholder="عنوان الدورة التدريبية&#10;Q: ما هو الإجراء الصحيح عند اكتشاف ثغرة؟&#10;- الإبلاغ الفوري لفريق الأمن | true | ممتاز، هذا تصرف صحيح&#10;- تجاهل الأمر | false | خطأ، هذا يسبب خطر أمني"></textarea>
            <br>
            <button type="submit">توليد هيكل اللعبة (JSON Game)</button>
        </form>
    </div>
</body>
</html>"""
            self.wfile.write(html_page.encode('utf-8'))
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/generate":
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = parse_qs(post_data)
            raw_text = params.get('content', [''])[0]

            game_data = GameAnythingEngine.parse_text_to_game(raw_text)

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(game_data, ensure_ascii=False, indent=2).encode('utf-8'))


def run_self_test():
    """اختبار ذاتي شامل للتحقق من سلامة منطق المحرك ومخرجات البيانات"""
    print("==================================================")
    print("   تشغيل الاختبار الذاتي لمحرك Game-Anything      ")
    print("==================================================")

    sample_input = """اختبار الأمن السيبراني للشركات
Q: وصلك بريد إلكتروني مشبوه يحتوي على رابط، كيف تتصرف؟
- فتح الرابط لمعاينة المحتوى | false | خطأ! قد ينزل ملفات ضارة.
- إبلاغ قسم تقنية المعلومات فوراً | true | أحسنت! هذا يمنع الهجمات.
- إعادة توجيهه للزملاء | false | تجنب نشر الخطر."""

    game = GameAnythingEngine.parse_text_to_game(sample_input)

    # التحقق من دقة تحليل العناوين والعقد والتغذية الراجعة
    assert game["title"] == "اختبار الأمن السيبراني للشركات", "[فشل] لم يتم استخراج العنوان الصحيح"
    assert len(game["game_tree"]) == 1, "[فشل] عدد العقد غير صحيح"
    assert len(game["game_tree"][0]["options"]) == 3, "[فشل] خيارات الأسئلة غير مكتملة"
    assert game["game_tree"][0]["options"][1]["correct"] is True, "[فشل] الإجابة الصحيحة غير معرفة بنجاح"

    print("[SUCCESS] تم استخراج نص العنوان بنجاح.")
    print("[SUCCESS] تم بناء عقد Decision-Nodes والأجوبة والردود التفاعلية.")
    print("\nنموذج مخرجات اللعبة الناتجة (JSON Payload):")
    print(json.dumps(game, ensure_ascii=False, indent=2))
    print("\n==================================================")
    print(" RESULT: ALL TESTS PASSED SUCCESSFULLY (CODE 0)   ")
    print("==================================================")


def main():
    parser = argparse.ArgumentParser(description="HKUDS/Game-Anything Core SaaS Engine")
    parser.add_argument("--self-test", action="store_true", help="تشغيل الاختبار الذاتي والتحقق من صحة النظام")
    parser.add_argument("--port", type=int, default=8080, help="منفذ تشغيل خادم الويب (الافتراضي 8080)")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        sys.exit(0)

    server_address = ('', args.port)
    httpd = HTTPServer(server_address, MicroSaaSHandler)
    print(f"تم تشغيل خادم Game-Anything بنجاح على الرابط: http://localhost:{args.port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nتم إيقاف الخادم بنجاح.")


if __name__ == "__main__":
    main()
