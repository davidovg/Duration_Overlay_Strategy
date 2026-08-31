# Duration Overlay — Systematische Duration-Steuerung im Euro-Bund-Future

Fünf-Faktoren-Programm (PF-5 / PF-5F) für ein ±20-Jahre-Duration-Mandat:
Topologie und Geometrie des Marktsystems steuern das **Risiko**, Nicht-Preis-Variablen
(„Brennstoffe") und Trendregeln die **Richtung**. Wochenfrequenz, eine Woche
Ausführungsverzögerung, nach Kosten. Methodik: `paper/main.tex` (Kern-Paper, mit
`refs.bib`); Sharpe 0,66 (t = 3,13) seit 2007, publizierte Zahlen im Paper.

## Repository-Struktur

```
├── README.md               ← diese Datei
├── PARAMETERS.md           ← jeder Parameter mit fachlicher Herleitung/Quelle
├── DECISIONS.md            ← Entwicklungshistorie & Designentscheidungen
├── requirements.txt
├── paper/                  ← Kern-Paper (LaTeX) + Literatur (BibTeX)
├── src/
│   ├── params.py           ← ZENTRALE Parameterdefinition (einzige Quelle)
│   ├── signals.py          ← Kern-Pipeline: Daten → Topologie/Geometrie → Faktoren → Score
│   ├── rv.py               ← Faktor RV (7 Spread-Bücher)
│   ├── backtest.py         ← Ausführungslogik, Kennzahlen, Splice-Serie
│   ├── watchdog.py         ← Sensor-Überwachung (monotone Drift)
│   ├── charts.py           ← Chart-Satz (CI) für Dashboard/Deck/Reports
│   ├── weekly_report.py    ← Montags-Report (PNG + Mailtext)
│   ├── dashboard.py        ← offline-fähiges HTML-Dashboard
│   └── feuer_video.py      ← Netzwerk-Animation 2021/22 (MP4/GIF)
├── tools/                  ← Daten-Downloader (Bloomberg-Terminal, Refinitiv Workspace)
├── deck/                   ← Präsentations-Builder (pptxgenjs, Node)
├── notebook/               ← Schritt-für-Schritt-Referenz (ausgeführtes Jupyter-Notebook)
├── data/                   ← Marktdaten (NICHT im Repo — siehe unten) + archiv/
├── reference_output/       ← Referenz-Stand der Signale per 28.08.2026
└── output/                 ← erzeugte Artefakte (gitignored)
```

## Daten (nicht im Repository — Lizenzgründe)

Vor dem ersten Lauf nach `data/` legen:

| Datei | Quelle | Erzeugung |
|---|---|---|
| `bbg_daily_v2.csv` | Bloomberg | `tools/download_bloomberg.py` am Terminal (Desktop-API) |
| `duration_futures.csv`, `govt_curves.csv` | Bloomberg | Themen-Splits desselben Abzugs |
| `fx_daily_raw.csv` | Fed H.10 (öffentlich) | GitHub-Mirror `datasets/exchange-rates`, `data/daily.csv` |
| `rft_daily_all.csv` (optional) | Refinitiv Workspace | `tools/download_refinitiv.py` — FX-Brücke für die H.10-Publikationslücke |
| `BERP10.xlsx` | Bloomberg | Benchmark-Index (Date/Close) |

`data/archiv/dashboard_v4_alte_serie.html` liegt im Repo: forensisches Archiv des
Sensor-Vorfalls (alte Dichte-Serie, Jahres-Netzwerk-Snapshots) — Quelle für Feuer-Karte,
Sensor-Chart und Splice-Serie.

## Wochenlauf (Montag, mit Freitagsdaten)

```bash
pip install -r requirements.txt
python src/signals.py        # Faktoren + Score → output/recovery_signals.csv (+ Watchdog)
python src/backtest.py       # Kennzahlen der kanonischen Splice-Serie
python src/weekly_report.py  # Wochenreport-PNG + Mailtext
python src/charts.py         # Chart-Satz (bei Bedarf)
python src/dashboard.py      # Dashboard-HTML (bei Bedarf)
node deck/build_deck_stiftung.js   # Präsentation (bei Bedarf)
```

Aktueller Referenz-Stand (Freitagsschluss 21.08.2026): PF-5F = −0,105 → −2,1 Jahre
(LG +0,58 · TS −1,00 · REV +0,25 · FUEL −0,54 · FIRE aus). Reproduzierbar über
`reference_output/recovery_signals.csv`.


## Bedienoberfläche

**Grafisch (Streamlit):**
```bash
streamlit run app.py
```
Seitenleiste: Dateien hochladen → „Dateien übernehmen". Reiter *Signal* → „Signal rechnen",
Reiter *Wochenreport* → „Report erzeugen". Die App enthält keine eigene Modelllogik — sie ruft
ausschließlich `src/signals.py`, `src/weekly_report.py`, `src/backtest.py` auf.

**Ein Befehl (ohne Browser):**
```bash
python run_weekly.py --bbg pfad/zu/bbg_daily_v2.csv --fx pfad/zu/daily.csv
```

## Wo was dokumentiert ist

* **Jede Konstante**: `src/params.py` (Code) + `PARAMETERS.md` (Herleitung, Quellen,
  Robustheitsbereiche) — inklusive der im Review angefragten Anzeige-Formel `rad = …`.
* **Jede Formel mit Zwischenschritten und Plots**: `notebook/…ipynb` (ausgeführt, 46 Zellen).
* **Warum es so gebaut ist (inkl. verworfener Alternativen)**: `DECISIONS.md`.
* **Wissenschaftliche Grundlage**: `paper/main.tex` + `paper/refs.bib` (30 Quellen).

## Konventionen

PEP8 (black, Zeilenlänge 100), deutsche Docstrings (Team-Konvention), keine
Modellkonstante außerhalb von `params.py`. Anzeige-/Pixel-Konstanten leben bewusst beim
jeweiligen Chart und sind dort kommentiert (Abgrenzung siehe `PARAMETERS.md`, letzter Abschnitt).
