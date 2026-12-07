# How to run recommendations

The **Recommendations** page builds a **daily trade plan**: ranked patterns, stock picks by cap tier and price bucket, entry/limit, target, stop, share counts, and charge-aware profit estimates. Running analysis **saves a snapshot** to the database for the next trading session.

**App:** Sidebar → **Recommendations** (*Recommendation Engine*).

**Animation:** [HTML walkthrough](animations/02-run-recommendations.html) · optional [MP4](videos/02-run-recommendations.mp4)

---

## Prerequisites

| Requirement | Why |
|-------------|-----|
| **Refresh market data** succeeded | Engine needs up-to-date NIFTY250 OHLCV |
| **Trading day, evening window** | UI expects analysis after **6:00 PM IST** (caption on page) |
| **No conflicting background job** | **Refresh market data** and **Run recommendation analysis** are disabled while another job runs |

First-time users: run **Pattern backtest → 30-day simulation → Hard refresh** once if you want fresh pattern rankings (analysis also uses recent backtest scores).

---

## Step-by-step: run morning (evening) analysis

1. Open the app and confirm the sidebar does **not** show *Database offline*.
2. Click **Refresh market data**. Wait until the sidebar/background tasks show success (or check **Trading** footer → **Market data & simulation**).
3. Go to **Recommendations**.
4. Set **Daily trading budget** (INR) — this is used for allocation when you place brackets, not only for display.
5. Adjust **Model target max (%)** if needed (caps how high the model target can sit above buy; default from universe config).
6. Click **Run recommendation analysis**.
7. Watch **Background tasks** in the sidebar (typically several minutes on Cloud — pattern scan + allocation).
8. When complete, the page loads the cached snapshot automatically on reruns.

You do **not** need to stay on the tab; the job runs in the background. Return when the job finishes.

---

## What to review after a run

Use the **Recommendation section** radio (three sections):

### Stock picks

- **Top patterns** table — 15-day hit rate for leading patterns used in the run.
- **Recommendation group** radio — one group at a time:
  - Large / Mid / Small cap
  - Price buckets (e.g. Below ₹100)
- Table columns: symbol, pattern, prices, confidence, volume, expected move, tax columns in expanders.
- **Chart** — pattern zone, target/stop markers.
- **Full details** expander — wide table for sharing/export mindset.

### Budget & orders

- Allocation metrics: budget, invested, net/expected profit, max loss.
- **Red error banner** — if expected profit after charges is negative; **do not place** until picks change or budget/model cap is adjusted.
- Per-line status: ready to place, **Order placed**, **Invalid bracket**, **Unprofitable**.

### Budget simulation

- **Read-only** — try ₹25K–₹200K presets without placing orders.
- Does not change `Daily trading budget` used for real placement.

---

## When analysis is “stale”

You may see warnings on **Trading** (footer) or **Recommendations** if:

- Session date moved (new calendar day) but snapshot is from a prior run.
- You need to **Run recommendation analysis** again for the new evening.

Morning picks are tied to the **recommendation_date** stored in the snapshot; placement creates plans for that date’s session.

---

## Cloud vs local

| Environment | How analysis runs |
|-------------|-------------------|
| **Streamlit Cloud** | **Run recommendation analysis** button → `RECOMMENDATIONS` background job |
| **GitHub Actions** | Workflow *Cloud Recommendations* (must be enabled in repo) |
| **Local** | Same button; requires `DATABASE_URL` and deps |

If scheduled Cloud jobs were disabled, use the UI button after **Refresh market data**.

---

## Mid-day analysis (separate action)

**Mid day recommendation analysis** is **not** the same button:

- Window **11:45 AM–4:30 PM IST**.
- Requires a **morning snapshot** from this tab first.
- **Run mid-day analysis** writes a **file cache** (`midday_recommendation_snapshot.json`), not the morning DB snapshot.
- Use when you want intraday recalibration; see [03 — Place order](03-place-order.md).

---

## Troubleshooting

| Symptom | What to try |
|---------|-------------|
| Button disabled | Wait for other background job; refresh page |
| Empty picks / all tiers empty | Stale OHLCV → **Refresh market data**; rerun analysis |
| Job failed message | Open sidebar job error; often DB timeout or missing data — sync then retry |
| Crashed during scan (older deploy) | Ensure app includes fix for non-numeric OHLCV on edge symbols; redeploy from `main` |

---

## After you run analysis

1. Review **Stock picks** and **Budget & orders**.
2. [Place bracket orders](03-place-order.md) before the next session.
3. Next session: **Trading → Positions → Live polling**.

Conceptual detail: [05 — How recommendations work](05-how-recommendations-work.md).

---

## Related

- [01 — Paper trading](01-paper-trading.md)
- [03 — Place order](03-place-order.md)
- [12-recommendations-engine.md](../project-architecture/12-recommendations-engine.md)