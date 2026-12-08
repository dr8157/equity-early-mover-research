# Early movers to the 20% circuit: research handoff (NSE cash, 7-8 Dec 2026)

Read this first in a new session. Nothing here is a tradable edge yet. Be sceptical, report honestly, never place orders, never put credentials in a repo.

## The question (Deepak, India, options/equities trader)
Which stocks that have touched +3-4% by 10:30 go on to reach the 20% circuit, and what identifies them early? He would be happy to capture 4-5% of such a move. Examples he gave: NACLIND, SAKSOFT, TATAELXSI, KALYANKJIL, HGINFRA, REDINGTON, OLAELEC, and KPIT on 7 Dec (first 15-minute candle the largest of the last 10-15 days, good volume). Focus on 2024, 2025 and 2026. Setup A in his original prompt was a morning entry 9:30-10:15, long only.

## Data and method
- 479 NSE cash symbols, 15-minute candles from Groww `/v1/historical/candles`, Jul 2024 to 7 Dec 2026 (the 1-7 Dec 2026 days were excluded from the tests). Prices are unadjusted. 5-minute candles allow only 30 days per call, so 15-minute was used. The data is NOT in the repo: re-pull with `eq_pull15.py` (about 30 minutes at the rate cap; needs a Groww token minted from the user's TOTP key, kept only in session-local files).
- Cleaning: sessions limited to 09:15-15:15; wicks above 10% of the candle body are clipped (feed glitches, e.g. a 97,405 high on 12 May 2025); symbol-days with a gap over 6 calendar days or opening gap over 20% are dropped.
- Discipline: development Jul 2024 to Jun 2026, holdout Jul to Nov 2026. A tally of tests run, stop-first rule when stop and target fall in one candle, costs about 12.5 bps round trip. Best-of-N t-stats are compared to a null simulation.

## Results
**1. Base rates. Touching +3% or +4% by 10:30 is a weak filter for the 20% circuit** (touch = high versus previous close, 09:15-10:15 candles):

| Year | touched +3%: n | reach +10% | +15% | +19% | touched +4%: n | reach +10% | +15% | +19% |
|---|---|---|---|---|---|---|---|---|
| 2024 | 5,575 | 6.3% | 2.0% | 0.70% | 2,967 | 10.1% | 3.4% | 1.25% |
| 2025 | 10,109 | 6.4% | 1.7% | 0.71% | 5,306 | 10.9% | 3.1% | 1.30% |
| 2026 | 12,406 | 6.3% | 1.6% | 0.64% | 6,554 | 11.0% | 3.0% | 1.19% |

The median stock that touched +3% finished the day at about +3% as well. Roughly 1 in 150 of the +3% group reached 19%+ (1 in 80 of the +4% group).

**2. Single features that rank the eventual big movers** (AUC for reaching +10% / +19% on the day; train, then 2026 test). Strong: change so far (0.86-0.94), distance from the 10:30 high, average candle range (0.79-0.87), cumulative relative volume (0.75-0.85), first-candle range (0.69-0.75), range expansion versus the last 10 days, VWAP distance. Weak or useless: previous-day return, 5/20-day returns, price, turnover, market change. Overhead supply (share of the last 10 sessions' volume traded above the 10:30 price) is inverse: low supply means a clear road up (AUC about 0.3 means the reverse ranks well). Much of the strong ranking is just "it is already up a lot", which is not tradable information.

**3. Model.** Logit and gradient boosting on early features: AUC about 0.91 for +10% and 0.89 for +19% on the 2026 holdout. Top 2% of events (n=247): +10% reached 84-100%, +15% about 35-38%, +19% about 11-13%. But the entry price already carries the move: net per trade after costs is around zero (-0.19% to +0.15% depending on exit design and cut), win rate 43-47%.

**4. Walk-forward on the forward label** (does it go another +5% / +10% after 10:30): AUC about 0.71, top 2% hit +5% 18% of the time against a 5.7% base, but mean forward return is about zero and net per trade is -0.05% to -0.7%.

**5. KPIT-style idea: biggest first 15-minute candle of the last 10-15 days, plus volume** (stocks up more than 2% at 09:30; "reach +19%" is versus previous close):

| Filter | 2024 n | 2024 +19% | 2026 n | 2026 +19% |
|---|---|---|---|---|
| base: up over 2% at 09:30 | 3,598 | 0.89% | 9,133 | 0.69% |
| biggest first candle (10 days) | 830 | 1.81% | 2,207 | 1.72% |
| + biggest (15d) + volume 3x | 399 | 2.26% | 1,022 | 3.33% |
| + change over 4% | 191 | 4.71% | 569 | 5.80% |

It enriches the odds of a circuit move about 5-8x, but the mean close return is about zero and a trade (stop 2%/target 4-6%, or stop 3%/target 8%) has win rate 33-42% and average net -0.4% to -0.02% per trade.

## Verdict
No tradable edge from candle, volume and daily-history features. The features identify big movers well after the fact, but by the time they show, the price has already absorbed the move. Setup A (morning entry) was also tested over about 25 iterations with no edge found.

## What is next (candidates)
1. **Pullback-entry variant** on candle data: wait for a pullback after the early spike instead of buying strength.
2. **Depth recorder** (built, not pushed): stock-agnostic recorder of bid/ask depth, OI, volume via Kite KiteTicker MODE_FULL for a watchlist, to test bid/ask pressure and order-book signals after about a month of data. Needs a new GitHub repo URL from the user. See `/home/user/depth-recorder` (local commit `1cdfc70`) in the previous session.
3. Relative-volume (true time-of-day) and RSI pass.

## Files here
`eq_lib.py` (load and clean candles, per-day table), `eq_bt.py` (backtest harness), `eq_pull15.py` (data pull), `iterate.py`, `iter2.py` (Setup A iterations), `v1.py`, `ev.py` (event table and base rates), `evfeat.py` (features), `evana.py` (AUCs and quintiles), `evmodel.py`, `evwalk.py`, `evtrade.py` (models and trade nets), `bigmove.py`, `bigc.py` (first-candle idea). `eq_pull15.py` imports a `gtoken` helper (mints the Groww token from the TOTP key); it is deliberately not in the repo. Paths inside point at `/tmp/gr/...`; change them when re-running.
