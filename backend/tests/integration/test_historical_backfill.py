"""Historical backfill helpers."""

from __future__ import annotations

from datetime import date

import pytest


@pytest.mark.quick
def test_analysis_evening_for_monday_prediction() -> None:
    from app.services.historical_backfill import analysis_evening_for_prediction

    # Mon 2025-09-15 → picks built Fri 2025-09-12 evening
    assert analysis_evening_for_prediction(date(2025, 9, 15)) == date(2025, 9, 12)


@pytest.mark.quick
def test_trading_days_back_count() -> None:
    from app.services.historical_backfill import trading_days_back

    days = trading_days_back(count=5, end=date(2025, 9, 15))
    assert len(days) == 5
    assert days[-1] == date(2025, 9, 15)
    assert days == sorted(days)