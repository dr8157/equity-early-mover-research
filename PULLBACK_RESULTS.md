# Pullback-entry variant (8 Dec 2026)
Event: running high reached +3% vs previous close by the 10:15 candle. Entry only after the spike candle. Entry types: A limit buy 1.5% below running high, B limit buy 3% below, C pullback of 1.5% then first green candle closing above the previous high. Exits: stop 2% with target +4% (p4) or retest of the high (hi); time exit 15:00. Filters: all events, or first-candle relative volume at least 2x. Costs 0.03% slippage each way plus 0.065% fees. Limit fills need price to trade 0.1% through the level; stop-first in the fill candle. 12 tests plus 2 controls (K1 buy at 10:30, K2 buy right after the spike). Dev Jul 2024-Jun 2026, holdout Jul-Nov 2026.

| Variant | Dev avg net | Holdout avg net |
|---|---|---|
| A 1.5% limit (4 combos) | -0.46% to -0.60% | -0.44% to -0.59% |
| C reclaim (4 combos) | -0.25% to -0.34% | -0.28% to -0.38% |
| B 3% limit, retest-high exit, all events | +0.14% (t +4.4) | +0.43% (t +5.8) |
| B 3% limit, other combos | -0.12% to -0.29% | +0.02% to +0.20% |
| Control K1 (buy 10:30) | -0.13% to -0.23% | -0.15% to -0.21% |
| Control K2 (buy after spike) | -0.80% to -1.10% | -0.84% to -1.12% |

Only B/hi/all is positive on both halves (5,850 trades, 588 days). Checks on it: trades on the same day are correlated; day-clustered t is +1.5 for the whole period (2024 -0.17%/day, 2025 +0.11%, 2026 +0.15%). Median trade -0.37%, win rate 47%. Entries after 11:00 lose (-0.3%). With 0.2% extra slippage per trade the average is about zero. Verdict: not tradable; no edge established.
