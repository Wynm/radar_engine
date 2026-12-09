import sys
import argparse
import json

class MarketArbitrageEngine:
    """
    نواة محرك تحليلي لحساب الفروق السعرية (Arbitrage) وعائد الاستثمار للتصنيع (Crafting ROI)
    يعتمد كلياً على المكتبات القياسية لـ Python.
    """
    def __init__(self, market_tax=0.065, setup_fee=0.025):
        self.market_tax = market_tax
        self.setup_fee = setup_fee
        self.total_fee_rate = market_tax + setup_fee

    def calculate_arbitrage(self, buy_price: float, sell_price: float, quantity: int = 1) -> dict:
        """حساب صافي الربح وعائد الاستثمار بين مدينتين بعد خصم الضرائب"""
        if buy_price <= 0 or sell_price <= 0 or quantity <= 0:
            return {"viable": False, "net_profit": 0.0, "roi_percent": 0.0}

        total_cost = buy_price * quantity
        gross_revenue = sell_price * quantity
        net_revenue = gross_revenue * (1.0 - self.total_fee_rate)
        net_profit = net_revenue - total_cost
        roi = (net_profit / total_cost) * 100.0 if total_cost > 0 else 0.0

        return {
            "viable": net_profit > 0,
            "total_cost": round(total_cost, 2),
            "net_revenue": round(net_revenue, 2),
            "net_profit": round(net_profit, 2),
            "roi_percent": round(roi, 2)
        }

    def calculate_crafting_roi(self, ingredient_costs: list, sell_price: float, rrr: float = 0.152) -> dict:
        """
        حساب عائد تصنيع المواد مع اعتبار نسبة استعادة الموارد (Resource Return Rate - RRR)
        """
        raw_cost = sum(ingredient_costs)
        effective_cost = raw_cost * (1.0 - rrr)
        net_revenue = sell_price * (1.0 - self.total_fee_rate)
        net_profit = net_revenue - effective_cost
        roi = (net_profit / effective_cost) * 100.0 if effective_cost > 0 else 0.0

        return {
            "viable": net_profit > 0,
            "raw_cost": round(raw_cost, 2),
            "effective_cost": round(effective_cost, 2),
            "net_profit": round(net_profit, 2),
            "roi_percent": round(roi, 2)
        }

def run_self_test() -> bool:
    """تنفيذ اختبار ذاتي تلقائي للتحقق من صحة العمليات الحسابية"""
    print("=== [SELF-TEST MODE] Running engine sanity checks ===")
    engine = MarketArbitrageEngine(market_tax=0.065, setup_fee=0.025)

    # Test 1: Profitable Arbitrage
    # Buy at 100, Sell at 150. Tax+Fee = 9%. Revenue = 150 * 0.91 = 136.5. Profit = 36.5. ROI = 36.5%
    res1 = engine.calculate_arbitrage(buy_price=100, sell_price=150, quantity=1)
    assert res1["viable"] == True, "Self-Test Failed: Opportunity should be profitable"
    assert res1["net_profit"] == 36.5, f"Self-Test Failed: Expected 36.5, got {res1['net_profit']}"

    # Test 2: Unprofitable Arbitrage
    res2 = engine.calculate_arbitrage(buy_price=100, sell_price=105, quantity=1)
    assert res2["viable"] == False, "Self-Test Failed: Opportunity should be unprofitable"

    # Test 3: Crafting ROI with RRR
    # Ingredients: 200, RRR: 15%. Eff cost = 170. Sell = 250. Net Rev = 227.5. Profit = 57.5
    res3 = engine.calculate_crafting_roi(ingredient_costs=[100, 100], sell_price=250, rrr=0.15)
    assert res3["viable"] == True, "Self-Test Failed: Crafting should be profitable"
    assert res3["effective_cost"] == 170.0, f"Self-Test Failed: Expected 170.0, got {res3['effective_cost']}"

    print("OK: All calculations validated successfully.")
    print("STATUS: SELF_TEST_PASSED")
    return True

def main():
    parser = argparse.ArgumentParser(description="TallyForge Data & Arbitrage Engine Core")
    parser.add_argument("--self-test", action="store_true", help="Run internal validation test suite")
    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    # التشغيل التوضيحي القياسي
    print("=== TallyForge Business Intelligence Engine ===")
    engine = MarketArbitrageEngine()
    
    sample_deal = engine.calculate_arbitrage(buy_price=45000, sell_price=62000, quantity=5)
    print("\n[Sample Market Deal Analysis]")
    print(json.dumps(sample_deal, indent=2))

if __name__ == "__main__":
    main()
