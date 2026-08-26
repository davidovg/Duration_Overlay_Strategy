# -*- coding: utf-8 -*-
"""Kern-Pipeline des Duration-Overlay: Daten -> Topologie/Geometrie -> Faktoren -> Score.

Rechnet aus den Rohdaten (Bloomberg-Wochenabzug, Fed-H.10-FX, optionale
Refinitiv-FX-Bruecke) die fuenf Faktoren und den finalen Score:

* ``LG``   – strukturell long, skaliert mit Gravitationsradius und Netz-Dichte
* ``TS``   – Topologie-Schalter (Trend-Ensemble im dichten Netz, sonst Carry/REV)
* ``REV``  – 4-Wochen-Gegenbewegung
* ``FUEL`` – vier Makro-Brennstoffe (CESI, Rohstoffe, 5y5y, Zinspfad)
* ``RV``   – Spread-Buecher (eigenes Modul :mod:`rv`; Beitrag zur
  Netto-Duration konstruktionsbedingt 0, daher hier nicht enthalten)

Score: ``PF-5 = (LG + TS + REV + FUEL + 0) / 5`` sowie ``PF-5F`` mit
FIRE-Bremse auf LG. Ergebnis wird nach ``output/recovery_signals.csv``
geschrieben und vom Wochenreport, Dashboard und Notebook konsumiert.

Aufruf::

    python src/signals.py

Alle Modellparameter sind zentral in :mod:`params` definiert und in
``PARAMETERS.md`` fachlich hergeleitet. Methodik: Paper ``paper/main.tex``.
"""

from __future__ import annotations

import os

import networkx as nx
import numpy as np
import pandas as pd

import params as P

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "output")

#: Optionale Refinitiv-FX-Bruecke (Monatsfenster); ``None`` = nur Fed H.10.
RFT_BRIDGE_CSV: str | None = os.path.join(DATA, "rft_daily_all.csv")

#: RIC-Zuordnung der EUR-Kreuzkurse in der Refinitiv-Bruecke.
RFT_FX_RICS = {
    "USD": "EUR=",
    "JPY": "EURJPY=R",
    "GBP": "EURGBP=R",
    "CHF": "EURCHF=R",
    "SEK": "EURSEK=R",
    "NOK": "EURNOK=R",
    "AUD": "EURAUD=R",
    "CAD": "EURCAD=R",
}

#: Fed-H.10-Laendernamen -> ISO-Code (alle Reihen des Mirrors: Einheiten je USD).
H10_COUNTRIES = {
    "Japan": "JPY",
    "United Kingdom": "GBP",
    "Switzerland": "CHF",
    "Sweden": "SEK",
    "Norway": "NOK",
    "Australia": "AUD",
    "Canada": "CAD",
}


def zscore(series: pd.Series, window: int = P.ZSCORE_WINDOW_WEEKS) -> pd.Series:
    """Rollierender z-Score gegen die eigene Historie (kein Look-Ahead).

    Parameters
    ----------
    series : pd.Series
        Wochenreihe der Zustandsgroesse.
    window : int
        Fensterlaenge in Wochen (Standard: ``params.ZSCORE_WINDOW_WEEKS``).
    """
    mean = series.rolling(window, min_periods=window // 3).mean()
    std = series.rolling(window, min_periods=window // 3).std()
    return (series - mean) / std


def weekly(series: pd.Series) -> pd.Series:
    """Tagesreihe auf Freitagsschluss ziehen (``params.WEEKLY_RULE``)."""
    return series.resample(P.WEEKLY_RULE).last()


# ---------------------------------------------------------------------------
# 1) Datenquellen
# ---------------------------------------------------------------------------
def load_bloomberg() -> pd.DataFrame:
    """Bloomberg-Masterdatei (taeglich, alle Modell-Ticker) laden."""
    return pd.read_csv(
        os.path.join(DATA, "bbg_daily_v2.csv"), index_col=0, parse_dates=True
    ).sort_index()


def load_fx() -> pd.DataFrame:
    """EUR-Kreuzkurse bauen: Fed H.10, optional mit Refinitiv-Bruecke verlaengert.

    H.10 (GitHub-Mirror ``datasets/exchange-rates``) quotiert alle Reihen in
    *Einheiten je USD*; EUR-Kreuz = (Waehrung je USD) / (EUR je USD).
    Die Bruecke wird je Waehrung mit dem Median-Skalenfaktor der Ueberlappung
    angepasst und nur HINTER das H.10-Ende gehaengt. Luecken werden maximal
    ``params.FX_FFILL_LIMIT_DAYS`` Tage gefuellt (Sensor-Lehre: laengere
    Luecken sollen auffallen, nicht verschwinden).
    """
    piv = (
        pd.read_csv(os.path.join(DATA, "fx_daily_raw.csv"))
        .pivot(index="Date", columns="Country", values="Exchange rate")
        .apply(pd.to_numeric, errors="coerce")
    )
    piv.index = pd.to_datetime(piv.index)
    piv = piv.loc["2004":]

    eur_per_usd = piv["Euro"]
    fx = pd.DataFrame({"USD": 1.0 / eur_per_usd})
    for country, code in H10_COUNTRIES.items():
        fx[code] = piv[country] / eur_per_usd

    if RFT_BRIDGE_CSV and os.path.exists(RFT_BRIDGE_CSV):
        rft = pd.read_csv(RFT_BRIDGE_CSV, index_col=0, parse_dates=True).sort_index()
        for code, ric in RFT_FX_RICS.items():
            bridge = pd.to_numeric(rft.get(ric), errors="coerce").dropna()
            if bridge.empty:
                continue
            overlap = fx[code].dropna().index.intersection(bridge.index)
            scale = (
                (fx.loc[overlap, code] / bridge.loc[overlap]).median()
                if len(overlap) >= P.FX_SPLICE_MIN_OVERLAP_DAYS
                else 1.0
            )
            ext = bridge.loc[bridge.index > fx[code].dropna().index.max()] * scale
            fx[code] = pd.concat([fx[code].dropna(), ext])

    return fx.ffill(limit=P.FX_FFILL_LIMIT_DAYS)


def build_nodes(bbg: pd.DataFrame, fx_returns: pd.DataFrame) -> pd.DataFrame:
    """Knoten-Panel des Korrelationsnetzes (20 Maerkte, Tagesaenderungen).

    Immer Aenderungen, nie Niveaus (gemeinsame Trends erzeugen sonst
    Schein-Korrelation). Anleihen: Renditeaenderungen, geklippt auf
    ``params.BOND_DIFF_CLIP_PP`` (Benchmark-Wechsel-Spruenge).
    """
    bonds = pd.DataFrame(
        {
            "DE2": bbg["GTDEM2Y Govt"].diff(),
            "DE10": bbg["GTDEM10Y Govt"].diff(),
            "DE30": bbg["GTDEM30Y Govt"].diff(),
            "US10": bbg["USGG10YR Index"].diff(),
            "IT10": bbg["GTITL10Y Govt"].diff(),
            "FR10": bbg["GTFRF10Y Govt"].diff(),
            "ES10": bbg["GTESP10Y Govt"].diff(),
        }
    ).clip(-P.BOND_DIFF_CLIP_PP, P.BOND_DIFF_CLIP_PP)
    equities = pd.DataFrame(
        {
            c: np.log(bbg[t]).diff()
            for c, t in [("SPX", "SPX Index"), ("DAX", "DAX Index"), ("SX5E", "SX5E Index")]
        }
    )
    vols = pd.DataFrame(
        {c: np.log(bbg[t]).diff() for c, t in [("VIX", "VIX Index"), ("V2X", "V2X Index")]}
    )
    fx_nodes = fx_returns.rename(columns={c: "EUR" + c for c in fx_returns.columns})
    return pd.concat([bonds, fx_nodes, equities, vols], axis=1).loc["2004":]


# ---------------------------------------------------------------------------
# 2) Topologie
# ---------------------------------------------------------------------------
def topology(nodes: pd.DataFrame) -> pd.DataFrame:
    """Woechentliche Netz-Kennzahlen: Dichte, kappa (Molloy-Reed), S, FIRE.

    Je Freitag: Korrelation der letzten ``CORR_WINDOW_DAYS`` Handelstage,
    Kante bei ``|rho| >= EDGE_THRESHOLD``. FIRE = kappa ueber der
    Molloy-Reed-Kritikalitaet UND Riesencluster ueber seinem expandierenden
    Median (Paper §5.5).
    """
    fridays = pd.date_range("2005-06-03", nodes.index[-1], freq=P.WEEKLY_RULE)
    rows = {}
    for day in fridays:
        window = nodes.loc[:day].tail(P.CORR_WINDOW_DAYS)
        if window.count().min() < P.MIN_VALID_DAYS:
            continue
        corr = window.corr().values
        adj = (np.abs(corr) >= P.EDGE_THRESHOLD).astype(int)
        np.fill_diagonal(adj, 0)
        n = adj.shape[0]
        degree = adj.sum(axis=1)
        graph = nx.from_numpy_array(adj)
        giant = max(nx.connected_components(graph), key=len)
        rows[day] = {
            "density": adj.sum() / (n * (n - 1)),
            "kappa": (degree**2).mean() / degree.mean() if degree.mean() > 0 else 0.0,
            "S": len(giant) / n,
        }
    topo = pd.DataFrame(rows).T
    topo["z_den"] = zscore(topo["density"])
    topo["FIRE"] = (
        (topo["kappa"] > P.KAPPA_CRITICAL)
        & (topo["S"] > topo["S"].expanding(min_periods=P.FIRE_S_MIN_PERIODS).median())
    ).astype(int)
    return topo


# ---------------------------------------------------------------------------
# 3) Geometrie
# ---------------------------------------------------------------------------
def gravity_radius(fx_returns: pd.DataFrame) -> pd.Series:
    """Realisierter Gravitationsradius der EUR-Kreuzkurse (taeglich).

    Je Waehrungspaar (i, j): ``R_ij = 1/3 * sqrt(s_i^2 + s_j^2 + 2 rho s_i s_j)``
    (Schwerpunkt des Volatilitaets-Dreiecks, Guldin–Pappus;
    Konstantinov/Fabozzi 2022). Man beachte das PLUS vor dem
    Korrelationsterm: Der Radius steigt, wenn Vols hoch sind UND die
    Waehrungen gleichlaufen — die Signatur systemischen Stresses.
    Faktor = Gleichgewichts-Mittel ueber alle 28 Paare.
    """
    vol = fx_returns.rolling(P.GR_WINDOW_DAYS).std() * np.sqrt(P.TRADING_DAYS_PER_YEAR)
    corr = fx_returns.rolling(P.GR_WINDOW_DAYS).corr()
    columns = list(fx_returns.columns)
    total, n_pairs = None, 0
    for i, ci in enumerate(columns):
        for cj in columns[i + 1 :]:
            rho = corr.xs(ci, level=1)[cj]
            radius = P.GR_CENTROID_FACTOR * np.sqrt(
                (vol[ci] ** 2 + vol[cj] ** 2 + 2 * rho * vol[ci] * vol[cj]).clip(lower=0)
            )
            total = radius if total is None else total + radius
            n_pairs += 1
    return total / n_pairs


# ---------------------------------------------------------------------------
# 4) Faktoren
# ---------------------------------------------------------------------------
def trend_ensemble(price_weekly: pd.Series) -> pd.Series:
    """TREND-Ensemble: Mittel aus MA-Crossover, Donchian und 52W-Momentum.

    Werte in {-1, -1/3, +1/3, +1}. Regeln nach Schwager (1996; geglaettetes
    10/40-Crossover statt roher Preis-vs-MA-Regel) und Moskowitz et al. (2012).
    """
    crossover = np.sign(
        price_weekly.rolling(P.TS_MA_FAST_WEEKS).mean()
        - price_weekly.rolling(P.TS_MA_SLOW_WEEKS).mean()
    )
    high = price_weekly.rolling(P.TS_DONCHIAN_WEEKS).max()
    low = price_weekly.rolling(P.TS_DONCHIAN_WEEKS).min()
    breakout = pd.Series(np.nan, index=price_weekly.index)
    breakout[price_weekly >= high.shift(1)] = 1
    breakout[price_weekly <= low.shift(1)] = -1
    donchian = breakout.ffill()
    momentum = np.sign(np.log(price_weekly).diff(P.TS_MOM_WEEKS))
    return pd.concat([crossover, donchian, momentum], axis=1).mean(axis=1)


def carry_signal(bbg: pd.DataFrame) -> pd.Series:
    """CARRY: tanh(z) der rekonstruierten Steilheit (10J minus Euribor 3M).

    Die 10J-Rendite wird aus der Future-Rendite rekonstruiert
    (``dy = -r / CTD_DURATION * 100``); z-Scores sind invariant gegen
    Niveauverschiebungen, daher genuegt die kumulierte Aenderung.
    Tagesbewegungen ueber ``CARRY_TRIM_PP`` sind Roll-Artefakte und werden
    genullt.
    """
    fut_ret = np.log(bbg["RX1 Comdty"].dropna()).diff()
    dy = -fut_ret / P.CTD_DURATION_YEARS * 100.0
    dy.loc[dy.abs() > P.CARRY_TRIM_PP] = 0.0
    slope = dy.cumsum() - bbg["EUR003M Index"].reindex(dy.index).ffill()
    return np.tanh(zscore(weekly(slope)))


def fuel_signal(bbg: pd.DataFrame) -> pd.Series:
    """FUEL: -1/4 * Summe tanh(z) der vier Makro-Brennstoffe.

    Beine (alle taeglich, alle NICHT aus dem Bond-Preis; Fenster
    ``FUEL_WINDOW_DAYS`` = 13 Wochen):
    CESI-EUR-Level, Rohstoff-Momentum (Oel/Kupfer/Weizen), Aenderung der
    Inflationserwartungen (EUR 5y5y, US Breakeven), Aenderung des
    eingepreisten Zinspfads (€STR-Swap 1J). Minus: heisser Brennstoff = short.
    """
    commodity_momentum = pd.concat(
        [
            np.log(bbg[t]).diff(P.FUEL_WINDOW_DAYS)
            for t in ("CL1 Comdty", "HG1 Comdty", "W 1 Comdty")
        ],
        axis=1,
    ).mean(axis=1)
    legs = pd.DataFrame(
        {
            "cesi": weekly(bbg["CESIEUR Index"]),
            "commodities": weekly(commodity_momentum),
            "inflation": weekly(
                pd.concat(
                    [
                        bbg["FWISEU55 Index"].diff(P.FUEL_WINDOW_DAYS),
                        bbg["USGGBE10 Index"].diff(P.FUEL_WINDOW_DAYS),
                    ],
                    axis=1,
                ).mean(axis=1)
            ),
            "policy": weekly(bbg["EESWE1 Curncy"].diff(P.FUEL_WINDOW_DAYS)),
        }
    )
    return -np.tanh(legs.apply(zscore)).mean(axis=1)


# ---------------------------------------------------------------------------
# 5) Zusammenbau
# ---------------------------------------------------------------------------
def compute_signals() -> pd.DataFrame:
    """Komplette Signal-Tabelle rechnen und nach ``output/`` schreiben."""
    bbg = load_bloomberg()
    fx = load_fx()
    fx_returns = np.log(fx).diff()
    nodes = build_nodes(bbg, fx_returns)
    topo = topology(nodes)
    gr_weekly = weekly(gravity_radius(fx_returns))

    price_weekly = weekly(bbg["RX1 Comdty"].dropna())
    grid = price_weekly.index

    z_den = topo["z_den"].reindex(grid).ffill(limit=P.STATE_FFILL_LIMIT_WEEKS)
    z_gr = zscore(gr_weekly).reindex(grid).ffill(limit=P.STATE_FFILL_LIMIT_WEEKS)
    fire = topo["FIRE"].reindex(grid).ffill(limit=P.STATE_FFILL_LIMIT_WEEKS).fillna(0)

    scale_gr = (1 / (1 + np.maximum(z_gr, 0))).clip(P.LG_SCALE_FLOOR, P.LG_SCALE_CAP)
    scale_den = (1 / (1 + np.maximum(z_den, 0))).clip(P.LG_SCALE_FLOOR, P.LG_SCALE_CAP)
    lg = np.sqrt(scale_gr * scale_den)

    trend = trend_ensemble(price_weekly)
    rev = -np.tanh(zscore(np.log(price_weekly).diff(P.REV_WINDOW_WEEKS)))
    carry = carry_signal(bbg)
    ts = trend.where(z_den > 0, 0.5 * carry + 0.5 * rev)
    fuel = fuel_signal(bbg).reindex(grid)

    net = (lg + ts + rev + fuel) / P.N_SLEEVES
    net_f = (lg * (1 - P.FIRE_BRAKE * fire) + ts + rev + fuel) / P.N_SLEEVES

    signals = pd.DataFrame(
        {
            "LG": lg,
            "TS": ts,
            "REV": rev,
            "FUEL": fuel,
            "TREND": trend,
            "CARRY": carry,
            "FIRE": fire,
            "z_den": z_den,
            "z_gr": z_gr,
            "NET": net,
            "NETF": net_f,
        }
    )
    os.makedirs(OUT, exist_ok=True)
    signals.to_csv(os.path.join(OUT, "recovery_signals.csv"))
    return signals


def main() -> None:
    """Pipeline ausfuehren, Watchdog pruefen, aktuellen Score ausgeben."""
    signals = compute_signals()
    last = signals[signals["NETF"].notna()].iloc[-1]
    date = signals[signals["NETF"].notna()].index[-1].date()
    print(f"Score per {date}:")
    print(
        f"  LG={last.LG:+.3f}  TS={last.TS:+.3f}  REV={last.REV:+.3f}  "
        f"FUEL={last.FUEL:+.3f}  FIRE={'AN' if last.FIRE else 'aus'}"
    )
    print(
        f"  PF-5 = {last.NET:+.3f} ({last.NET * P.MANDATE_YEARS:+.1f}J)   "
        f"PF-5F = {last.NETF:+.3f} ({last.NETF * P.MANDATE_YEARS:+.1f}J)"
    )
    try:
        from watchdog import check_state_series

        check_state_series(signals)
    except Exception as exc:  # Monitoring darf die Signal-Rechnung nie blockieren
        print(f"WARNUNG: Watchdog nicht gelaufen: {exc}")


if __name__ == "__main__":
    main()
