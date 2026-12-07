#!/usr/bin/env python3
"""Backfill historical recommendation, simulation, and bracket EOD for paper P&L.

Usage (from repo root, DATABASE_URL set):

  # One trade session (prediction date):
  python scripts/backfill.py --date 2025-09-15

  # Last 60 trading days (oldest → newest), 60s pause between days:
  python scripts/backfill.py --days 60 --poll-interval 60

  # Skip bracket placement (snapshots + simulation only):
  python scripts/backfill.py --date 2025-09-15 --no-place

  # Ensure OHLCV is fresh first (polls subprocess until market-sync exits):
  python scripts/backfill.py --days 60 --sync-first --poll-interval 60
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"

sys.path.insert(0, str(BACKEND))
os.chdir(BACKEND)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
log = logging.getLogger("backfill")


def _parse_date(value: str) -> date:
    return date.fromisoformat(value[:10])


def _poll_subprocess(cmd: list[str], *, interval_sec: int, label: str) -> int:
    log.info("Starting %s: %s", label, " ".join(cmd))
    proc = subprocess.Popen(cmd)
    while True:
        rc = proc.poll()
        if rc is not None:
            log.info("%s finished exit=%s", label, rc)
            return int(rc)
        time.sleep(max(1, interval_sec))


async def _seed() -> None:
    from app.db.session import AsyncSessionLocal
    from app.services.ingestion import seed_instruments, seed_paper_account

    async with AsyncSessionLocal() as session:
        await seed_instruments(session)
        await seed_paper_account(session)


async def _run_days(
    days: list[date],
    *,
    budget_inr: float,
    max_target_profit_pct: float | None,
    replace: bool,
    run_simulation: bool,
    place_brackets: bool,
    poll_interval_sec: int,
) -> list:
    from app.services.historical_backfill import BackfillDayResult, backfill_trading_day

    await _seed()
    results: list[BackfillDayResult] = []
    total = len(days)
    for i, d in enumerate(days, start=1):
        log.info("=== Backfill %s (%s/%s) ===", d.isoformat(), i, total)
        result = await backfill_trading_day(
            d,
            budget_inr=budget_inr,
            max_target_profit_pct=max_target_profit_pct,
            replace=replace,
            run_simulation=run_simulation,
            place_brackets=place_brackets,
        )
        results.append(result)
        log.info(
            "Done %s picks=%s placed=%s filled=%s pnl=%.2f stats=%s",
            d,
            result.picks,
            result.plans_placed,
            result.entries_filled,
            result.day_realized_pnl,
            result.eod_stats,
        )
        if i < total and poll_interval_sec > 0:
            log.info("Waiting %ss before next day…", poll_interval_sec)
            await asyncio.sleep(poll_interval_sec)
    return results


def _print_summary(results: list) -> None:
    if not results:
        return
    log.info("--- Daily realized P&L (paper brackets) ---")
    profitable = 0
    total_pnl = 0.0
    for r in results:
        mark = "+" if r.day_realized_pnl > 0 else ""
        log.info(
            "%s %s%s picks=%s plans=%s",
            r.prediction_date.isoformat(),
            mark,
            f"{r.day_realized_pnl:.2f}",
            r.picks,
            r.plans_placed,
        )
        if r.day_realized_pnl > 0:
            profitable += 1
        total_pnl += r.day_realized_pnl
    log.info(
        "Summary: %s days, %s profitable, total P&L %.2f",
        len(results),
        profitable,
        total_pnl,
    )


def main(argv: list[str] | None = None) -> int:
    from app.config import settings
    from app.services.historical_backfill import trading_days_back

    parser = argparse.ArgumentParser(description="Backfill recommendations + simulation + EOD")
    parser.add_argument(
        "--date",
        type=_parse_date,
        help="Trade session / prediction date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--days",
        type=int,
        help="Backfill this many trading days ending at --end or last completed day",
    )
    parser.add_argument(
        "--end",
        type=_parse_date,
        help="Last trading session to include (default: last completed NSE day)",
    )
    parser.add_argument("--budget-inr", type=float, default=None)
    parser.add_argument("--max-target-profit-pct", type=float, default=None)
    parser.add_argument(
        "--no-replace",
        action="store_true",
        help="Keep existing snapshot/plans for a date instead of clearing",
    )
    parser.add_argument("--no-simulation", action="store_true")
    parser.add_argument(
        "--no-place",
        action="store_true",
        help="Save recommendation snapshot only (no paper brackets / EOD replay)",
    )
    parser.add_argument(
        "--poll-interval",
        type=int,
        default=60,
        help="Seconds to wait between days in a multi-day run (default: 60)",
    )
    parser.add_argument(
        "--sync-first",
        action="store_true",
        help="Run scripts/cloud_jobs.py market-sync --force before backfill",
    )
    parser.add_argument(
        "--sync-poll-interval",
        type=int,
        default=60,
        help="Poll interval while market-sync subprocess runs (default: 60)",
    )

    args = parser.parse_args(argv)
    if not args.date and not args.days:
        parser.error("Provide --date or --days")

    safe = settings.database_url.split("@")[-1] if "@" in settings.database_url else "?"
    log.info("Database target: %s", safe)

    if args.sync_first:
        rc = _poll_subprocess(
            [sys.executable, str(ROOT / "scripts" / "cloud_jobs.py"), "market-sync", "--force"],
            interval_sec=args.sync_poll_interval,
            label="market-sync",
        )
        if rc != 0:
            log.error("market-sync failed")
            return rc

    budget = args.budget_inr
    if budget is None:
        budget = float(settings.daily_trading_budget_inr)

    if args.date:
        day_list = [args.date]
    else:
        from app.services.market_calendar import last_completed_trading_day

        end = args.end or last_completed_trading_day()
        day_list = trading_days_back(count=args.days, end=end)

    results = asyncio.run(
        _run_days(
            day_list,
            budget_inr=budget,
            max_target_profit_pct=args.max_target_profit_pct,
            replace=not args.no_replace,
            run_simulation=not args.no_simulation,
            place_brackets=not args.no_place,
            poll_interval_sec=max(0, args.poll_interval),
        )
    )
    _print_summary(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())