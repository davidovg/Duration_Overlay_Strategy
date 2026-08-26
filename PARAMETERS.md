# Parameter-Referenz — Duration Overlay (PF-5 / PF-5F)

Jeder Modellparameter ist in `src/params.py` **einmalig** definiert. Diese Datei liefert
die fachliche Herleitung und die Quelle. Konvention: *kein* Zahlenwert erscheint im Code,
der nicht hier hergeleitet ist. Paper-Verweise beziehen sich auf `paper/main.tex`,
Literatur auf `paper/refs.bib`.

## Zeitraster & Ausführung

| Parameter | Wert | Herleitung / Quelle |
|---|---|---|
| `WEEKLY_RULE` | `W-FRI` | Wochensignale auf Freitagsschluss; Reporting montags. Paper §3.3. |
| `EXECUTION_LAG_WEEKS` | 1 | Ausführungsverzögerung gegen Look-Ahead: Freitagssignal wird erst in der Folgewoche verdient. Paper §3.3. |
| `EVAL_START` | 2007-01-01 | Datenbeginn 2004 + 3 Jahre Burn-in der rollierenden Fenster. Paper §4. |

## z-Score (alle Signale)

| Parameter | Wert | Herleitung |
|---|---|---|
| `ZSCORE_WINDOW_WEEKS` | 156 (3 Jahre) | Überspannt einen Zins-Zyklus, erfasst Regimewechsel; einheitlich für **alle** Signale, keine signalspezifische Feinjustierung (Overfitting-Schutz). Paper §3.3; Robustheit §5.6. |
| `ZSCORE_MIN_PERIODS` | 52 | window // 3: erst nach einem Jahr Historie wird normiert. |

Begrenzte Signale laufen durch `tanh(z)` → (−1, +1).

## Topologie

| Parameter | Wert | Herleitung |
|---|---|---|
| `CORR_WINDOW_DAYS` | 126 | ~½ Jahr: Standardfenster der Netzwerk-Literatur (Konstantinov/Sadeghi 2025); Kompromiss Rauschen vs. Reaktionszeit. |
| `EDGE_THRESHOLD` | 0.30 | Bei n = 126 ist \|ρ\| ≥ 0,3 zufällig selten (p < 0,1 %). Robustheit 0,2–0,4 getestet (Paper §5.6: Vol-Prognose-t 2,46–3,47). |
| `EDGE_THRESHOLD_DISPLAY` | 0.50 | **Nur Illustration** (Feuer-Video): zeigt ausschließlich starke Kanten. Geht nie in Signale ein. |
| `MIN_VALID_DAYS` | 60 | Wochen mit Datenlücken > 50 % je Knoten werden übersprungen statt gerechnet. |
| `KAPPA_CRITICAL` | 2 | Molloy-Reed-Kriterium: κ = ⟨k²⟩/⟨k⟩ > 2 ⇒ Riesencluster / Ausbreitung möglich (Barabási 2016, Kap. 8). Theoriewert, nicht gefittet. |
| `KAPPA_DRY` / `KAPPA_VERY_DRY` | 8 / 10 | **Nur Kommunikation** (Feuer-Karte): Terzile der beobachteten Jahres-κ 2007–2026 (Spanne 5,3–15,4). Kein Signal-Input. |
| `FIRE_S_MIN_PERIODS` | 52 | FIRE = κ > 2 **und** S > expandierender Median (min. 1 Jahr). Expanding statt rolling, damit die Referenz im Stress nicht mitwandert. Paper §5.5. |

## Geometrie (Gravitationsradius)

| Parameter | Wert | Herleitung |
|---|---|---|
| `GR_WINDOW_DAYS` | 63 | ~1 Quartal für realisierte Vol/Korrelation; wie Konstantinov/Fabozzi (2022). |
| `GR_CENTROID_FACTOR` | 1/3 | **Kein freier Parameter:** „the gravity point divides m in a relation 2:1" (K/F 2022, §2.3, S. 132; Fig. 4) — Schwerpunktabstand vom Scheitel = 2m/3, mit klassischer Median-Formel ⇒ Faktor ⅓. |
| Formel | R = ⅓·√(σᵢ² + σⱼ² + 2ρσᵢσⱼ) | **Geschlossene Form der K/F-Konstruktion:** Kosinussatz (K/F Gl. 2–3, S. 129) in die Median-Formel m = ½√(2σᵢ²+2σⱼ²−σᵢⱼ²) eingesetzt, mal ⅔. Das Kosinussatz-Minus wird dabei zum Plus: Radius steigt mit Vol **und** Gleichlauf — Stress-Signatur. **Deklarierte Vereinfachung** gegenüber K/F Gl. (11) (S. 133: G_fx = sin α·2m/3): die Winkelprojektion sin α (für die Guldin-Pappus-Rotationsfläche) entfällt, verwendet wird der reine Scheitel-Schwerpunkt-Abstand; vgl. K/F Fußnote 6 („other, simpler solutions … might exist"). Portfolio-Aggregation: gleichgewichtetes Mittel aller Paare (K/F Gl. 12, S. 135, mit w=1/n). |

## Faktor LG

| Parameter | Wert | Herleitung |
|---|---|---|
| Skala | 1/(1+max(z,0)) | Nur überdurchschnittliches Risiko drückt; nie Hebel > 1. Paper Gl. (5). |
| `LG_SCALE_FLOOR` | 1/3 | LG nie 0/short: die Short-Seite liegt bewusst bei TS/REV/FUEL. Robustheit 0,25–0,5: Sharpe 0,17–0,18 (Paper §5.6). |
| Kombination | √(s_GR · s_Dichte) | Geometrisches Mittel: beide Messer müssen „ruhig" sagen. |
| `STATE_FFILL_LIMIT_WEEKS` | 1 | Zustandsgrößen max. 1 Woche fortschreiben — Lehre aus dem Sensor-Vorfall (DECISIONS.md #sensor). |

## Faktor TS

| Parameter | Wert | Herleitung |
|---|---|---|
| MA 10/40 Wochen | | Geglättetes Crossover nach Schwager (1996) — filtert Whipsaws (rohe Preis-vs-MA-Regel: Sharpe −0,19; Crossover +0,09; Paper §5.3). |
| Donchian 20 Wochen | | Klassischer Kanal-Ausbruch (Schwager 1996). |
| Momentum 52 Wochen | | Zeitreihen-Momentum (Moskowitz/Ooi/Pedersen 2012). |
| `CTD_DURATION_YEARS` | 9,5 | Modifizierte Duration des Cheapest-to-Deliver des Euro-Bund-Future (Eurex-Kontraktspezifikation: 8,5–10,5j Restlaufzeit; historischer Mittelwert). Verwendet für dy ≈ −r/9,5·100 und den Mandats-Hebel 20/9,5. <a id="ctd"></a> |
| `CARRY_TRIM_PP` | 0,25 | Tages-\|dy\| > 25 bp im verketteten Kontrakt sind Roll-/Benchmark-Artefakte (Paper §4). |
| Schalter | z_Dichte > 0 | Dicht = systemisch gekoppelt = Trend-Regime; locker = Range → ½ CARRY + ½ REV. Operationalisiert Schwagers Regime-Problem per Topologie (Paper §5.7). |

## Faktor REV

| `REV_WINDOW_WEEKS` | 4 | Kurzfrist-Überschießen des Bund; REV = −tanh(z₁₅₆(4W-Rendite)). Paper §3.4. |
|---|---|---|

## Faktor FUEL

| Parameter | Wert | Herleitung |
|---|---|---|
| `FUEL_WINDOW_DAYS` | 65 (=13 Wochen) | Horizont, auf dem die Beine in den Richtungsregressionen signifikant sind (Paper Tab. 5). |
| Beine | CESI-EUR; CL1/HG1/W1; FWISEU55+USGGBE10; EESWE1 | Nicht-Preis-Variablen mit dokumentierter Richtungs-Prognosekraft (bis −74 bp/σ auf 26 W, t = −2,2). Rohstoff-Basket = CRB-Proxy (Öl, Kupfer, Weizen). |
| Vorzeichen | − Mittel | Heißer Brennstoff ⇒ steigende Renditen ⇒ short. |

## Faktor RV

| Parameter | Wert | Herleitung |
|---|---|---|
| `RV_LEG_VOL_WEEKS` | 52 | Vol-Neutralisierung je Bein, um 1 W verzögert (kein Look-Ahead) → Netto-Duration ≈ 0. |
| `RV_TARGET_VOL` | 5 % p.a. | Vergleichbarkeit der 7 Bücher untereinander. |
| `RV_VALUE_WINDOW_WEEKS` | 26 | Value = Fade der 26-W-Spread-Änderung; Momentum auf Spreads wurde vorab getestet und **verworfen** (Paper §5.4, „honest failure"). |
| `RV_COST_BP` | 2 | Zwei Beine à 1 bp. |
| `RV_YIELD_CLIP` | ±3 %/W | Benchmark-Wechsel in Rendite-Proxy-Beinen. |

## Score & Umsetzung

| Parameter | Wert | Herleitung |
|---|---|---|
| `N_SLEEVES` | 5 | Gleichgewichtung; RV stimmt mit 0 (Enthaltung), es wird **bewusst** trotzdem durch 5 geteilt (DECISIONS.md #div5). |
| `FIRE_BRAKE` | 0,25 | Bremse **nur auf LG**; robust 25–40 % (Sharpe unverändert 0,66). Als 6. Richtungsfaktor: Sharpe fällt auf 0,45–0,57 (Paper §5.5) — Topologie gehört auf die Risikoseite. |
| `SCORE_CLIP` / `MANDATE_YEARS` | ±1 / 20 | Mandatsdefinition: Score × 20 Jahre = Duration-Position. |
| `COST_BP` | 1 | Bund-Future-Transaktionskosten; robust bis 5 bp (Paper §5.6). |

## Daten-Bereinigung

| Parameter | Wert | Herleitung |
|---|---|---|
| `BOND_DIFF_CLIP_PP` | ±0,30 | Benchmark-Wechsel-Sprünge der generischen Renditereihen. |
| `FX_FFILL_LIMIT_DAYS` | 3 | Lücken > 3 Tage sollen sichtbar fehlen statt Null-Renditen zu erzeugen (Sensor-Lehre). |
| `FX_SPLICE_MIN_OVERLAP_DAYS` | 5 | Mindestüberlappung für den Median-Skalenfaktor beim Quellen-Splice. |

## Monitoring

| Parameter | Wert | Herleitung <a id="watchdog"></a> |
|---|---|---|
| `WATCHDOG_MAX_MONOTONE_WEEKS` | 6 | Die eingefrorene Dichte-Serie lief 20 Wochen exakt monoton (+0,02/W); in lebendigen Jahren 2008–2025 waren Läufe > 6 Wochen selten. Alarm = Prüfauftrag, kein Auto-Stopp (echte Regimewechsel können lange Läufe erzeugen, z. B. κ im Frühjahr 2026: 11 Wochen). |

## Reporting / Anzeige-Konstanten

| Parameter | Wert | Herleitung |
|---|---|---|
| Benchmark | BERP10 − €STR/252 | BERP10 ist ein Total-Return-Index, das Future-Buch unfinanziert → Excess-Return-Vergleich. |
| `LABEL_LONG/SHORT` | ±0,10 | Beschriftungsschwellen LONG/NEUTRAL/SHORT im Report — reine Kommunikation. |

### Das im Review genannte Beispiel: `rad = sqrt(60 + 750*n["eig"]) / 2 / 150`

Diese Zeile stammt aus dem **Dashboard-JavaScript** (Feuer-Karten-Zeichnung) und ist eine
reine **Pixel-Darstellungsformel, kein Modellbestandteil**: `n["eig"]` ist die
Eigenvektor-Zentralität des Knotens (0–1); `60` ist die Mindest-Markerfläche in px²
(damit periphere Knoten sichtbar bleiben), `750` die Spreizung der Fläche über den
Zentralitätsbereich, `sqrt(...)/2` macht aus der Fläche einen Radius, `/150` normiert auf
die Canvas-Koordinaten (Einheitsquadrat bei 150 px Referenzbreite). Im Python-Pendant
(`src/charts.py`) steht dieselbe Idee lesbar als `s = 26 + 70 * node["e"]`
(matplotlib-Markerfläche). Solche Anzeige-Konstanten sind bewusst NICHT in `params.py` —
dort stehen ausschließlich Modellparameter; Darstellungskonstanten leben beim jeweiligen
Chart und sind dort kommentiert.


## Primärquellen & Beschaffung

* **Konstantinov/Fabozzi (2022)** — Gravitationsradius: Springer, DOI 10.1007/s10614-021-10140-7
  (Bibliothek/Abo). Die implementierte Formel ist elementargeometrisch selbst herleitbar
  (Kosinussatz + Dreiecks-Schwerpunkt; Herleitung in paper/main.tex §3.1 und im Notebook §7) —
  unsere Implementierung ist eine deklarierte Variante (eurobasiert, realisierte 63-Tage-Vols,
  8 Kreuze/28 Paare) des dortigen Rezepts (dollarbasiert, implizite Vols).
* **Barabási (2016), Network Science** — Perkolation/Molloy-Reed (Kap. „Network Robustness"):
  vollständig frei unter networksciencebook.com. Originalquelle des κ-Kriteriums:
  **Molloy/Reed (1995)**, Random Structures & Algorithms 6, 161–180 (in refs.bib ergänzt).
* Freie Bezugswege aller übrigen Quellen: siehe Literatur-Download-Liste im Team-Laufwerk
  (arXiv-Preprints, Autoren-Seiten, SSRN; Paywall-Titel via DOI über den Bibliothekszugang).
