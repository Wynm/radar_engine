#!/usr/bin/env python3
"""
Crypto Grid Strategy Core & Simulator (Micro-SaaS Engine)
Standard Library Only - No External Dependencies Required.
"""

import sys
import json
import math
import argparse
from typing import List, Dict, Any

class GridTradingEngine:
    def __init__(self, lower_price: float, upper_price: float, grid_count: int, total_capital: float):
        if lower_price >= upper_price:
            raise ValueError("Lower price must be strictly less than upper price.")
        if grid_count < 2:
            raise ValueError("Grid count must be at least 2.")
        if total_capital <= 0:
            raise ValueError("Total capital must be greater than zero.")

        self.lower_price = lower_price
        self.upper_price = upper_price
        self.grid_count = grid_count
        self.total_capital = total_capital
        self.step_size = (upper_price - lower_price) / grid_count
        self.capital_per_grid = total_capital / grid_count
        self.levels = [lower_price + i * self.step_size for i in range(grid_count + 1)]

    def generate_grid_config(self) -> Dict[str, Any]:
        """Generates grid levels and expected profit margins per step."""
        avg_price = (self.lower_price + self.upper_price) / 2
        profit_per_step_pct = (self.step_size / avg_price) * 100
        
        return {
            "lower_price": self.lower_price,
            "upper_price": self.upper_price,
            "grid_count": self.grid_count,
            "step_size": round(self.step_size, 4),
            "capital_per_grid": round(self.capital_per_grid, 2),
            "est_profit_per_grid_pct": round(profit_per_step_pct, 2),
            "grid_levels": [round(lvl, 4) for lvl in self.levels]
        }

    def simulate_ticks(self, price_series: List[float]) -> Dict[str, Any]:
        """Simulates grid execution over a price history sequence."""
        position_units = 0.0
        cash_balance = self.total_capital
        executed_buys = 0
        executed_sells = 0
        grid_status = [False] * len(self.levels)  # True if bought at level

        initial_price = price_series[0] if price_series else self.lower_price
        
        for price in price_series:
            for idx, level in enumerate(self.levels):
                # Buy signal: price drops below or hits a grid level
                if price <= level and not grid_status[idx] and cash_balance >= self.capital_per_grid:
                    buy_units = self.capital_per_grid / level
                    position_units += buy_units
                    cash_balance -= self.capital_per_grid
                    grid_status[idx] = True
                    executed_buys += 1
                # Sell signal: price moves above higher grid level where position exists
                elif price > level and idx > 0 and grid_status[idx - 1]:
                    sell_units = self.capital_per_grid / self.levels[idx - 1]
                    if position_units >= sell_units:
                        position_units -= sell_units
                        cash_balance += sell_units * price
                        grid_status[idx - 1] = False
                        executed_sells += 1

        final_price = price_series[-1] if price_series else self.upper_price
        portfolio_value = cash_balance + (position_units * final_price)
        total_profit = portfolio_value - self.total_capital
        roi_pct = (total_profit / self.total_capital) * 100

        return {
            "initial_capital": self.total_capital,
            "final_portfolio_value": round(portfolio_value, 2),
            "cash_balance": round(cash_balance, 2),
            "asset_units_held": round(position_units, 6),
            "total_profit": round(total_profit, 2),
            "roi_percent": round(roi_pct, 2),
            "executed_buys": executed_buys,
            "executed_sells": executed_sells
        }

def run_self_test() -> bool:
    """Executes non-destructive self-test for engine validation."""
    print("[SELF-TEST] Initializing Crypto Grid Engine test...")
    try:
        lower, upper, count, capital = 50000.0, 60000.0, 10, 1000.0
        engine = GridTradingEngine(lower, upper, count, capital)
        config = engine.generate_grid_config()
        
        assert len(config["grid_levels"]) == 11, "Grid level count mismatch."
        assert config["step_size"] == 1000.0, "Step size calculation error."

        # Simulate price fluctuations (Buy low, Sell high within grid)
        ticks = [55000.0, 52000.0, 51000.0, 54000.0, 58000.0, 53000.0, 59000.0]
        result = engine.simulate_ticks(ticks)

        assert result["executed_buys"] > 0, "Engine failed to register buy orders."
        assert result["executed_sells"] > 0, "Engine failed to register sell orders."
        assert "roi_percent" in result, "ROI calculation missing."

        print(json.dumps({
            "status": "PASSED",
            "test_config": config,
            "simulation_result": result
        }, indent=2))
        print("\n[SELF-TEST] SUCCESS: Grid Trading Core validated successfully.")
        return True
    except Exception as e:
        print(f"\n[SELF-TEST] FAILED: {str(e)}", file=sys.stderr)
        return False

def main():
    parser = argparse.ArgumentParser(description="Crypto Grid Trading SaaS Engine")
    parser.add_argument("--lower", type=float, default=50000.0, help="Lower grid boundary price")
    parser.add_argument("--upper", type=float, default=60000.0, help="Upper grid boundary price")
    parser.add_argument("--grids", type=int, default=10, help="Number of grid intervals")
    parser.add_argument("--capital", type=float, default=1000.0, help="Total investment capital USD")
    parser.add_argument("--self-test", action="store_true", help="Run internal self-test suite")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    engine = GridTradingEngine(args.lower, args.upper, args.grids, args.capital)
    config = engine.generate_grid_config()
    print(json.dumps(config, indent=2))

if __name__ == "__main__":
    main()
