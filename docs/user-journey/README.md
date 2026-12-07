# User journey guides

Step-by-step guides for the Streamlit app ([testnse.streamlit.app](https://testnse.streamlit.app/)). Use the left **Navigate** radio to switch pages.

| Guide | What you will learn |
|-------|---------------------|
| [01 — Paper trading](01-paper-trading.md) | Virtual account, brackets vs manual, live polling, end-of-day behavior |
| [02 — Run recommendations](02-run-recommendations.md) | When and how to run the evening analysis, budget, and sections |
| [03 — Place order](03-place-order.md) | Bracket orders from recommendations, manual orders, cancel, mid-day |
| [04 — Profit and loss](04-profit-and-loss.md) | Where to read P&L, colors, after-tax, trend window |
| [05 — How recommendations work](05-how-recommendations-work.md) | Patterns, filters, ranking, allocation (conceptual) |

### Animated walkthroughs & video

| Format | Location |
|--------|-----------|
| **HTML** (autoplay, Streamlit-style UI) | [animations/](animations/README.md) — open `01-paper-trading.html` … `05-how-recommendations-work.html` in a browser |
| **MP4** (optional export) | `python scripts/export_journey_videos.py` → [videos/](videos/) (Pillow + ffmpeg) |

**Companion docs**

- [Share guide — patterns & overview](../SHARE_GUIDE_PATTERNS_AND_PAPER_TRADING.md)
- [UI tour — all seven sections](../SHARE_GUIDE_PATTERNS_AND_PAPER_TRADING.md#6-ui-tour--all-seven-sidebar-sections)
- Architecture: [paper trading & brackets](../project-architecture/11-paper-trading-and-brackets.md), [recommendations engine](../project-architecture/12-recommendations-engine.md)

**Suggested first week**

```text
Day 0 (evening): Refresh market data → Run recommendation analysis
Day 1 (morning):  Budget & orders → Place trade(s) → Trading → Live polling ON
Day 1 (evening):  Analysis & EOD → Paper trading trend
```