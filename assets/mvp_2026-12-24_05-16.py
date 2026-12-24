import sys
import json
import time

class MemoryWriterAgent:
    """
    نموذج أولي خفيف الوزن (MVP) لمحاكاة كتابة وتنظيم الذاكرة طويلة المدى لوكلاء الذكاء الاصطناعي.
    يعتمد بالكامل على مكتبات Python القياسية (Standard Library) بدون أي تبعيات خارجية.
    """
    def __init__(self):
        self.memory_store = []

    def process_and_store(self, raw_input: str) -> dict:
        """يقوم باستخراج، تنظيف، وهيكلة المعلومات المهمة من المدخلات الخام."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        # محاكاة التنظيف والاستخراج الذكي للمعلومات
        cleaned_memory = {
            "timestamp": timestamp,
            "raw_text": raw_input,
            "entities": [word for word in raw_input.split() if word.istitle()],
            "importance_score": len(raw_input) % 10 + 1
        }
        self.memory_store.append(cleaned_memory)
        return cleaned_memory

    def get_long_term_memory(self) -> list:
        return self.memory_store

def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي للتحقق من سلامة وعمل الأداة."""
    print("[*] بدء الاختبار الذاتي (Self-Test) لأداة Memory Writer...")
    agent = MemoryWriterAgent()
    
    test_inputs = [
        "User Ahmed prefers to receive notifications via Email about Python updates.",
        "Project Alpha deadline is scheduled for next Friday with High priority."
    ]
    
    for inp in test_inputs:
        res = agent.process_and_store(inp)
        print(f"[+] تمت معالجة الذاكرة بنجاح: {json.dumps(res, ensure_ascii=False)}")
        
    stored_memories = agent.get_long_term_memory()
    assert len(stored_memories) == 2, "فشل الاختبار: عدد الذكريات المخزنة غير مطابق!"
    print(f"[SUCCESS] اجتاز الكود الاختبار الذاتي بنجاح! إجمالي الذكريات المخزنة: {len(stored_memories)}")

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        run_self_test()
    else:
        print("تشغيل افتراضي: استخدم المعامل --self-test لتنفيذ الاختبار الذاتي.")
        agent = MemoryWriterAgent()
        agent.process_and_store("Customer Sarah likes fast shipping options.")
        print(json.dumps(agent.get_long_term_memory(), ensure_ascii=False, indent=2))
