# -*- coding: utf-8 -*-
"""Teil 1 der Notebook-Zellen: Setup, Helfer, Daten, Knoten, Topologie, Geometrie."""

CELLS_1 = [
("md", r"""# Duration Overlay — Die komplette Signal-Rechnung, Schritt für Schritt

**Stand: Freitagsschluss 21.08.2026 · Score PF-5F = −0,11 (−2,1 Jahre, leicht short)**

Dieses Notebook rechnet jedes Signal der Strategie von den Rohdaten bis zum finalen Score nach —
mit jeder Formel, jedem Parameter und jedem Zwischenschritt. Es ist die ausführbare Referenz:
Wer eine Zahl im Wochenreport anzweifelt, findet hier die Zeile, die sie erzeugt.

## Inhalt

1. **Setup & Helfer** — Bibliotheken, Farbwelt, die z-Score-Funktion (Herzstück aller Signale)
2. **Datenquellen** — jede Datei, jede Spalte, jeder Verwendungszweck
3. **Bund-Future & Rendite** — das Instrument, das wir handeln
4. **Währungen** — Fed-H.10-Kreuzkurse + Refinitiv-Brücke (Splice-Logik)
5. **Das Knoten-Panel** — die 20 Märkte des Korrelations-Walds
6. **Topologie** — Dichte, κ (Molloy-Reed), Riesencluster S, FIRE-Bremse
7. **Geometrie** — der Gravitationsradius (Währungsdreieck, mit Zahlenbeispiel)
8. **Faktor LG** — strukturell long, risikoskaliert
9. **Faktor TS** — Topologie-Schalter (Trend-Ensemble vs. Carry/REV)
10. **Faktor REV** — die Gegenbewegung
11. **Faktor FUEL** — die vier Makro-Brennstoffe
12. **Faktor RV** — die sieben Spread-Bücher
13. **Der Score** — Zusammenbau, FIRE-Bremse, die Rechnung dieser Woche
14. **Backtest** — Ausführungslogik, Kosten, Splice, Sharpe
15. **Benchmark & YTD** — BERP10 als Excess Return, Outperformance
16. **Anhang** — Sensor-Watchdog + Parameter-Referenztabelle
"""),

("md", r"""## 1 · Setup & Helfer

Alle Rechnungen laufen auf einem **Wochenraster (Freitagsschluss, `W-FRI`)**. Tagesdaten werden
mit `.resample("W-FRI").last()` auf Freitage gezogen.

### Die z-Score-Funktion — Herzstück aller Signale

Jede Zustandsgröße wird gegen ihre **eigene rollierende Historie** normiert:

$$z_t = \frac{x_t - \text{Mittel}_{156w}(x)}{\text{Std}_{156w}(x)}$$

**Parameter überall identisch:** Fenster = **156 Wochen** (3 Jahre), Mindestlänge = **52 Wochen**
(`min_periods = window // 3`), rollierend — es fließt **nie** Zukunftsinformation ein.
Wo ein Signal beschränkt sein soll, wird der z-Score durch **tanh** gedrückt: `tanh(z)` ∈ (−1, +1).
"""),

("code", r"""import numpy as np, pandas as pd, networkx as nx
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import warnings; warnings.filterwarnings("ignore")

BASE = "/home/claude/bund-overlay"
UP   = "/root/.claude/uploads/acd2364b-62ed-5976-a63d-e22d2ee8ef99"

# Farbwelt (Stiftungs-CI)
PETROL, TAN, TEAL, RUST, SAGE, GRAU = "#002E3C", "#AF9673", "#3A7E8A", "#9B5C2F", "#93C1B4", "#8a8984"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "figure.figsize": (11, 3),
                     "axes.edgecolor": "#d8d5cf", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#efece7", "grid.linewidth": 0.7, "axes.axisbelow": True})

def zscore(s, window=156):
    "Rollierender z-Score. window in WOCHEN (Standard 156 = 3 Jahre), min_periods = window//3."
    m = s.rolling(window, min_periods=window // 3).mean()
    v = s.rolling(window, min_periods=window // 3).std()
    return (s - m) / v

wk = lambda s: s.resample("W-FRI").last()      # Tagesdaten -> Freitagsschluss

STICHTAG = pd.Timestamp("2026-08-21")           # letzte vollständige Woche
print("Helfer geladen. Stichtag:", STICHTAG.date())"""),

("code", r"""# Demo: was der z-Score tut — am Beispiel der 10J-Bund-Rendite
B = pd.read_csv(f"{BASE}/data/refresh2/bbg_daily_v2.csv", index_col=0, parse_dates=True).sort_index()
y10 = wk(B["GTDEM10Y Govt"].dropna())
z10 = zscore(y10, 156)
fig, axs = plt.subplots(2, 1, figsize=(11, 4.5), sharex=True)
axs[0].plot(y10.loc["2015":], color=PETROL, lw=1.2); axs[0].set_title("10J-Bund-Rendite (%) — Rohserie", loc="left", fontweight="bold", color=PETROL)
axs[1].plot(z10.loc["2015":], color=TEAL, lw=1.2); axs[1].axhline(0, color="#999", lw=0.7)
axs[1].fill_between(z10.loc["2015":].index, -1, 1, color=SAGE, alpha=0.15)
axs[1].set_title("z-Score (156 Wochen rollierend) — ±1-Band schattiert", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print(f"Aktuell: Rendite {y10.loc[STICHTAG]:.2f}% | z = {z10.loc[STICHTAG]:+.2f} (d.h. {z10.loc[STICHTAG]:+.1f} Std.-Abw. über dem 3-Jahres-Mittel)")"""),

("md", r"""## 2 · Datenquellen — jede Datei, jede Spalte

| Datei | Quelle | Rolle |
|---|---|---|
| `bbg_daily_v2.csv` | Bloomberg (wöchentl. Abzug, 130 Spalten, 2004→heute) | **Master-Datei**: Anleihen, Aktien, Vol, Futures, Rohstoffe, FUEL-Beine, €STR |
| `fx_daily_raw.csv` | Fed H.10 (öffentl., via GitHub-Mirror `datasets/exchange-rates`) | 8 EUR-Kreuzkurse für Netzwerk + Gravitationsradius |
| `rft_daily_all.csv` | Refinitiv (Monatsfenster) | **FX-Brücke**: verlängert H.10 (erscheint mit ~1 Woche Verzug) bis zum Stichtag |
| `BERP10.xlsx` | Bloomberg | Benchmark (Euro-Govt 7–10J Total-Return-Index) |
| `duration_futures.csv` / `govt_curves.csv` | Bloomberg (Themen-Splits) | RV-Bücher (Schatz/Bobl/Bund, TY1; Renditen für Carry) |
| `splice_backtest.csv` | eigene Ableitung | kanonische Positionsserie: offizielle Historie ≤2025 + neue Pipeline ab 2026 |

Die übrigen Themen-CSVs des Wochenabzugs (commodities, credit, sentiment_risk, swaption_vol, …)
sind Teilmengen bzw. Reserve — die Strategie liest alles Nötige aus der Master-Datei.

### Aus `bbg_daily_v2.csv` verwendete Spalten

| Spalte | Verwendung |
|---|---|
| `RX1 Comdty` | Bund-Future: Trend, REV, Carry-Rekonstruktion, Backtest-Rendite |
| `GTDEM2Y/10Y/30Y Govt`, `USGG10YR Index`, `GTITL10Y/GTFRF10Y/GTESP10Y Govt` | Anleihe-Knoten (Renditeänderungen) |
| `SPX/DAX/SX5E Index` | Aktien-Knoten |
| `VIX/V2X Index` | Volatilitäts-Knoten |
| `EUR003M Index` | Euribor 3M (Carry-Formel) |
| `ESTRON Index` | €STR (Benchmark-Finanzierung) |
| `CESIEUR Index` | FUEL-Bein 1: Makro-Überraschungen |
| `CL1/HG1/W 1 Comdty` | FUEL-Bein 2: Rohstoff-Momentum (Öl, Kupfer, Weizen) |
| `FWISEU55 Index`, `USGGBE10 Index` | FUEL-Bein 3: Inflationserwartungen (EUR 5y5y, US Breakeven) |
| `EESWE1 Curncy` | FUEL-Bein 4: eingepreister Zinspfad (€STR-Swap 1J) |
"""),

("code", r"""print(f"bbg_daily_v2.csv : {B.shape[0]} Tage x {B.shape[1]} Spalten | {B.index.min().date()} -> {B.index.max().date()}")
USED = ["RX1 Comdty","GTDEM2Y Govt","GTDEM10Y Govt","GTDEM30Y Govt","USGG10YR Index","GTITL10Y Govt",
        "GTFRF10Y Govt","GTESP10Y Govt","SPX Index","DAX Index","SX5E Index","VIX Index","V2X Index",
        "EUR003M Index","ESTRON Index","CESIEUR Index","CL1 Comdty","HG1 Comdty","W 1 Comdty",
        "FWISEU55 Index","USGGBE10 Index","EESWE1 Curncy"]
chk = pd.DataFrame({"vorhanden": [c in B.columns for c in USED],
                    "letzter Wert": [B[c].dropna().index.max().date() if c in B.columns else None for c in USED]},
                   index=USED)
print(chk.to_string())
assert chk["vorhanden"].all(), "FEHLER: Spalte fehlt im Bloomberg-Abzug!" """),

("md", r"""## 3 · Der Bund-Future — das Instrument

Wir handeln den **Euro-Bund-Future (RX1, Front-Kontrakt, fortlaufend verkettet)**. Alle
Strategie-Renditen sind Log-Renditen des Freitagsschlusses:
$r_t = \ln(P_t / P_{t-1})$.
Die modifizierte Duration des CTD liegt bei ≈ **9,5 Jahren** — der Umrechnungsfaktor zwischen
Future-Rendite und Renditeänderung (wird in der Carry-Rekonstruktion in §9 gebraucht).
"""),

("code", r"""rx_d = B["RX1 Comdty"].dropna()          # taeglich
w_rx = wk(rx_d)                           # woechentlich (Freitagsschluss)
ret  = np.log(w_rx).diff()                # Wochen-Log-Rendite
fig, axs = plt.subplots(2, 1, figsize=(11, 4.5), sharex=True)
axs[0].plot(w_rx, color=PETROL, lw=1.0)
axs[0].set_title("Euro-Bund-Future RX1, Freitagsschluss (verkettet, 2004–2026)", loc="left", fontweight="bold", color=PETROL)
axs[1].plot(wk(B["GTDEM10Y Govt"].dropna()), color=TEAL, lw=1.0)
axs[1].set_title("10J-Bund-Rendite (%)", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print(f"RX1 am Stichtag: {w_rx.loc[STICHTAG]:.2f} | Wochenrendite: {ret.loc[STICHTAG]*100:+.2f}%")"""),

("md", r"""## 4 · Währungen: Fed H.10 + Refinitiv-Brücke

Die 8 EUR-Kreuzkurse (USD, JPY, GBP, CHF, SEK, NOK, AUD, CAD) stammen aus der **öffentlichen
Fed-H.10-Statistik** (GitHub-Mirror `datasets/exchange-rates`, alle Reihen normiert auf
*Einheiten je USD*; die Euro-Reihe entsprechend invertiert). H.10 erscheint mit ~1 Woche Verzug —
deshalb wird das Ende mit dem **Refinitiv-Monatsfenster** überbrückt:

1. Überlappungstage beider Quellen suchen (≥ 5 Tage nötig)
2. **Skalenfaktor = Median(H.10 / Refinitiv)** über die Überlappung (fängt Quotierungskonventionen ab)
3. Refinitiv × Skalenfaktor hinter das H.10-Ende hängen
4. `ffill(limit=3)`: maximal 3 Tage Lücke füllen — mehr nicht, sonst entstehen künstliche Null-Renditen

*(Genau so ein stiller Datenausfall — eine eingefrorene Eingangsserie — hat uns Anfang 2026 die
Regime-Klassifikation verzerrt; das `limit=3` und der Watchdog in §16 sind die Lehren daraus.)*
"""),

("code", r"""piv = (pd.read_csv(f"{BASE}/data/fx_daily_raw.csv")
       .pivot(index="Date", columns="Country", values="Exchange rate").apply(pd.to_numeric, errors="coerce"))
piv.index = pd.to_datetime(piv.index); piv = piv.loc["2004":]
epu = piv["Euro"]                                     # EUR je USD (Mirror-Konvention)
fx = pd.DataFrame({"USD": 1.0 / epu})                  # -> USD je EUR
for c, code in {"Japan": "JPY", "United Kingdom": "GBP", "Switzerland": "CHF", "Sweden": "SEK",
                "Norway": "NOK", "Australia": "AUD", "Canada": "CAD"}.items():
    fx[code] = piv[c] / epu                            # (Waehrung je USD)/(EUR je USD) = Waehrung je EUR
print("H.10-Stand:", fx.dropna(how='all').index.max().date())

# Refinitiv-Bruecke
R = pd.read_csv(f"{UP}/e467f93b-1786964415413_rft_daily_all.csv", index_col=0, parse_dates=True).sort_index()
RMAP = {"USD": "EUR=", "JPY": "EURJPY=R", "GBP": "EURGBP=R", "CHF": "EURCHF=R",
        "SEK": "EURSEK=R", "NOK": "EURNOK=R", "AUD": "EURAUD=R", "CAD": "EURCAD=R"}
scales = {}
for code, ric in RMAP.items():
    r = pd.to_numeric(R[ric], errors="coerce").dropna()
    ov = fx[code].dropna().index.intersection(r.index)
    scale = (fx.loc[ov, code] / r.loc[ov]).median() if len(ov) >= 5 else 1.0
    scales[code] = round(scale, 4)
    ext = r.loc[r.index > fx[code].dropna().index.max()] * scale
    fx[code] = pd.concat([fx[code].dropna(), ext])
fx = fx.ffill(limit=3)
fx_ret = np.log(fx).diff()
print("Skalenfaktoren (Median H.10/Refinitiv):", scales)
print("FX-Panel nach Bruecke bis:", fx.index.max().date())"""),

("code", r"""# Splice-Zone sichtbar machen: EURUSD um die Nahtstelle
zone = fx["USD"].loc["2026-07-15":]
fig, ax = plt.subplots(figsize=(11, 2.6))
h10_end = pd.to_datetime(pd.read_csv(f"{BASE}/data/fx_daily_raw.csv")["Date"]).max()
ax.plot(zone.loc[:h10_end], color=PETROL, lw=1.6, label="Fed H.10")
ax.plot(zone.loc[h10_end:], color=TAN, lw=1.6, label="Refinitiv-Bruecke (skaliert)")
ax.axvline(h10_end, color=RUST, lw=0.8, ls="--")
ax.legend(frameon=False); ax.set_title("EUR/USD — Nahtstelle H.10 -> Refinitiv", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()"""),

("md", r"""## 5 · Das Knoten-Panel: die 20 Märkte des Walds

Das offizielle Universum hat 23 Knoten; in der aktuellen Pipeline fehlen GB/JP/CH-10J
(Datenanbindung), es bleiben **20**. Entscheidend ist, **was** je Knoten in die Korrelation eingeht:

| Block | Knoten | Reihe | Warum so |
|---|---|---|---|
| Anleihen (7) | DE2, DE10, DE30, US10, IT10, FR10, ES10 | **Renditeänderung** (Prozentpunkte/Tag), **geklippt auf ±0,30** | Klip fängt Benchmark-Wechsel-Sprünge ab, die sonst Schein-Korrelationen erzeugen |
| Währungen (8) | EUR-Kreuze | **Log-Rendite** des Kurses | |
| Aktien (3) | SPX, DAX, SX5E | Log-Rendite | |
| Volatilität (2) | VIX, V2X | **Log-Rendite des Indexstands** | Level wäre nicht stationär |

Immer **Änderungen, nie Niveaus** — zwei Reihen mit gemeinsamem Trend wären sonst scheinbar
perfekt korreliert.
"""),

("code", r"""bonds = pd.DataFrame({
    "DE2": B["GTDEM2Y Govt"].diff(),  "DE10": B["GTDEM10Y Govt"].diff(), "DE30": B["GTDEM30Y Govt"].diff(),
    "US10": B["USGG10YR Index"].diff(), "IT10": B["GTITL10Y Govt"].diff(),
    "FR10": B["GTFRF10Y Govt"].diff(), "ES10": B["GTESP10Y Govt"].diff()}).clip(-0.30, 0.30)
eq = pd.DataFrame({"SPX": np.log(B["SPX Index"]).diff(), "DAX": np.log(B["DAX Index"]).diff(),
                   "SX5E": np.log(B["SX5E Index"]).diff()})
vv = pd.DataFrame({"VIX": np.log(B["VIX Index"]).diff(), "V2X": np.log(B["V2X Index"]).diff()})
fxn = fx_ret.rename(columns={c: "EUR" + c for c in fx_ret.columns})
nodes = pd.concat([bonds, fxn, eq, vv], axis=1).loc["2004":]
print(f"{len(nodes.columns)} Knoten: {list(nodes.columns)}")
print("\nDatenabdeckung letzte 126 Handelstage (je Knoten):")
print(nodes.loc[:STICHTAG].tail(126).count().to_string())"""),

("md", r"""## 6 · Topologie: Dichte, κ, Riesencluster, FIRE

**Jeden Freitag** wird aus den letzten **126 Handelstagen** (≈ ein halbes Jahr) die
Korrelationsmatrix der 20 Knoten gerechnet und zum Netz gemacht:

$$a_{ij} = \mathbf{1}\{|\rho_{ij}| \ge 0{,}3\}$$

(Eine Woche wird nur gerechnet, wenn jeder Knoten ≥ 60 gültige Tage im Fenster hat.)
Daraus drei Kennzahlen:

- **Dichte** = aktive Kanten ÷ mögliche Kanten. Signal-Input ist ihr z-Score (156 W).
- **κ = ⟨k²⟩/⟨k⟩** (Molloy-Reed): wie ungleich die Verbindungen verteilt sind. κ > 2 ⇒ das Netz
  ist überkritisch, eine Störung kann sich ausbreiten („der Wald ist trocken").
  Für die Feuer-Karte: κ ≥ 8 *trocken*, κ ≥ 10 *sehr trocken*.
- **S** = Anteil der Knoten im größten zusammenhängenden Cluster.
- **FIRE = 1**, wenn κ > 2 **und** S über seinem expandierenden Median (min. 52 Wochen) liegt —
  die Perkolations-Bremse (§13).
"""),

("code", r"""fris = pd.date_range("2005-06-03", nodes.index[-1], freq="W-FRI")
dens, kap, Ssh = {}, {}, {}
for d in fris:
    win = nodes.loc[:d].tail(126)
    if win.count().min() < 60: continue
    corr = win.corr().values
    A = (np.abs(corr) >= 0.3).astype(int); np.fill_diagonal(A, 0)
    n = A.shape[0]
    dens[d] = A.sum() / (n * (n - 1))
    deg = A.sum(axis=1)
    kap[d] = (deg ** 2).mean() / deg.mean() if deg.mean() > 0 else 0
    g = nx.from_numpy_array(A)
    Ssh[d] = len(max(nx.connected_components(g), key=len)) / n
DEN, KAP, SS = pd.Series(dens), pd.Series(kap), pd.Series(Ssh)
z_den = zscore(DEN, 156)
fire = ((KAP > 2) & (SS > SS.expanding(min_periods=52).median())).astype(int)
print(f"Stichtag: Dichte {DEN.loc[STICHTAG]:.2f} | z {z_den.loc[STICHTAG]:+.2f} | "
      f"kappa {KAP.loc[STICHTAG]:.1f} | S {SS.loc[STICHTAG]:.0%} | FIRE {'AN' if fire.loc[STICHTAG] else 'aus'}")"""),

("code", r"""# Die Korrelationsmatrix des Stichtags als Heatmap
win = nodes.loc[:STICHTAG].tail(126)
C = win.corr()
fig, ax = plt.subplots(figsize=(8.5, 7))
im = ax.imshow(C.values, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(C))); ax.set_xticklabels(C.columns, rotation=90, fontsize=7.5)
ax.set_yticks(range(len(C))); ax.set_yticklabels(C.columns, fontsize=7.5)
ax.set_title(f"Korrelationsmatrix, 126 Tage bis {STICHTAG.date()} — |ρ| ≥ 0,3 wird zur Kante",
             loc="left", fontweight="bold", color=PETROL)
ax.grid(False); plt.colorbar(im, shrink=0.75); plt.tight_layout(); plt.show()
mask = np.triu(np.ones_like(C, dtype=bool), 1)
print(f"Aktive Kanten: {(np.abs(C.values[mask]) >= 0.3).sum()} von {mask.sum()} moeglichen "
      f"= Dichte {(np.abs(C.values[mask]) >= 0.3).mean():.2f}")"""),

("code", r"""fig, axs = plt.subplots(3, 1, figsize=(11, 7), sharex=True)
axs[0].plot(DEN, color=TEAL, lw=0.9)
axs[0].set_title("Netz-Dichte (Anteil aktiver Kanten)", loc="left", fontweight="bold", color=PETROL)
ax2 = axs[0].twinx(); ax2.plot(z_den, color=TAN, lw=0.7, alpha=0.8); ax2.axhline(0, color=TAN, lw=0.5, ls=":")
ax2.set_ylabel("z-Score", color=TAN, fontsize=8); ax2.grid(False)
axs[1].plot(KAP, color=PETROL, lw=0.9)
for lvl, c in [(8, TAN), (10, RUST)]: axs[1].axhline(lvl, color=c, lw=0.8, ls="--")
axs[1].set_title("κ (Molloy-Reed) — gestrichelt: 8 = trocken, 10 = sehr trocken", loc="left", fontweight="bold", color=PETROL)
axs[2].plot(SS, color=TEAL, lw=0.9)
axs[2].plot(SS.expanding(min_periods=52).median(), color=GRAU, lw=0.8, ls="--")
fw = fire[fire > 0]
axs[2].scatter(fw.index, [1.02] * len(fw), marker="|", s=14, color=RUST)
axs[2].set_title("Riesencluster S (Anteil verbundener Knoten) — rote Striche: FIRE aktiv", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()"""),

("md", r"""## 7 · Geometrie: der Gravitationsradius

**Idee (Konstantinov/Fabozzi 2022):** Zwei Währungen $i, j$ gegen den Euro spannen mit ihren
Volatilitäten ein Dreieck auf — der Winkel zwischen den Vol-Vektoren ist die Korrelation
($\cos\theta = \rho$). Der Schwerpunkt des Dreiecks liegt bei

$$R_{ij} = \tfrac{1}{3}\sqrt{\sigma_i^2 + \sigma_j^2 + 2\rho_{ij}\,\sigma_i\sigma_j}$$

Man beachte das **Plus** vor dem Korrelationsterm (die Kreuzkurs-Vol nach Kosinussatz hätte ein
Minus): Der Radius ist am größten, wenn Volatilitäten hoch sind **und** die Währungen gleichlaufen —
genau die Signatur systemischen Stresses. Der Faktor ist der Gleichgewichts-Durchschnitt über
alle $\binom{8}{2} = 28$ Paare.

**Parameter:** realisierte Vols und Korrelationen über **63 Handelstage**, annualisiert (×√252).
Diese realisierte Version korreliert 0,90 mit der impliziten aus Optionspreisen (Paper, §3.1).
"""),

("code", r"""# Zahlenbeispiel am Stichtag: das Paar USD–JPY
v63 = fx_ret.rolling(63).std() * np.sqrt(252)
c63 = fx_ret.rolling(63).corr()
si = v63.loc[:STICHTAG, "USD"].dropna().iloc[-1]
sj = v63.loc[:STICHTAG, "JPY"].dropna().iloc[-1]
rho = c63.xs("USD", level=1)["JPY"].loc[:STICHTAG].dropna().iloc[-1]
Rij = np.sqrt(si**2 + sj**2 + 2 * rho * si * sj) / 3
print("Beispiel EUR/USD vs. EUR/JPY am Stichtag:")
print(f"  sigma_USD = {si:.4f} ({si:.1%} p.a.)   sigma_JPY = {sj:.4f}   rho = {rho:+.2f}")
print(f"  R = 1/3 * sqrt({si:.4f}^2 + {sj:.4f}^2 + 2*({rho:+.2f})*{si:.4f}*{sj:.4f}) = {Rij:.4f}")
print(f"  -> Beitrag dieses Paars zum Radius: {Rij*100:.2f} Vol-Punkte")"""),

("code", r"""# Der volle Radius: Durchschnitt ueber alle 28 Paare
cols_fx = list(fx_ret.columns); acc, nn2 = None, 0
for i in range(len(cols_fx)):
    for j in range(i + 1, len(cols_fx)):
        ci, cj = cols_fx[i], cols_fx[j]
        rho_s = c63.xs(ci, level=1)[cj]
        r_ = np.sqrt((v63[ci]**2 + v63[cj]**2 + 2 * rho_s * v63[ci] * v63[cj]).clip(lower=0)) / 3
        acc = r_ if acc is None else acc + r_; nn2 += 1
GR = acc / nn2
z_gr = zscore(wk(GR), 156)
fig, ax = plt.subplots(figsize=(11, 3))
ax.plot(wk(GR).loc["2007":] * 100, color=TEAL, lw=1.0, label="Gravitationsradius (realisiert, %)")
ax.plot(wk(B["V2X Index"]).loc["2007":] / 10, color=GRAU, lw=0.8, label="V2X / 10")
ax.legend(frameon=False)
ax.set_title(f"Gravitationsradius ({nn2} Paare) vs. Aktien-Vol — das Risiko-Thermometer", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
gr_w = wk(GR).dropna(); zg_last = z_gr.dropna()
print(f"Letzter Radius-Wert: {gr_w.iloc[-1]*100:.2f}% (per {gr_w.index[-1].date()}) | z_gr = {zg_last.iloc[-1]:+.2f}")
print("Hinweis: Fed H.10 erscheint mit ~1 Woche Verzug — fuer die Signal-Rechnung wird der letzte")
print("Radius-z hoechstens 1 Woche fortgeschrieben (ffill(limit=1), siehe Faktor LG).")"""),
]
print(f"Teil 1: {len(CELLS_1)} Zellen definiert")
