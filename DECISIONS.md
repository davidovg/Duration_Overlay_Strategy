# Entwicklungshistorie & Designentscheidungen — Duration Overlay

Chronologisches Protokoll der wesentlichen Entscheidungen, inklusive der verworfenen
Alternativen. Die Commit-Historie dieses Repositories folgt derselben Reihenfolge.
(Ein früherer Arbeitsstand mit Git-Historie existiert als Archiv-Zip `duration_overlay_code_full.zip`,
Stand Commit 33f5121; die dortige Historie deckt die Phasen 1–6 ab.)

## Phase 1 — Fundament (Juli 2026)

**Zwei-Ebenen-Prinzip.** Ausgangspunkt waren Konstantinov/Fabozzi (2022, Gravitationsradius)
und Konstantinov/Sadeghi (2025, Netz-Dichte als Regime-Signal). Der zentrale empirische
Befund (Paper, Tab. 4): Preis-basierte Zustandsgrößen prognostizieren **Risiko**
(Vol-t-Statistik ≈ 4,9), aber **nicht die Richtung** (alle Richtungs-t < 1,9). Konsequenz:
Topologie/Geometrie skalieren Positionen, Richtung kommt aus Nicht-Preis-Variablen (FUEL)
und Trendregeln. Zwölf getestete Preis-Richtungssignale: alle ohne Ergebnis — dokumentiert
statt verschwiegen.

**Wochenfrequenz + 1 Woche Lag + Kosten** von Beginn an fixiert, um Look-Ahead- und
Kosten-Illusionen auszuschließen.

## Phase 2 — Die fünf Faktoren

* **LG**: geometrisches Mittel zweier Risiko-Skalierer, Untergrenze 1/3, nie short.
  Alternative „Inverse-Realized-Vol" getestet: Sharpe 0,06 vs. 0,18 — verworfen (Paper Tab. 6).
* **TS**: Topologie löst Schwagers Regime-Erkennungsproblem. Rohe Preis-vs-MA-Regel
  verworfen (Sharpe −0,19, Umschlag 0,23/W) zugunsten 10/40-Crossover + Donchian + TSMOM.
* **REV**: 4-Wochen-Fade; einziges Kurzfrist-Signal.
* **FUEL**: vier Beine; Sleeve drehte im Backtest am 17.07.2020 short — sechs Quartale vor
  dem 2022-Bär. Kernargument für Nicht-Preis-Daten.
* **RV**: 7 vol-neutrale Bücher. Vorab deklarierte Hypothese „Momentum auf Spreads"
  wurde **abgelehnt** (kein Zusatznutzen neben Value+Carry) — im Paper als honest failure
  dokumentiert; das produktive Signal enthält deshalb kein Spread-Momentum.

<a id="div5"></a>
**Entscheidung ÷5:** RV trägt konstruktionsbedingt 0 Netto-Duration bei; dennoch wird durch 5
geteilt (Demuts-Abschlag). Alternativen später erneut geprüft (Phase 7): ÷4 hält die Sharpe,
wurde aber vom PM verworfen (Architektur „5 Stimmen" soll wörtlich gelten); RV als ±1-Stimme
kostet Sharpe (0,39→0,33) und wurde verworfen.

<a id="fire"></a>
**FIRE als Bremse, nicht als Stimme:** Perkolations-Zustand (κ > 2 & S über expandierendem
Median) kürzt nur LG um 25 %. Als 6. Richtungsfaktor (binär oder graduell) fällt die
Sharpe von 0,66 auf 0,45–0,57 — konsistent mit den Richtungs-Nullen. Die Bremse wurde
NACH den Hauptergebnissen spezifiziert; berichtet wird sie wegen ihrer
Parameter-Unempfindlichkeit (25 %/40 % gleichwertig), nicht wegen einer Optimierung.

## Phase 3 — Publizierte Ergebnisse

PF-5 / PF-5F: Sharpe 0,66 (t_NW = 3,13), MaxDD −2,8 %, 2022 +4,4 %. Vier-Sleeve-Programm
PF1: 0,47 (t = 2,30). GCN-Benchmark (Kipf/Welling) findet keine zusätzliche Richtung.

## Phase 4 — Sensor-Vorfall (August 2026) <a id="sensor"></a>

**Befund:** Die offizielle Netz-Dichte-Serie fror am 26.12.2025 ein und lief 20 Wochen als
mechanische Drift (exakt +0,02/Woche aus dem Rollfenster) weiter. Forensik: In jedem Jahr
2008–2025 bewegte sich die Serie in 12–48 % der Wochen, 2026 in 3 %. Quelle der Diagnose:
archiviertes Dashboard v4 (`data/archiv/dashboard_v4_alte_serie.html`), das die alte Serie
als JSON enthält.

**Folge:** Nur die Regime-Klassifikation 2026 war falsch (Netz real dicht → TREND-Modus seit
April; Buch flach/short statt long). **Historie und Backtest bis 2025 sind unberührt.**
Kein Datenanbieter-Fehler; Defekt im Feed/Rechenweg.

**Abhilfen (alle im Code):** (a) Recovery-Pipeline mit zweiter Datenquelle
(Fed H.10 public + Refinitiv-Brücke), Anker-Validierung je Woche; (b) `ffill`-Limits
(FX 3 Tage, Zustandsgrößen 1 Woche); (c) Sensor-Watchdog (`src/watchdog.py`):
Alarm bei > 6 Wochen monotonem Lauf.

<a id="splice"></a>
**Splice-Entscheidung:** Kanonische Positionsserie = offizielle Historie ≤ 26.12.2025
+ neue Pipeline ab 2026 (`output/splice_backtest.csv`; Sharpe 0,61 auf Bloomberg-RX1-Preisen).
Der reine Recovery-Backtest über die volle Historie (Sharpe 0,39) ist wegen einer
Covid-Basisverzerrung des reduzierten 20-Knoten-Universums zu pessimistisch und wird
**nicht** als Referenz verwendet. Bekannte kleine Abweichung: RX1 (Bloomberg) vs. FGBLc1
(Refinitiv) Freitagsschlüsse differieren ~0,45 Punkte; Effekt auf Wochensignale ±0,05
in Einzelwochen (REV-Vorzeichen bei Kleinstbewegungen).

## Phase 5 — Benchmark & Reporting

BERP10 (Total-Return-Index) als Benchmark, verglichen als **Excess Return vs. €STR**
(Future-Buch ist unfinanziert). Wochenreport (eine PNG + Mailtext, montags mit
Freitagsdaten), Dashboard (offline-fähige Einzeldatei), Deck (Stiftungs-CI), Notebook
(Schritt-für-Schritt-Referenz, `notebook/`).

## Phase 6 — Kommunikation

Feuer-Karte als Jahres-Netzgrafiken mit drei Trockenheitsstufen (κ-Terzile 8/10 — reine
Anzeige); Feuer-Video 2021/22 (Anzeige-Schwelle |ρ| ≥ 0,5 — nie Signal-Input).

## Phase 7 — Verstärkungs-Studien (August 2026, alle dokumentiert, meist verworfen)

Anlass: Score selten > +0,5 (9,4 % der Wochen), Bull-Jahr-Mitnahme 20–40 % — strukturelle
Unterlegenheit gegen eine 10J-Benchmark bei fallenden Renditen. Getestet (Basis jeweils
angegeben, K.-o.-Kriterium: Sharpe darf nicht fallen):

| Variante | Ergebnis | Status |
|---|---|---|
| ÷4 statt ÷5 | Sharpe unverändert, Up-Capture 19→23 % | fachlich ok, vom PM verworfen (5-Stimmen-Architektur) |
| Long-Signale ×1,5 | Sharpe 0,61→0,56, 2022 negativ | verworfen |
| LG doppelt gewichtet | Sharpe fällt deutlich | verworfen |
| VALUE als 5. Stimme (4 Varianten) | Sharpe 0,39→0,18–0,29; Anti-Momentum: short in Rallys, long 2022 | verworfen |
| RV-Stimme ±1 | Sharpe 0,39→0,33; Richtungs-Trefferquote 56 % vs. 54 % | verworfen |
| RV-Stimme +1/0 (asymmetrisch) | Up-Capture 17→26 %, Sharpe −0,05; ≈ verrauschter Mini-Anker | offen (PM-Entscheid) |
| Benchmark-Anker 0–10J | Stufenlose Preisliste: je 2,5J Anker ≈ −0,08 Sharpe, +12 pp Up-Capture, vs. BM +0,85→+1,20 %/J | offen (Mandatsentscheid) |

Kernbefund: In Wochendaten steckt kaum verlässliche Long-Richtungsinformation
(Richtungs-Nullen des Papers); „mehr Long" ist eine strategische Meinung und gehört in
einen expliziten Anker, nicht in die Signalmaschine.

## Offene Punkte

* Refinitiv-Downloader mit Jahres-Chunks (Workspace kappt Historie auf ~1 Monat) —
  `tools/download_refinitiv.py` ist die Vollhistorien-Spezifikation.
* RV-Bücher XG (Gilt) und XJ (JGB): benötigen Refinitiv-Beine (FLGc1/JGBc1, GB/JP-Renditen).
* Wiederanbindung GB10/JP10/CH10 als Netz-Knoten (Universum 20 → 23).
* Paper: Sensor-Vorfall als Data-Quality-Abschnitt; BERP10-Benchmark-Abschnitt.
