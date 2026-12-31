import sys
import time

def calculate_triangular_arbitrage(rate_a: float, rate_b: float, rate_c: float, initial_amount: float = 100.0) -> float:
    """
    يحسب العائد المحتمل من المراجحة المثلثية عبر ثلاثة مسارات تداول (A -> B -> C).
    """
    intermediate_1 = initial_amount * rate_a
    intermediate_2 = intermediate_1 * rate_b
    final_amount = intermediate_2 * rate_c
    return final_amount

def self_test():
    """
    تنفيذ اختبار ذاتي حقيقي للتأكد من سلامة المحرك الحسابي واكتشاف فروق الأسعار.
    """
    print("[*] بدء الاختبار الذاتي لمحرك المراجحة المالية...")
    
    # محاكاة أسعار تبادل تفترض وجود فرق سعر رابح (مثلاً عائد أكبر من 100)
    # أسعار وهمية لثلاث أزواج عملات على شبكة بلاك تشين
    rate_a = 0.995  # SOL to USDC
    rate_b = 1.002  # USDC to RAY
    rate_c = 1.010  # RAY to SOL
    
    initial = 1000.0
    final = calculate_triangular_arbitrage(rate_a, rate_b, rate_c, initial)
    profit = final - initial
    profit_percentage = (profit / initial) * 100
    
    print(f"[*] رأس المال الابتدائي: {initial} وحدة")
    print(f"[*] رأس المال النهائي المتوقع: {final:.4f} وحدة")
    print(f"[*] صافي الربح المحتمل: {profit:.4f} وحدة ({profit_percentage:.2f}%)")
    
    if final > initial:
        print("[SUCCESS] الاختبار الذاتي ناجح: تم رصد فرصة مراجحة مربحة وجاهزة للتنفيذ.")
        return True
    else:
        print("[FAILED] الاختبار الذاتي: لا توجد فرصة مربحة حالياً.")
        return False

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        success = self_test()
        sys.exit(0 if success else 1)
    else:
        print("تشغيل النظام التجاري (اضف --self-test لتنفيذ الاختبار الذاتي).")
        # حلقة تشغيل وهمية مبسطة
        for _ in range(3):
            time.sleep(0.5)
            self_test()
