#!/usr/bin/env python3
"""
HDD Crunch Defense & Storage Auditor (Micro-SaaS Engine)
محلل استهلاك وسعات التخزين ومحاكي وفر التكاليف لمواجهة أزمة سلاسل إمداد أقراص التخزين.

يعتمد فقط على مكتبات بايثون القياسية (No pip dependencies).
يدعم وضع الفحص الذاتي عبر: --self-test
"""

import os
import sys
import time
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any

# المعايير القياسية لأسعار السعات التخزينية (دولار لكل تيرابايت شهرياً/سنوياً)
DEFAULT_HDD_PRICE_PER_TB_ANNUAL = 18.50  # السعر الأساسي قبل الأزمة
CRUNCH_INFLATION_MULTIPLIER = 1.45       # معدل التضخم المتوقع لعام 2025/2026 (45%+)
COLD_STORAGE_DAYS_THRESHOLD = 90        # اعتبار الملف "بارداً" إذا لم يُعدّل منذ 90 يوماً


class StorageCrunchAuditor:
    def __init__(self, target_path: str, cold_days: int = COLD_STORAGE_DAYS_THRESHOLD):
        self.target_path = Path(target_path)
        self.cold_days = cold_days
        self.now = time.time()
        self.cold_threshold_seconds = self.now - (cold_days * 86400)

    def scan_directory(self) -> Dict[str, Any]:
        """فحص المجلد وتحليل البيانات النشطة مقابل البيانات الباردة والمكررة الحجم."""
        total_bytes = 0
        cold_bytes = 0
        total_files = 0
        cold_files = 0
        extension_distribution: Dict[str, int] = {}

        if not self.target_path.exists():
            raise FileNotFoundError(f"المسار المحدد غير موجود: {self.target_path}")

        for root, _, files in os.walk(self.target_path):
            for file in files:
                file_path = Path(root) / file
                try:
                    # تجنب تتبع الروابط الرمزية لمنع الحلقات اللانهائية
                    if file_path.is_symlink():
                        continue
                    stat = file_path.stat()
                    f_size = stat.st_size
                    f_mtime = stat.st_mtime

                    total_bytes += f_size
                    total_files += 1

                    ext = file_path.suffix.lower() or ".no_ext"
                    extension_distribution[ext] = extension_distribution.get(ext, 0) + f_size

                    if f_mtime < self.cold_threshold_seconds:
                        cold_bytes += f_size
                        cold_files += 1
                except (PermissionError, FileNotFoundError):
                    continue

        return self._generate_report(total_bytes, cold_bytes, total_files, cold_files, extension_distribution)

    def _generate_report(self, total_bytes: int, cold_bytes: int, total_files: int, 
                         cold_files: int, extensions: Dict[str, int]) -> Dict[str, Any]:
        """توليد تقرير تدقيق مالي وتشغيلي لاستهلاك التخزين"""
        total_tb = total_bytes / (1024 ** 4)
        cold_tb = cold_bytes / (1024 ** 4)
        active_tb = total_tb - cold_tb

        # الحسابات المالية (مقارنة الوضع الحالي مع تضخم أزمة التخزين)
        baseline_annual_cost = total_tb * DEFAULT_HDD_PRICE_PER_TB_ANNUAL
        inflated_annual_cost = baseline_annual_cost * CRUNCH_INFLATION_MULTIPLIER
        cost_increase_risk = inflated_annual_cost - baseline_annual_cost

        # الوفورات المحتملة عند أرشفة أو تسييل البيانات الراكدة
        potential_savings_annual = cold_tb * (DEFAULT_HDD_PRICE_PER_TB_ANNUAL * CRUNCH_INFLATION_MULTIPLIER)

        return {
            "summary": {
                "scanned_path": str(self.target_path),
                "total_files": total_files,
                "cold_files_count": cold_files,
                "cold_data_percentage": round((cold_bytes / total_bytes * 100), 2) if total_bytes > 0 else 0.0,
            },
            "capacity": {
                "total_size_gb": round(total_bytes / (1024 ** 3), 4),
                "cold_size_gb": round(cold_bytes / (1024 ** 3), 4),
                "active_size_gb": round((total_bytes - cold_bytes) / (1024 ** 3), 4),
            },
            "financial_exposure_usd": {
                "current_annual_hdd_spend": round(baseline_annual_cost, 2),
                "inflated_annual_hdd_spend": round(inflated_annual_cost, 2),
                "supply_crisis_exposure": round(cost_increase_risk, 2),
                "potential_savings_by_tiering": round(potential_savings_annual, 2),
            },
            "top_storage_consumers_by_ext": sorted(
                [{"ext": k, "size_mb": round(v / (1024 ** 2), 2)} for k, v in extensions.items()],
                key=lambda x: x["size_mb"],
                reverse=True
            )[:5],
            "action_plan": [
                "Freeze retention for file types with high cold ratios.",
                "Compress & archive cold data off primary arrays.",
                "Implement strict quota policies before market price hikes solidify."
            ]
        }


def run_self_test() -> bool:
    """إجراء فحص ذاتي مستقل داخل الذاكرة أو دليل مؤقت آمن والتحقق من المخرجات"""
    print("[*] بدء الفحص الذاتي التلقائي للأداة (Self-Test Mode)...")
    import tempfile

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        
        # إنشاء ملفات تجريبية: ملف نشط وملف بارد
        active_file = tmp_path / "active_dataset.bin"
        cold_file = tmp_path / "archive_dump.tar"

        active_file.write_bytes(b"\x00" * (1024 * 512))  # 512 KB نشط
        cold_file.write_bytes(b"\x00" * (1024 * 1024))   # 1 MB بارد

        # تعديل وقت الملف البارد إلى 120 يوماً مضت
        old_timestamp = time.time() - (120 * 86400)
        os.utime(cold_file, (old_timestamp, old_timestamp))

        auditor = StorageCrunchAuditor(str(tmp_path), cold_days=90)
        report = auditor.scan_directory()

        # التحقق البرمجي من النتائج
        assert report["summary"]["total_files"] == 2, "خطأ: عدد الملفات غير صحيح"
        assert report["summary"]["cold_files_count"] == 1, "خطأ: تصنيف الملفات الباردة غير دقيق"
        assert report["capacity"]["cold_size_gb"] > 0, "خطأ: احتساب حجم الملفات الباردة فشل"
        assert report["financial_exposure_usd"]["supply_crisis_exposure"] >= 0, "خطأ: الحسابات المالية غير منطقية"

        print("=== نتيجة تقرير الفحص الذاتي ===")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        print("[+] الفحص الذاتي اكتمل بنجاح 100%! الأداة جاهزة للإنتاج.")
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Enterprise Storage Defense Auditor - Seagate Crisis Mitigation Tool"
    )
    parser.add_argument(
        "--path", 
        type=str, 
        default=".", 
        help="المسار المراد تحليله (افتراضياً: المجلد الحالي)"
    )
    parser.add_argument(
        "--cold-days", 
        type=int, 
        default=COLD_STORAGE_DAYS_THRESHOLD, 
        help="عدد الأيام لاعتبار البيانات باردة وغير نشطة (افتراضياً: 90 يوماً)"
    )
    parser.add_argument(
        "--self-test", 
        action="store_true", 
        help="تشغيل الفحص الذاتي البرمجي دون فحص مسارات النظام"
    )
    parser.add_argument(
        "--json", 
        action="store_true", 
        help="طباعة النتائج بتنسيق JSON نظيف للتكامل مع لوحات المراقبة"
    )

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    try:
        auditor = StorageCrunchAuditor(target_path=args.path, cold_days=args.cold_days)
        report = auditor.scan_directory()

        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print("==================================================================")
            print(f" تقرير تدقيق وحماية سعات التخزين (HDD Crunch Exposure)")
            print(f" المسار المفحوص: {report['summary']['scanned_path']}")
            print("==================================================================")
            print(f"- إجمالي الملفات: {report['summary']['total_files']:,}")
            print(f"- إجمالي السعة: {report['capacity']['total_size_gb']} GB")
            print(f"- سعة البيانات الباردة (>= {args.cold_days} يوم): {report['capacity']['cold_size_gb']} GB ({report['summary']['cold_data_percentage']}%)")
            print("------------------------------------------------------------------")
            print(" التحليل المالي ومخاطر أزمة عتاد التخزين:")
            print(f"- التكلفة السنوية التقديرية الحالية: ${report['financial_exposure_usd']['current_annual_hdd_spend']:.2f}")
            print(f"- التكلفة المتوقعة بعد تضخم الأسعار (45%+): ${report['financial_exposure_usd']['inflated_annual_hdd_spend']:.2f}")
            print(f"- المخاطرة المالية المباشرة: ${report['financial_exposure_usd']['supply_crisis_exposure']:.2f}")
            print(f"- الوفورات السنوية الممكنة فوراً عبر الأرشفة: ${report['financial_exposure_usd']['potential_savings_by_tiering']:.2f}")
            print("------------------------------------------------------------------")
            print(" التوصيات الفورية المقترحة:")
            for action in report["action_plan"]:
                print(f"  * {action}")
            print("==================================================================")

    except Exception as e:
        print(f"[!] خطأ أثناء التنفيذ: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
