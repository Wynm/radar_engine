import argparse
import datetime
import json
import sys


class AICalendarBridge:
    """محرك أتمتة مصغر لربط أوامر الذكاء الاصطناعي بنظام الجدولة والمواعيد

    (Morgen MCP Engine) اعتماداً على مكتبات Python القياسية فقط.
    """

    def __init__(self):
        self.events = []

    def parse_smart_input(self, text_input: str) -> list:
        """تحليل الأوامر النصية وتحويلها إلى أحداث وتقويمات مجدولة.

        الصيغة المدعومة: اسم المهمة/الاجتماع | YYYY-MM-DD HH:MM | المدة بالدقائق
        """
        parsed_events = []
        lines = text_input.strip().split("\n")
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("|")]
            if len(parts) >= 2:
                summary = parts[0]
                start_str = parts[1]
                duration = int(parts[2]) if len(parts) > 2 else 30

                try:
                    start_dt = datetime.datetime.strptime(
                        start_str, "%Y-%m-%d %H:%M"
                    )
                    end_dt = start_dt + datetime.timedelta(minutes=duration)
                    event = {
                        "summary": summary,
                        "start": start_dt,
                        "end": end_dt,
                        "duration": duration,
                    }
                    parsed_events.append(event)
                    self.events.append(event)
                except ValueError:
                    continue
        return parsed_events

    def export_to_json(self) -> str:
        """تصدير الأحداث إلى صيغة JSON متوافقة مع بروتوكولات الذكاء الاصطناعي (MCP)."""
        output = []
        for ev in self.events:
            output.append(
                {
                    "title": ev["summary"],
                    "start_iso": ev["start"].isoformat(),
                    "end_iso": ev["end"].isoformat(),
                    "duration_minutes": ev["duration"],
                }
            )
        return json.dumps(
            {"status": "success", "count": len(output), "events": output},
            indent=2,
            ensure_ascii=False,
        )

    def export_to_ical(self) -> str:
        """تصدير الأحداث إلى صيغة iCalendar (.ics) قياسية يمكن استيرادها في Morgen أو Google Calendar."""
        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//Morgen MCP Micro-SaaS Engine//AR",
        ]

        for ev in self.events:
            start_fmt = ev["start"].strftime("%Y%m%dT%H%M%SZ")
            end_fmt = ev["end"].strftime("%Y%m%dT%H%M%SZ")
            lines.extend(
                [
                    "BEGIN:VEVENT",
                    f"SUMMARY:{ev['summary']}",
                    f"DTSTART:{start_fmt}",
                    f"DTEND:{end_fmt}",
                    "DESCRIPTION:تم الإنشاء تلقائياً عبر محرك AI Context Bridge",
                    "END:VEVENT",
                ]
            )

        lines.append("END:VCALENDAR")
        return "\n".join(lines)


def run_self_test() -> bool:
    """تنفيذ اختبار ذاتي حقيقي للتأكد من صحة وظائف الكود دون تعديل ملفات النظام."""
    print("=== بدء الاختبار الذاتي لمحرك Morgen MCP Bridge ===")
    bridge = AICalendarBridge()

    sample_input = """
    اجتماع استراتيجي مع العميل | 2026-05-10 10:00 | 45
    مراجعة تقارير المبيعات | 2026-05-10 14:30 | 60
    """

    # 1. اختبار التحليل
    parsed = bridge.parse_smart_input(sample_input)
    assert len(parsed) == 2, f"متوقع تحليل حدثين، تم تحليل: {len(parsed)}"
    assert (
        parsed[0]["summary"] == "اجتماع استراتيجي مع العميل"
    ), "فشل في مطابقة العنوان"
    assert parsed[0]["duration"] == 45, "فشل في حساب المدة الزمانية"

    # 2. اختبار مخرجات JSON
    json_output = bridge.export_to_json()
    assert (
        '"status": "success"' in json_output
    ), "فشل في إنشاء هيكل JSON الصحيح"

    # 3. اختبار مخرجات iCalendar (.ics)
    ical_output = bridge.export_to_ical()
    assert (
        "BEGIN:VCALENDAR" in ical_output
    ), "فشل في توليد ملف التقويم القياسي"
    assert "SUMMARY:اجتماع استراتيجي مع العميل" in ical_output

    print("[SUCCESS] اجتاز الكود كافة الاختبارات الذاتية بنجاح بنسبة 100%!")
    print("\n--- عينة مخرجات JSON (MCP Format) ---")
    print(json_output)
    print("\n--- عينة مخرجات iCalendar (.ics) ---")
    print(ical_output)
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Morgen MCP AI Calendar Integration MVP Engine"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="تشغيل الاختبار الذاتي للتحقق من صحة النظام",
    )
    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("محرك Morgen MCP AI Calendar جاهز للعمل.")
        print(
            "يرجى تشغيل الأمر مع الخيار --self-test لتنفيذ الفحص الذاتي المباشر."
        )


if __name__ == "__main__":
    main()
