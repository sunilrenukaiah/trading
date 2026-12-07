# How recommendation works

This guide explains **what happens when you click Run recommendation analysis** — without requiring code changes. For UI steps see [02 — Run recommendations](02-run-recommendations.md); for placement see [03 — Place order](03-place-order.md).

**Animation:** [HTML walkthrough](animations/05-how-recommendations-work.html) · optional [MP4](videos/05-how-recommendations-work.mp4)

---

## Purpose

The recommendation engine answers:

1. Which **patterns** have been most accurate recently on NIFTY250?
2. Which **stocks** show a **bullish** pattern signal tonight?
3. What **entry, target, and stop** make a valid bracket after expected costs?
4. How many **shares** fit your **daily budget**?

Output is a **snapshot** (database + UI cache) used for charts, allocation tables, and bracket placement the next session.

**Universe:** NIFTY250 constituents with stored OHLCV (latest list refreshed during sync/analysis).

---

## End-to-end pipeline

```mermaid
flowchart TB
    A[Refresh OHLCV] --> B[Run recommendation analysis]
    B --> C[Rank patterns 15-day window]
    C --> D[Top patterns + expanded pool]
    D --> E[For each cap tier and price bucket]
    E --> F[Scan symbols for bullish signals]
    F --> G[Filter: move, volume, bracket validity]
    G --> H[Tax-aware target tuning]
    H --> I[allocate_budget]
    I --> J[Save snapshot]
    J --> K[UI: picks + Budget and orders]
```

**Code entry:** `run_recommendation_engine()` in `backend/app/services/recommendation_engine.py`.

---

## Step 1 — Pattern ranking

- Uses recent **backtest / validation scores** (hit rate over a **15 trading-day** window).
- Patterns with too few signals rank lower.
- Config (`recommendation_universe.json`) can:
  - **Boost** tie-breaks for preferred patterns (e.g. Swing Structure, NR4).
  - **Exclude** pattern IDs from ranking and scans.
  - Cap **max picks per day** per pattern (e.g. RSI Momentum).

Only **bullish** signals from registered patterns are candidates for stock picks (bearish/neutral do not become long recommendations).

---

## Step 2 — Stock scan (two dimensions)

For each run, stocks are grouped and filled **up to ~3 picks per section**:

### Cap tier (by latest close)

Typical breakpoints (config-driven):

- Large cap — e.g. ≥ ₹100
- Mid cap — e.g. ≥ ₹30
- Small cap — e.g. ≥ ₹10

### Price buckets

Examples: Below ₹100, Below ₹500, etc. A symbol appears in **at most one** bucket. Stocks already picked in a cap tier are **not repeated** in buckets.

### Scan order within a section

The engine scans **one pattern at a time** in ranked order (plus NR4 union when configured), looking for profitable setups until the section is full or patterns are exhausted.

---

## Step 3 — Per-stock filters

A symbol must pass all of:

| Filter | Rule (typical) |
|--------|----------------|
| **Bullish signal** | At least one qualified pattern fires on the lookback window |
| **Minimum move** | Expected sell − buy ≥ ₹1 per share (configurable) |
| **Volume** | Latest volume ≥ 0.75× 20-day average (configurable) |
| **Valid bracket** | stop &lt; buy &lt; target after levels are computed |

**Confidence** incorporates volume (thin volume reduces confidence).

**NR4 confluence:** If NR4 fires with another bullish pattern, confidence gets a boost and tie-break preference.

---

## Step 4 — Prices: entry, target, stop

- **Entry** is typically anchored near the latest close (limit buy level).
- **Target** is projected using model rules (ATR, resistance factor) and capped by **Model target max (%)** in the UI.
- **Stop** sits below entry per pattern/risk rules.
- **Net-profit gate:** At a reference allocation (~₹5,500), target may be **raised** toward the cap until net profit after charges is positive; if no target works within the cap, the symbol is **skipped**.

Tax/charge model (Sharekhan-style delivery) feeds **expected net profit** columns in the UI.

---

## Step 5 — Budget allocation

**Service:** `budget_allocator.py`

| Step | Description |
|------|-------------|
| Weight by confidence | Stronger picks get larger share of budget |
| Integer shares | `floor(alloc / entry_price)` |
| Budget cap | Total ≤ **Daily trading budget** |
| Invalid bracket skip | Recorded in skipped list; may **backfill** another symbol from same tier |
| Output lines | Symbol, shares, INR, target, stop for **Place trade** |

UI re-validates brackets before enabling **Place trade**.

---

## Step 6 — Snapshot

Saved to the database (`save_recommendation_snapshot`) with:

- Prediction / recommendation date
- Top patterns table payload
- Tier and bucket pick lists
- Allocation lines

On tab load, UI **auto-loads** the latest snapshot (session state restore). **Mid-day** analysis uses a **separate file cache** and does not overwrite this morning snapshot.

---

## What recommendations are **not**

| Misconception | Reality |
|---------------|---------|
| Intraday tips app | Plans are built from **daily** bars; intraday refinement is **mid-day** optional |
| Guaranteed profit | Backtest hit rates are historical; filters reduce bad brackets, not risk |
| Auto-trading | You **place** bracket orders; fills need **live polling** or EOD processing |
| Real broker orders | Paper account only |

---

## Budget simulation vs real allocation

**Budget simulation** section recomputes share counts at alternate INR totals **without** writing orders. Session key is separate from the budget used for placement.

---

## How this ties to paper trading

1. Snapshot → **Budget & orders** → creates `PaperTradePlan` + LIMIT BUY.
2. Next session → live quotes → entry fill → open position.
3. Target/stop/time exit → **Trades** + **Paper trading trend** realized P&L.

Bracket lifecycle detail: [11-paper-trading-and-brackets.md](../project-architecture/11-paper-trading-and-brackets.md).

---

## Configuration reference (for readers of the repo)

| File / constant | Role |
|-----------------|------|
| `DAILY_TRADING_BUDGET_INR` | Default budget |
| `MAX_TARGET_PROFIT_PCT` / UI slider | Target cap |
| `backend/app/data/recommendation_universe.json` | Buckets, boosts, exclusions, volume thresholds |
| `MARKET_DATA_UNIVERSE` | Usually NIFTY250 |

---

## Related

- [02 — Run recommendations](02-run-recommendations.md)
- [01 — Paper trading](01-paper-trading.md)
- [04 — Profit and loss](04-profit-and-loss.md)
- [12-recommendations-engine.md](../project-architecture/12-recommendations-engine.md)
- [Share guide — pattern catalog](../SHARE_GUIDE_PATTERNS_AND_PAPER_TRADING.md#2-how-patterns-work)