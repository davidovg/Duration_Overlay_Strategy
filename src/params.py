# -*- coding: utf-8 -*-
"""Zentrale Parameter des Duration-Overlay-Modells (PF-5 / PF-5F).

Jede Konstante des Modells ist hier definiert und mit ihrer fachlichen
Herleitung bzw. Quelle kommentiert. Ausfuehrliche Herleitungen und die
Robustheitsbereiche stehen in ``PARAMETERS.md``; die Paper-Referenzen
(z. B. Konstantinov/Fabozzi 2022) in ``paper/refs.bib``.

Konvention: Alle Module importieren ausschliesslich von hier —
es gibt keine zweite Definition eines Modellparameters im Code.
"""

# ---------------------------------------------------------------------------
# Zeitraster
# ---------------------------------------------------------------------------
#: Wochenraster: Signale werden auf den Freitagsschluss gerechnet.
WEEKLY_RULE = "W-FRI"

#: Ausfuehrungsverzoegerung in Wochen: Das Freitagssignal wird erst in der
#: Folgewoche gehandelt (kein Look-Ahead; Paper §3.3).
EXECUTION_LAG_WEEKS = 1

#: Beginn der Auswertung: 2007 gibt den rollierenden 3-Jahres-Fenstern
#: einen Burn-in ab Datenbeginn 2004 (Paper §4).
EVAL_START = "2007-01-01"

# ---------------------------------------------------------------------------
# z-Score-Normierung (alle Signale)
# ---------------------------------------------------------------------------
#: Fenster des rollierenden z-Scores in WOCHEN. 156 = 3 Jahre: lang genug,
#: um einen Zyklus zu ueberspannen, kurz genug, um Regimewechsel zu erfassen
#: (Standard der Signalnormierung im Paper; Robustheit §5.6).
ZSCORE_WINDOW_WEEKS = 156

#: Mindestlaenge, bevor ein z-Score gerechnet wird (window // 3 = 52 Wochen).
ZSCORE_MIN_PERIODS = ZSCORE_WINDOW_WEEKS // 3

# ---------------------------------------------------------------------------
# Topologie (Korrelationsnetz)
# ---------------------------------------------------------------------------
#: Korrelationsfenster in Handelstagen (~ ein halbes Jahr). Kurz genug fuer
#: Regimewechsel, lang genug gegen Rauschen (Paper §3.2).
CORR_WINDOW_DAYS = 126

#: Kanten-Schwelle |rho| >= 0.3. Bei n = 126 Beobachtungen ist eine Zufalls-
#: korrelation dieser Groesse statistisch selten (p < 0.1 %); Ergebnisse sind
#: robust fuer 0.2–0.4 (Paper §5.6). Fuer reine ILLUSTRATION (Video) wird
#: EDGE_THRESHOLD_DISPLAY verwendet — nie fuer Signale.
EDGE_THRESHOLD = 0.3
EDGE_THRESHOLD_DISPLAY = 0.5

#: Mindestanzahl gueltiger Tage je Knoten im Fenster, sonst wird die Woche
#: uebersprungen (Datenluecken sollen keine Schein-Topologie erzeugen).
MIN_VALID_DAYS = 60

#: Molloy-Reed-Kritikalitaet: kappa = <k^2>/<k> > 2 bedeutet, dass sich eine
#: Stoerung ueber das Netz ausbreiten kann (Barabasi 2016, Kap. 8;
#: Molloy/Reed-Kriterium). Grundlage der FIRE-Bremse.
KAPPA_CRITICAL = 2.0

#: Anzeige-Stufen der Feuer-Karte (nur Kommunikation, kein Signal):
#: Terzile der beobachteten Jahres-kappas 2007–2026 (5.3–15.4).
KAPPA_DRY = 8.0  # "trocken"
KAPPA_VERY_DRY = 10.0  # "sehr trocken"

#: FIRE-Definition: kappa > KAPPA_CRITICAL UND Riesencluster-Anteil S ueber
#: seinem expandierenden Median (Mindesthistorie 52 Wochen). Expanding statt
#: rolling, damit die Referenz nicht selbst im Stress mitwandert (Paper §5.5).
FIRE_S_MIN_PERIODS = 52

# ---------------------------------------------------------------------------
# Geometrie (Gravitationsradius)
# ---------------------------------------------------------------------------
#: Fenster fuer realisierte Vol und Korrelation der FX-Renditen in Handels-
#: tagen (~ ein Quartal), annualisiert mit sqrt(252).
GR_WINDOW_DAYS = 63
TRADING_DAYS_PER_YEAR = 252

#: Der Faktor 1/3 ist KEIN freier Parameter: Der Schwerpunkt eines Dreiecks
#: liegt bei einem Drittel der Vektorsumme seiner Ecken (Guldin–Pappus;
#: Konstantinov/Fabozzi 2022, Gl. (3); Paper Gl. (2)–(3)).
GR_CENTROID_FACTOR = 1.0 / 3.0

# ---------------------------------------------------------------------------
# Faktor LG (strukturell long, risikoskaliert)
# ---------------------------------------------------------------------------
#: Skalierungsfunktion s = 1/(1 + max(z, 0)): Nur ueberdurchschnittliches
#: Risiko (z > 0) drueckt die Long-Basis — es wird nie gehebelt.
#: Untergrenze 1/3: LG ist nie 0 und nie short; die Short-Faehigkeit liegt
#: bewusst bei TS/REV/FUEL (Paper §3.3, Robustheit der Untergrenze §5.6).
LG_SCALE_FLOOR = 1.0 / 3.0
LG_SCALE_CAP = 1.0

#: Ein Topologie-/Geometrie-Wert darf hoechstens 1 Woche fortgeschrieben
#: werden (ffill-Limit) — Lehre aus dem Sensor-Vorfall 2026 (DECISIONS.md).
STATE_FFILL_LIMIT_WEEKS = 1

# ---------------------------------------------------------------------------
# Faktor TS (Topologie-Schalter)
# ---------------------------------------------------------------------------
#: Trendregeln (Schwager 1996; Moskowitz et al. 2012):
TS_MA_FAST_WEEKS = 10  # schneller MA des Crossovers
TS_MA_SLOW_WEEKS = 40  # langsamer MA (10/40 = geglaettete Schwager-Variante)
TS_DONCHIAN_WEEKS = 20  # Kanal-Ausbruch
TS_MOM_WEEKS = 52  # Vorzeichen der 52-Wochen-Rendite

#: Carry-Rekonstruktion: Renditeaenderung aus der Future-Rendite,
#: dy ≈ -r / CTD_DURATION * 100. 9.5 = modifizierte Duration des
#: Cheapest-to-Deliver des Euro-Bund-Future (Eurex-Kontraktspezifikation,
#: historischer Mittelwert; PARAMETERS.md #ctd).
CTD_DURATION_YEARS = 9.5

#: Tagesbewegungen |dy| > 0.25 pp sind Roll-/Benchmarkwechsel-Artefakte des
#: verketteten Kontrakts und werden genullt (Paper §4).
CARRY_TRIM_PP = 0.25

# ---------------------------------------------------------------------------
# Faktor REV (Gegenbewegung)
# ---------------------------------------------------------------------------
#: Fade-Horizont: 4 Wochen (kurzfristiges Ueberschiessen; Paper §3.4).
REV_WINDOW_WEEKS = 4

# ---------------------------------------------------------------------------
# Faktor FUEL (Makro-Brennstoffe)
# ---------------------------------------------------------------------------
#: Momentum-/Aenderungsfenster der Brennstoff-Beine: 65 Handelstage
#: (= 13 Wochen; Horizont der Richtungsregressionen im Paper, Tab. 5).
FUEL_WINDOW_DAYS = 65

# ---------------------------------------------------------------------------
# Faktor RV (Spread-Buecher)
# ---------------------------------------------------------------------------
RV_LEG_VOL_WEEKS = 52  # Vol-Neutralisierung je Bein (1 Woche verzoegert)
RV_TARGET_VOL = 0.05  # 5 % p.a. Zielvol je Buch
RV_VALUE_WINDOW_WEEKS = 26  # Value: Fade der 26-Wochen-Spread-Aenderung
RV_COST_BP = 2.0  # 2 Beine -> 2 bp je Einheit Umschichtung
RV_YIELD_CLIP = 0.03  # Rendite-Proxy-Beine: +-3 %/Woche (Benchmarkwechsel)

# ---------------------------------------------------------------------------
# Score und Umsetzung
# ---------------------------------------------------------------------------
#: Fuenf gleichgewichtete Faktoren; RV traegt konstruktionsbedingt 0 zur
#: Netto-Duration bei, es wird BEWUSST trotzdem durch 5 geteilt
#: (Demuts-Abschlag; Entscheidung dokumentiert in DECISIONS.md #div5).
N_SLEEVES = 5

#: FIRE-Bremse: Im Brandfall wird NUR der Long-Faktor LG um 25 % gekuerzt.
#: Ergebnis robust fuer 25–40 %; als 6. Richtungsfaktor kostet die Topologie
#: dagegen Sharpe (Paper §5.5) — sie gehoert auf die Risikoseite.
FIRE_BRAKE = 0.25

#: Score-Klip und Mandat: Score in [-1, +1], Position = Score * 20 Jahre.
SCORE_CLIP = 1.0
MANDATE_YEARS = 20.0

#: Transaktionskosten Bund-Future: 1 bp je Einheit Positionsaenderung
#: (einer der liquidesten Kontrakte der Welt; Robustheit bis 5 bp, Paper §5.6).
COST_BP = 1.0

# ---------------------------------------------------------------------------
# Daten-Bereinigung
# ---------------------------------------------------------------------------
#: Anleihe-Knoten: Tages-Renditeaenderungen werden auf +-0.30 pp geklippt
#: (Benchmark-Wechsel der generischen Renditereihen).
BOND_DIFF_CLIP_PP = 0.30

#: FX-Luecken: maximal 3 Tage ffill — laengere Luecken sollen sichtbar
#: fehlen statt kuenstliche Null-Renditen zu erzeugen (Sensor-Lehre).
FX_FFILL_LIMIT_DAYS = 3

#: Splice der FX-Quellen: Mindestueberlappung fuer den Skalenfaktor.
FX_SPLICE_MIN_OVERLAP_DAYS = 5

# ---------------------------------------------------------------------------
# Benchmark / Reporting
# ---------------------------------------------------------------------------
#: Benchmark BERP10 (Euro-Govt 7–10J, Total Return) wird um die taegliche
#: Geldmarktverzinsung bereinigt (Excess Return vs. €STR), damit der
#: Vergleich mit dem unfinanzierten Future-Buch fair ist.
BENCHMARK_TICKER = "BERP10 Index"
FUNDING_TICKER = "ESTRON Index"

#: Schwellen der Score-Beschriftung im Wochenreport (nur Kommunikation).
LABEL_LONG = 0.10
LABEL_SHORT = -0.10

# ---------------------------------------------------------------------------
# Monitoring (Sensor-Watchdog)
# ---------------------------------------------------------------------------
#: Alarm, wenn eine Zustandsgroesse laenger als 6 Wochen monoton laeuft.
#: Herleitung: Im Sensor-Vorfall 2026 driftete die eingefrorene Dichte-Serie
#: 20 Wochen monoton (+0.02/Woche); in den lebendigen Jahren 2008–2025 waren
#: Monotonie-Laeufe > 6 Wochen selten (DECISIONS.md #watchdog).
WATCHDOG_MAX_MONOTONE_WEEKS = 6
WATCHDOG_TOL = 1e-6
