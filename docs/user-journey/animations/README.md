# User journey animations

Two ways to view each guide as motion:

## 1. Interactive HTML (recommended)

Open in a browser (double-click or `open docs/user-journey/animations/01-paper-trading.html`). Steps auto-advance every ~4.5 seconds; use **Pause**, **Previous**, **Next**.

| File | Guide |
|------|--------|
| [01-paper-trading.html](01-paper-trading.html) | [01-paper-trading.md](../01-paper-trading.md) |
| [02-run-recommendations.html](02-run-recommendations.html) | [02-run-recommendations.md](../02-run-recommendations.md) |
| [03-place-order.html](03-place-order.html) | [03-place-order.md](../03-place-order.md) |
| [04-profit-and-loss.html](04-profit-and-loss.html) | [04-profit-and-loss.md](../04-profit-and-loss.md) |
| [05-how-recommendations-work.html](05-how-recommendations-work.html) | [05-how-recommendations-work.md](../05-how-recommendations-work.md) |

**Record your own MP4:** fullscreen the browser tab → macOS **Screenshot** app → **Record**, or share the HTML file as-is.

## 2. Generated MP4 (repo)

From repo root (needs **Pillow** and **ffmpeg**):

```bash
pip install Pillow
python scripts/export_journey_videos.py
```

Outputs land in [../videos/](../videos/) (`01-paper-trading.mp4`, …).

Step timing and copy come from [journeys.json](journeys.json). HTML walkthroughs use richer mock UI; MP4s use the same step order with a simplified frame layout.

## Note on AI video

Cursor cloud video generation is not enabled on this account. These animations are **accurate to the Streamlit labels** in `backend/ui/dashboard.py`, not generic stock footage.