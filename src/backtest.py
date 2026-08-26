# -*- coding: utf-8 -*-
"""Backtest-Bausteine: Ausfuehrungslogik, Kennzahlen, kanonische Splice-Serie.

Ausfuehrungslogik (Paper §3.3)::

    r_t = pos_{t-1} * ln(P_t / P_{t-1}) - |pos_{t-1} - pos_{t-2}| * COST

Das ``shift(1)`` ist die einwoechige Ausfuehrungsverzoegerung: Das
Freitagssignal wird erst in der Folgewoche verdient. Kosten fallen auf die
Positionsaenderung an, nicht auf den Bestand.

Kanonische Positionsserie (``output/splice_backtest.csv``): validierte
Original-Historie bis 26.12.2025, ab 2026 die neue Pipeline
(Sensor-Vorfall; DECISIONS.md #sensor und #splice).

Aufruf::

    python src/backtest.py
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

import params as P

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "output")


def run_backtest(
    signal: pd.Series, futures_return: pd.Series, cost_bp: float = P.COST_BP
) -> pd.Series:
    """Wochen-PnL einer Signalserie auf dem Bund-Future (nach Kosten)."""
    position = signal.clip(-P.SCORE_CLIP, P.SCORE_CLIP).shift(P.EXECUTION_LAG_WEEKS)
    position = position.reindex(futures_return.index)
    return (position * futures_return - position.diff().abs() * cost_bp / 1e4).dropna()


def sharpe(pnl: pd.Series) -> float:
    """Annualisierte Sharpe-Ratio (52 Wochen)."""
    return float(pnl.mean() / pnl.std() * np.sqrt(52))


def newey_west_t(pnl: pd.Series, lags: int = 4) -> float:
    """Newey-West-t-Statistik des Wochenmittels (Standard: 4 Lags)."""
    centered = pnl - pnl.mean()
    n = len(pnl)
    variance = (centered @ centered) / n
    for lag in range(1, lags + 1):
        weight = 1 - lag / (lags + 1)
        variance += 2 * weight * (centered.iloc[lag:].values @ centered.iloc[:-lag].values) / n
    return float(pnl.mean() / np.sqrt(variance / n))


def max_drawdown(pnl: pd.Series) -> float:
    """Maximaler Drawdown der kumulierten (additiven) Wochenrenditen."""
    cumulative = pnl.cumsum()
    return float((cumulative - cumulative.cummax()).min())


def summary(pnl: pd.Series) -> dict:
    """Kennzahlen-Zeile fuer Tabellen und Reports."""
    return {
        "Sharpe": round(sharpe(pnl), 2),
        "t_NW": round(newey_west_t(pnl), 2),
        "MaxDD_%": round(100 * max_drawdown(pnl), 1),
        "AnnRet_%": round(100 * pnl.mean() * 52, 2),
        "AnnVol_%": round(100 * pnl.std() * np.sqrt(52), 2),
    }


def main() -> None:
    """Kanonischen Backtest (Splice-Serie) rechnen und Kennzahlen drucken."""
    bbg = pd.read_csv(
        os.path.join(BASE, "data", "bbg_daily_v2.csv"), index_col=0, parse_dates=True
    ).sort_index()
    weekly_price = bbg["RX1 Comdty"].dropna().resample(P.WEEKLY_RULE).last()
    futures_return = np.log(weekly_price).diff()

    splice = pd.read_csv(os.path.join(OUT, "splice_backtest.csv"), index_col=0, parse_dates=True)[
        "pos"
    ].dropna()
    pnl = run_backtest(splice, futures_return)
    passive = futures_return.reindex(pnl.index)

    print("Duration-Buch PF-5F (Splice, seit 2007):", summary(pnl))
    print("Bund-Future long-only              :", summary(passive.dropna()))
    print(
        f"Kalenderjahr 2022: Buch {pnl.loc['2022'].sum()*100:+.1f}% "
        f"vs. long-only {passive.loc['2022'].sum()*100:+.1f}%"
    )


if __name__ == "__main__":
    main()
