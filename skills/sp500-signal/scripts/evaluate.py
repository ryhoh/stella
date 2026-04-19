"""Evaluate buy-in ladder against a MarketSnapshot.

Pure logic. Reads thresholds from a config dict (loaded from .private/investment.yml
by the caller). Does not touch files or make network calls.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Signal:
    kind: str  # "fire" | "watch" | "cooldown" | "unknown"
    amount: int = 0
    trigger_pct: Optional[float] = None
    reason: str = ""
    next_trigger_pct: Optional[float] = None
    gap_to_next_pct: Optional[float] = None


def drawdown_from_high(history_close: list[float], window: int = 60) -> float:
    """Return % deviation of latest close from the max of the last `window` sessions."""
    if len(history_close) < window + 1:
        return 0.0
    recent = history_close[-window:]
    high = max(recent)
    current = history_close[-1]
    return (current - high) / high * 100.0


def sma(history_close: list[float], window: int) -> Optional[float]:
    if len(history_close) < window:
        return None
    return sum(history_close[-window:]) / window


def consecutive_below(history_close: list[float], threshold_pct: float, window: int = 60) -> int:
    """Count trailing days where drawdown_from_high <= threshold_pct."""
    count = 0
    for i in range(len(history_close) - 1, window, -1):
        high = max(history_close[i - window : i])
        dd = (history_close[i] - high) / high * 100.0
        if dd <= threshold_pct:
            count += 1
        else:
            break
    return count


def evaluate(
    history_close: list[float],
    vix: Optional[float],
    config: dict,
    days_since_last_buy: Optional[int] = None,
) -> Signal:
    """Walk the ladder top-down, return the deepest firing step.

    TODO: full implementation. Sketch:
      1. If days_since_last_buy is not None and < config["cooldown_days"] -> cooldown.
      2. Compute current dd = drawdown_from_high(history_close).
      3. For each rung in config["ladder"], check trigger / confirm_days / vix_override.
      4. Pick the deepest firing rung. If none, return watch with gap info.
    """
    raise NotImplementedError("evaluate(): ladder walk pending")
