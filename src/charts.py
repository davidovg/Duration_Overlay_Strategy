# -*- coding: utf-8 -*-
"""Kanonischer Chart-Satz (Stiftungs-CI) fuer Dashboard, Deck und Reports.

Erzeugt alle PNG-Bausteine unter ``assets/ci/``. Zwei Datenwelten, EINE
Quelle je Chart (frueher waren dies zwei Skripte, deren zweites die Ausgaben
des ersten ueberschrieb — im Review-Umbau zu einem Skript konsolidiert):

* Faktor-Historien, 2026-Detail, YTD, Radius: aktuelle Signal-Serie
  (``output/recovery_signals.csv``).
* Backtest, NET-Historie: kanonische Splice-Serie (validierte
  Original-Historie bis 26.12.2025 + neue Pipeline ab 2026;
  DECISIONS.md #splice). Der reine Recovery-Backtest 2007–2025 ist wegen
  einer Covid-Basisverzerrung des 20-Knoten-Universums zu pessimistisch
  und wird NICHT dargestellt.
* Feuer-Karte, Sensor-Chart: Jahres-Netzwerk-Snapshots und alte
  Dichte-Serie aus dem Archiv ``data/archiv/dashboard_v4_alte_serie.html``
  (forensische Quelle des Sensor-Vorfalls); ohne Archiv werden diese
  beiden Charts uebersprungen.

Aufruf::

    python src/charts.py
"""

from __future__ import annotations

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import params as P
from backtest import run_backtest, sharpe
from signals import weekly, zscore

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "assets", "ci")
ARCHIV = os.path.join(BASE, "data", "archiv", "dashboard_v4_alte_serie.html")

# Stiftungs-CI-Farbwelt
PETROL, TAN, TEAL, RUST, SAGE = "#002E3C", "#AF9673", "#3A7E8A", "#9B5C2F", "#93C1B4"
GRAU, MUT = "#b9b8b3", "#5c6b70"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.edgecolor": "#d8d5cf",
        "axes.linewidth": 0.8,
    }
)


def style(ax, title: str | None = None) -> None:
    """Einheitlicher Achsen-Stil (CI)."""
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#efece7", lw=0.7)
    ax.tick_params(labelsize=8, colors="#444")
    if title:
        ax.set_title(title, loc="left", fontsize=10, fontweight="bold", color=PETROL, pad=8)


def save(fig, name: str) -> None:
    """Chart unter ``assets/ci/<name>.png`` ablegen."""
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, f"{name}.png"), dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ok", name)


def signed_area(ax, series: pd.Series, line_color: str) -> None:
    """Flaechenplot: blau ueber, rostrot unter null."""
    ax.fill_between(
        series.index, 0, series.values, where=series.values >= 0, color=TEAL, alpha=0.55, lw=0
    )
    ax.fill_between(
        series.index, 0, series.values, where=series.values < 0, color=RUST, alpha=0.55, lw=0
    )
    ax.plot(series.index, series.values, color=line_color, lw=0.7)
    ax.axhline(0, color="#999", lw=0.6)


def load_inputs():
    """Signal-Serie, Bund-Wochenrenditen und Splice-Position laden."""
    signals = pd.read_csv(
        os.path.join(BASE, "output", "recovery_signals.csv"), index_col=0, parse_dates=True
    )
    signals = signals[signals["NETF"].notna()].loc[P.EVAL_START :]
    bbg = pd.read_csv(
        os.path.join(BASE, "data", "bbg_daily_v2.csv"), index_col=0, parse_dates=True
    ).sort_index()
    weekly_price = weekly(bbg["RX1 Comdty"].dropna())
    futures_return = np.log(weekly_price).diff()
    splice = pd.read_csv(
        os.path.join(BASE, "output", "splice_backtest.csv"), index_col=0, parse_dates=True
    )["pos"].dropna()
    return signals, bbg, futures_return, splice


def factor_histories(signals: pd.DataFrame) -> None:
    """Vier Faktor-Historien seit 2007 (LG, TS, REV, FUEL)."""
    specs = [
        ("LG", "LG — strukturell long (Geometrie x Topologie)", TEAL),
        ("TS", "TS — Topologie-Schalter (Trend im dichten Netz)", PETROL),
        ("REV", "REV — Gegenbewegung (4-Wochen-Fade)", TAN),
        ("FUEL", "FUEL — Makro-Richtung (CESI, Rohstoffe, 5y5y, Zinspfad)", RUST),
    ]
    for column, title, color in specs:
        fig, ax = plt.subplots(figsize=(7.6, 1.9))
        series = signals[column].dropna()
        signed_area(ax, series, color)
        ax.annotate(
            f" {series.iloc[-1]:+.2f}".replace(".", ","),
            (series.index[-1], series.iloc[-1]),
            fontsize=9.5,
            fontweight="bold",
            color=PETROL,
            va="center",
            xytext=(4, 0),
            textcoords="offset points",
            annotation_clip=False,
        )
        style(ax, title)
        save(fig, f"hist_{column.lower()}")


def net_history_and_backtest(futures_return: pd.Series, splice: pd.Series) -> None:
    """NET-Historie und Backtest-Chart auf der kanonischen Splice-Serie."""
    fig, ax = plt.subplots(figsize=(7.6, 2.3))
    signed_area(ax, splice, PETROL)
    ax.scatter([splice.index[-1]], [splice.iloc[-1]], s=35, color=PETROL, zorder=5)
    ax.annotate(
        f" {splice.iloc[-1]:+.2f}".replace(".", ","),
        (splice.index[-1], splice.iloc[-1]),
        fontsize=10,
        fontweight="bold",
        color=PETROL,
        va="center",
        xytext=(5, 0),
        textcoords="offset points",
        annotation_clip=False,
    )
    style(ax, "NETTO-DURATION (Score −1 bis +1) — seit 2007")
    save(fig, "hist_net")

    pnl = run_backtest(splice, futures_return)
    passive = futures_return.reindex(pnl.index)
    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    ax.plot(
        pnl.index,
        100 * pnl.cumsum().values,
        color=PETROL,
        lw=1.7,
        label=f"Duration-Buch PF-5F (Sharpe {sharpe(pnl):.2f})".replace(".", ","),
    )
    ax.plot(
        passive.index,
        100 * passive.cumsum().values,
        color=GRAU,
        lw=1.0,
        label=f"Bund-Future long-only (Sharpe {sharpe(passive.dropna()):.2f})".replace(".", ","),
    )
    ax.axhline(0, color="#999", lw=0.6)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    style(ax, "BACKTEST seit 2007 — kumulierte Rendite des Duration-Buchs (%, nach Kosten)")
    save(fig, "backtest")


def detail_2026(signals: pd.DataFrame) -> None:
    """2026-Detail: Netto-Duration und Netz-Dichte (z-Score)."""
    frame = signals.loc["2026-01-01":]
    fig, axes = plt.subplots(
        2, 1, figsize=(7.6, 3.6), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]}
    )
    net = frame["NETF"]
    signed_area(axes[0], net, PETROL)
    axes[0].scatter([net.index[-1]], [net.iloc[-1]], s=40, color=PETROL, zorder=5)
    axes[0].annotate(
        f" {net.iloc[-1]:+.2f} ({net.iloc[-1] * P.MANDATE_YEARS:+.1f}J)".replace(".", ","),
        (net.index[-1], net.iloc[-1]),
        fontsize=10,
        fontweight="bold",
        color=PETROL,
        va="center",
        xytext=(5, 0),
        textcoords="offset points",
        annotation_clip=False,
    )
    style(axes[0], "NETTO-DURATION 2026 (PF-5F)")
    density = frame["z_den"]
    axes[1].plot(density.index, density.values, color=TEAL, lw=1.4)
    axes[1].axhline(0, color="#999", lw=0.6)
    axes[1].fill_between(
        density.index, 0, density.values, where=density.values > 0, color=SAGE, alpha=0.45, lw=0
    )
    axes[1].annotate(
        "dicht → TREND-Modus", xy=(pd.Timestamp("2026-05-15"), 1.6), fontsize=8.5, color=MUT
    )
    style(axes[1], "Netz-Dichte (z-Score) 2026")
    for ax in axes:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    save(fig, "detail_2026")


def ytd_vs_benchmark(bbg: pd.DataFrame, futures_return: pd.Series, splice: pd.Series) -> None:
    """YTD-Performance: Buch vs. BERP10-Excess vs. Bund long-only."""
    pnl = run_backtest(splice, futures_return)
    ytd_book = 100 * pnl.loc["2026":].cumsum()
    ytd_passive = 100 * futures_return.loc["2026" : pnl.index.max()].cumsum()
    fig, ax = plt.subplots(figsize=(7.6, 2.8))
    ax.plot(
        ytd_book.index,
        ytd_book.values,
        color=PETROL,
        lw=2.0,
        label="Strategie (Duration-Buch, nach Kosten)",
    )
    benchmark_file = os.path.join(BASE, "data", "BERP10.xlsx")
    if os.path.exists(benchmark_file):
        raw = pd.read_excel(benchmark_file, header=0)
        raw.columns = ["Date", "Close"]
        index_series = (
            raw.assign(Date=pd.to_datetime(raw["Date"]))
            .set_index("Date")["Close"]
            .astype(float)
            .sort_index()
        )
        funding = bbg[P.FUNDING_TICKER].reindex(index_series.index).ffill()
        excess = np.log(index_series).diff() - funding / 100 / P.TRADING_DAYS_PER_YEAR
        ytd_bench = (
            100 * excess.resample(P.WEEKLY_RULE).sum().loc["2026" : pnl.index.max()].cumsum()
        )
        ax.plot(
            ytd_bench.index,
            ytd_bench.values,
            color=TAN,
            lw=1.5,
            label="BERP10 (Excess Return vs. €STR)",
        )
    ax.plot(
        ytd_passive.index, ytd_passive.values, color=GRAU, lw=1.1, label="Bund-Future long-only"
    )
    ax.axhline(0, color="#999", lw=0.6)
    ax.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    style(ax, "PERFORMANCE 2026 YTD — kumuliert, %")
    save(fig, "ytd")


def radius_charts(bbg: pd.DataFrame, futures_return: pd.Series) -> None:
    """Gravitationsradius vs. V2X sowie Radius-Quintile vs. Folge-Vol."""
    from signals import gravity_radius, load_fx

    fx_returns = np.log(load_fx()).diff()
    radius_weekly = weekly(gravity_radius(fx_returns) * 100).dropna().loc[P.EVAL_START :]
    v2x = (weekly(bbg["V2X Index"]) / 10).reindex(radius_weekly.index)
    fig, ax = plt.subplots(figsize=(7.6, 2.6))
    ax.plot(
        radius_weekly.index,
        radius_weekly.values,
        color=TEAL,
        lw=1.0,
        label="Gravitationsradius (realisiert, %)",
    )
    ax.plot(v2x.index, v2x.values, color=GRAU, lw=0.8, label="V2X / 10")
    ax.legend(frameon=False, fontsize=8.5)
    style(ax, "GRAVITATIONSRADIUS der EUR-Kreuzkurse — Risiko-Thermometer")
    save(fig, "radius")

    next_vol = futures_return.rolling(4).std().shift(-4) * np.sqrt(52) * 100
    frame = pd.concat(
        [radius_weekly, next_vol.reindex(radius_weekly.index)], axis=1, keys=["gr", "vol"]
    ).dropna()
    frame["quintile"] = pd.qcut(
        frame["gr"], 5, labels=["Q1\n(ruhig)", "Q2", "Q3", "Q4", "Q5\n(turbulent)"]
    )
    means = frame.groupby("quintile", observed=True)["vol"].mean()
    errors = frame.groupby("quintile", observed=True)["vol"].sem() * 1.96
    fig, ax = plt.subplots(figsize=(5.2, 2.8))
    ax.bar(
        range(5),
        means.values,
        yerr=errors.values,
        color=[SAGE, SAGE, TEAL, TEAL, PETROL],
        width=0.62,
        capsize=3,
        error_kw={"lw": 0.9, "ecolor": "#666"},
    )
    for i, value in enumerate(means.values):
        ax.annotate(
            f"{value:.1f}".replace(".", ","),
            (i, value + errors.values[i] + 0.15),
            ha="center",
            fontsize=9,
            fontweight="bold",
            color=PETROL,
        )
    ax.set_xticks(range(5))
    ax.set_xticklabels(means.index, fontsize=8)
    ax.set_ylabel("Bund-Vol nächste 4 Wochen (% p.a.)", fontsize=8)
    style(ax, "GROSSER RADIUS → UNRUHIGER BUND")
    save(fig, "radius_quintile")


def fire_map_and_sensor(signals: pd.DataFrame) -> None:
    """Feuer-Karte (Jahres-Netzwerke) und Sensor-Chart aus dem Archiv.

    Die Jahres-Snapshots (``FIREY``) und die alte Dichte-Serie stammen aus
    dem archivierten Dashboard v4 — der forensischen Quelle des
    Sensor-Vorfalls. Fehlt das Archiv, werden beide Charts uebersprungen.
    """
    if not os.path.exists(ARCHIV):
        print("HINWEIS: Archiv fehlt — Feuer-Karte/Sensor-Chart uebersprungen.")
        return
    html = open(ARCHIV, encoding="utf-8", errors="ignore").read()

    start = html.find("const FIREY = ") + 14
    depth = 0
    for pos in range(start, len(html)):
        if html[pos] == "{":
            depth += 1
        elif html[pos] == "}":
            depth -= 1
            if depth == 0:
                break
    yearly = json.loads(html[start : pos + 1])

    class_colors = {"rates": PETROL, "fx": TEAL, "equity": SAGE, "vol": RUST}
    years = [str(y) for y in range(2007, 2027)]
    fig, axes = plt.subplots(4, 5, figsize=(11.4, 8.2))
    for ax, year in zip(axes.flat, years):
        snap = yearly[year]
        xs = [node["x"] for node in snap["nodes"]]
        ys = [node["y"] for node in snap["nodes"]]
        for a, b, weight in snap["edges"]:
            ax.plot(
                [xs[a], xs[b]],
                [ys[a], ys[b]],
                color="#c9b8a4",
                lw=0.4 + 0.8 * abs(weight),
                alpha=0.5,
                zorder=1,
            )
        for node in snap["nodes"]:
            ax.scatter(
                node["x"],
                node["y"],
                s=26 + 70 * node.get("e", 0.3),
                color=class_colors.get(node["c"], "#888"),
                edgecolors="white",
                linewidths=0.5,
                zorder=3,
            )
        kappa = snap["kappa"]
        if kappa >= P.KAPPA_VERY_DRY:
            border, width, label = RUST, 1.6, "sehr trocken"
        elif kappa >= P.KAPPA_DRY:
            border, width, label = TAN, 1.3, "trocken"
        else:
            border, width, label = "#b9b8b3", 0.8, "nicht trocken"
        ax.set_title(
            f"{year} · κ {kappa:.1f} · {label}".replace(".", ","),
            fontsize=8.3,
            color=border if kappa >= P.KAPPA_DRY else "#7d7c78",
            fontweight="bold" if kappa >= P.KAPPA_VERY_DRY else "normal",
            pad=3,
        )
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color(border)
            spine.set_linewidth(width)
        ax.set_xlim(-0.06, 1.06)
        ax.set_ylim(-0.06, 1.06)
    legend = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=color, markersize=7, label=label)
        for label, color in [
            ("Anleihen", PETROL),
            ("Währungen", TEAL),
            ("Aktien", SAGE),
            ("Volatilität", RUST),
        ]
    ]
    legend += [
        Patch(facecolor="white", edgecolor=color, linewidth=width, label=label)
        for label, color, width in [
            (f"nicht trocken (κ < {P.KAPPA_DRY:.0f})", "#b9b8b3", 0.8),
            (f"trocken ({P.KAPPA_DRY:.0f} ≤ κ < {P.KAPPA_VERY_DRY:.0f})", TAN, 1.3),
            (f"sehr trocken (κ ≥ {P.KAPPA_VERY_DRY:.0f})", RUST, 1.6),
        ]
    ]
    fig.legend(
        handles=legend,
        loc="lower center",
        ncol=7,
        frameon=False,
        fontsize=8.3,
        columnspacing=1.1,
        handletextpad=0.5,
    )
    fig.suptitle(
        "FEUER-KARTE — das Korrelationsnetz Jahr für Jahr: Wie trocken ist der Wald?",
        x=0.02,
        ha="left",
        fontsize=12,
        fontweight="bold",
        color=PETROL,
    )
    fig.tight_layout(rect=[0, 0.035, 1, 0.96])
    save(fig, "fire_map")

    data_start = html.find("const DATA = ")
    payload = json.loads(html[data_start + 13 : html.find("};", data_start) + 1])
    old_density = pd.Series(
        payload["density_z"]["v"], index=pd.to_datetime(payload["density_z"]["d"])
    )
    old = old_density.loc["2025-07-01":]
    new = signals["z_den"].loc["2025-07-01":]
    fig, ax = plt.subplots(figsize=(7.6, 2.6))
    ax.plot(
        old.index,
        old.values,
        color=GRAU,
        lw=1.5,
        label="alte Serie — Sensor ab 26.12.2025 eingefroren",
    )
    ax.plot(
        new.index,
        new.values,
        color=TEAL,
        lw=1.6,
        label="korrigierte Serie (seit Aug. 2026 im Einsatz)",
    )
    ax.axhline(0, color="#999", lw=0.6)
    ax.axvspan(pd.Timestamp("2025-12-26"), old.index.max(), color=RUST, alpha=0.07)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    style(ax, "SENSOR-KORREKTUR 2026 — Netz-Dichte (z-Score): alt vs. korrigiert")
    save(fig, "sensor")


def main() -> None:
    """Kompletten Chart-Satz erzeugen."""
    signals, bbg, futures_return, splice = load_inputs()
    factor_histories(signals)
    net_history_and_backtest(futures_return, splice)
    detail_2026(signals)
    ytd_vs_benchmark(bbg, futures_return, splice)
    radius_charts(bbg, futures_return)
    fire_map_and_sensor(signals)
    print("fertig")


if __name__ == "__main__":
    main()
