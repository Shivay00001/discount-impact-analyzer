#!/usr/bin/env python3
"""Sim tests for Discount Impact Analyzer (no server, no LLM).

Run: python3 test_sim.py
"""
import sys

import discount_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():

    # acceptance: Rs100, cost 60, 500 units, 20% off -> price 80, profit 40->20, BE 1000 units
    r = discount_engine.build(discount_engine.parse_inputs({
        "price": 100, "unit_cost": 60, "monthly_volume": 500, "discount_pct": 20}))
    check("disc price 80", r["discounted_price"] == 80, str(r["discounted_price"]))
    check("margin before 40", r["margin_before_pct"] == 40.0)
    check("margin after 25", r["margin_after_pct"] == 25.0)
    check("profit before 40", r["unit_profit_before"] == 40)
    check("profit after 20", r["unit_profit_after"] == 20)
    check("total before 20000", r["total_profit_before"] == 20000)
    check("total after 10000", r["total_profit_after_same_volume"] == 10000)
    check("BE units 1000", r["breakeven_units"] == 1000.0, str(r["breakeven_units"]))
    check("extra 500 units", r["extra_units_needed"] == 500.0)
    check("extra pct 100", r["extra_volume_pct"] == 100.0)
    check("no warning", r["warning"] is None)
    # 0% discount -> no change, BE = current volume
    r = discount_engine.build(discount_engine.parse_inputs({
        "price": 100, "unit_cost": 60, "monthly_volume": 500, "discount_pct": 0}))
    check("0% disc price 100", r["discounted_price"] == 100)
    check("0% BE 500", r["breakeven_units"] == 500.0)
    # discount = margin (40%) -> zero profit, no BE, warning
    r = discount_engine.build(discount_engine.parse_inputs({
        "price": 100, "unit_cost": 60, "monthly_volume": 500, "discount_pct": 40}))
    check("40% zero profit", r["unit_profit_after"] == 0)
    check("40% no BE", r["breakeven_units"] is None)
    check("40% warning", r["warning"] is not None)
    # discount > margin (50%) -> loss per sale, warning
    r = discount_engine.build(discount_engine.parse_inputs({
        "price": 100, "unit_cost": 60, "monthly_volume": 500, "discount_pct": 50}))
    check("50% loss -10", r["unit_profit_after"] == -10)
    check("50% warning mentions LOSES", "LOSES" in (r["warning"] or ""))
    check("50% no BE", r["breakeven_units"] is None)
    # validation
    for bad, why in [
            ({"price": 0, "unit_cost": 10, "monthly_volume": 5, "discount_pct": 10}, "zero price"),
            ({"price": 100, "unit_cost": 100, "monthly_volume": 5, "discount_pct": 10}, "cost = price"),
            ({"price": 100, "unit_cost": 120, "monthly_volume": 5, "discount_pct": 10}, "cost > price"),
            ({"price": 100, "unit_cost": 60, "monthly_volume": -1, "discount_pct": 10}, "negative volume"),
            ({"price": 100, "unit_cost": 60, "monthly_volume": 5, "discount_pct": 101}, "discount > 100"),
            ("not a dict", "non-dict"),
    ]:
        try:
            discount_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    r = discount_engine.build(discount_engine.parse_inputs({
        "price": 100, "unit_cost": 60, "monthly_volume": 500, "discount_pct": 20}))
    md = discount_engine.export_text(r, "md")
    check("export md has BE", "1000" in md, md[:200])
    check("export txt has margin", "25.0%" in discount_engine.export_text(r, "txt"))

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
