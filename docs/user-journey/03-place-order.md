# How to place order

All orders in this app are **paper** orders stored in PostgreSQL. There are three placement paths: **recommendation brackets** (primary), **batch brackets**, and **manual** sidebar orders. **Mid-day** placement can create or calibrate brackets without overwriting the morning snapshot.

**Live app:** [testnse.streamlit.app](https://testnse.streamlit.app/)

**Animation:** [HTML walkthrough](animations/03-place-order.html) · optional [MP4](videos/03-place-order.mp4)

---

## Order types and statuses

| Type | Behavior |
|------|----------|
| **MARKET** | Fills immediately at latest close or live LTP |
| **LIMIT** | Stays **PENDING** until price crosses limit; then **FILLED** |

You can **Cancel** only **PENDING** orders (Trading → **Orders**).

---

## Path A — Recommendation bracket (single stock)

**When:** After [running recommendations](02-run-recommendations.md), before or during the trade session.

1. **Recommendations** → **Recommendation section** → **Budget & orders**.
2. Confirm no red **expected profit** error banner.
3. Find the row for your symbol.
4. Click **Place trade**.

**What the app creates**

- A `PaperTradePlan` with entry limit, target, stop, shares, pattern name, recommendation date.
- A **PENDING LIMIT BUY** at the entry limit (unless logic marks line invalid).

**Button states**

| Label | Meaning |
|-------|---------|
| **Place trade** | Ready |
| **Order placed** | Plan/order already exists for this line |
| **Invalid bracket** | stop ≥ buy or target ≤ buy — not placed |
| **Unprofitable** | Net after tax/charges below threshold |

---

## Path B — Place all recommendation brackets

1. Same section: **Budget & orders**.
2. Click **Place order for all**.

Places every valid pending line in one action. Already-placed symbols stay disabled.

---

## Path C — Manual order (Trading sidebar)

**When:** Discretionary trades without a recommendation plan.

1. Sidebar → **Trading** (any page; form is on Trading).
2. **Symbol** → **Side** → **Type** → **Quantity** → **Limit price** (if LIMIT).
3. **Submit order**.

**Rules**

- **BUY** checked against daily budget.
- **SELL** cannot exceed held quantity.
- **SELL blocked** if symbol has active Rec plan (`PENDING_ENTRY` or `OPEN`).

Manual positions show **Manual** in Positions; use row **Sell** to exit (not for Rec).

---

## Path D — Mid-day placement / calibration

**Page:** **Mid day recommendation analysis**  
**When:** **11:45 AM–4:30 PM IST**, after morning analysis exists.

**Section radio**

- **Analysis** — compare morning vs mid-day picks; read-only budget context.
- **Place orders** — same UX as Recommendations **Budget & orders**.

**Place order** behavior by plan state:

| Existing plan | Action |
|---------------|--------|
| None | New bracket (`place_recommendation_plan`) |
| **PENDING_ENTRY** | Cancel old limit; new limit + target/stop |
| **OPEN** | Update target/stop only |
| Closed (target/stop/time) | Disabled |

**Mid-day budget:** **Available for mid-day** = morning budget − open position cost − |today’s realized P&L| (profits are not reinvested mid-day).

Nothing applies until you click **Place order** / **Place order for all** — calibrations are not automatic.

---

## During the session: fills without clicking “buy” again

Recommendation **LIMIT BUY** fills when:

- **Live polling** sees session low ≤ entry limit, or
- **EOD** processing sees day low ≤ entry limit.

Exits (Rec only):

- Target when session high ≥ target.
- Stop when session low ≤ stop.
- **3:25 PM IST** square-off if still open.

Enable **Trading → Positions → Live polling (10s)** during market hours for intraday accuracy.

---

## Cancel an order

1. **Trading** → **Trading data** → **Orders**.
2. Find **PENDING** row.
3. **Cancel**.

Cancelling a bracket entry may leave the plan in a cancelled state depending on service rules — prefer cancelling before entry fills when you change your mind.

---

## Duplicate placement guards

The app blocks:

- Second active plan for the same symbol in the same session when one is already **PENDING_ENTRY** / **OPEN**.
- Another entry order for the same symbol **today** (IST).

If you see **Order placed** but want to change prices, use **Mid-day** calibration rules or cancel pending orders first.

---

## FastAPI (optional local API)

If FastAPI runs on port 8000:

| Method | Path |
|--------|------|
| POST | `/api/paper/orders` |
| DELETE | `/api/paper/orders/{id}` |

Streamlit is the normal UI path.

---

## Checklist

- [ ] Recommendation analysis run (for Path A/B)
- [ ] **Budget & orders** — no error banner
- [ ] **Place trade** or **Place order for all**
- [ ] **Orders** tab shows PENDING limits
- [ ] **Live polling** ON next session
- [ ] No manual SELL on Rec symbols

---

## Related

- [01 — Paper trading](01-paper-trading.md)
- [02 — Run recommendations](02-run-recommendations.md)
- [04 — Profit and loss](04-profit-and-loss.md)
- [11-paper-trading-and-brackets.md](../project-architecture/11-paper-trading-and-brackets.md)