from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime

@dataclass
class TournamentRecord:
    tournament_name: str
    held_on: datetime
    sport_name: str
    winner_fullname: str
    prize_amount: float

    @property
    def winner_earnings(self) -> float:
        return  round (self.prize_amount*0.6, 2)

    def matches_name_or_date(self, text:str) -> bool:
        text=text.strip().lower()

        if not text:
            return True
        return (
            text in self.tournament_name.lower()
            or text in self.held_on.strftime("%m/%d/%Y").lower()
            or text in self.held_on.isoformat().lower()
        )


    def matches_sport_or_winner(self, sport:str, winner:str) -> bool:
        sport=sport.strip().lower()
        winner=winner.strip().lower()

        if not sport and not winner:
            return True

        if sport:
            sport_ok = sport in self.sport_name.lower()
        else:
            sport_ok=False
        if winner:
            winner_ok = winner in self.winner_fullname.lower()
        else:
            winner_ok=False
        return sport_ok or winner_ok

    def matches_prize_range(self, low:float|None, high:float|None) -> bool:
        if low is not None and self.prize_amount < low:
            return False
        if high is not None and self.prize_amount > high:
            return False
        return True

    def matches_earnings_range(self, low: float | None, high: float | None) -> bool:
        earnings = self.winner_earnings
        if low is not None and earnings < low:
            return False
        if high is not None and earnings > high:
            return False
        return True
    def to_dict (self):
        return {
            "tournament_name": self.tournament_name,
            "held_on": self.held_on,
            "sport_name": self.sport_name,
            "winner_fullname": self.winner_fullname,
            "prize_amount": self.prize_amount,
            "winner_earnings": self.winner_earnings,
        }

