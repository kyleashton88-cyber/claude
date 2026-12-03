# Profitability
Tool: `tools/calc.py` (tests: `cd tools && PYTHONPATH=. python3 -m unittest test_calc`; 6/6 pass). Takes live difficulty/tariff as inputs; embeds no market data.
Formulas: J/TH = W/TH·s⁻¹; kWh/day = W/1000×h; pooled BTC/day = H/NetH × 144 × reward × (1−fee); solo expected blocks = H×t/(D×2³²); P≥1 = 1−e^(−λ).
Check: pooled expectation equals solo expectation (tested) - solo is the same mean with extreme variance.

## ILLUSTRATIVE ONLY (difficulty 1.0e14 is a placeholder, NOT current; tariff 0.30/kWh placeholder)
30.06 TH/s, 472 W: 3.40/day electricity; solo P(≥1 block in a year) ≈ 0.22%; pooled ≈ 1.9e-5 BTC/day. Re-run with live data before quoting anything.
Always add: pool/withdrawal fees, depreciation, payback, break-even tariff/price, difficulty sensitivity, solar opportunity cost. Scrypt: compute LTC and DOGE separately. No guarantees.
