# -*- coding: utf-8 -*-
"""FEUER-VIDEO 2022 v2: Wald-Evolution (Okt 21 – Dez 22) gegen den Bund-Future.
v2-Regeln (User-Wunsch):
  - gezeigt werden nur STARKE Verbindungen |ρ| >= 0,5
  - eine neue Kante flammt beim Erscheinen hell auf (Zeichnen-Effekt)
  - Knoten erscheinen erst mit ihrer ersten starken Verbindung, JEDER sichtbare
    Knoten traegt seine Beschriftung, neue Knoten werden mit Namen hervorgehoben
  - κ weiterhin auf dem offiziellen 0,3-Netz (konsistent mit Deck/Strategie)
Rendert Frames -> MP4 + GIF.
"""

import os, shutil, numpy as np, pandas as pd, networkx as nx
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR = "/tmp/frames"
os.makedirs(FR, exist_ok=True)

BG, PANEL = "#04222e", "#062c3a"
TAN, TEAL, SAGE, RUST = "#AF9673", "#4FA3B8", "#93C1B4", "#C86A38"
GRAU, WHITE, FLASH = "#8fa3aa", "#eef4f6", "#ffd9a8"
plt.rcParams.update({"font.family": "DejaVu Sans"})

# ---------- Daten ----------
B = pd.read_csv(f"{BASE}/data/bbg_daily_v2.csv", index_col=0, parse_dates=True).sort_index()
piv = (
    pd.read_csv(f"{BASE}/data/fx_daily_raw.csv")
    .pivot(index="Date", columns="Country", values="Exchange rate")
    .apply(pd.to_numeric, errors="coerce")
)
piv.index = pd.to_datetime(piv.index)
piv = piv.loc["2004":]
epu = piv["Euro"]
fx = pd.DataFrame({"USD": 1.0 / epu})
for c, code in {
    "Japan": "JPY",
    "United Kingdom": "GBP",
    "Switzerland": "CHF",
    "Sweden": "SEK",
    "Norway": "NOK",
    "Australia": "AUD",
    "Canada": "CAD",
}.items():
    fx[code] = piv[c] / epu
fx = fx.ffill(limit=3)
fx_ret = np.log(fx).diff()

bonds = pd.DataFrame(
    {
        "DE2": B["GTDEM2Y Govt"].diff(),
        "DE10": B["GTDEM10Y Govt"].diff(),
        "DE30": B["GTDEM30Y Govt"].diff(),
        "US10": B["USGG10YR Index"].diff(),
        "IT10": B["GTITL10Y Govt"].diff(),
        "FR10": B["GTFRF10Y Govt"].diff(),
        "ES10": B["GTESP10Y Govt"].diff(),
    }
).clip(-0.30, 0.30)
eq = pd.DataFrame(
    {
        "SPX": np.log(B["SPX Index"]).diff(),
        "DAX": np.log(B["DAX Index"]).diff(),
        "SX5E": np.log(B["SX5E Index"]).diff(),
    }
)
vv = pd.DataFrame({"VIX": np.log(B["VIX Index"]).diff(), "V2X": np.log(B["V2X Index"]).diff()})
fxn = fx_ret.rename(columns={c: "EUR" + c for c in fx_ret.columns})
nodes = pd.concat([bonds, fxn, eq, vv], axis=1).loc["2018":]
cols = list(nodes.columns)
NCLASS = {
    **{c: "rates" for c in bonds.columns},
    **{c: "fx" for c in fxn.columns},
    **{c: "equity" for c in eq.columns},
    **{c: "vol" for c in vv.columns},
}
CCLASS = {"rates": "#7fd0e8", "fx": TEAL, "equity": SAGE, "vol": RUST}
NAME = {
    "DE2": "DE 2J",
    "DE10": "Bund",
    "DE30": "DE 30J",
    "US10": "US 10J",
    "IT10": "BTP",
    "FR10": "OAT",
    "ES10": "Bono",
    "EURUSD": "€/$",
    "EURJPY": "€/¥",
    "EURGBP": "€/£",
    "EURCHF": "€/CHF",
    "EURSEK": "€/SEK",
    "EURNOK": "€/NOK",
    "EURAUD": "€/AUD",
    "EURCAD": "€/CAD",
    "SPX": "S&P",
    "DAX": "DAX",
    "SX5E": "SX5E",
    "VIX": "VIX",
    "V2X": "V2X",
}

STRONG = 0.5  # Anzeige-Schwelle
KTH = 0.3  # offizielles Netz fuer kappa

w = B["RX1 Comdty"].dropna().resample("W-FRI").last()
SP = pd.read_csv(f"{BASE}/output/splice_backtest.csv", index_col=0, parse_dates=True)
pos_book = SP["pos"]
weeks = pd.date_range("2021-05-07", "2023-01-06", freq="W-FRI")
px = w.reindex(weeks).ffill()
po = pos_book.reindex(weeks).ffill()

# ---------- Wochen-Snapshots ----------
metas, prev_pos = [], None
for d in weeks:
    win = nodes.loc[:d].tail(126)
    corr = win.corr().to_numpy()
    Aabs = np.abs(corr)
    np.fill_diagonal(Aabs, 0)
    A03 = np.where(Aabs >= KTH, Aabs, 0.0)
    deg03 = (A03 > 0).sum(axis=1)
    kappa = (deg03**2).mean() / deg03.mean() if deg03.mean() > 0 else 0.0
    A50 = np.where(Aabs >= STRONG, Aabs, 0.0)
    deg50 = (A50 > 0).sum(axis=1)
    g = nx.from_numpy_array(A03)
    if prev_pos is None:
        p0 = nx.spring_layout(g, seed=7, k=0.42, iterations=200, weight="weight")
    else:
        p0 = nx.spring_layout(g, pos=prev_pos, k=0.42, iterations=18, weight="weight")
    prev_pos = p0
    metas.append(
        {"d": d, "kappa": kappa, "A": A50, "deg": deg50, "pos": {i: p0[i].copy() for i in p0}}
    )
print("Wochen:", len(metas))


def dry_level(k):
    if k >= 10:
        return "SEHR TROCKEN", RUST
    if k >= 8:
        return "trocken", TAN
    return "nicht trocken", GRAU


TW, FPS = 9, 25  # langsamer: ~0,36 s je Woche


def phase_text(d):
    if d < pd.Timestamp("2021-11-15"):
        return "Der Wald ist grün: getrennte Baumgruppen — das Buch darf long sein."
    if d < pd.Timestamp("2022-04-01"):
        return "Es wird trocken: die Gruppen wachsen zusammen, erste Funken."
    if d < pd.Timestamp("2022-10-15"):
        return "Der Wald brennt: alles hängt zusammen — das Buch ist short."
    return "Das Feuer erlischt: der Wald kühlt ab, die Verbindungen lösen sich."


lerp = lambda a, b, t: a + (b - a) * t
n = len(cols)
nf = 0
for wi in range(len(metas) - 1):
    f0, f1 = metas[wi], metas[wi + 1]
    vis0 = f0["deg"] > 0
    vis1 = f1["deg"] > 0
    for s in range(TW):
        t = s / TW
        d_show = f0["d"] if t < 0.5 else f1["d"]
        kappa = lerp(f0["kappa"], f1["kappa"], t)
        P = {i: lerp(f0["pos"][i], f1["pos"][i], t) for i in range(n)}
        deg = lerp(f0["deg"].astype(float), f1["deg"].astype(float), t)

        fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
        fig.patch.set_facecolor(BG)
        fig.text(
            0.045,
            0.948,
            "VOM GRÜNEN WALD ZUM FEUER — 2021/2022",
            fontsize=20,
            fontweight="bold",
            color=WHITE,
        )
        fig.text(
            0.045,
            0.912,
            "Starke Verbindungen (|ρ| ≥ 0,5 · 126 Tage) zwischen 20 Märkten — und der Euro-Bund-Future",
            fontsize=10,
            color=GRAU,
        )
        fig.text(0.045, 0.878, phase_text(d_show), fontsize=12, color=TAN, style="italic")
        fig.text(
            0.955,
            0.948,
            d_show.strftime("%d.%m.%Y"),
            fontsize=16,
            fontweight="bold",
            color=TAN,
            ha="right",
        )

        axN = fig.add_axes([0.03, 0.29, 0.60, 0.565])
        axN.set_facecolor(BG)
        axN.set_xticks([])
        axN.set_yticks([])
        for sp in axN.spines.values():
            sp.set_visible(False)

        # ---- Kanten (nur stark) mit Aufflammen/Ausblenden ----
        for i in range(n):
            for j in range(i + 1, n):
                a0, a1 = f0["A"][i, j], f1["A"][i, j]
                if a0 == 0 and a1 == 0:
                    continue
                x0, y0 = P[i]
                x1, y1 = P[j]
                if a0 == 0 and a1 > 0:  # NEU: flammt auf
                    frac = min(1.0, t * 1.6)  # zeichnet sich ein
                    xe, ye = lerp(x0, x1, frac), lerp(y0, y1, frac)
                    glow = 1 - t
                    axN.plot(
                        [x0, xe],
                        [y0, ye],
                        color=FLASH,
                        alpha=0.5 + 0.5 * glow,
                        lw=1.4 + 2.6 * a1 + 2.5 * glow,
                        zorder=2.6,
                        solid_capstyle="round",
                    )
                elif a0 > 0 and a1 == 0:  # stirbt: ausblenden
                    axN.plot(
                        [x0, x1],
                        [y0, y1],
                        color="#3d6a7a",
                        alpha=0.5 * (1 - t),
                        lw=0.8 + 2.0 * a0,
                        zorder=1,
                    )
                else:  # bestehend
                    a = lerp(a0, a1, t)
                    hot = a > 0.65
                    axN.plot(
                        [x0, x1],
                        [y0, y1],
                        color=RUST if hot else "#4a7d8f",
                        lw=0.9 + 2.6 * a,
                        alpha=0.35 + 0.5 * (a - STRONG) / 0.5,
                        zorder=2 if hot else 1,
                    )

        # ---- Knoten: erscheinen mit erster starker Verbindung, alle beschriftet ----
        for i, c in enumerate(cols):
            v0, v1 = vis0[i], vis1[i]
            if not v0 and not v1:
                continue
            alpha = 1.0 if (v0 and v1) else (t if v1 else 1 - t)
            x, y = P[i]
            cls = NCLASS[c]
            sz = 100 + 40 * deg[i]
            axN.scatter(
                x,
                y,
                s=sz,
                color=CCLASS[cls],
                alpha=alpha,
                edgecolors=WHITE,
                linewidths=1.0,
                zorder=3,
            )
            new = (not v0) and v1
            if c == "DE10" and alpha > 0.3:
                axN.scatter(
                    x,
                    y,
                    s=sz * 2.4,
                    facecolors="none",
                    edgecolors=TAN,
                    linewidths=1.8,
                    alpha=alpha,
                    zorder=3.5,
                )
            if new:  # Halo + Name gross
                axN.scatter(
                    x,
                    y,
                    s=sz * (2.0 + 4.0 * t),
                    facecolors="none",
                    edgecolors=FLASH,
                    linewidths=2.2,
                    alpha=1 - t * 0.7,
                    zorder=3.6,
                )
                axN.annotate(
                    NAME[c],
                    (x, y),
                    xytext=(0, 15),
                    textcoords="offset points",
                    ha="center",
                    fontsize=12,
                    fontweight="bold",
                    color=FLASH,
                    alpha=alpha,
                    zorder=5,
                )
            else:
                axN.annotate(
                    NAME[c],
                    (x, y),
                    xytext=(0, 13 if c == "DE10" else -15),
                    textcoords="offset points",
                    ha="center",
                    fontsize=9.5 if c == "DE10" else 8,
                    fontweight="bold" if c == "DE10" else "normal",
                    color=TAN if c == "DE10" else WHITE,
                    alpha=min(alpha, 0.9),
                    zorder=4,
                )
        xs = [P[i][0] for i in range(n)]
        ys = [P[i][1] for i in range(n)]
        pad = 0.13
        axN.set_xlim(min(xs) - pad, max(xs) + pad)
        axN.set_ylim(min(ys) - pad - 0.03, max(ys) + pad)

        # ---- κ-Panel ----
        axK = fig.add_axes([0.67, 0.29, 0.30, 0.565])
        axK.set_facecolor(BG)
        axK.axis("off")
        lab, col = dry_level(kappa)
        axK.add_patch(
            FancyBboxPatch(
                (0.04, 0.62),
                0.92,
                0.33,
                boxstyle="round,pad=0.02",
                fc=PANEL,
                ec=col,
                lw=2.2,
                transform=axK.transAxes,
            )
        )
        axK.text(
            0.5,
            0.875,
            "Wie trocken ist der Wald?",
            transform=axK.transAxes,
            ha="center",
            fontsize=11,
            color=GRAU,
        )
        axK.text(
            0.5,
            0.775,
            f"κ = {kappa:.1f}".replace(".", ","),
            transform=axK.transAxes,
            ha="center",
            fontsize=30,
            fontweight="bold",
            color=WHITE,
        )
        axK.text(
            0.5,
            0.675,
            lab,
            transform=axK.transAxes,
            ha="center",
            fontsize=15,
            fontweight="bold",
            color=col,
        )
        axK.add_patch(
            plt.Rectangle((0.08, 0.50), 0.84, 0.05, fc="#0d3b4c", transform=axK.transAxes)
        )
        axK.add_patch(
            plt.Rectangle(
                (0.08, 0.50), min(kappa, 16) / 16 * 0.84, 0.05, fc=col, transform=axK.transAxes
            )
        )
        for kv in (8, 10):
            xk = 0.08 + kv / 16 * 0.84
            axK.plot([xk, xk], [0.485, 0.565], color=WHITE, lw=1.0, transform=axK.transAxes)
            axK.text(
                xk, 0.44, str(kv), transform=axK.transAxes, ha="center", fontsize=8.5, color=GRAU
            )
        axK.text(
            0.06,
            0.30,
            "κ = ⟨k²⟩/⟨k⟩ — Molloy-Reed-Kennzahl auf dem\n"
            "vollen Netz (|ρ| ≥ 0,3): wie ungleich die\nVerbindungen verteilt sind. Je höher, desto\n"
            "leichter springt ein Funke von Baum zu Baum.",
            transform=axK.transAxes,
            fontsize=9.5,
            color=GRAU,
            va="top",
            linespacing=1.5,
        )
        for li, (cls, nm) in enumerate(
            [
                ("rates", "Anleihen"),
                ("fx", "Währungen"),
                ("equity", "Aktien"),
                ("vol", "Volatilität"),
            ]
        ):
            axK.scatter(
                0.08 + li * 0.24,
                0.045,
                s=60,
                color=CCLASS[cls],
                transform=axK.transAxes,
                clip_on=False,
            )
            axK.text(
                0.08 + li * 0.24 + 0.035,
                0.045,
                nm,
                transform=axK.transAxes,
                fontsize=8.5,
                color=GRAU,
                va="center",
            )

        # ---- Bund-Panel ----
        axB = fig.add_axes([0.06, 0.055, 0.91, 0.19])
        axB.set_facecolor(BG)
        axB.tick_params(colors=GRAU, labelsize=8)
        for spn in ["top", "right"]:
            axB.spines[spn].set_visible(False)
        for spn in ["left", "bottom"]:
            axB.spines[spn].set_color("#28505f")
        upto = weeks[min(wi + 1, len(weeks) - 1)]
        cur = px.loc[:upto]
        for k2 in range(len(cur.index) - 1):
            dk = cur.index[k2]
            pk = po.loc[dk]
            if pd.isna(pk) or abs(pk) < 0.05:
                continue
            axB.axvspan(
                dk,
                cur.index[k2 + 1],
                color="#2f8ba6" if pk > 0 else "#d4622a",
                alpha=min(0.55, 0.18 + abs(pk) * 0.55),
                lw=0,
            )
        axB.plot(cur.index, cur.values, color=WHITE, lw=2.0, zorder=5)
        axB.scatter([cur.index[-1]], [cur.iloc[-1]], s=42, color=TAN, zorder=6)
        chg = 100 * (cur.iloc[-1] / px.iloc[0] - 1)
        axB.annotate(
            f" {chg:+.1f}%".replace(".", ","),
            (cur.index[-1], cur.iloc[-1]),
            xytext=(8, 2),
            textcoords="offset points",
            color=TAN,
            fontsize=12,
            fontweight="bold",
            zorder=6,
        )
        axB.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        axB.set_xlim(weeks[0], weeks[-1] + pd.Timedelta(days=45))
        axB.set_ylim(px.min() * 0.985, px.max() * 1.015)
        axB.set_title(
            "EURO-BUND-FUTURE  ·  Schattierung = unser Buch (blau long · rostrot short)",
            loc="left",
            fontsize=9.5,
            color=GRAU,
            pad=4,
        )
        axB.grid(axis="y", color="#0e3644", lw=0.6)
        fig.text(
            0.045,
            0.008,
            "Quelle: Bloomberg, Fed H.10, eigene Berechnungen · nur zur internen Information",
            fontsize=7,
            color="#5c7681",
        )

        fig.savefig(f"{FR}/f_{nf:05d}.png", facecolor=BG)
        plt.close(fig)
        nf += 1
        if wi == 0 and s == 0:  # Startbild 2 s halten
            for _ in range(int(2.0 * FPS)):
                shutil.copy(f"{FR}/f_{nf-1:05d}.png", f"{FR}/f_{nf:05d}.png")
                nf += 1
    if wi % 15 == 0:
        print("Woche", wi, f0["d"].date())

last = f"{FR}/f_{nf-1:05d}.png"
for _ in range(int(2.5 * FPS)):
    shutil.copy(last, f"{FR}/f_{nf:05d}.png")
    nf += 1
print("Frames:", nf)
