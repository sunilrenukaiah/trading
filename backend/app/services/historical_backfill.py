"""Historical recommendation + simulation + paper bracket replay for one trade date."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
import pandas as pd
from sqlalchemy import delete, select

from app.db.ui_session import ui_session
from app.models import (
    PaperOrder,
    PaperTrade,
    PaperTradePlan,
    RecommendationSnapshot,
    TradePlanStatus,
)
from app.services.backtest import BacktestEngine, min_candles_for_simulation
from app.services.budget_allocator import allocate_budget
from app.services.market_calendar import (
    IST,
    get_next_trading_day,
    get_previous_trading_day,
    is_trading_day,
    last_completed_trading_day,
)
from app.services.recommendation_cache import save_recommendation_snapshot
from app.services.recommendation_engine import (
    load_market_universe_candles_from_db,
    partition_symbol_data_by_tier,
    refresh_market_universe_symbol_set,
    run_recommendation_engine,
    universe_config,
)

log = logging.getLogger(__name__)


def analysis_evening_for_prediction(prediction_date: date) -> date:
    """Calendar evening when picks for ``prediction_date`` would have been built."""
    if not is_trading_day(prediction_date):
        raise ValueError(f"{prediction_date} is not an NSE trading day")
    probe = get_previous_trading_day(prediction_date)
    for _ in range(12):
        if get_next_trading_day(probe) == prediction_date:
            return probe
        probe = get_previous_trading_day(probe)
    raise ValueError(f"Could not resolve analysis evening for session {prediction_date}")


def trading_days_back(*, count: int, end: date | None = None) -> list[date]:
    """Up to ``count`` trading days ending at ``end`` (inclusive), oldest first."""
    if count < 1:
        return []
    anchor = end or last_completed_trading_day()
    found: list[date] = []
    probe = anchor
    while len(found) < count and probe >= date(2000, 1, 1):
        if is_trading_day(probe):
            found.append(probe)
        probe -= timedelta(days=1)
    return sorted(found)


def _truncate_frames(
    data: dict[str, pd.DataFrame],
    through: date,
) -> dict[str, pd.DataFrame]:
    out: dict[str, pd.DataFrame] = {}
    for symbol, df in data.items():
        if df is None or df.empty:
            continue
        col = df["trade_date"]
        if pd.api.types.is_datetime64_any_dtype(col):
            dates = col.dt.date
        else:
            dates = col.apply(lambda x: x.date() if hasattr(x, "date") else x)
        trimmed = df.loc[dates <= through].reset_index(drop=True)
        if not trimmed.empty:
            out[symbol] = trimmed
    return out


@dataclass
class BackfillDayResult:
    prediction_date: date
    analysis_date: date
    data_through: date | None
    picks: int
    plans_placed: int
    entries_filled: int
    eod_stats: dict[str, int]
    day_realized_pnl: float
    simulation_saved: bool


async def _clear_prediction_day(prediction_date: date) -> None:
    async with ui_session() as session:
        account_id = (
            await session.scalar(
                select(PaperTradePlan.account_id)
                .where(PaperTradePlan.recommendation_date == prediction_date)
                .limit(1)
            )
        )
        plans = (
            await session.scalars(
                select(PaperTradePlan).where(
                    PaperTradePlan.recommendation_date == prediction_date
                )
            )
        ).all()
        order_ids = {
            oid
            for plan in plans
            for oid in (plan.entry_order_id, plan.exit_order_id)
            if oid is not None
        }
        if order_ids:
            await session.execute(delete(PaperTrade).where(PaperTrade.order_id.in_(order_ids)))
            await session.execute(delete(PaperOrder).where(PaperOrder.id.in_(order_ids)))
        await session.execute(
            delete(PaperTradePlan).where(PaperTradePlan.recommendation_date == prediction_date)
        )
        await session.execute(
            delete(RecommendationSnapshot).where(
                RecommendationSnapshot.prediction_date == prediction_date
            )
        )
        await session.commit()
        if account_id:
            log.info("Cleared prior snapshot/plans for %s", prediction_date)


async def backfill_trading_day(
    prediction_date: date,
    *,
    budget_inr: float,
    max_target_profit_pct: float | None = None,
    replace: bool = True,
    run_simulation: bool = True,
    place_brackets: bool = True,
) -> BackfillDayResult:
    """
    Replay one session: evening rec (as-of analysis evening) → optional sim cache → bracket EOD.
    """
    from app.services.paper_trading import PaperTradingService
    from app.services.trade_plans import TradePlanService

    analysis_date = analysis_evening_for_prediction(prediction_date)
    as_of = datetime.combine(analysis_date, time(18, 30), IST)
    data_through = analysis_date

    if replace:
        await _clear_prediction_day(prediction_date)

    allowed = refresh_market_universe_symbol_set()
    cfg = universe_config()
    min_rows = min_candles_for_simulation(
        int(cfg.get("lookback_days", 30)),
        int(cfg.get("eval_days", 30)),
    )

    async with ui_session() as session:
        raw = await load_market_universe_candles_from_db(
            session, min_rows=min_rows, allowed=allowed
        )

    trimmed = _truncate_frames(raw, data_through)
    if not trimmed:
        raise RuntimeError(
            f"No OHLCV through {data_through} — run market-sync before backfill."
        )

    tier_data = partition_symbol_data_by_tier(trimmed)

    report = run_recommendation_engine(
        tier_data,
        ranking_data_by_tier=tier_data,
        bucket_symbol_data=trimmed,
        max_target_profit_pct=max_target_profit_pct,
        as_of=as_of,
    )
    if report.prediction_date != prediction_date:
        log.warning(
            "Engine prediction %s != requested %s — overriding",
            report.prediction_date,
            prediction_date,
        )
        report.prediction_date = prediction_date

    allocation = allocate_budget(
        report,
        budget_inr,
        tier_budget_split_pct=cfg.get("tier_budget_split_pct", 33.33),
    )

    async with ui_session() as session:
        await save_recommendation_snapshot(
            session,
            report,
            allocation,
            budget_inr=budget_inr,
            max_target_profit_pct=max_target_profit_pct or report.max_target_profit_pct,
            analysis_date=analysis_date,
        )

    simulation_saved = False
    if run_simulation:
        engine = BacktestEngine(symbols=sorted(trimmed.keys()))
        async with ui_session() as session:
            sim_report = await asyncio_to_thread_run(engine, trimmed)
            await engine.persist(session, sim_report, simulation_date=analysis_date)
            simulation_saved = True

    plans_placed = 0
    entries_filled = 0
    eod_stats: dict[str, int] = {}

    if place_brackets and allocation.lines:
        async with ui_session() as session:
            tp = TradePlanService(session)
            for line in allocation.lines:
                try:
                    await tp.place_recommendation_plan(
                        line,
                        prediction_date,
                        budget_inr=budget_inr,
                    )
                    plans_placed += 1
                except Exception as exc:
                    log.warning("Skip place %s: %s", line.symbol, exc)

            entries_filled = await tp.fill_pending_entries_from_session_bar(prediction_date)
            eod_stats = await tp.process_eod_for_recommendation_session(prediction_date)
            pending_left = (
                await session.scalars(
                    select(PaperTradePlan).where(
                        PaperTradePlan.recommendation_date == prediction_date,
                        PaperTradePlan.status == TradePlanStatus.PENDING_ENTRY,
                    )
                )
            ).all()
            for plan in pending_left:
                await tp._cancel_pending_entry_plan(plan)

            paper = PaperTradingService(session)
            day_pnl = float(await paper.day_realized_pnl_from_trades(prediction_date))
    else:
        day_pnl = 0.0

    picks = len(allocation.lines)

    return BackfillDayResult(
        prediction_date=prediction_date,
        analysis_date=analysis_date,
        data_through=report.data_through_date,
        picks=picks,
        plans_placed=plans_placed,
        entries_filled=entries_filled,
        eod_stats=eod_stats,
        day_realized_pnl=day_pnl,
        simulation_saved=simulation_saved,
    )


async def asyncio_to_thread_run(engine: BacktestEngine, trimmed: dict[str, pd.DataFrame]):
    import asyncio

    return await asyncio.to_thread(engine.run_on_data, trimmed, None, 0.0)