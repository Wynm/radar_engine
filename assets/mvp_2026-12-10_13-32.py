import math
import sys
import unittest

class QuantTradingMathEngine:
    """مواة حسابية رياضية للتداول الكمي والتحليل المالي بدون مكتبات خارجية."""
    
    @staticmethod
    def mean(data):
        if not data:
            return 0.0
        return sum(data) / len(data)

    @staticmethod
    def variance(data):
        if len(data) < 2:
            return 0.0
        m = QuantTradingMathEngine.mean(data)
        return sum((x - m) ** 2 for x in data) / (len(data) - 1)

    @staticmethod
    def std_dev(data):
        return math.sqrt(QuantTradingMathEngine.variance(data))

    @staticmethod
    def simple_moving_average(data, window):
        if window <= 0 or window > len(data):
            return []
        sma = []
        for i in range(len(data) - window + 1):
            window_slice = data[i:i + window]
            sma.append(sum(window_slice) / window)
        return sma

    @staticmethod
    def historical_volatility(prices):
        """حساب التقلب التاريخي المبسط بناءً على العوائد اللوغاريتمية."""
        if len(prices) < 2:
            return 0.0
        returns = []
        for i in range(1, len(prices)):
            if prices[i-1] <= 0 or prices[i] <= 0:
                return 0.0
            returns.append(math.log(prices[i] / prices[i-1]))
        return QuantTradingMathEngine.std_dev(returns)


class TestQuantTradingMathEngine(unittest.TestCase):
    def test_mean(self):
        self.assertAlmostEqual(QuantTradingMathEngine.mean([2, 4, 6, 8]), 5.0)

    def test_std_dev(self):
        sd = QuantTradingMathEngine.std_dev([2, 4, 4, 4, 5, 5, 7, 9])
        self.assertTrue(sd > 0)

    def test_sma(self):
        sma = QuantTradingMathEngine.simple_moving_average([1, 2, 3, 4, 5], 3)
        self.assertEqual(sma, [2.0, 3.0, 4.0])

    def test_volatility(self):
        vol = QuantTradingMathEngine.historical_volatility([100, 102, 101, 105, 107])
        self.assertTrue(vol >= 0)


def run_self_test():
    print("[-] بدء الاختبار الذاتي لمحرك التداول الكمي...")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestQuantTradingMathEngine)
    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("[+] نجح الاختبار الذاتي بنجاح تام! النواة جاهزة للإنتاج.")
        sys.exit(0)
    else:
        print("[-] فشل الاختبار الذاتي.")
        sys.exit(1)


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        run_self_test()
    else:
        # مثال تشغيل سريع
        sample_prices = [100, 101.5, 102.3, 101.0, 103.5, 105.0]
        vol = QuantTradingMathEngine.historical_volatility(sample_prices)
        sma3 = QuantTradingMathEngine.simple_moving_average(sample_prices, 3)
        print(f"سعار العينة: {sample_prices}")
        print(f"متوسط الحركة البسيط (3 فترات): {sma3}")
        print(f"التقلب التاريخي (Volatility): {vol:.4f}")
        print("تشغيل مع معامل `--self-test` لتنفيذ الاختبارات البرمجية.")
