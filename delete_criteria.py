from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DeleteCriteria:
    name_or_date: str = ""
    sport_name: str = ""
    winner_name: str = ""
    prize_low: float | None = None
    prize_high: float | None = None
    earnings_low: float | None = None
    earnings_high: float | None = None