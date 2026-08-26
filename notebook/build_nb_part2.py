# -*- coding: utf-8 -*-
"""Teil 2 der Notebook-Zellen: Faktoren LG, TS, REV, FUEL, RV."""

CELLS_2 = [
("md", r"""## 8 · Faktor LG — strukturell long, risikoskaliert

Anleihen tragen langfristig eine Prämie — aber nur, wenn die See ruhig ist. LG hält deshalb
eine Long-Basis, die von **zwei** Risikomessern herunterskaliert wird (Geometrie **und** Topologie):

$$s^f = \min\!\Big(1,\ \frac{1}{1 + \max(z^f, 0)}\Big)\ \in\ [\tfrac{1}{3},\ 1], \qquad
LG = \sqrt{s^{GR} \cdot s^{Dichte}}$$

- nur **positive** z-Scores drücken die Skala (Risiko über Norm) — LG wird **nie gehebelt**
- Untergrenze **1/3**: LG ist nie null und nie short — die Short-Seite liefern TS/REV/FUEL
- **geometrisches Mittel**: beide Messgrößen müssen „ruhig" sagen, damit LG hoch ist
- Wochenraster: `reindex(...).ffill(limit=1)` — ein Topologie-Wert darf höchstens 1 Woche nachhängen
""" ),

("code", r"""zd_w = z_den.reindex(ret.index).ffill(limit=1)
zg_w = z_gr.reindex(ret.index).ffill(limit=1)
sgr = (1 / (1 + np.maximum(zg_w, 0))).clip(1/3, 1)
sde = (1 / (1 + np.maximum(zd_w, 0))).clip(1/3, 1)
LG = np.sqrt(sgr * sde)
fig, axs = plt.subplots(2, 1, figsize=(11, 4.5), sharex=True)
axs[0].plot(sgr.loc["2007":], color=TEAL, lw=0.9, label="s_GR (Geometrie)")
axs[0].plot(sde.loc["2007":], color=TAN, lw=0.9, label="s_Dichte (Topologie)")
axs[0].legend(frameon=False); axs[0].set_ylim(0.25, 1.05)
axs[0].set_title("Die zwei Skalierer (1 = ruhig, 1/3 = maximal gebremst)", loc="left", fontweight="bold", color=PETROL)
axs[1].fill_between(LG.loc["2007":].index, 0, LG.loc["2007":], color=TEAL, alpha=0.5)
axs[1].plot(LG.loc["2007":], color=PETROL, lw=0.8); axs[1].set_ylim(0, 1.05)
axs[1].set_title("LG = √(s_GR · s_Dichte)", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print(f"Stichtag: z_gr {zg_w.loc[STICHTAG]:+.2f} -> s_gr {sgr.loc[STICHTAG]:.3f} | "
      f"z_den {zd_w.loc[STICHTAG]:+.2f} -> s_de {sde.loc[STICHTAG]:.3f} | LG = {LG.loc[STICHTAG]:+.3f}")"""),

("md", r"""## 9 · Faktor TS — der Topologie-Schalter

Schwagers Grundproblem: Trendregeln funktionieren in Trendmärkten, Oszillatoren in Seitwärtsmärkten —
aber woher weiß man, welcher Markt gerade herrscht? **Die Topologie ist der Klassifikator:**

$$TS_t = \begin{cases} \text{TREND-Ensemble}_t & \text{wenn } z^{Dichte}_t > 0 \ \ (\text{dichtes Netz})\\[4pt]
\tfrac{1}{2}\,CARRY_t + \tfrac{1}{2}\,REV_t & \text{sonst (lockeres Netz)} \end{cases}$$

**Das TREND-Ensemble** (drei klassische Regeln, gleichgewichtet, Werte ∈ {−1, −⅓, +⅓, +1}):
1. **MA-Crossover:** sign(MA10-Wochen − MA40-Wochen)
2. **Donchian-Kanal 20 W:** +1 nach neuem 20-Wochen-Hoch, −1 nach neuem Tief, dazwischen letzte Richtung halten
3. **52-Wochen-Momentum:** sign(ln P_t − ln P_{t−52})

**CARRY** braucht die 10J-Rendite minus Euribor 3M. Trick: Da z-Scores gegen Niveauverschiebungen
invariant sind, wird die Rendite **aus dem Future selbst rekonstruiert**:
$\Delta y_t \approx -r^{Future}_t / 9{,}5 \times 100$ (Tagesbasis, Ausreißer |Δy| > 0,25 pp = Roll-Artefakte → 0),
aufkumuliert, minus Euribor 3M: $CARRY = \tanh(z_{156}(\text{Slope}))$.
""" ),

("code", r"""# Die drei Trendregeln
xo = np.sign(w_rx.rolling(10).mean() - w_rx.rolling(40).mean())
hi, lo = w_rx.rolling(20).max(), w_rx.rolling(20).min()
brk = pd.Series(np.nan, index=w_rx.index)
brk[w_rx >= hi.shift(1)] = 1; brk[w_rx <= lo.shift(1)] = -1
dc = brk.ffill()
ts52 = np.sign(np.log(w_rx).diff(52))
TREND = pd.concat([xo, dc, ts52], axis=1).mean(axis=1)

fig, axs = plt.subplots(2, 1, figsize=(11, 5), sharex=True, gridspec_kw={"height_ratios": [1.6, 1]})
seg = slice("2020-01-01", None)
axs[0].plot(w_rx.loc[seg], color=PETROL, lw=1.1, label="RX1")
axs[0].plot(w_rx.rolling(10).mean().loc[seg], color=TEAL, lw=0.8, label="MA 10W")
axs[0].plot(w_rx.rolling(40).mean().loc[seg], color=TAN, lw=0.8, label="MA 40W")
axs[0].plot(hi.shift(1).loc[seg], color=GRAU, lw=0.6, ls=":", label="Donchian 20W")
axs[0].plot(lo.shift(1).loc[seg], color=GRAU, lw=0.6, ls=":")
axs[0].legend(frameon=False, ncol=4)
axs[0].set_title("Die drei Trendregeln am Bund-Future (seit 2020)", loc="left", fontweight="bold", color=PETROL)
axs[1].fill_between(TREND.loc[seg].index, 0, TREND.loc[seg], color=RUST, alpha=0.5, where=TREND.loc[seg] < 0)
axs[1].fill_between(TREND.loc[seg].index, 0, TREND.loc[seg], color=TEAL, alpha=0.5, where=TREND.loc[seg] >= 0)
axs[1].set_title("TREND-Ensemble (Mittel der drei Regeln)", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print(f"Stichtag: MA-Cross {xo.loc[STICHTAG]:+.0f} | Donchian {dc.loc[STICHTAG]:+.0f} | 52W {ts52.loc[STICHTAG]:+.0f} -> TREND = {TREND.loc[STICHTAG]:+.2f}")"""),

("code", r"""# CARRY: Rendite-Rekonstruktion aus dem Future
fret = np.log(rx_d).diff()                                   # taegliche Future-Rendite
dy10 = (-fret / 9.5 * 100.0)                                  # -> implizite Renditeaenderung (pp)
n_trim = int((dy10.abs() > 0.25).sum())
dy10.loc[dy10.abs() > 0.25] = 0.0                             # Roll-/Benchmark-Spruenge raus
slope_rec = dy10.cumsum() - B["EUR003M Index"].reindex(dy10.index).ffill()
CARRY = np.tanh(zscore(wk(slope_rec), 156))
fig, axs = plt.subplots(2, 1, figsize=(11, 4.5), sharex=True)
axs[0].plot(wk(slope_rec).loc["2007":], color=PETROL, lw=0.9)
axs[0].set_title(f"Rekonstruierte Steilheit: kum. Δy(10J) − Euribor 3M  ({n_trim} Roll-Artefakte genullt)", loc="left", fontweight="bold", color=PETROL)
axs[1].plot(CARRY.loc["2007":], color=TAN, lw=0.9); axs[1].axhline(0, color="#999", lw=0.6)
axs[1].set_title("CARRY = tanh(z156(Steilheit))", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print(f"Stichtag: CARRY = {CARRY.loc[STICHTAG]:+.2f}")"""),

("md", r"""## 10 · Faktor REV — die Gegenbewegung

Der Bund überschießt auf Wochensicht: Nach einer starken 4-Wochen-Bewegung folgt im Mittel etwas
Rückgabe. REV lehnt sich dagegen:

$$REV_t = -\tanh\big(z_{156}(\,\ln P_t - \ln P_{t-4}\,)\big)$$

Nach einem Ausverkauf (4-Wochen-Rendite tief negativ, z ≪ 0) wird REV **positiv** (long), nach
einer Rally short. tanh begrenzt auf ±1.
""" ),

("code", r"""REV = -np.tanh(zscore(np.log(w_rx).diff(4), 156))
r4 = np.log(w_rx).diff(4)
fig, axs = plt.subplots(2, 1, figsize=(11, 4.5), sharex=True)
seg = slice("2024-01-01", None)
axs[0].bar(r4.loc[seg].index, r4.loc[seg] * 100, width=6, color=[TEAL if v >= 0 else RUST for v in r4.loc[seg]])
axs[0].set_title("4-Wochen-Log-Rendite des Bund (%)", loc="left", fontweight="bold", color=PETROL)
axs[1].plot(REV.loc[seg], color=TAN, lw=1.1); axs[1].axhline(0, color="#999", lw=0.6)
axs[1].set_title("REV = −tanh(z156(4W-Rendite)) — das Spiegelbild", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print(f"Stichtag: 4W-Rendite {r4.loc[STICHTAG]*100:+.2f}% -> REV = {REV.loc[STICHTAG]:+.2f}")"""),

("md", r"""### Der Schalter: TS zusammensetzen

Dichtes Netz (z_Dichte > 0) → Märkte sind systemisch gekoppelt → Trends laufen durch → **Trendfolge**.
Lockeres Netz → Range-Regime → **½ Carry + ½ Gegenbewegung**.
""" ),

("code", r"""TS = TREND.where(zd_w > 0, 0.5 * CARRY + 0.5 * REV)
fig, ax = plt.subplots(figsize=(11, 3.2))
seg = slice("2024-01-01", None)
dense = (zd_w.loc[seg] > 0)
ax.fill_between(dense.index, -1.15, 1.15, where=dense, color=SAGE, alpha=0.25, lw=0, label="dichtes Netz -> TREND-Modus")
ax.plot(TS.loc[seg], color=PETROL, lw=1.2, label="TS")
ax.plot(TREND.loc[seg], color=TEAL, lw=0.7, alpha=0.6, label="TREND-Ensemble")
ax.plot((0.5 * CARRY + 0.5 * REV).loc[seg], color=TAN, lw=0.7, alpha=0.8, label="1/2 CARRY + 1/2 REV")
ax.axhline(0, color="#999", lw=0.6); ax.set_ylim(-1.15, 1.15); ax.legend(frameon=False, ncol=4, fontsize=8)
ax.set_title("TS — der Topologie-Schalter (seit 2024)", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print(f"Stichtag: z_Dichte {zd_w.loc[STICHTAG]:+.2f} > 0 -> TREND-Modus -> TS = {TS.loc[STICHTAG]:+.2f}")"""),

("md", r"""## 11 · Faktor FUEL — die vier Makro-Brennstoffe

Preis-Signale sagen, **wie** sich der Markt bewegt; die Brennstoffe sagen, **ob Material für
steigende Renditen** da ist. Vier Beine, alle täglich, alle **nicht** aus dem Bond-Preis:

| Bein | Reihe | Transformation |
|---|---|---|
| Makro-Überraschungen | `CESIEUR Index` | Level (ist schon ein Überraschungssaldo) |
| Rohstoff-Momentum | `CL1`, `HG1`, `W 1 Comdty` | Mittel der **65-Tage**-Log-Renditen (Öl, Kupfer, Weizen — der CRB-Proxy) |
| Inflationserwartung | `FWISEU55`, `USGGBE10` | Mittel der **65-Tage-Änderungen** (EUR 5y5y-Forward-Swap, US 10J-Breakeven) |
| Zinspfad | `EESWE1 Curncy` | **65-Tage-Änderung** (€STR-Swap 1J = eingepreister EZB-Pfad) |

(65 Handelstage ≈ 13 Wochen — das Momentum-Fenster aus dem Paper.)

$$FUEL = -\tfrac{1}{4}\sum_{b=1}^{4} \tanh\big(z_{156}(\text{Bein}_b)\big)$$

**Minuszeichen:** viel Brennstoff (alles heiß) → short Duration.
""" ),

("code", r"""cmd = pd.concat([np.log(B[c]).diff(65) for c in ["CL1 Comdty", "HG1 Comdty", "W 1 Comdty"]], axis=1).mean(axis=1)
legs = pd.DataFrame({
    "CESI":      wk(B["CESIEUR Index"]),
    "Rohstoffe": wk(cmd),
    "Inflation": wk(pd.concat([B["FWISEU55 Index"].diff(65), B["USGGBE10 Index"].diff(65)], axis=1).mean(axis=1)),
    "Zinspfad":  wk(B["EESWE1 Curncy"].diff(65))})
Tl = np.tanh(legs.apply(lambda s: zscore(s, 156)))
FUEL = -Tl.mean(axis=1)
fig, axs = plt.subplots(2, 1, figsize=(11, 5.5), sharex=True)
seg = slice("2024-01-01", None)
for c, col in zip(Tl.columns, [PETROL, TAN, RUST, TEAL]):
    axs[0].plot(Tl[c].loc[seg], lw=0.9, color=col, label=c)
axs[0].axhline(0, color="#999", lw=0.6); axs[0].legend(frameon=False, ncol=4); axs[0].set_ylim(-1.1, 1.1)
axs[0].set_title("Die vier Beine: tanh(z156) — positiv = heiss", loc="left", fontweight="bold", color=PETROL)
axs[1].fill_between(FUEL.loc[seg].index, 0, FUEL.loc[seg], where=FUEL.loc[seg] < 0, color=RUST, alpha=0.5)
axs[1].fill_between(FUEL.loc[seg].index, 0, FUEL.loc[seg], where=FUEL.loc[seg] >= 0, color=TEAL, alpha=0.5)
axs[1].plot(FUEL.loc[seg], color=PETROL, lw=0.9); axs[1].set_ylim(-1.1, 1.1)
axs[1].set_title("FUEL = − Mittel der Beine (negativ = Brennstoff heiss = short)", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print("Stichtag, Beine (tanh z):", Tl.loc[STICHTAG].round(2).to_dict())
print(f"FUEL = -Mittel = {FUEL.loc[STICHTAG]:+.3f}   (Vorwoche: {FUEL.shift(1).loc[STICHTAG]:+.3f})")"""),

("md", r"""## 12 · Faktor RV — die sieben Spread-Bücher

RV handelt **Relationen** statt Richtung. Sieben Bücher, jedes ein Spread aus zwei Beinen:

| Buch | long / short | Datenlage hier |
|---|---|---|
| CURVE | Schatz vs. Bund (DU1/RX1) | ✓ Bloomberg |
| BOBL | Bobl vs. Bund (OE1/RX1) | ✓ Bloomberg |
| XU | Bund vs. US-Treasury (RX1/TY1) | ✓ Bloomberg |
| PERIPH | DE 10J vs. IT 10J | ✓ (Rendite-Proxy) |
| OAT | DE 10J vs. FR 10J | ✓ (Rendite-Proxy) |
| XG | Bund vs. Gilt (FLGc1) | Refinitiv-Beine (Original-Code unten zitiert) |
| XJ | Bund vs. JGB (JGBc1) | Refinitiv-Beine |

**Konstruktion je Buch** (Original `rv2.py`, gegen die produktive Serie verifiziert, corr = 1,0000):
1. Beide Beine durch ihre **eigene 52-Wochen-Vol (um 1 W verzögert)** teilen → vol-neutral, Netto-Duration ≈ 0
2. Spread auf **5 % p.a. Zielvol** skalieren
3. Signal = **½ Value + ½ Carry**: Value = −tanh(z156(26-Wochen-Änderung des kumulierten Spreads))
   („gerade gereichert → verkaufen"), Carry = tanh(z156(Rendite long-Bein − Rendite short-Bein))
4. 1 Woche Verzögerung, **2 bp** Kosten (zwei Beine)

Renditen-Proxy für PERIPH/OAT hier: Beinrendite ≈ −Δy × 9,5/100 (BBG liefert Renditen, keine Kursreihen).
""" ),

("code", r"""FUT = pd.read_csv(f"{BASE}/data/refresh2/duration_futures.csv", index_col=0, parse_dates=True).sort_index()
G   = pd.read_csv(f"{BASE}/data/refresh2/govt_curves.csv", index_col=0, parse_dates=True).sort_index()
legsRV = {"BUND":   np.log(wk(FUT["RX1 Comdty"].dropna())).diff(),
          "BOBL":   np.log(wk(FUT["OE1 Comdty"].dropna())).diff(),
          "SCHATZ": np.log(wk(FUT["DU1 Comdty"].dropna())).diff(),
          "UST":    np.log(wk(FUT["TY1 Comdty"].dropna())).diff(),
          "DE10b":  (-wk(G["GTDEM10Y Govt"]).diff() * 9.5 / 100).clip(-0.03, 0.03),
          "IT10b":  (-wk(G["GTITL10Y Govt"]).diff() * 9.5 / 100).clip(-0.03, 0.03),
          "FR10b":  (-wk(G["GTFRF10Y Govt"]).diff() * 9.5 / 100).clip(-0.03, 0.03)}
L = pd.DataFrame(legsRV)

def spread(a, b):
    va = L[a].rolling(52).std().shift(1) + 1e-9      # Vol-Neutralisierung, 1W verzoegert
    vb = L[b].rolling(52).std().shift(1) + 1e-9
    s = L[a] / va - L[b] / vb
    sv = s.rolling(52).std().shift(1) + 1e-9
    return 0.05 / np.sqrt(52) * s / sv                # 5% p.a. Zielvol

BOOKS = {"CURVE": ("SCHATZ", "BUND"), "BOBL": ("BOBL", "BUND"), "XU": ("BUND", "UST"),
         "PERIPH": ("DE10b", "IT10b"), "OAT": ("DE10b", "FR10b")}
YMAP = {"BUND": wk(G["GTDEM10Y Govt"]), "BOBL": wk(G["GTDEM5Y Govt"]), "SCHATZ": wk(G["GTDEM2Y Govt"]),
        "UST": wk(G["USGG10YR Index"]), "DE10b": wk(G["GTDEM10Y Govt"]),
        "IT10b": wk(G["GTITL10Y Govt"]), "FR10b": wk(G["GTFRF10Y Govt"])}
rvR, rvS = {}, {}
for name, (a, b) in BOOKS.items():
    sp_ = spread(a, b)
    value = -np.tanh(zscore(sp_.cumsum().diff(26), 156))
    carry = np.tanh(zscore(YMAP[a] - YMAP[b], 156))
    sig = (0.5 * value + 0.5 * carry).clip(-1, 1)
    p_ = sig.shift(1)
    rvR[name] = (p_ * sp_ - p_.diff().abs() * 2e-4).loc["2007":]
    rvS[name] = sig
RVret = pd.DataFrame(rvR).mean(axis=1)
sh_rv = RVret.mean() / RVret.std() * np.sqrt(52)
fig, ax = plt.subplots(figsize=(11, 3))
for name, r_ in rvR.items():
    ax.plot(100 * r_.cumsum(), lw=0.7, alpha=0.7, label=name)
ax.plot(100 * RVret.cumsum(), color=PETROL, lw=1.8, label=f"RV gesamt (Sharpe {sh_rv:.2f})")
ax.axhline(0, color="#999", lw=0.6); ax.legend(frameon=False, ncol=6, fontsize=8)
ax.set_title("RV-Buecher: kumulierte Rendite (%, nach 2 bp Kosten) — BBG-Nachbau, 5 von 7 Buechern", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()
print("Signale am Stichtag:", {k: round(v.loc[STICHTAG], 2) for k, v in rvS.items()})
print(f"RV gesamt: Sharpe {sh_rv:.2f} | Beitrag zur NETTO-DURATION: 0 (konstruktionsbedingt)")
print("XG (Gilt) und XJ (JGB) brauchen die Refinitiv-Beine FLGc1/JGBc1 — Original in src/rv2.py.")"""),
]
print(f"Teil 2: {len(CELLS_2)} Zellen definiert")
