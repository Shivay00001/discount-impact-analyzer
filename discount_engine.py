#!/usr/bin/env python3
"""Discount Impact Analyzer — item #193.

Formulas (verified 11 Nov 2026; see README):
- Discounted price = price x (1 - discount%).
- Unit profit before = price - unit cost; after = discounted price - unit cost.
- Margin % = unit profit / selling price x 100.
- Profit kept = new unit profit / original unit profit.
- Break-even units (same total profit) = (original unit profit x current
  volume) / new unit profit; extra volume % = discount% / (original
  margin% - discount%). When discount% >= original margin%, every sale
  is at a loss and no volume can break even.
Estimates only — gross margin here excludes fixed overheads.
"""

def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n

def _inr(n):
    return "{:,.2f}".format(n)

def _opt_num(payload, field, default, minimum=None, maximum=None):
    v = payload.get(field, None)
    if v is None or v == "":
        return default
    return _num(v, field, minimum=minimum, maximum=maximum)

def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    price = _num(payload.get("price"), "price", minimum=0.01)
    cost = _num(payload.get("unit_cost"), "unit_cost", minimum=0)
    if cost >= price:
        raise ValueError("unit_cost must be below price (else there is no margin to discount)")
    vol = _num(payload.get("monthly_volume"), "monthly_volume", minimum=0)
    disc = _num(payload.get("discount_pct"), "discount_pct", minimum=0, maximum=100)
    return {"price": price, "unit_cost": cost, "monthly_volume": vol,
            "discount_pct": disc}

def build(inp):
    p, c, v, d = inp["price"], inp["unit_cost"], inp["monthly_volume"], inp["discount_pct"]
    disc_price = round(p * (1 - d / 100.0), 2)
    prof_before = round(p - c, 2)
    prof_after = round(disc_price - c, 2)
    margin_before = round(prof_before / p * 100, 2)
    margin_after = round(prof_after / disc_price * 100, 2) if disc_price > 0 else 0.0
    total_before = round(prof_before * v, 2)
    total_after_same_vol = round(prof_after * v, 2)
    profit_change_pct = round((prof_after - prof_before) / prof_before * 100, 1) if prof_before else 0.0
    if prof_after > 0:
        be_units = round(total_before / prof_after, 1)
        extra_units = round(be_units - v, 1)
        extra_pct = round(d / (margin_before - d) * 100, 1) if margin_before > d else None
        warning = None
    elif prof_after == 0:
        be_units = None; extra_units = None; extra_pct = None
        warning = "Discount equals your margin — unit profit is exactly Rs 0. No volume can make a profit."
    else:
        be_units = None; extra_units = None; extra_pct = None
        warning = "WARNING: discount (%.1f%%) exceeds your margin (%.1f%%) — every discounted sale LOSES Rs %s." % (d, margin_before, _inr(-prof_after))
    return {
        "title": "Discount %.1f%% on Rs %s — margin %.1f%% -> %.1f%%" % (d, _inr(p), margin_before, margin_after),
        "inputs": {"price": p, "unit_cost": c, "monthly_volume": v, "discount_pct": d},
        "discounted_price": disc_price, "unit_profit_before": prof_before,
        "unit_profit_after": prof_after, "margin_before_pct": margin_before,
        "margin_after_pct": margin_after, "total_profit_before": total_before,
        "total_profit_after_same_volume": total_after_same_vol,
        "profit_change_pct": profit_change_pct,
        "breakeven_units": be_units, "extra_units_needed": extra_units,
        "extra_volume_pct": extra_pct, "warning": warning,
        "breakdown": [
            "Selling price: Rs %s -> discounted price: Rs %s (%.1f%% off)" % (_inr(p), _inr(disc_price), d),
            "Unit profit: Rs %s -> Rs %s (%.1f%% change)" % (_inr(prof_before), _inr(prof_after), profit_change_pct),
            "Margin: %.1f%% -> %.1f%%" % (margin_before, margin_after),
            "Total profit at current volume (%s units): Rs %s -> Rs %s" % (_inr(v), _inr(total_before), _inr(total_after_same_vol)),
        ] + (["Break-even volume for the same total profit: %s units (%s extra, +%s%%)" % (_inr(be_units), _inr(extra_units), extra_pct)] if be_units is not None else ["No break-even volume exists — unit profit is zero or negative."]) +
          ([warning] if warning else []),
        "footnotes": [
            "Unit cost is held fixed — a discount comes straight out of profit, never out of cost.",
            "Break-even volume assumes every extra unit sells at the discounted price with the same unit cost.",
            "Estimate only — excludes fixed overheads, payment fees and returns.",
        ],
    }

def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"]); lines.append("")
        lines.append("**Discounted price:** Rs %s" % _inr(result["discounted_price"]))
        lines.append("**Unit profit before / after:** Rs %s / Rs %s" % (_inr(result["unit_profit_before"]), _inr(result["unit_profit_after"])))
        lines.append("**Margin before / after:** %.1f%% / %.1f%%" % (result["margin_before_pct"], result["margin_after_pct"]))
        lines.append("**Break-even units:** %s" % (result["breakeven_units"] if result["breakeven_units"] is not None else "none — loss-making"))
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Discounted price: Rs %s" % _inr(result["discounted_price"]))
        lines.append("Unit profit before / after: Rs %s / Rs %s" % (_inr(result["unit_profit_before"]), _inr(result["unit_profit_after"])))
        lines.append("Margin before / after: %.1f%% / %.1f%%" % (result["margin_before_pct"], result["margin_after_pct"]))
        lines.append("Break-even units: %s" % (result["breakeven_units"] if result["breakeven_units"] is not None else "none"))
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
