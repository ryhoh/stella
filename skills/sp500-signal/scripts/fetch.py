"""Fetch S&P500 and VIX data via yfinance.

Returns a dict consumed by evaluate.py. No thresholds or user-specific config here.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class MarketSnapshot:
    ticker: str
    current: float
    prev_close: float
    history_close: list[float]  # oldest -> newest, at least 300 sessions
    vix: Optional[float]


def fetch(ticker: str = "^GSPC", lookback_days: int = 400) -> MarketSnapshot:
    """Fetch daily close history and latest VIX.

    TODO: implement with yfinance.
      import yfinance as yf
      data = yf.Ticker(ticker).history(period=f"{lookback_days}d")
      vix = yf.Ticker("^VIX").history(period="5d")["Close"].iloc[-1]
    """
    raise NotImplementedError("fetch(): yfinance integration pending")


if __name__ == "__main__":
    snap = fetch()
    print(f"{snap.ticker} current={snap.current} prev={snap.prev_close} vix={snap.vix}")
