# How to do paper trading

Paper trading is **simulated** NSE delivery-style trading: virtual cash, no real broker login. You can trade **manually** from the Trading tab or follow **recommendation brackets** (automated entry, target, stop).

**App:** [testnse.streamlit.app](https://testnse.streamlit.app/) → sidebar **Trading** (labeled *NIFTY Paper Trading* in code).

**Animation:** [HTML walkthrough](animations/01-paper-trading.html) · optional [MP4](videos/01-paper-trading.mp4) after `python scripts/export_journey_videos.py`

---

## Before you trade

1. **Database connected** — If the sidebar shows *Database offline*, start Postgres (local) or use the hosted app where DB is already wired.
2. **Refresh market data** (sidebar, every page) — Downloads **NIFTY250** daily OHLCV. Without this, closes are stale and recommendations/backtests are unreliable.
3. Know your **daily trading budget** — Shown in the Trading **Portfolio summary** and on the Recommendations page. BUY orders (manual and bracket) respect this cap.

Optional: on trading days the app may auto-sync at **3:45 PM** and **6:00 PM IST** (skipped if today was already synced after 4 PM).

---

## Two ways to paper trade

| Mode | How you start | How exits work |
|------|----------------|----------------|
| **Recommendation (Rec)** | Recommendations → **Budget & orders** → **Place trade** / **Place order for all** | Bracket: limit buy → target or stop or **3:25 PM** square-off |
| **Manual** | Trading sidebar → **Place order** (MARKET or LIMIT) | You **Sell** from Positions, or hold until **3:25 PM** square-off (manual only) |

Positions show a **Source** badge: blue **Rec**, orange **Manual**.

You **cannot** sidebar-SELL or use **Sell** on a **Rec** row — the bracket controls exits.

---

## Step-by-step: recommendation paper trading

This is the main “system” workflow.

### Evening before the trade day

1. Sidebar → **Pattern backtest** (optional) — **Hard refresh** or **Validate today's predictions** to refresh pattern scores.
2. Sidebar → **Recommendations**.
3. Set **Daily trading budget** (INR).
4. After **6:00 PM IST** on a trading day, click **Run recommendation analysis**. Wait for the background job (sidebar shows progress).
5. Review **Stock picks** (patterns, tiers, charts).
6. Open **Budget & orders** → fix any error banner (e.g. negative expected profit) → **Place trade** per line or **Place order for all**.

You now have **pending LIMIT BUY** orders (and linked trade plans) for the next session.

### During market hours (9:15 AM–4:30 PM IST)

1. Sidebar → **Trading**.
2. **Trading data** radio → **Positions**.
3. Turn **Live polling (10s)** **ON**.

Polling:

- Fetches NSE quotes about every 10 seconds.
- Fills limit entries when price trades through your limit (using session lows).
- Exits at **target** or **stop** when session highs/lows cross levels.
- At **3:25 PM IST**, open bracket positions square off at live price (**TIME_EXIT**).

If polling was off or the tab was closed:

- Click **Fetch live prices** once, or
- Click **Reconcile brackets** to catch up using session high/low.

### After the close

1. **Refresh market data** so today’s candle exists.
2. **Analysis & EOD** — Review that day’s bracket batch (optional but useful).
3. **Paper trading trend** — **Refresh trend** for win rate and cumulative P&L over the retention window.

Bracket plans can also be processed on **EOD bars** when sync runs (`process_eod`) — live polling is still required for intraday target/stop accuracy.

---

## Step-by-step: manual paper trading

1. **Trading** → sidebar: pick **Symbol**, **Side** (BUY/SELL), **Type** (MARKET/LIMIT), **Quantity**, and **Limit price** if LIMIT.
2. **Submit order**.
3. **MARKET** buys/sells fill immediately at latest close/LTP.
4. **LIMIT** orders appear under **Trading data → Orders** until price crosses the limit or you **Cancel** (PENDING only).
5. To exit a manual long: **Positions** → **Sell** (full quantity at live price when polling is on).

**SELL** in the sidebar is **blocked** if that symbol has an active Rec bracket.

---

## Trading tab views (what to use when)

| **Trading data** view | Use for |
|----------------------|---------|
| **Positions** | Open holdings, live P&L, polling, Reconcile, charts |
| **Orders** | Today’s orders (IST), cancel pending limits |
| **Trades** | Today’s fills and per-trade realized P&L |
| **NIFTY250** | Constituents, day change, who was in today’s rec list |

**Trading page footer:** **Summary only** vs **Market data & simulation** — latter shows OHLCV date range, last sync, stale recommendation warning.

---

## Budget and cash rules (short)

- Starting cash comes from app config (`PAPER_STARTING_CASH`); daily deployment is capped by **daily trading budget**.
- BUY reduces cash; SELL increases cash and records **realized P&L**.
- Tax/charges on fills are **informational** in places; after-tax views are on **Paper trading trend**.

---

## Mid-day paper trading (advanced)

**Mid day recommendation analysis** (11:45 AM–4:30 PM IST):

- Does **not** replace the morning DB snapshot.
- Can place **new** brackets or **calibrate** pending limits / open target-stop from mid-day picks.
- Budget **available for mid-day** excludes reinvesting today’s realized profits.

See [03 — Place order](03-place-order.md) for placement details.

---

## Checklist

- [ ] Market data refreshed
- [ ] Evening recommendation run (for Rec path)
- [ ] Bracket orders placed before session
- [ ] **Live polling (10s)** ON during session for Rec brackets
- [ ] **Reconcile brackets** if you missed polling
- [ ] EOD sync + **Paper trading trend** for performance review

---

## Related

- [02 — Run recommendations](02-run-recommendations.md)
- [03 — Place order](03-place-order.md)
- [04 — Profit and loss](04-profit-and-loss.md)
- [11-paper-trading-and-brackets.md](../project-architecture/11-paper-trading-and-brackets.md)