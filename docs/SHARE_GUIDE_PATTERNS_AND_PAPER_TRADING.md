# NIFTY Paper Trading App — Patterns, How to Run, Paper Trading Guide

Shareable overview for friends evaluating or using this project.

- **Live demo:** https://testnse.streamlit.app/
- **Repo:** https://github.com/sunilrenukaiah/trading

---

## 1. What this application does

Streamlit UI + PostgreSQL backend for:

- Syncing **NIFTY250** daily OHLCV (NSE first, yfinance fallback on Cloud)
- Running **60+ technical/candlestick/chart patterns** on historical bars
- **30-day pattern backtest** and “today’s prediction” scoring
- **Daily recommendations** (cap tiers + price buckets) with budget allocation
- **Paper trading** (virtual cash, orders, positions) including **bracket** plans from recommendations
- **EOD analysis** and **paper trading trend** (P&L, win rate, charges)

Optional FastAPI on port 8000 for REST (`/api/paper/...`, market sync).

---

## 2. How patterns work

### Registration and evaluation

- Patterns live under `backend/app/strategies/patterns/`.
- Each class uses `@register_pattern`; instances are in `get_all_patterns()` (`registry.py`).
- On each bar, `evaluate(candles: DataFrame) -> Signal` returns **BULLISH**, **BEARISH**, or **NEUTRAL** using a **20-day lookback** window (unless noted).
- **Backtest:** signal on day *T* (from lookback ending *T−1*) is scored against actual close move on day *T*.
- **Recommendations:** only **BULLISH** signals count; patterns are ranked by recent hit rate, then stocks are scanned tier-by-tier.

### Full pattern catalog (id → display name)

#### Technical indicators (`technical.py`)

| ID | Name |
|----|------|
| `p1_sma_cross` | SMA Crossover (5/20) |
| `p2_rsi_momentum` | RSI (14) Momentum |
| `p3_macd_cross` | MACD Signal Cross (12,26,9) |

#### Bollinger (`bollinger.py`)

| ID | Name |
|----|------|
| `p4_bb_mean_reversion` | Bollinger Mean Reversion (20,2) |
| `p5_bb_breakout` | Bollinger Breakout (20,2) |
| `p6_bb_squeeze` | Bollinger Squeeze Breakout (20,2) |

#### Classic candlestick (`candlestick.py`)

| ID | Name |
|----|------|
| `p7_engulfing` | Engulfing Candle |
| `p10_doji` | Doji Reversal |
| `p11_hammer` | Hammer Reversal |

#### Price action (`price_action.py`)

| ID | Name |
|----|------|
| `p8_sma_trend` | Price vs SMA20 Trend |
| `p9_swing_structure` | Swing Structure (5-day) |
| `p12_volume_breakout` | Volume Breakout (20-day) |

#### Fidelity-style indicators (`fidelity_indicators.py`)

| ID | Name |
|----|------|
| `p13_adx_trend` | ADX Trend Strength |
| `p14_atr_expansion` | ATR Volatility Expansion |
| `p15_obv_breakout` | OBV Breakout |
| `p16_cmf_flow` | Chaikin Money Flow |
| `p17_stochastic` | Stochastic Oscillator |
| `p18_stoch_rsi` | Stochastic RSI |

#### Combinations (`combinations.py`)

| ID | Name |
|----|------|
| `c1_sma_cross_rsi` | SMA Cross + RSI Filter |
| `c2_macd_sma_trend` | MACD + SMA20 Trend |
| `c3_engulfing_volume` | Engulfing + Volume |
| `c4_hammer_bb` | Hammer + BB Lower Band |
| `c5_doji_bb` | Doji + BB Mean Reversion |

#### Chart / price-action patterns (`chart_patterns.py`)

| ID | Name |
|----|------|
| `pa_inside_bar` | Inside Bar |
| `pa_nr4` | NR4 (Narrow Range 4) |
| `pa_breakout_failure` | Breakout Failure |
| `pa_double_top` | Double Top |
| `pa_double_bottom` | Double Bottom |
| `pa_head_shoulders` | Head and Shoulders |
| `pa_inverse_head_shoulders` | Inverse Head and Shoulders |
| `pa_cup_handle` | Cup and Handle |
| `pa_bull_flag` | Bull Flag |
| `pa_bear_flag` | Bear Flag |
| `pa_ascending_triangle` | Ascending Triangle |
| `pa_descending_triangle` | Descending Triangle |
| `pa_symmetrical_triangle` | Symmetrical Triangle |
| `pa_rectangle` | Rectangle (Trading Range) |
| `pa_rising_wedge` | Rising Wedge |
| `pa_falling_wedge` | Falling Wedge |

#### Fidelity candlestick (`fidelity_candlestick.py`)

| ID | Name |
|----|------|
| `cs_harami_cross` | Harami Cross |
| `cs_marubozu` | Marubozu |
| `cs_spinning_top` | Spinning Top |
| `cs_high_wave` | High-Wave Candle |
| `cs_long_legged_doji` | Long-Legged Doji |

#### Groww-style candlestick catalog (`groww_candlestick.py`)

| ID | Name |
|----|------|
| `cs_morning_star` | Morning Star |
| `cs_evening_star` | Evening Star |
| `cs_piercing_line` | Piercing Line |
| `cs_dark_cloud_cover` | Dark Cloud Cover |
| `cs_bullish_harami` | Bullish Harami |
| `cs_bearish_harami` | Bearish Harami |
| `cs_three_white_soldiers` | Three White Soldiers |
| `cs_three_black_crows` | Three Black Crows |
| `cs_inverted_hammer` | Inverted Hammer |
| `cs_shooting_star` | Shooting Star |
| `cs_hanging_man` | Hanging Man |
| `cs_dragonfly_doji` | Dragonfly Doji |
| `cs_bullish_abandoned_baby` | Bullish Abandoned Baby |
| `cs_bearish_abandoned_baby` | Bearish Abandoned Baby |
| `cs_three_inside_up` | Three Inside Up |
| `cs_three_inside_down` | Three Inside Down |
| `cs_three_outside_up` | Three Outside Up |
| `cs_three_outside_down` | Three Outside Down |
| `cs_bullish_kicker` | Bullish Kicker |
| `cs_bearish_kicker` | Bearish Kicker |
| `cs_tweezer_bottom` | Tweezer Bottom |
| `cs_tweezer_top` | Tweezer Top |
| `cs_rising_three_methods` | Rising Three Methods |
| `cs_bearish_mat_hold` | Bearish Mat Hold |
| `cs_bullish_mat_hold` | Bullish Mat Hold |
| `cs_concealing_baby_swallow` | Concealing Baby Swallow |
| `cs_bullish_separating_lines` | Bullish Separating Lines |
| `cs_bullish_belt_hold` | Bullish Belt Hold |
| `cs_bearish_belt_hold` | Bearish Belt Hold |
| `cs_bullish_three_line_strike` | Bullish Three-Line Strike |
| `cs_bearish_three_line_strike` | Bearish Three-Line Strike |
| `cs_ladder_bottom` | Ladder Bottom |
| `cs_meeting_lines` | Meeting Lines |
| `cs_bearish_doji_star` | Bearish Doji Star |
| `cs_upside_gap_two_crows` | Upside Gap Two Crows |

**Total:** 74 registered patterns (count may change if new files are added).

### Where patterns appear in the UI

| Tab | Use |
|-----|-----|
| **Pattern backtest** | 30-day simulation ranks all patterns |
| **Pattern definitions** | Short descriptions + example charts |
| **Trading** | Top-3 recommendation pattern stats (15d BUY hit rate) |
| **Recommendations** | Picks tagged with winning pattern + confluence |
| **Recommendations → chart** | Highlights candles for pattern id (see `recommendation_chart.py`) |

### Recommendation-specific tuning

Config: `backend/app/data/recommendation_universe.json`

- Min pattern hit rate (~55%), eval/lookback days, tier/bucket minimums
- Pattern ranking boosts (e.g. Swing Structure, NR4, Engulfing)
- Exclusions (`pattern_exclude_ids`), max picks per pattern per day
- Net-profit gate after Indian delivery charges + STCG

---

## 3. How to run the application

### Prerequisites

- Python **3.11+**, PostgreSQL **15+**, Git
- See `docs/project-architecture/01-prerequisites.md`

### Local setup (first time)

```bash
git clone git@github-personal:sunilrenukaiah/trading.git
cd trading
python Setup.py          # venv, deps, .env, DB migrate
python scripts/run_app.py
```

Open **http://localhost:8501**

### Cloud (Streamlit)

- App: https://testnse.streamlit.app/
- Needs `DATABASE_URL` (e.g. Neon) in Streamlit secrets
- Market sync: sidebar **Refresh market data** or GitHub Action `Cloud Market Sync`

### Scheduled jobs (optional)

```bash
export DATABASE_URL='postgresql+asyncpg://...'
python scripts/cloud_jobs.py migrate
python scripts/cloud_jobs.py market-sync --force
python scripts/cloud_jobs.py recommendations   # after 6 PM IST window
```

Cron workflows (if enabled on GitHub): 3:45 PM & 6:00 PM IST market sync.

### Daily operator checklist

1. **Refresh market data** (Trading sidebar) — especially after holidays
2. After **6:00 PM IST** (trading day): **Run recommendation analysis**
3. During session **9:15–16:30 IST**: enable **Live polling (10s)** if bracket trades are open
4. After close: **Analysis & EOD** for bracket outcomes

---

## 4. Paper trading — detailed walkthrough

### Concepts

| Piece | Meaning |
|-------|---------|
| **Paper account** | Virtual cash (`PAPER_STARTING_CASH` in config) |
| **Order** | MARKET (instant) or LIMIT (pending until price crosses) |
| **Position** | Shares held, avg cost, unrealized P&L |
| **Trade plan** | Bracket: limit entry + target + stop (+ 3:25 PM exit) |
| **Rec vs Manual** | Rec = from Recommendations; Manual = sidebar order |

Service: `backend/app/services/paper_trading.py`  
Bracket plans: `backend/app/services/trade_plans.py`

### Path A — Manual paper trading

1. **Trading** tab → sync data (**Refresh market data**).
2. Sidebar **Place order**:
   - Symbol, BUY/SELL, MARKET or LIMIT, quantity, limit price if needed
3. **Positions** tab — see holdings, P&L (live if polling on).
4. **Orders** / **Trades** — session-scoped history.

Rules:

- Cannot sell more than held
- BUYs respect daily budget (`DAILY_TRADING_BUDGET_INR`)
- SELL blocked for symbols with active **Rec** bracket plans

### Path B — Recommendation bracket trading (main workflow)

1. **Evening (≥ 6:00 PM IST, trading day)** → **Recommendations** → **Run recommendation analysis**
   - Sets budget and model target %
   - Produces picks with buy ref, stop, model/actual sell, pattern
2. **Budget & orders** section → review allocation (shares per stock)
3. **Place trade** (one symbol) or **Place order for all**
   - Creates `PaperTradePlan` + **LIMIT BUY** at entry price
   - Status: `PENDING_ENTRY`
4. **Next session (market hours)**:
   - Turn on **Live polling (10s)** on Positions
   - Entry fills when session low ≤ limit (live) or EOD low (after sync)
   - Open plan (`OPEN`): exit at target, stop, or **3:25 PM IST** square-off
5. **Manual Sell is disabled** for Rec symbols — brackets manage exit.

### Bracket lifecycle (summary)

```
PENDING_ENTRY → (limit buy fills) → OPEN → TARGET_HIT | STOP_HIT | TIME_EXIT (3:25 PM)
```

- Valid levels: **stop < entry < target**
- One active plan per symbol per recommendation session (duplicate guard)
- **Reconcile brackets** button after downtime → `reconcile_session_brackets_after_downtime`

### Mid-day flow (optional)

**Mid day recommendation analysis** tab (11:45 AM–4:30 PM IST):

- Refreshes partial session OHLC
- Can recalibrate pending entry limits or open target/stop
- Does not overwrite morning DB snapshot

### Charges and P&L

- Fills do not deduct tax from cash (informational)
- Recommendations use Sharekhan-style delivery charges + STCG in projections
- **Paper trading trend** tab: Sharekhan vs Zerodha after-tax comparison

### API (if FastAPI running)

| Method | Path |
|--------|------|
| POST | `/api/paper/orders` |
| DELETE | `/api/paper/orders/{id}` |
| GET | `/api/paper/positions` |
| GET | `/api/paper/trades` |

---

## 5. Git: personal account via SSH (this repo)

Use **SSH keys**, not tokens in chat or in the repo. Fine-grained PATs (GitHub → Developer settings) are for **HTTPS/API**; for this workspace, SSH is recommended.

### One-time setup

```bash
# 1) Personal key
ssh-keygen -t ed25519 -C "your-email@example.com" -f ~/.ssh/id_ed25519_personal

# 2) Copy public key → GitHub (sunilrenukaiah) → Settings → SSH and GPG keys → New
pbcopy < ~/.ssh/id_ed25519_personal.pub

# 3) Host alias (~/.ssh/config)
cat >> ~/.ssh/config <<'EOF'
Host github-personal
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_ed25519_personal
  IdentitiesOnly yes
EOF

# 4) This clone
cd /path/to/trading
git remote set-url origin git@github-personal:sunilrenukaiah/trading.git
ssh -T git@github-personal

# 5) Commit identity (this repo only)
git config user.name "Your Name"
git config user.email "your-personal-email@example.com"
```

### Clone for a friend

```bash
git clone git@github-personal:sunilrenukaiah/trading.git
```

Friends need their own fork or read access; they use **their** SSH key on GitHub.

### If you use HTTPS + fine-grained PAT instead

- Never paste tokens into chat, commits, or Cursor
- Use `gh auth login` or Git credential manager; scope: **Contents** (read/write) on `sunilrenukaiah/trading`
- Revoke any exposed token immediately in GitHub → Developer settings → Fine-grained tokens

---

## 6. UI tour — all seven sidebar sections

The left **Navigate** radio selects the main page. On every page (when the database is connected), the sidebar also shows:

| Control | What it does |
|---------|----------------|
| **Refresh market data** | Starts a background **NIFTY250 OHLCV sync** (NSE → yfinance fallback). Required before backtests, recommendations, and fresh closes. Disabled while another background job runs. |
| **Background tasks** | Progress for sync, simulation, recommendations, etc. |
| Auto-sync caption | On trading days, app tries **3:45 PM** and **6:00 PM IST** sync (skips if today already synced after 4 PM). |

**Typical day:** sync → (evening) recommendations → (next session) place brackets + **live polling** → (after close) EOD + trend.

---

### 6.1 Trading (`NIFTY Paper Trading`)

**Purpose:** Paper portfolio, manual orders, open positions, orders/trades for today, NIFTY250 snapshot, optional market-data stats.

#### Main area

| Element | Action |
|---------|--------|
| **Portfolio summary** table | Daily budget, invested, cash, equity (market), unrealized P&L, gross realized P&L. |
| **Trading data** radio | Switches sub-views: **Positions · Orders · Trades · NIFTY250** (only the active tab loads heavy data). |
| **Trading page footer** radio | **Summary only** vs **Market data & simulation** (extra stats table). |

#### Sidebar (this page only)

| Control | Action |
|---------|--------|
| **Symbol** selectbox | Choose stock for chart / manual order. |
| **Days** slider (7–90) | History length for chart dialog. |
| **Show chart** | Opens daily OHLC dialog for selected symbol. |
| **Place order** — Side | BUY or SELL. |
| **Place order** — Type | MARKET or LIMIT. |
| **Quantity** | Integer shares. |
| **Limit price** | Shown only for LIMIT. |
| Warning (SELL) | If symbol has an active **Rec** bracket, sidebar SELL is blocked — exits are automatic. |
| **Submit order** | Places manual paper order (budget-checked on BUY). |

#### Positions sub-tab

| Control | Action |
|---------|--------|
| **Live polling (10s)** toggle | During 9:15–16:30 IST, polls NSE, runs bracket entry/target/stop and **3:25 PM** square-off. |
| **Fetch live prices** | One-shot quote refresh + bracket processing (redundant if polling on in session). |
| **Reconcile brackets** | Catch-up using NSE session high/low after downtime. |
| Column header buttons | Sort by symbol, qty, cost, open, high, current, P&L, target, stop, etc. |
| **Chart** (per row) | Intraday/position chart dialog. |
| **Sell** (Manual only) | MARKET sell full quantity at live price. |
| **Bracket** (Rec only) | Disabled — bracket manages exit. |

Color legend: **blue symbol** = recommendation bracket; **black** = manual; green/red pricing vs target/stop.

#### Orders sub-tab

- Today’s orders only (IST session).
- Auto **cleanup** banner if duplicate/stuck bracket orders were fixed.
- Columns: symbol, side, type, qty, status, current price (\* = live), target buy/sell from plan.
- **Cancel** on **PENDING** orders.

#### Trades sub-tab

- Table of today’s executed trades (symbol, side, qty, price, realized P&L, time).

#### NIFTY250 sub-tab

- All constituents: last close, day change %, profitable day, whether in **today’s recommendation** list (blue/orange highlights).

#### Market data & simulation (footer)

| Stat / message | Meaning |
|----------------|---------|
| Stocks with OHLCV | Count in DB. |
| OHLCV date range | Earliest–latest candle dates. |
| Last simulation | From Pattern backtest cache. |
| Top 3 patterns | From latest recommendation snapshot or backtest cache. |
| Sync progress / success / error | From last **Refresh market data**. |
| Stale recommendation warning | Prompts re-run on Recommendations tab if session date moved. |

---

### 6.2 Paper trading trend (`Paper Trading Trend`)

**Purpose:** Proof-of-performance over a rolling retention window (default ~30 days) — not for placing trades.

| Section / control | Action |
|-------------------|--------|
| **After-tax P&L & total value** | Sharekhan vs Zerodha realized after tax; total portfolio value at cost and incl. unrealized. |
| Expander **Tax & charge breakdown** | STT, stamp, brokerage, DP, exchange/GST, STCG — side by side. |
| **Refresh trend** | Reloads report from DB. |
| **Performance summary** metrics | Window return %, realized P&L, portfolio value, win rate, profitable days, closed trade count, best/worst day. |
| Charts | Cumulative P&L, daily P&L bars, daily win rate line. |
| **Daily results** table | Per-day closed trades, wins/losses, P&L, cumulative P&L, win rate, target/stop hit counts. |
| **Performance by pattern** | P&L and win rate grouped by pattern name (when trades exist). |
| **Trades by day** expanders | Drill-down list of each closed trade. |

Empty charts mean **no closed trades** in the window yet — place and close brackets or manual trades first.

---

### 6.3 Pattern backtest (`Pattern Backtesting`)

**Purpose:** Score all registered patterns on stored OHLCV.

| Control | Action |
|---------|--------|
| **Simulation universe** | Usually **NIFTY250** (stock count shown). |
| Section radio | **Today's validation** vs **30-day simulation**. |

#### Today's validation

| Control | Action |
|---------|--------|
| **Validate today's predictions** | Background job: patterns on lookback through yesterday, score vs today’s close. |
| Results | Pattern scorecard, bullish matrix (predicted vs actual), optional bearish expander. |

#### 30-day simulation

| Control | Action |
|---------|--------|
| **Hard refresh** | Re-run full eval in background (auto-backfills missing history). |
| **Cancel simulation** | While job running. |
| Cached caption | Today’s saved run unless hard refresh. |
| Expander **Patterns that will be tested** | Full pattern name list (when no cache). |
| Expander **Latest day from 30-day sim** | Same validation view for last sim day. |
| Rankings table + bar chart | Hit rate, avg correct/day, totals. |
| **Pattern detail** selectbox | Per-stock hit rates + predicted vs actual rows. |

One simulation per day is cached until **Hard refresh**.

---

### 6.4 Recommendations (`Recommendation Engine`)

**Purpose:** Build **tomorrow’s** trade plan from ranked patterns and budget.

| Control | Action |
|---------|--------|
| **Daily trading budget** | Total INR for allocation / bracket sizing. |
| **Model target max (%)** | Cap on model sell target above buy (from universe config default). |
| Evening caption / info | Analysis allowed after **6:00 PM IST** on trading days. |
| **Run recommendation analysis** | Background: rank patterns → scan tiers/buckets → allocate → **save DB snapshot**. |

After a run, **Recommendation section** radio:

#### Stock picks

| Control | Action |
|---------|--------|
| Top patterns table | 15d hit rate for top 3 patterns. |
| **Recommendation group** radio | Large / Mid / Small cap or price buckets (Below ₹100, etc.). |
| Pick table + **Chart** | Per-stock pattern chart (pattern zone, targets, stops). |
| Expander **Full details** | Wide table with tax columns. |

#### Budget & orders

| Control | Action |
|---------|--------|
| Allocation metrics | Budget, invested, net profit, expected profit\*, max loss. |
| Error banner | Blocks placement if expected profit negative after charges. |
| **Place order for all** | Bracket LIMIT buys for all pending valid lines. |
| Per-line **Place trade** | Single-symbol bracket plan. |
| Disabled states | Order placed · Invalid bracket · Unprofitable. |
| Expander **Full allocation breakdown** | Charges, STCG, per-line detail. |

#### Budget simulation

| Control | Action |
|---------|--------|
| Presets ₹25K–₹200K | Quick simulation budget. |
| **Simulation budget** input | What-if only — does not place orders. |
| Tables | Shares/investment at that budget; expanders for full breakdown and multi-budget share compare. |

---

### 6.5 Mid day recommendation analysis

**Purpose:** Intraday refresh ( **11:45 AM–4:30 PM IST** ) vs morning snapshot; optional recalibration orders.

| Control | Action |
|---------|--------|
| Budget metrics | Morning budget, invested, today’s realized P&L, **available for mid-day** (profits not reinvested). |
| **Model target max (%)** | Same role as morning tab. |
| **Run mid-day analysis** | Updates session OHLC, reruns engine, saves **separate** JSON cache (does not overwrite morning DB snapshot). |
| Section radio | **Analysis** vs **Place orders**. |

**Analysis:** comparison table (morning vs mid-day picks), mid-day allocation metrics.

**Place orders:** same placement/calibration semantics as Recommendations (pending entry → new limit; open → new target/stop) using mid-day lines.

Requires morning analysis on **Recommendations** first.

---

### 6.6 Analysis & EOD (`Analysis & EOD Report`)

**Purpose:** Post-close review of **recommendation bracket** batches.

| Control | Action |
|---------|--------|
| **Trade date** selectbox | Recommendation batch date. |
| **Refresh EOD analysis** | Recompute report for that date. |
| Summary metrics | Orders, entries, stop/target touches, exit types, missed targets, day P&L. |
| **Trade breakdown** table | Per-symbol status, entry, targets, exit, P&L. |
| **Executed trades that missed target** | Subset that did not reach target. |
| **Alternative patterns** | Other patterns that would have done better same day. |
| **Trades taken — peak vs exit** | Intraday high vs actual exit (after ~3:45 PM sync). |
| **NIFTY250 — profitable closes not recommended** | Movers you did not pick. |
| **Reasoning engine** expanders | Rule-based insights + **Suggested actions for tomorrow**. |

Many post-session blocks need **today’s OHLCV** from **Refresh market data**.

---

### 6.7 Pattern definitions (`Pattern Definitions`)

**Purpose:** Educational reference — not trading actions.

| Control | Action |
|---------|--------|
| **Category** filter | All or one category (Technical, Candlestick, etc.). |
| **Search patterns** | Filter by name, id, or formula text. |
| **Patterns shown** metric | Count after filters. |
| **Select pattern** | Pick one definition. |
| Detail view | Signal bias, pattern ID, lookback, **Formula**, **How it calculates**, synthetic **Example** chart. |
| Expander **All patterns in this view** | Summary table of filtered set. |

---

### 6.8 Suggested workflow for a new user

```text
1. Trading → Refresh market data (wait for success)
2. Pattern backtest → Hard refresh (optional, once) + Today's validation
3. After 6 PM IST → Recommendations → Run analysis
4. Recommendations → Budget & orders → Place trade(s)
5. Next session 9:15–16:30 → Trading → Positions → Live polling ON
6. After close → Analysis & EOD → Refresh; Paper trading trend → Refresh trend
```

---

## 7. Further reading (in repo)

### User journey (step-by-step)

| Guide | Topic |
|-------|--------|
| [docs/user-journey/README.md](user-journey/README.md) | Index |
| [01 — Paper trading](user-journey/01-paper-trading.md) | Brackets, manual, live polling |
| [02 — Run recommendations](user-journey/02-run-recommendations.md) | Evening analysis workflow |
| [03 — Place order](user-journey/03-place-order.md) | Bracket and manual placement |
| [04 — Profit and loss](user-journey/04-profit-and-loss.md) | Where to read P&L |
| [05 — How recommendations work](user-journey/05-how-recommendations-work.md) | Engine concepts |

### Architecture & ops

| Doc | Topic |
|-----|--------|
| `docs/project-architecture/11-paper-trading-and-brackets.md` | Brackets, safeguards, reconcile |
| `docs/project-architecture/12-recommendations-engine.md` | Ranking, buckets, snapshots |
| `docs/project-architecture/15-operations-runbook.md` | Sync, cron, incidents |
| `docs/MIGRATION.md` | Windows / Cursor setup |

---

*Generated for sharing — pattern list and UI sections reflect the Streamlit app in `backend/ui/dashboard.py` at doc commit time.*