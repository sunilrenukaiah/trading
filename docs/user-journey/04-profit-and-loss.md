# How to read and check profit / loss

P&L in this app splits into **unrealized** (open positions), **realized** (closed trades today or historically), and **after-tax** summaries (Sharekhan vs Zerodha models). None of this connects to a real broker — it is simulation for learning and strategy review.

**App:** [testnse.streamlit.app](https://testnse.streamlit.app/)

**Animation:** [HTML walkthrough](animations/04-profit-and-loss.html) · optional [MP4](videos/04-profit-and-loss.mp4)

---

## Quick map: where to look

| What you want | Where in the app |
|---------------|------------------|
| **Right now** on open trades | **Trading** → **Positions** |
| **Today’s** closed trade P&L | **Trading** → **Trades** |
| **Portfolio** cash, invested, gross realized | **Trading** → **Portfolio summary** |
| **After-tax** realized + total portfolio value | **Paper trading trend** → top section |
| **Day-by-day** performance | **Paper trading trend** → charts + **Daily results** |
| **Recommendation batch** for a date | **Analysis & EOD** |
| **Expected** profit before you place | **Recommendations** → **Budget & orders** |

---

## Trading → Portfolio summary

Top of **Trading** tab:

| Column | Meaning |
|--------|---------|
| Daily budget | Cap for deploying cash today |
| Invested | Cost basis of open positions |
| Cash available | Unallocated cash |
| Equity (market) | Mark-to-market value of holdings |
| Unrealized P&L | Sum of open position P&L vs avg cost |
| Gross realized P&L | Realized from sells (before after-tax breakdown) |

**Note:** Sharekhan/Zerodha **after-tax** comparison is on **Paper trading trend**, not this table.

---

## Trading → Positions (live P&L)

Key columns:

| Column | How to read |
|--------|-------------|
| **Avg cost** | Weighted average from your BUY fills |
| **Open / High / Current** | Session OHLC context; **Current** updates with live polling |
| **Unrealized P&L** | `(current − avg_cost) × qty` — **green** profit, **red** loss |
| **Target / Stop** | Bracket levels for **Rec** rows |
| **To target** | Distance to target; green when in profit toward target |

**Color legend (important)**

| Column | Green / red means |
|--------|-------------------|
| **Current price** | Nearer **target** vs nearer **stop** within the bracket — **not** the same as profit/loss |
| **Unrealized P&L** | Actual profit vs cost |
| **To target** | Progress toward target when profitable |

**Source** badge: **Rec** (bracket-managed) vs **Manual**.

Turn **Live polling (10s)** ON during market hours so **Current** and unrealized P&L track NSE.

---

## Trading → Trades (realized today)

Lists **today’s** executions (IST session date):

- Symbol, side, quantity, price
- **Realized P&L** on SELL rows (vs avg cost)

Use this for a same-day scorecard. Historical closed trades roll into **Paper trading trend**.

---

## Paper trading trend (performance over time)

Sidebar → **Paper trading trend**.

### After-tax P&L & total value

- **Realized P&L after tax** under Sharekhan and Zerodha charge models.
- **Total value (at cost)** and **with unrealized** — portfolio including cash and open marks.

Expand **Tax & charge breakdown** for STT, stamp, brokerage, exchange/GST, STCG, DP (Zerodha).

### Performance summary

Metrics over the retention window (~30 days): return %, realized P&L, win rate, profitable days, closed trade count, best/worst day.

### Charts and tables

| Widget | Content |
|--------|---------|
| Cumulative P&L line | Closed-trade P&L summed over time |
| Daily P&L bars | Per trading day |
| Daily win rate | % winning closed trades per day |
| **Daily results** | Trades count, wins/losses, P&L, cumulative, target/stop hits |
| **Performance by pattern** | When trades exist, grouped by pattern name |
| **Trades by day** expanders | Each closed trade detail |

Click **Refresh trend** after new closes sync to the DB.

**Empty charts** — “No closed trades in this window yet” until brackets/manual trades complete (target, stop, time exit, or manual sell).

---

## Analysis & EOD (recommendation batches)

Sidebar → **Analysis & EOD**.

1. Pick **Trade date** (recommendation batch date).
2. **Refresh EOD analysis** if needed.

Summary: orders, entries, stop/target touches, exit types, **day P&L** for that batch.

Tables:

- **Trade breakdown** — per-symbol status, entry, exit, P&L
- **Executed trades that missed target**
- **Trades taken — peak vs exit** (after ~3:45 PM data)

Good for answering: “Did yesterday’s rec picks make money after charges?”

---

## Recommendations (expected vs actual)

Before placing orders:

- **Budget & orders** shows **expected profit**, **max loss**, net after tax on each line.
- Red banner if portfolio-level expected profit is negative.

After the session, compare to **Trades**, **Paper trading trend**, and **Analysis & EOD** for **actual** outcomes.

---

## Charges and tax (mental model)

- Fills adjust **cash**; some charge lines are **informational** on the trading ledger.
- Recommendation ranking tries to ensure **net profit after tax** &gt; 0 at a reference allocation before a pick is shown.
- **Paper trading trend** is the place for broker-profile comparisons.

---

## Example workflow: “Am I up this week?”

1. **Paper trading trend** → **Refresh trend**.
2. Read **Performance summary** → realized P&L and win rate.
3. Open **Daily results** → scan last 5 trading days.
4. Drill **Trades by day** for symbols that drove losses.
5. Optional: **Analysis & EOD** per batch date for bracket exit reasons (target vs stop vs 3:25).

For **intraday** checks: **Trading → Positions** (unrealized) and **Trades** (realized today).

---

## Related

- [01 — Paper trading](01-paper-trading.md)
- [03 — Place order](03-place-order.md)
- [05 — How recommendations work](05-how-recommendations-work.md)
- [08-streamlit-ui.md](../project-architecture/08-streamlit-ui.md) (portfolio formulas)