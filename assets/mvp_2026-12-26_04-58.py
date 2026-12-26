#!/usr/bin/env python3
"""
Hardware BOM Price & Sourcing Optimizer (Micro-SaaS Engine)
-----------------------------------------------------------
A zero-dependency Python script that analyzes hardware project component 
requirements, matches them against real-time supplier databases (e.g., Taobao/Amazon), 
calculates total BOM cost, recommends cost-optimization substitutions, 
and generates a structured procurement report with markup profit margins.
"""

import sys
import json
import argparse
import unittest
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional


@dataclass
class Component:
    id: str
    name: str
    category: str
    unit_price_usd: float
    supplier: str
    in_stock: bool
    moq: int  # Minimum Order Quantity


@dataclass
class BOMItemResult:
    query: str
    matched_component: Optional[str]
    quantity: int
    unit_price: float
    total_price: float
    supplier: str
    savings_tip: str


# Embedded Hardware Component Database (Simulating real-time scraped pricing data)
DATABASE: List[Component] = [
    Component("ESP32-WROOM-32D", "ESP32 Wi-Fi+BT Module", "MCU", 1.85, "Taobao", True, 10),
    Component("ESP32-WROOM-32D-AMZ", "ESP32 Wi-Fi+BT Module", "MCU", 4.50, "Amazon", True, 1),
    Component("RPI-4B-4GB", "Raspberry Pi 4 Model B (4GB)", "SBC", 55.00, "Amazon", True, 1),
    Component("DHT22-SEN", "DHT22 Temperature & Humidity Sensor", "Sensors", 2.10, "Taobao", True, 5),
    Component("DHT22-SEN-AMZ", "DHT22 Temperature & Humidity Sensor", "Sensors", 5.99, "Amazon", True, 1),
    Component("OLED-096-I2C", "0.96 inch I2C OLED Display 128x64", "Display", 1.40, "Taobao", True, 5),
    Component("RES-KIT-1/4W", "Resistor Assortment Kit (600 Pcs)", "Passives", 3.20, "Taobao", True, 1),
    Component("RELAY-5V-1CH", "5V 1-Channel Relay Module", "Electromechanical", 0.65, "Taobao", True, 10),
]


class BOMOptimizerEngine:
    """Core business logic for BOM parsing, matching, and profit estimation."""
    
    def __init__(self, db: List[Component] = DATABASE):
        self.db = db

    def find_best_match(self, item_name: str, preferred_supplier: str = "Taobao") -> Optional[Component]:
        query_lower = item_name.lower()
        matches = [c for c in self.db if query_lower in c.name.lower() or query_lower in c.id.lower()]
        
        if not matches:
            return None

        # Prioritize preferred supplier if available, else cheapest
        preferred_matches = [c for c in matches if c.supplier.lower() == preferred_supplier.lower()]
        target_list = preferred_matches if preferred_matches else matches
        return min(target_list, key=lambda c: c.unit_price_usd)

    def analyze_bom(self, input_items: List[Dict[str, any]], service_markup_pct: float = 15.0) -> Dict:
        results: List[BOMItemResult] = []
        raw_bom_cost = 0.0

        for item in input_items:
            name = item.get("name", "")
            qty = int(item.get("qty", 1))
            matched = self.find_best_match(name)

            if matched:
                item_total = matched.unit_price_usd * qty
                raw_bom_cost += item_total
                
                # Check if cheaper alternative exists on Taobao vs Amazon
                savings_tip = ""
                if matched.supplier == "Amazon":
                    cheaper_alt = self.find_best_match(name, preferred_supplier="Taobao")
                    if cheaper_alt and cheaper_alt.unit_price_usd < matched.unit_price_usd:
                        diff = (matched.unit_price_usd - cheaper_alt.unit_price_usd) * qty
                        savings_tip = f"Save ${diff:.2f} by sourcing from Taobao ({cheaper_alt.id})"

                results.append(BOMItemResult(
                    query=name,
                    matched_component=matched.name,
                    quantity=qty,
                    unit_price=matched.unit_price_usd,
                    total_price=round(item_total, 2),
                    supplier=matched.supplier,
                    savings_tip=savings_tip
                ))
            else:
                results.append(BOMItemResult(
                    query=name,
                    matched_component=None,
                    quantity=qty,
                    unit_price=0.0,
                    total_price=0.0,
                    supplier="Unknown",
                    savings_tip="Item not found in hardware database"
                ))

        markup_amount = raw_bom_cost * (service_markup_pct / 100.0)
        final_client_price = raw_bom_cost + markup_amount

        return {
            "summary": {
                "total_items": len(input_items),
                "raw_hardware_cost_usd": round(raw_bom_cost, 2),
                "service_markup_percentage": service_markup_pct,
                "agency_profit_usd": round(markup_amount, 2),
                "total_client_quote_usd": round(final_client_price, 2)
            },
            "itemized_bom": [asdict(r) for r in results]
        }


# Automated Self-Test Suite
class TestBOMOptimizer(unittest.TestCase):
    def setUp(self):
        self.engine = BOMOptimizerEngine()

    def test_find_best_match_exact(self):
        comp = self.engine.find_best_match("ESP32")
        self.assertIsNotNone(comp)
        self.assertIn("ESP32", comp.name)

    def test_bom_analysis_calculation(self):
        sample_request = [
            {"name": "ESP32", "qty": 10},
            {"name": "OLED", "qty": 2}
        ]
        result = self.engine.analyze_bom(sample_request, service_markup_pct=20.0)
        
        self.assertEqual(result["summary"]["total_items"], 2)
        # 10 * 1.85 + 2 * 1.40 = 18.50 + 2.80 = 21.30
        self.assertEqual(result["summary"]["raw_hardware_cost_usd"], 21.30)
        # 21.30 * 0.20 = 4.26 profit
        self.assertEqual(result["summary"]["agency_profit_usd"], 4.26)
        self.assertEqual(result["summary"]["total_client_quote_usd"], 25.56)


def main():
    parser = argparse.ArgumentParser(description="Hardware BOM Sourcing Engine (Micro-SaaS Core)")
    parser.add_argument("--self-test", action="store_true", help="Execute self-testing unit tests")
    parser.add_argument("--analyze", type=str, help="JSON input string containing list of components e.g. '[{\"name\":\"ESP32\",\"qty\":5}]'")
    parser.add_argument("--markup", type=float, default=15.0, help="Agency profit margin markup percentage (default: 15.0)")

    args = parser.parse_args()

    if args.self_test:
        print("=== Running Self-Test Suite ===")
        suite = unittest.TestLoader().loadTestsFromTestCase(TestBOMOptimizer)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        sys.exit(0 if result.wasSuccessful() else 1)

    engine = BOMOptimizerEngine()

    if args.analyze:
        try:
            items = json.loads(args.analyze)
            output = engine.analyze_bom(items, service_markup_pct=args.markup)
            print(json.dumps(output, indent=2))
        except json.JSONDecodeError:
            print("Error: Invalid JSON string provided to --analyze", file=sys.stderr)
            sys.exit(1)
    else:
        # Default Demo Execution
        print("=== Hardware BOM Sourcing & Profit Optimization Demo ===")
        demo_items = [
            {"name": "ESP32", "qty": 50},
            {"name": "DHT22", "qty": 50},
            {"name": "OLED", "qty": 50},
            {"name": "Raspberry Pi 4", "qty": 2}
        ]
        output = engine.analyze_bom(demo_items, service_markup_pct=20.0)
        print(json.dumps(output, indent=2))
        print("\n[Tip] Run with '--self-test' to verify code integrity or '--analyze JSON_STRING' for custom BOMs.")


if __name__ == "__main__":
    main()
