# -*- coding: utf-8 -*-
"""Duration Overlay — Bedienoberflaeche (Streamlit).

Drei Schritte, jeweils ein Knopf:

1. **Daten laden** — Bloomberg-Wochenabzug (+ optional FX/Refinitiv) hochladen
   oder die Dateien aus ``data/`` verwenden; Abdeckung pruefen.
2. **Signal rechnen** — die Kern-Pipeline (``src/signals.py``) laufen lassen:
   Faktoren, Score, Watchdog.
3. **Report erzeugen** — Wochenreport-PNG und Mailtext (``src/weekly_report.py``).

Dazu Reiter fuer Backtest und Parameter. Es wird ausschliesslich der
Review-Code aus ``src/`` aufgerufen — die App enthaelt keine eigene Modelllogik.

Start::

    pip install -r requirements.txt
    streamlit run app.py
"""

from __future__ import annotations

import io
import os
import subprocess
import sys

import pandas as pd
import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "src")
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "output")
sys.path.insert(0, SRC)

import params as P  # noqa: E402

os.makedirs(DATA, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

st.set_page_config(page_title="Duration Overlay", page_icon="📈", layout="wide")

PETROL, TAN, TEAL, RUST = "#002E3C", "#AF9673", "#3A7E8A", "#9B5C2F"
st.markdown(
    f"""
    <style>
      .score-card {{ background:{PETROL}; color:white; padding:22px 28px; border-radius:6px; }}
      .score-big {{ font-size:56px; font-weight:700; line-height:1; }}
      .score-sub {{ color:{TAN}; font-size:18px; font-weight:600; margin-top:6px; }}
      .score-mut {{ color:#c9d4d8; font-size:13px; margin-top:8px; }}
    </style>
    """,
    unsafe_allow_html=True,
)

#: Erwartete Dateien in data/ und ihre Rolle (fuer die Abdeckungs-Tabelle).
REQUIRED_FILES = {
    "bbg_daily_v2.csv": "Bloomberg-Masterdatei (Pflicht)",
    "fx_daily_raw.csv": "Fed H.10 Kreuzkurse (Pflicht)",
    "duration_futures.csv": "Futures fuer RV-Buecher (optional)",
    "govt_curves.csv": "Renditekurven fuer RV-Buecher (optional)",
    "rft_daily_all.csv": "Refinitiv-FX-Bruecke (optional)",
    "BERP10.xlsx": "Benchmark, falls nicht im Abzug (optional)",
}

REQUIRED_COLUMNS = [
    "RX1 Comdty",
    "GTDEM2Y Govt",
    "GTDEM10Y Govt",
    "GTDEM30Y Govt",
    "USGG10YR Index",
    "GTITL10Y Govt",
    "GTFRF10Y Govt",
    "GTESP10Y Govt",
    "SPX Index",
    "DAX Index",
    "SX5E Index",
    "VIX Index",
    "V2X Index",
    "EUR003M Index",
    "ESTRON Index",
    "CESIEUR Index",
    "CL1 Comdty",
    "HG1 Comdty",
    "W 1 Comdty",
    "FWISEU55 Index",
    "USGGBE10 Index",
    "EESWE1 Curncy",
]


def run_script(name: str) -> tuple[int, str]:
    """Ein src-Skript als Subprozess ausfuehren; (Returncode, Ausgabe) zurueckgeben."""
    proc = subprocess.run(
        [sys.executable, os.path.join(SRC, name)],
        capture_output=True,
        text=True,
        cwd=SRC,
    )
    text = proc.stdout + ("\n" + proc.stderr if proc.returncode else "")
    return proc.returncode, "\n".join(
        line for line in text.splitlines() if "Warning" not in line and "result = " not in line
    )


def data_status() -> pd.DataFrame:
    """Abdeckungs-Tabelle der Dateien in data/."""
    rows = []
    for fname, role in REQUIRED_FILES.items():
        path = os.path.join(DATA, fname)
        if os.path.exists(path):
            try:
                if fname.endswith(".xlsx"):
                    frame = pd.read_excel(path)
                    last = pd.to_datetime(frame.iloc[:, 0]).max().date()
                elif fname == "fx_daily_raw.csv":
                    last = pd.to_datetime(pd.read_csv(path)["Date"]).max().date()
                else:
                    last = pd.read_csv(path, index_col=0, parse_dates=True).index.max().date()
                rows.append(
                    {"Datei": fname, "Rolle": role, "Status": "vorhanden", "letzter Tag": str(last)}
                )
            except Exception as exc:  # defekte Datei sichtbar machen
                rows.append(
                    {"Datei": fname, "Rolle": role, "Status": f"FEHLER: {exc}", "letzter Tag": ""}
                )
        else:
            rows.append({"Datei": fname, "Rolle": role, "Status": "fehlt", "letzter Tag": ""})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Seitenleiste: Daten laden
# ---------------------------------------------------------------------------
st.sidebar.markdown("## 1 · Daten laden")
st.sidebar.caption(
    "Hochgeladene Dateien werden nach `data/` geschrieben und ersetzen dort die Vorversion."
)
uploads = {
    "bbg_daily_v2.csv": st.sidebar.file_uploader(
        "Bloomberg-Wochenabzug (bbg_daily_v2.csv)", type="csv"
    ),
    "fx_daily_raw.csv": st.sidebar.file_uploader("Fed H.10 FX (fx_daily_raw.csv)", type="csv"),
    "duration_futures.csv": st.sidebar.file_uploader(
        "duration_futures.csv (RV, optional)", type="csv"
    ),
    "govt_curves.csv": st.sidebar.file_uploader("govt_curves.csv (RV, optional)", type="csv"),
    "rft_daily_all.csv": st.sidebar.file_uploader("Refinitiv-FX-Bruecke (optional)", type="csv"),
}
if st.sidebar.button("Dateien uebernehmen", type="primary"):
    written = []
    for fname, upload in uploads.items():
        if upload is not None:
            with open(os.path.join(DATA, fname), "wb") as handle:
                handle.write(upload.getbuffer())
            written.append(fname)
    st.sidebar.success(f"Uebernommen: {', '.join(written) if written else 'nichts ausgewaehlt'}")

st.sidebar.markdown("---")
st.sidebar.markdown(
    f"**Modell-Stand:** PF-5F · Mandat ±{P.MANDATE_YEARS:.0f}J · z-Fenster {P.ZSCORE_WINDOW_WEEKS}W · "
    f"Netz |ρ| ≥ {P.EDGE_THRESHOLD} / {P.CORR_WINDOW_DAYS}d"
)

# ---------------------------------------------------------------------------
# Hauptbereich
# ---------------------------------------------------------------------------
st.title("Duration Overlay — Signal-Rechner")
st.caption("Review-Oberflaeche: ruft ausschliesslich die Module aus `src/` auf.")

tab_data, tab_signal, tab_report, tab_bt, tab_params = st.tabs(
    ["Daten", "Signal", "Wochenreport", "Backtest", "Parameter"]
)

with tab_data:
    st.subheader("Datenabdeckung")
    st.table(data_status())
    bbg_path = os.path.join(DATA, "bbg_daily_v2.csv")
    if os.path.exists(bbg_path):
        bbg = pd.read_csv(bbg_path, index_col=0, parse_dates=True, nrows=5)
        missing = [c for c in REQUIRED_COLUMNS if c not in bbg.columns]
        if missing:
            st.error(f"Im Bloomberg-Abzug fehlen Spalten: {missing}")
        else:
            st.success(f"Alle {len(REQUIRED_COLUMNS)} Modell-Spalten im Bloomberg-Abzug vorhanden.")
    st.info(
        "H.10-FX erscheint mit ~1 Woche Verzug; die Pipeline schreibt Radius/Dichte hoechstens "
        f"{P.STATE_FFILL_LIMIT_WEEKS} Woche fort (Sensor-Lehre, DECISIONS.md)."
    )

with tab_signal:
    st.subheader("2 · Signal rechnen")
    if st.button("Signal rechnen (src/signals.py)", type="primary"):
        with st.spinner("Topologie, Geometrie, Faktoren … (ca. 1–3 Minuten)"):
            code, log = run_script("signals.py")
        st.code(log, language="text")
        if code != 0:
            st.error("Pipeline abgebrochen — Ausgabe oben pruefen.")
    sig_path = os.path.join(OUT, "recovery_signals.csv")
    if os.path.exists(sig_path):
        signals = pd.read_csv(sig_path, index_col=0, parse_dates=True)
        signals = signals[signals["NETF"].notna()]
        last, prev = signals.iloc[-1], signals.iloc[-2]
        date = signals.index[-1].date()
        score = last["NETF"]
        label = (
            "LONG" if score > P.LABEL_LONG else ("SHORT" if score < P.LABEL_SHORT else "NEUTRAL")
        )
        st.markdown(
            f"""<div class="score-card">
              <div class="score-big">{score:+.2f}</div>
              <div class="score-sub">= {score * P.MANDATE_YEARS:+.1f} Jahre Duration · {label}</div>
              <div class="score-mut">PF-5F per Freitagsschluss {date} · Vorwoche {prev['NETF']:+.2f} ·
              FIRE {'AN' if last['FIRE'] else 'aus'} · Dichte-z {last['z_den']:+.2f}
              ({'TREND-Modus' if last['z_den'] > 0 else 'CARRY/REV-Modus'})</div>
            </div>""",
            unsafe_allow_html=True,
        )
        st.markdown("&nbsp;")
        table = pd.DataFrame(
            {
                "Faktor": [
                    "LG strukturell long",
                    "TS Topologie-Schalter",
                    "REV Gegenbewegung",
                    "FUEL Makro-Richtung",
                    "RV Spread-Buecher",
                ],
                "Signal": [last["LG"], last["TS"], last["REV"], last["FUEL"], 0.0],
                "Δ Woche": [
                    last["LG"] - prev["LG"],
                    last["TS"] - prev["TS"],
                    last["REV"] - prev["REV"],
                    last["FUEL"] - prev["FUEL"],
                    0.0,
                ],
            }
        )
        st.dataframe(
            table.style.format({"Signal": "{:+.3f}", "Δ Woche": "{:+.3f}"}),
            use_container_width=True,
            hide_index=True,
        )
        st.markdown(
            f"**Rechnung:** [ {last['LG']:+.3f} × (1 − {P.FIRE_BRAKE}×{last['FIRE']:.0f}) + ({last['TS']:+.3f}) "
            f"+ ({last['REV']:+.3f}) + ({last['FUEL']:+.3f}) + 0 ] / {P.N_SLEEVES} = **{score:+.3f}**"
        )
        st.line_chart(signals.loc["2026-01-01":, ["LG", "TS", "REV", "FUEL", "NETF"]])
    else:
        st.info("Noch kein Signal gerechnet.")

with tab_report:
    st.subheader("3 · Wochenreport")
    if st.button("Report erzeugen (src/weekly_report.py)", type="primary"):
        with st.spinner("Report wird gezeichnet …"):
            code, log = run_script("weekly_report.py")
        st.code(log, language="text")
    png = os.path.join(OUT, "wochenreport.png")
    mail = os.path.join(OUT, "wochenreport_mail.txt")
    if os.path.exists(png):
        st.image(png, use_container_width=True)
        with open(png, "rb") as handle:
            st.download_button("PNG herunterladen", handle, file_name="wochenreport.png")
    if os.path.exists(mail):
        st.text_area("Mailtext", open(mail, encoding="utf-8").read(), height=260)

with tab_bt:
    st.subheader("Backtest (kanonische Splice-Serie)")
    if st.button("Backtest rechnen (src/backtest.py)"):
        code, log = run_script("backtest.py")
        st.code(log, language="text")
    splice = os.path.join(OUT, "splice_backtest.csv")
    if os.path.exists(splice):
        frame = pd.read_csv(splice, index_col=0, parse_dates=True)
        if "pnl" in frame.columns:
            st.line_chart((100 * frame["pnl"].dropna().cumsum()).rename("kum. Rendite %"))
    st.caption(
        "Historie ≤ 2025 aus der validierten Originalrechnung, ab 2026 die neue Pipeline (DECISIONS.md #splice)."
    )

with tab_params:
    st.subheader("Modellparameter (src/params.py)")
    rows = [(k, v) for k, v in vars(P).items() if k.isupper() and not k.startswith("_")]
    st.dataframe(
        pd.DataFrame(rows, columns=["Parameter", "Wert"]), use_container_width=True, hide_index=True
    )
    st.caption("Herleitung und Quellen je Parameter: PARAMETERS.md")
