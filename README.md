# Discount Impact Analyzer

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Price, unit cost, volume and discount % -> margin before/after, profit kept, and the volume needed to make the same total profit. Warns when the discount exceeds the margin. **Estimate only — verify with your CA / contract.**

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules (verified 11 Nov 2026)

- Discounted price = price x (1 - discount%).
- Unit profit = selling price - unit cost (cost held fixed).
- Margin % = unit profit / selling price x 100.
- Break-even units (same total profit) = (original unit profit x current volume) / new unit profit; equivalently extra volume % = discount% / (original margin% - discount%).
- When discount% >= original margin%, unit profit is zero or negative — every sale loses money and no volume can break even.

Sources (11 Nov 2026 search): commoninja.com discount-impact calculator, ecommerce-toolbox.com, leithenlane.com/guides/discount-break-even-formula, weinvestsmart.com — all use the same formulas.