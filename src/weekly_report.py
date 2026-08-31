# -*- coding: utf-8 -*-
"""Wochenreport als eine E-Mail-taugliche PNG-Grafik.
Input: output/recovery_signals.csv (bzw. sleeve_signals der offiziellen Pipeline)
Output: output/wochenreport.png + output/wochenreport_mail.txt
"""

import os
import pandas as pd, numpy as np, matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

PETROL, TAN, MUT = "#002E3C", "#AF9673", "#537173"
C1, SER, GREEN, GOLD = "#2a78d6", "#d95926", "#1baf7a", "#eda100"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

S = pd.read_csv(f"{BASE}/output/recovery_signals.csv", index_col=0, parse_dates=True)
S = S.dropna(subset=["NET"])
idx = S.index[-1]
prev = S.index[-2]
row, rowp = S.loc[idx], S.loc[prev]
W3 = S.loc["2026-01-01":]  # nur laufendes Jahr

score, scoreF = row.NET, row.NETF
scol = SER if scoreF < -0.05 else (C1 if scoreF > 0.05 else MUT)
slabel = "SHORT" if scoreF < -0.05 else ("LONG" if scoreF > 0.05 else "NEUTRAL")

fig = plt.figure(figsize=(11, 11.2), facecolor="white")
gs = fig.add_gridspec(
    7,
    2,
    height_ratios=[1.35, 0.95, 0.72, 0.72, 0.30, 1.0, 0.95],
    hspace=0.58,
    wspace=0.16,
    left=0.07,
    right=0.955,
    top=0.97,
    bottom=0.045,
)

# ---------- Kopf ----------
axh = fig.add_subplot(gs[0, :])
axh.axis("off")
axh.add_patch(
    FancyBboxPatch(
        (0, 0.02),
        1,
        0.96,
        boxstyle="round,pad=0.012",
        facecolor=PETROL,
        edgecolor="none",
        transform=axh.transAxes,
    )
)
axh.text(
    0.03,
    0.74,
    "DURATION OVERLAY — WOCHENREPORT",
    transform=axh.transAxes,
    fontsize=13,
    fontweight="bold",
    color=TAN,
)
monday = idx + pd.Timedelta(days=3)
axh.text(
    0.03,
    0.44,
    f"Montag, {monday.strftime('%d.%m.%Y')}  ·  Daten per Freitagsschluss {idx.strftime('%d.%m.%Y')}",
    transform=axh.transAxes,
    fontsize=11,
    color="#C3CAC8",
)
axh.text(
    0.03,
    0.13,
    "PF-5F = gehandeltes Signal (inkl. FIRE-Bremse) · ±20J Rahmen",
    transform=axh.transAxes,
    fontsize=8.5,
    color="#8FA6A9",
)
axh.text(
    0.72,
    0.52,
    f"{scoreF:+.2f}".replace(".", ","),
    transform=axh.transAxes,
    fontsize=42,
    fontweight="bold",
    color="white",
    ha="center",
)
axh.text(
    0.72,
    0.13,
    f"= {scoreF*20:+.1f} Jahre Duration  ·  {slabel}".replace(".", ","),
    transform=axh.transAxes,
    fontsize=12,
    fontweight="bold",
    color=TAN,
    ha="center",
)
d = scoreF - rowp.NETF
axh.text(
    0.955,
    0.62,
    f"Δ Woche\n{d:+.2f}".replace(".", ","),
    transform=axh.transAxes,
    fontsize=11,
    color="#C3CAC8",
    ha="center",
)

# ---------- Faktor-Tabelle ----------
axt = fig.add_subplot(gs[1, :])
axt.axis("off")
mode = "TREND-Modus" if row.z_den > 0 else "Seitwärts-Modus"
rows = [
    (
        "LG  strukturell long",
        row.LG,
        rowp.LG,
        f"Radius-z {row.z_gr:+.1f}, Dichte-z {row.z_den:+.1f} → Skala",
    ),
    ("TS  Topologie-Schalter", row.TS, rowp.TS, f"{mode} (Dichte-z {row.z_den:+.1f})"),
    ("REV  Gegenbewegung", row.REV, rowp.REV, "fade der 4-Wochen-Bewegung"),
    ("FUEL  Makro-Richtung", row.FUEL, rowp.FUEL, "CESI · Rohstoffe · 5y5y · Zinspfad"),
    ("RV  Spread-Bücher", 0.0, 0.0, "aktiv, Netto-Duration ≈ 0"),
]
y = 0.90
axt.text(0.01, 1.00, "Faktor", fontsize=9.5, fontweight="bold", color=MUT, transform=axt.transAxes)
axt.text(
    0.40,
    1.00,
    "Signal",
    fontsize=9.5,
    fontweight="bold",
    color=MUT,
    ha="center",
    transform=axt.transAxes,
)
axt.text(
    0.52,
    1.00,
    "Δ Woche",
    fontsize=9.5,
    fontweight="bold",
    color=MUT,
    ha="center",
    transform=axt.transAxes,
)
axt.text(0.60, 1.00, "Kontext", fontsize=9.5, fontweight="bold", color=MUT, transform=axt.transAxes)
for nm, v, vp, ctx in rows:
    col = C1 if v > 0.05 else (SER if v < -0.05 else "#333333")
    axt.text(0.01, y, nm, fontsize=10.5, fontweight="bold", color=PETROL, transform=axt.transAxes)
    axt.text(
        0.40,
        y,
        f"{v:+.2f}".replace(".", ","),
        fontsize=11,
        fontweight="bold",
        color=col,
        ha="center",
        transform=axt.transAxes,
    )
    axt.text(
        0.52,
        y,
        f"{v-vp:+.2f}".replace(".", ","),
        fontsize=9.5,
        color=MUT,
        ha="center",
        transform=axt.transAxes,
    )
    axt.text(0.60, y, ctx, fontsize=9.5, color=MUT, transform=axt.transAxes)
    y -= 0.21
axt.plot([0, 1], [0.97, 0.97], color="#E2E0DA", lw=1, transform=axt.transAxes, clip_on=False)


# ---------- Panels (3 Jahre) ----------
def panel(ax, s, col, title, ylim, shade=True):
    s = s.dropna()
    if shade:
        ax.fill_between(s.index, 0, s.where(s > 0), color=C1, alpha=0.7, step="mid")
        ax.fill_between(s.index, 0, s.where(s < 0), color=SER, alpha=0.8, step="mid")
        ax.axhline(0, color="#555", lw=0.7)
    else:
        ax.fill_between(s.index, 0, s, color=col, alpha=0.55, step="mid")
    ax.plot(s.index, s.values, color=col, lw=0.8)
    ax.set_ylim(*ylim)
    ax.set_title(title, fontsize=9.5, loc="left", fontweight="bold", color=PETROL)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#eee", lw=0.6)
    ax.tick_params(labelsize=8)
    ax.annotate(
        f"{s.iloc[-1]:+.2f}".replace(".", ","),
        (s.index[-1], s.iloc[-1]),
        xytext=(6, 0),
        textcoords="offset points",
        fontsize=9,
        fontweight="bold",
        color=col,
        va="center",
        annotation_clip=False,
    )


specs = [
    ("LG — strukturell long", W3["LG"], C1, (0, 1.08), False),
    ("TS — Topologie-Schalter", W3["TS"], GREEN, (-1.15, 1.15), True),
    ("REV — Gegenbewegung", W3["REV"], GOLD, (-1.15, 1.15), True),
    ("FUEL — Makro-Richtung", W3["FUEL"], SER, (-1.15, 1.15), True),
]
for i, (t, s, c, yl, sh) in enumerate(specs):
    ax = fig.add_subplot(gs[2 + i // 2, i % 2])
    panel(ax, s, c, t, yl, sh)

axf = fig.add_subplot(gs[4, :])
f = W3["FIRE"].dropna()
axf.fill_between(f.index, 0, f, color=SER, alpha=0.6, step="mid")
axf.set_ylim(0, 1.15)
axf.set_yticks([])
axf.set_title(
    "FIRE — Perkolations-Bremse (orange = aktiv; aktuell aus)",
    fontsize=9.5,
    loc="left",
    fontweight="bold",
    color=PETROL,
)
axf.spines[["top", "right", "left"]].set_visible(False)
axf.tick_params(labelsize=8)

axn = fig.add_subplot(gs[5, :])
panel(
    axn,
    W3["NET"],
    PETROL,
    "NETTO-DURATION (Score) 2026 — gestrichelt: PF-5F mit FIRE-Bremse",
    (-0.55, 0.65),
    True,
)
axn.plot(W3["NETF"].dropna().index, W3["NETF"].dropna().values, color=SER, lw=1.0, ls="--")
axn.scatter([idx], [scoreF], s=60, color=scol, zorder=6)
axn.annotate(
    f"  {scoreF:+.2f} ({scoreF*20:+.1f}J)".replace(".", ","),
    (idx, scoreF),
    xytext=(10, 12),
    textcoords="offset points",
    fontsize=11,
    fontweight="bold",
    color=scol,
    annotation_clip=False,
)

# ---------- Performance YTD vs Benchmark ----------
B = pd.read_csv(f"{BASE}/data/bbg_daily_v2.csv", index_col=0, parse_dates=True).sort_index()
wpx = B["RX1 Comdty"].dropna().resample("W-FRI").last()
retw = np.log(wpx).diff()
posl = S["NET"].clip(-1, 1).shift(1).reindex(retw.index)
pnl = (posl * retw - posl.diff().abs() * 1 / 1e4).loc["2026-01-01":idx]

# Benchmark-Quelle: 1) BERP10-Spalte im Wochenabzug (aktuell), 2) BERP10.xlsx, 3) Proxy.
# BERP10 ist ein Total-Return-Index -> Excess Return vs. €STR (taeglich), Wochen summiert.
bp = None
if "BERP10 Index" in B.columns and B["BERP10 Index"].notna().sum() > 10:
    bp = B["BERP10 Index"].dropna().astype(float).sort_index()
elif os.path.exists(f"{BASE}/data/BERP10.xlsx"):
    raw = pd.read_excel(f"{BASE}/data/BERP10.xlsx", header=0)
    raw.columns = ["Date", "Close"]
    bp = (
        raw.assign(Date=pd.to_datetime(raw["Date"]))
        .set_index("Date")["Close"]
        .astype(float)
        .sort_index()
    )
if bp is not None:
    estr = B["ESTRON Index"].reindex(bp.index).ffill()
    r_x = np.log(bp).diff() - estr / 100 / 252  # Excess Return vs. Euro-STR
    bench = r_x.resample("W-FRI").sum().loc["2026-01-01":idx]
    bname = "Benchmark BERP10 (Excess Return vs. €STR)"
else:
    bench = retw.loc["2026-01-01":idx]
    bname = "Bund-Future long-only (Proxy; BERP10 folgt mit Datenlieferung)"
axp = fig.add_subplot(gs[6, :])
cs = 100 * ((1 + pnl.dropna()).cumprod() - 1)
cb = 100 * ((1 + bench.dropna()).cumprod() - 1)
axp.plot(cs.index, cs.values, color=PETROL, lw=2.0, label="Strategie (Duration-Buch, nach Kosten)")
axp.plot(cb.index, cb.values, color="#b9b8b3", lw=1.5, label=bname)
axp.axhline(0, color="#888", lw=0.7)
axp.set_title(
    "PERFORMANCE YTD — Strategie vs. Benchmark (kumuliert, %)",
    fontsize=9.5,
    loc="left",
    fontweight="bold",
    color=PETROL,
)
axp.legend(frameon=False, fontsize=8.5, loc="lower left")
axp.spines[["top", "right"]].set_visible(False)
axp.grid(axis="y", color="#eee", lw=0.6)
axp.tick_params(labelsize=8)
for ser_, col_ in [(cs, PETROL), (cb, "#8a8984")]:
    axp.annotate(
        f"{ser_.iloc[-1]:+.1f}%".replace(".", ","),
        (ser_.index[-1], ser_.iloc[-1]),
        xytext=(6, 0),
        textcoords="offset points",
        fontsize=9.5,
        fontweight="bold",
        color=col_,
        va="center",
        annotation_clip=False,
    )

fig.text(
    0.07,
    0.005,
    f"Quelle: Refinitiv, Bloomberg, Fed H.10, eigene Berechnungen · Stand {idx.strftime('%d.%m.%Y')} · "
    "Nur zur internen Information; keine Anlageempfehlung.",
    fontsize=7.5,
    color=MUT,
)
fig.savefig(f"{BASE}/output/wochenreport.png", dpi=180, bbox_inches="tight")

# ---------- Mail-Text ----------
ytd_s, ytd_b = cs.iloc[-1], cb.iloc[-1]
mail = f"""Betreff: Duration Overlay – Wochensignal {idx.strftime('%d.%m.%Y')}: {scoreF:+.2f} ({scoreF*20:+.1f}J, {slabel})

Liebe Kollegen,

anbei das Wochensignal des Duration-Overlay-Programms per Freitagsschluss {idx.strftime('%d.%m.%Y')}.

Score (PF-5F, gehandelt): {scoreF:+.2f} → {scoreF*20:+.1f} Jahre Duration ({slabel}); Vorwoche: {rowp.NETF:+.2f}.
Faktoren: LG {row.LG:+.2f} · TS {row.TS:+.2f} ({mode}) · REV {row.REV:+.2f} · FUEL {row.FUEL:+.2f} · RV ≈ 0.
YTD: Strategie {ytd_s:+.1f}% vs. Benchmark {ytd_b:+.1f}%.

Kurzkommentar: [1–2 Sätze zur Woche einfügen]

Details und Verlauf seit Jahresbeginn in der Grafik. Methodik wie dokumentiert: fünf gleichgewichtete Faktoren, ±1-Begrenzung, eine Woche Ausführungsverzögerung, nach Kosten.

Viele Grüße
Boyan
"""
open(f"{BASE}/output/wochenreport_mail.txt", "w").write(mail)
print("report + mail geschrieben:", idx.date(), f"Score {scoreF:+.2f}")
