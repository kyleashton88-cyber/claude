# Grid Bot Elite build-in pack

Educational content only, not financial advice.

This workbook is a study tool for a paper plan. Every prefilled number is an EXAMPLE. Replace the white cells with your own paper figures. Teal cells are formulas. Do not type over them.

Rebuild the file from `build_pack.py` if you need a clean copy:

```bash
python3 course/elite-rebuild/build-in-pack/build_pack.py
```

The file is `Grid_Bot_Elite_Build_In_Pack.xlsx`. It does not send an order, and it does not tell you how to file.

## Capital Allocator

Multi-layer capital for Core, Scalp, and Opportunity, split across a primary exchange and a secondary exchange. In the EXAMPLE the primary name is Bybit and the secondary name is Pionex.

White cells: total paper capital, idle buffer share, the three layer shares, and how much of each layer sits on the primary exchange. The layer shares are shares of deployable capital, which is total capital after the idle buffer. They must sum to 1. The sheet says OK when they do, and BALANCED when allocated capital plus idle cash equals the total.

## ATR Spacing

14-period average true range, then arithmetic and geometric spacing on a band you type.

Enter 15 highs, lows, and closes. The first true range is high minus low. Each later true range is the widest of the bar, the gap from the prior close up to the high, and the gap from the prior close down to the low. ATR is the average of those 14 later true ranges.

Line count minus one is the gap count. The arithmetic step is the band divided by the gaps. The geometric ratio is the upper price divided by the lower price, taken to the power of one over the gaps. The sheet compares the arithmetic step with three times the round trip fee. A last price outside the band proposes a shifted band of the same width.

## Liquidation Scale

An EXAMPLE approximation of liquidation distance for an isolated position, then the same distance at notionals from 10000 to 100000.

Side is 1 for long and -1 for short. Distance as a share of entry does not change when notional changes. Cash set aside does. The extra buffer is cash you hold. It is not a change to the venue price. If leverage is left at zero, the price cell stays blank instead of dividing by zero.

## Weekly Risk

Ten pair rows. You type a correlation. The sheet does not measure one.

0.80 and above is the SAME bucket. 0.50 up to 0.80 is RELATED. Anything lower, including a negative number, is SEPARATE. Same-bucket notional is compared with the cap. The EXAMPLE is over the cap on purpose, so you can see the flag.

## Monthly Tracker

Twelve months. Month 1 starts from the capital you type. Each later month starts from the prior end.

Net change is the realised result, minus trading fees, minus funding fees, plus transfers in, minus transfers out. A negative realised result is allowed. Idle cash is the end capital times the idle share. Deployable capital is the rest.

The check at the bottom is end minus start, minus the sum of results, plus both fee sums, minus net transfers. It reads CHECK IS ZERO when the buckets explain the change. A transfer is not a realised result.

## Kill Switch Log

Each row has a direction. ABOVE is a breach when the observed value is greater than or equal to the threshold. BELOW is a breach when the observed value is less than or equal to the threshold. Leave direction blank on an empty row and the state stays blank.

An open breach is a BREACH whose reset note is empty. Writing a reset note removes it from that count. The log does not send an order.

## Capstone Rubric

Nine rows, maximum points 12, 14, 12, 14, 12, 10, 10, 8, and 8. The maximums sum to 100.

Type a self score in the white column. The sheet caps it at that row's maximum. Leave the self scores blank and the band says ENTER SELF SCORES.

The EXAMPLE column is a finished teaching case. The capped total is 82, and the band says REVISE GAPS. The bands are:

- 90 and above: ready for review
- 75 to 89: revise the gaps
- 60 to 74: rework the plan
- under 60: rebuild on paper

This is a study score. It is not a grade from an exchange, and it is not tax advice.

Educational content only, not financial advice.
