# -*- coding: utf-8 -*-
"""Faktor RV: sieben vol-neutrale Spread-Buecher (Relative Value).

Jedes Buch ist ein Spread aus zwei Beinen. Konstruktion (Paper §5.4):

1. Beide Bein-Renditen durch ihre eigene 52-Wochen-Vol teilen (eine Woche
   verzoegert) -> vol-neutral, Beitrag zur Netto-Duration ~ 0.
2. Spread auf ``params.RV_TARGET_VOL`` (5 % p.a.) skalieren.
3. Signal je Buch = 1/2 Value + 1/2 Carry:
   Value  = -tanh(z156(26-Wochen-Aenderung des kumulierten Spreads))
   ("gerade gereichert -> verkaufen"),
   Carry  = tanh(z156(Rendite Long-Bein - Rendite Short-Bein)).
4. Eine Woche Verzoegerung, 2 bp Kosten (zwei Beine).

Der Sleeve verdient in den Spreads und steht in der Score-Zeile als 0 —
er enthaelt sich bei der Richtungsfrage (DECISIONS.md #div5).

Datenvarianten
--------------
* ``BOOKS_BBG`` (Standard): 5 der 7 Buecher aus Bloomberg-Daten
  (DU1/OE1/RX1/TY1-Futures; DE/IT/FR-Rendite-Proxys ``-dy * 9.5 / 100``).
* Die Original-Spezifikation mit allen 7 Buechern (zusaetzlich Bund–Gilt
  ``FLGc1`` und Bund–JGB ``JGBc1``) benoetigt die Refinitiv-Beine; sie ist
  gegen die produktive Serie verifiziert (Korrelation 1.0000) und in der
  Entwicklungshistorie dokumentiert.

Aufruf::

    python src/rv.py
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

import params as P
from signals import weekly, zscore

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

#: Buecher der Bloomberg-Variante: Name -> (Long-Bein, Short-Bein).
BOOKS_BBG = {
    "CURVE": ("SCHATZ", "BUND"),  # DE 2J vs. 10J (Steilheit)
    "BOBL": ("BOBL", "BUND"),  # DE 5J vs. 10J (Steilheit)
    "XU": ("BUND", "UST"),  # DE vs. US 10J
    "PERIPH": ("DE10", "IT10"),  # DE vs. IT 10J
    "OAT": ("DE10", "FR10"),  # DE vs. FR 10J
}


def build_legs() -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    """Bein-Wochenrenditen und zugehoerige Renditen (fuer Carry) laden.

    Futures-Beine: Log-Renditen der Front-Kontrakte. Rendite-Proxy-Beine
    (10J-Benchmarks ohne Future in Bloomberg): ``-dy * CTD_DURATION / 100``,
    geklippt auf ``params.RV_YIELD_CLIP`` (Benchmark-Wechsel).
    """
    futures = pd.read_csv(
        os.path.join(DATA, "duration_futures.csv"), index_col=0, parse_dates=True
    ).sort_index()
    curves = pd.read_csv(
        os.path.join(DATA, "govt_curves.csv"), index_col=0, parse_dates=True
    ).sort_index()

    def yield_leg(ticker: str) -> pd.Series:
        return (-weekly(curves[ticker]).diff() * P.CTD_DURATION_YEARS / 100).clip(
            -P.RV_YIELD_CLIP, P.RV_YIELD_CLIP
        )

    legs = pd.DataFrame(
        {
            "BUND": np.log(weekly(futures["RX1 Comdty"].dropna())).diff(),
            "BOBL": np.log(weekly(futures["OE1 Comdty"].dropna())).diff(),
            "SCHATZ": np.log(weekly(futures["DU1 Comdty"].dropna())).diff(),
            "UST": np.log(weekly(futures["TY1 Comdty"].dropna())).diff(),
            "DE10": yield_leg("GTDEM10Y Govt"),
            "IT10": yield_leg("GTITL10Y Govt"),
            "FR10": yield_leg("GTFRF10Y Govt"),
        }
    )
    yields = {
        "BUND": weekly(curves["GTDEM10Y Govt"]),
        "BOBL": weekly(curves["GTDEM5Y Govt"]),
        "SCHATZ": weekly(curves["GTDEM2Y Govt"]),
        "UST": weekly(curves["USGG10YR Index"]),
        "DE10": weekly(curves["GTDEM10Y Govt"]),
        "IT10": weekly(curves["GTITL10Y Govt"]),
        "FR10": weekly(curves["GTFRF10Y Govt"]),
    }
    return legs, yields


def vol_neutral_spread(legs: pd.DataFrame, long_leg: str, short_leg: str) -> pd.Series:
    """Vol-neutraler Spread auf Zielvol skaliert (Schritte 1–2 der Doku)."""
    vol_long = legs[long_leg].rolling(P.RV_LEG_VOL_WEEKS).std().shift(1) + 1e-9
    vol_short = legs[short_leg].rolling(P.RV_LEG_VOL_WEEKS).std().shift(1) + 1e-9
    spread = legs[long_leg] / vol_long - legs[short_leg] / vol_short
    spread_vol = spread.rolling(P.RV_LEG_VOL_WEEKS).std().shift(1) + 1e-9
    return P.RV_TARGET_VOL / np.sqrt(52) * spread / spread_vol


def book_signal(spread: pd.Series, yield_diff: pd.Series) -> pd.Series:
    """Signal je Buch: 1/2 Value + 1/2 Carry, geklippt auf +-1."""
    value = -np.tanh(zscore(spread.cumsum().diff(P.RV_VALUE_WINDOW_WEEKS)))
    carry = np.tanh(zscore(yield_diff))
    return (0.5 * value + 0.5 * carry).clip(-1, 1)


def compute_rv() -> tuple[pd.DataFrame, pd.Series]:
    """Alle Buecher rechnen; (Signale je Buch, Sleeve-Rendite) zurueckgeben."""
    legs, yields = build_legs()
    signal_frame, returns = {}, {}
    for name, (long_leg, short_leg) in BOOKS_BBG.items():
        spread = vol_neutral_spread(legs, long_leg, short_leg)
        signal = book_signal(spread, yields[long_leg] - yields[short_leg])
        position = signal.shift(P.EXECUTION_LAG_WEEKS)
        returns[name] = (position * spread - position.diff().abs() * P.RV_COST_BP / 1e4).loc[
            P.EVAL_START :
        ]
        signal_frame[name] = signal
    sleeve_return = pd.DataFrame(returns).mean(axis=1)
    return pd.DataFrame(signal_frame), sleeve_return


def main() -> None:
    """Sleeve rechnen und Kennzahlen je Buch drucken."""
    from backtest import summary

    signals, sleeve = compute_rv()
    print("RV-Signale, letzte Woche:")
    print(signals.dropna().iloc[-1].round(2).to_string())
    print("\nSleeve gesamt:", summary(sleeve.dropna()))
    print("Beitrag zur Netto-Duration: 0 (konstruktionsbedingt)")


if __name__ == "__main__":
    main()
