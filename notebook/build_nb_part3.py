# -*- coding: utf-8 -*-
"""Teil 3 der Notebook-Zellen: Score, Backtest, Benchmark, Anhang."""

CELLS_3 = [
("md", r"""## 13 · Der Score — Zusammenbau und FIRE-Bremse

$$\text{PF-5} = \frac{LG + TS + REV + FUEL + \underbrace{0}_{RV}}{5}, \qquad
\text{PF-5F} = \frac{LG \cdot (1 - 0{,}25 \cdot FIRE) + TS + REV + FUEL + 0}{5}$$

- **RV steht als 0 in der Score-Zeile**, weil sein Beitrag zur Netto-Duration konstruktionsbedingt
  null ist — er verdient in den Spreads, stimmt aber bei der Richtungsfrage mit „Enthaltung".
  Dass trotzdem durch 5 geteilt wird, ist ein bewusster Demutsabschlag.
- **FIRE** (κ > 2 und wachsender Riesencluster) kürzt **nur LG** um 25 % — Topologie gehört auf
  die Risikoseite, nicht auf die Richtungsseite (als 6. Richtungsfaktor kostet sie Sharpe).
- Der Score wird auf **±1 geklippt** und mit dem Mandat multipliziert: **Score × 20 Jahre = Duration**.
"""),

("code", r"""fire_w = fire.reindex(ret.index).ffill(limit=1).fillna(0)
FUELw = FUEL.reindex(ret.index)
NET  = (LG + TS + REV + FUELw) / 5
NETF = (LG * (1 - 0.25 * fire_w) + TS + REV + FUELw) / 5
tbl = pd.DataFrame({"LG": LG, "TS": TS, "REV": REV, "FUEL": FUELw,
                    "FIRE": fire_w, "PF-5": NET, "PF-5F": NETF}).loc["2026-07-03":STICHTAG]
print("Die letzten 8 Wochen:")
print(tbl.round(3).to_string())
r_ = tbl.loc[STICHTAG]
print(f"\nDie Rechnung dieser Woche ({STICHTAG.date()}):")
print(f"  [ {r_['LG']:+.3f} x (1 - 0.25x{r_['FIRE']:.0f}) + ({r_['TS']:+.3f}) + ({r_['REV']:+.3f}) "
      f"+ ({r_['FUEL']:+.3f}) + 0 ] / 5 = {r_['PF-5F']:+.3f}")
print(f"  x 20 Jahre Mandat = {r_['PF-5F']*20:+.1f} Jahre Duration")"""),

("code", r"""fig, ax = plt.subplots(figsize=(11, 3.2))
seg = slice("2026-01-01", None)
nn_ = NETF.loc[seg]
ax.fill_between(nn_.index, 0, nn_, where=nn_ >= 0, color=TEAL, alpha=0.55, lw=0)
ax.fill_between(nn_.index, 0, nn_, where=nn_ < 0, color=RUST, alpha=0.55, lw=0)
ax.plot(nn_, color=PETROL, lw=1.0); ax.axhline(0, color="#999", lw=0.7)
ax.scatter([STICHTAG], [nn_.loc[STICHTAG]], s=50, color=PETROL, zorder=5)
ax.annotate(f"  {nn_.loc[STICHTAG]:+.2f} ({nn_.loc[STICHTAG]*20:+.1f}J)", (STICHTAG, nn_.loc[STICHTAG]),
            fontsize=11, fontweight="bold", color=PETROL, va="center")
ax.set_title("PF-5F 2026 — der gehandelte Score", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()"""),

("md", r"""## 14 · Backtest — Ausführungslogik und Kosten

$$r^{Strategie}_t = \underbrace{p_{t-1}}_{\text{Signal der Vorwoche}} \cdot \underbrace{\ln(P_t/P_{t-1})}_{\text{Future-Rendite}} \; - \; \underbrace{|p_{t-1} - p_{t-2}| \cdot 1\,\text{bp}}_{\text{Kosten auf die Umschichtung}}$$

- **`shift(1)` = eine Woche Ausführungsverzögerung**: Das Freitagssignal wird erst in der Folgewoche
  verdient — keine Look-Ahead-Illusion.
- Kosten: **1 bp** je Einheit Positionsänderung (RV-Bücher: 2 bp, zwei Beine).
- Gezeigt wird das **ungehebelte Buch** (Score/5); im ±20J-Mandat skaliert der Hebel 20/9,5 ≈ 2,1
  Rendite und Vol gleichermaßen — die Sharpe-Ratio ändert sich nicht.

**Die kanonische Positionsserie** (`splice_backtest.csv`) klebt die validierte Original-Historie
(bis 26.12.2025) mit der neuen Pipeline (ab 2026) zusammen — Hintergrund ist der im August 2026
entdeckte Sensor-Defekt in der alten Dichte-Serie; Historie und Backtest bis 2025 sind davon
unberührt.
"""),

("code", r"""def bt(sig, cost=1e-4):
    "Backtest: 1 Woche Verzoegerung, Kosten auf |Positionsaenderung|."
    p = sig.clip(-1, 1).shift(1).reindex(ret.index)
    return (p * ret - p.diff().abs() * cost).dropna()

SPL = pd.read_csv(f"{BASE}/output/splice_backtest.csv", index_col=0, parse_dates=True)["pos"]
pnl = bt(SPL)
lo  = ret.reindex(pnl.index)
def sharpe(x): return x.mean() / x.std() * np.sqrt(52)
def nw_t(x, lags=4):
    e = x - x.mean(); T = len(x); s = (e @ e) / T
    for l in range(1, lags + 1):
        s += 2 * (1 - l / (lags + 1)) * (e.iloc[l:].values @ e.iloc[:-l].values) / T
    return x.mean() / np.sqrt(s / T)
fig, axs = plt.subplots(2, 1, figsize=(11, 5), sharex=True, gridspec_kw={"height_ratios": [1.6, 1]})
axs[0].plot(100 * pnl.cumsum(), color=PETROL, lw=1.5, label=f"Duration-Buch PF-5F (Sharpe {sharpe(pnl):.2f}, t_NW {nw_t(pnl):.2f})")
axs[0].plot(100 * lo.cumsum(), color=GRAU, lw=0.9, label=f"Bund long-only (Sharpe {sharpe(lo):.2f})")
axs[0].axhline(0, color="#999", lw=0.6); axs[0].legend(frameon=False)
axs[0].set_title("Kumulierte Rendite seit 2007 (%, nach Kosten)", loc="left", fontweight="bold", color=PETROL)
cum = pnl.cumsum(); dd = 100 * (cum - cum.cummax())
cuml = lo.cumsum(); ddl = 100 * (cuml - cuml.cummax())
axs[1].fill_between(dd.index, dd, 0, color=PETROL, alpha=0.6)
axs[1].fill_between(ddl.index, ddl, 0, color=GRAU, alpha=0.35)
axs[1].set_title(f"Drawdown (%): Buch max {dd.min():.1f} vs. long-only {ddl.min():.1f}", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
yr = pnl.groupby(pnl.index.year).sum() * 100
print("Jahresrenditen des Buchs (%):"); print(yr.round(1).to_string())"""),

("md", r"""## 15 · Benchmark & YTD — BERP10 als Excess Return

BERP10 ist ein **Total-Return-Index** (enthält Geldmarktverzinsung); unser Future-Buch ist
**unfinanziert**. Fairer Vergleich daher:

$$r^{Benchmark}_t = \Delta\ln(\text{BERP10}_t) - \frac{\text{€STR}_t}{100 \cdot 252} \quad (\text{täglich, dann auf Wochen summiert})$$

**Outperformance = kumulierte Buchrendite − kumulierter Benchmark-Excess.**
"""),

("code", r"""bpx = pd.read_excel(f"{BASE}/data/BERP10.xlsx", header=0); bpx.columns = ["Date", "Close"]
bp = bpx.assign(Date=pd.to_datetime(bpx["Date"])).set_index("Date")["Close"].astype(float).sort_index()
estr = B["ESTRON Index"].reindex(bp.index).ffill()
r_x = (np.log(bp).diff() - estr / 100 / 252).resample("W-FRI").sum()
ytd_s = 100 * pnl.loc["2026":].cumsum()
ytd_b = 100 * r_x.loc["2026":].cumsum()
ytd_l = 100 * lo.loc["2026":].cumsum()
fig, ax = plt.subplots(figsize=(11, 3.2))
ax.plot(ytd_s, color=PETROL, lw=2, label="Strategie (Duration-Buch)")
ax.plot(ytd_b, color=TAN, lw=1.4, label="BERP10 (Excess Return vs. €STR)")
ax.plot(ytd_l, color=GRAU, lw=1.0, label="Bund-Future long-only")
ax.axhline(0, color="#999", lw=0.6); ax.legend(frameon=False)
for s_, c_ in [(ytd_s, PETROL), (ytd_b, TAN), (ytd_l, GRAU)]:
    ax.annotate(f" {s_.iloc[-1]:+.1f}%", (s_.index[-1], s_.iloc[-1]), color=c_, fontweight="bold", fontsize=10, va="center")
ax.set_title("Performance 2026 YTD, kumuliert (%)", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print(f"YTD: Strategie {ytd_s.iloc[-1]:+.2f}% | BERP10-Excess {ytd_b.iloc[-1]:+.2f}% (bis {bp.index.max().date()}) | long-only {ytd_l.iloc[-1]:+.2f}%")
print(f"Outperformance vs. BERP10: {ytd_s.iloc[-1] - ytd_b.iloc[-1]:+.2f} pp (ungehebelt) | im Mandat x2,1: {(ytd_s.iloc[-1] - ytd_b.iloc[-1]) * 20 / 9.5:+.2f} pp")"""),

("md", r"""## 16 · Anhang A — der Sensor-Watchdog

Lehre aus dem 2026er Vorfall (eingefrorene Dichte-Serie, die 20 Wochen lang exakt +0,02/Woche
driftete): Eine echte Marktserie bewegt sich unregelmäßig. Der Watchdog schlägt an, wenn eine
Zustandsgröße **> 6 Wochen monoton** läuft oder ihre Wochenänderung praktisch konstant wird.
"""),

("code", r"""def watchdog(s, max_mono=6, tol=1e-6):
    "Alarm-Wochen: Serie laeuft laenger als max_mono Wochen monoton (Vorzeichen der Aenderung konstant)."
    d = s.diff().dropna()
    sgn = np.sign(d.where(d.abs() > tol, 0))
    run, runs = 0, pd.Series(0, index=d.index)
    prev = 0
    for i, v in enumerate(sgn):
        run = run + 1 if (v != 0 and v == prev) else (1 if v != 0 else 0)
        prev = v if v != 0 else prev
        runs.iloc[i] = run
    return runs
for name, s_ in [("Dichte-z", z_den), ("kappa", KAP), ("Radius-z", z_gr.dropna()), ("CARRY", CARRY.dropna())]:
    r_ = watchdog(s_)
    cur = int(r_.iloc[-1]); mx = int(r_.loc["2026":].max()) if len(r_.loc["2026":]) else 0
    flag = "  <<< ALARM" if cur > 6 else ""
    print(f"{name:10s}: aktuelle Monotonie-Laenge {cur} Wochen | Max 2026: {mx}{flag}")
print("\n(Die alte, eingefrorene Dichte-Serie haette hier ab Februar 2026 dauerhaft ALARM gezeigt.)")"""),

("md", r"""## 16 · Anhang B — Parameter-Referenz (alles auf einen Blick)

| Parameter | Wert | Wo |
|---|---|---|
| Wochenraster | `W-FRI` (Freitagsschluss), Ausführung +1 Woche | überall |
| z-Score-Fenster | **156 Wochen**, `min_periods` 52 | alle Signale |
| Korrelationsfenster Netz | **126 Handelstage**, min. 60 gültige je Knoten | Topologie |
| Kanten-Schwelle | **\|ρ\| ≥ 0,3** (Video/Illustration: 0,5) | Topologie |
| FIRE | κ > 2 **und** S > expandierender Median (min. 52 W) → LG × 0,75 | Score |
| Feuer-Karten-Stufen | κ < 8 nicht trocken · 8–10 trocken · ≥ 10 sehr trocken | Darstellung |
| Radius | 63-Tage-Vol (×√252) und -Korrelation, ÷3, Mittel über 28 Paare | Geometrie |
| LG-Skala | 1/(1+max(z,0)), Klip **[1/3, 1]**, geometrisches Mittel | LG |
| Trendregeln | MA 10/40 W · Donchian 20 W · 52-W-Vorzeichen, Mittel | TS |
| Carry-Rekonstruktion | Δy = −r/9,5×100, Trim \|Δy\| > 0,25 pp, kumuliert − Euribor 3M | TS |
| REV-Fenster | 4 Wochen, −tanh(z156) | REV |
| FUEL-Fenster | 65 Handelstage (≈ 13 W) je Bein, −¼·Σ tanh(z156) | FUEL |
| RV | Beine ÷ 52-W-Vol (1 W Lag), Zielvol 5 % p.a., ½ Value (26 W) + ½ Carry | RV |
| Anleihe-Klips | Knoten ±0,30 pp/Tag · RV-Rendite-Proxys ±3 %/W | Daten |
| Kosten | 1 bp je Einheit Umschichtung (RV: 2 bp) | Backtest |
| Score | Σ/5, Klip ±1, × 20 Jahre Mandat (Hebel 20/9,5 ≈ 2,1 aufs Buch) | Umsetzung |
| Benchmark | BERP10 minus €STR/252 täglich (Excess Return) | Reporting |

*Notebook erzeugt am 24.08.2026 · Rechenstand Freitagsschluss 21.08.2026 · Quelle: Bloomberg,
Fed H.10, Refinitiv, eigene Berechnungen · Nur zur internen Information.*
"""),
]
print(f"Teil 3: {len(CELLS_3)} Zellen definiert")
