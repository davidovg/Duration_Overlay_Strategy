# -*- coding: utf-8 -*-
"""Baut das deutsche Live-Dashboard (Stiftungs-CI, eine Datei, offline-faehig).
Charts als eingebettete PNGs aus assets/ci/, Zahlen aus recovery_signals.csv."""

import base64
import os
import pandas as pd, numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = pd.read_csv(f"{BASE}/output/recovery_signals.csv", index_col=0, parse_dates=True)
S = S[S["NETF"].notna()]
idx = S.index[-1]
row, rowp = S.loc[idx], S.iloc[-2]
scoreF = row["NETF"]
mode = "TREND-Modus" if row["z_den"] > 0 else "CARRY/REV-Modus"
slabel = "LONG" if scoreF > 0.15 else ("SHORT" if scoreF < -0.15 else "NEUTRAL")


def b64(name):
    return base64.b64encode(open(f"{BASE}/assets/ci/{name}.png", "rb").read()).decode()


de = lambda x, n=2: f"{x:+.{n}f}".replace(".", ",")

IMGS = {
    k: b64(k)
    for k in [
        "hist_lg",
        "hist_ts",
        "hist_rev",
        "hist_fuel",
        "hist_net",
        "detail_2026",
        "fire_map",
        "backtest",
        "ytd",
        "radius",
        "radius_quintile",
        "sensor",
    ]
}

fdelta = lambda a, b: de(a - b)
tiles = [
    (
        "LG",
        "strukturell long",
        row["LG"],
        fdelta(row["LG"], rowp["LG"]),
        "Wie viel „Ruhe-Prämie“ wir uns leisten: kleiner Radius + lockeres Netz → mehr Long.",
    ),
    (
        "TS",
        "Topologie-Schalter",
        row["TS"],
        fdelta(row["TS"], rowp["TS"]),
        f"Netz ist dicht (z {de(row['z_den'],1)}) → Trendfolge aktiv; Bund-Trend zeigt nach unten.",
    ),
    (
        "REV",
        "Gegenbewegung",
        row["REV"],
        fdelta(row["REV"], rowp["REV"]),
        "Lehnt sich gegen die letzte 4-Wochen-Bewegung.",
    ),
    (
        "FUEL",
        "Makro-Richtung",
        row["FUEL"],
        fdelta(row["FUEL"], rowp["FUEL"]),
        "CESI, Rohstoffe, 5y5y-Inflation, Zinspfad — aktuell nahe null.",
    ),
    (
        "RV",
        "Spread-Bücher",
        0.0,
        "+0,00",
        "7 vol-neutrale Länder-Spreads; Netto-Duration konstruktionsbedingt 0.",
    ),
]

tile_html = ""
for code, name, val, dlt, txt in tiles:
    col = "#3A7E8A" if val > 0.05 else ("#9B5C2F" if val < -0.05 else "#5c6b70")
    tile_html += f"""
    <div class="tile">
      <div class="tile-head"><span class="tile-code">{code}</span><span class="tile-name">{name}</span></div>
      <div class="tile-val" style="color:{col}">{de(val)}</div>
      <div class="tile-delta">Δ Woche {dlt}</div>
      <div class="tile-txt">{txt}</div>
    </div>"""

html = f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Duration Overlay — Live-Dashboard</title>
<style>
  :root {{ --petrol:#002E3C; --tan:#AF9673; --teal:#3A7E8A; --rust:#9B5C2F; --sage:#93C1B4; --mut:#5c6b70; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family: Arial, "Helvetica Neue", sans-serif; background:#f4f2ee; color:#1c2b30; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:0 20px 60px; }}
  header {{ background:var(--petrol); color:#fff; padding:26px 0 22px; }}
  header .wrap {{ padding-bottom:0; }}
  .brand {{ display:flex; justify-content:space-between; align-items:baseline; }}
  .brand h1 {{ font-size:21px; letter-spacing:.5px; color:var(--tan); }}
  .brand .wordmark {{ font-size:13px; font-weight:bold; letter-spacing:2px; color:#fff; }}
  .sub {{ margin-top:6px; font-size:13px; color:#c9d4d8; }}
  .goldbar {{ height:4px; background:var(--tan); margin-top:18px; }}
  .live {{ background:#fff; border:1px solid #e3ded6; border-top:none; padding:24px 26px;
          display:flex; gap:34px; align-items:center; flex-wrap:wrap; }}
  .score {{ font-size:64px; font-weight:bold; color:var(--petrol); line-height:1; }}
  .score small {{ display:block; font-size:13px; font-weight:normal; color:var(--mut); margin-top:6px; }}
  .badge {{ display:inline-block; background:#eef1f0; color:var(--petrol); font-weight:bold;
           padding:6px 14px; border-radius:3px; font-size:15px; border-left:4px solid var(--tan); }}
  .live .facts {{ font-size:14px; color:#333; line-height:1.75; }}
  .tiles {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; margin-top:16px; }}
  .tile {{ background:#fff; border:1px solid #e3ded6; padding:14px 15px; }}
  .tile-code {{ font-weight:bold; color:var(--petrol); font-size:14px; }}
  .tile-name {{ font-size:11.5px; color:var(--mut); margin-left:6px; }}
  .tile-val {{ font-size:27px; font-weight:bold; margin:6px 0 1px; }}
  .tile-delta {{ font-size:11px; color:var(--mut); margin-bottom:7px; }}
  .tile-txt {{ font-size:11.5px; color:#4a5559; line-height:1.45; }}
  h2 {{ margin:38px 0 4px; font-size:16px; color:var(--petrol); border-bottom:2px solid var(--tan);
       display:inline-block; padding-bottom:3px; }}
  .note {{ font-size:12.5px; color:var(--mut); margin:6px 0 14px; max-width:860px; line-height:1.5; }}
  .chart {{ background:#fff; border:1px solid #e3ded6; padding:12px; margin-bottom:14px; }}
  .chart img {{ width:100%; height:auto; display:block; }}
  .grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
  @media (max-width:800px) {{ .grid2 {{ grid-template-columns:1fr; }} }}
  .alert {{ background:#fdf6ef; border:1px solid var(--tan); border-left:5px solid var(--tan);
           padding:14px 18px; font-size:13px; line-height:1.6; margin:14px 0; }}
  .steps {{ display:grid; grid-template-columns:repeat(5,1fr); gap:8px; margin:12px 0 6px; }}
  .step {{ background:#fff; border:1px solid #e3ded6; border-top:4px solid var(--teal); padding:12px; font-size:12px; line-height:1.45; }}
  .step b {{ color:var(--petrol); display:block; margin-bottom:5px; font-size:12.5px; }}
  @media (max-width:900px) {{ .steps {{ grid-template-columns:1fr 1fr; }} }}
  footer {{ margin-top:44px; font-size:11px; color:var(--mut); border-top:1px solid #ddd; padding-top:12px; line-height:1.6; }}
</style></head><body>

<header><div class="wrap">
  <div class="brand"><h1>DURATION OVERLAY — LIVE-DASHBOARD</h1><span class="wordmark">COMMERZBANK</span></div>
  <div class="sub">Montag, 17.08.2026 &nbsp;·&nbsp; Daten per Freitagsschluss 14.08.2026 &nbsp;·&nbsp; Mandat ±20 Jahre Duration, Euro-Bund-Future</div>
  <div class="goldbar"></div>
</div></header>

<div class="wrap">
  <div class="live">
    <div class="score">{de(scoreF)}<small>PF-5F, gehandeltes Signal</small></div>
    <div>
      <div class="badge">{de(scoreF*20,1)} Jahre Duration &nbsp;·&nbsp; {slabel}</div>
      <div class="facts" style="margin-top:10px">
        Vorwoche: {de(rowp['NETF'])} &nbsp;·&nbsp; Modus: {mode} (Dichte-z {de(row['z_den'],1)})<br>
        FIRE-Bremse: {"AKTIV" if row['FIRE'] else "aus"} &nbsp;·&nbsp; YTD: Strategie +0,5&thinsp;% vs. BERP10 (Excess) −1,2&thinsp;%
      </div>
    </div>
  </div>

  <div class="tiles">{tile_html}</div>

  <h2>Wie der Score entsteht — 5 Schritte</h2>
  <div class="steps">
    <div class="step"><b>1 · Radius messen</b>Gravitationsradius der 8 EUR-Kreuzkurse: Wie weit schwingen die Währungen auseinander?</div>
    <div class="step"><b>2 · Wald bauen</b>Korrelationsnetz aus 23 Märkten (|ρ| ≥ 0,3, 126 Tage): Dichte, Grad-Kennzahl κ, Riesencluster S.</div>
    <div class="step"><b>3 · Faktoren rechnen</b>LG, TS, REV, FUEL, RV — jeder Faktor liefert eine Zahl zwischen −1 und +1.</div>
    <div class="step"><b>4 · Mitteln &amp; bremsen</b>Score = Durchschnitt der 5 Faktoren; FIRE-Bremse kürzt LG um 25&thinsp;% bei Ansteckungsgefahr.</div>
    <div class="step"><b>5 · Umsetzen</b>Score × 20 Jahre = Duration-Position im Bund-Future. Ausführung eine Woche später, nach Kosten.</div>
  </div>

  <div class="alert"><b>Hinweis zur Datenkorrektur (August 2026):</b>
  Eine Eingangsserie der Netzwerk-Rechnung (Netz-Dichte) ist Ende Dezember 2025 eingefroren
  und lief unbemerkt als Drift weiter. Im August 2026 entdeckt und behoben. Betroffen ist nur
  die Regime-Klassifikation 2026 (korrekt: dichtes Netz → TREND-Modus seit April);
  Historie bis 2025 und Backtest sind unverändert gültig.</div>
  <div class="chart"><img src="data:image/png;base64,{IMGS['sensor']}" alt="Sensor-Korrektur"></div>

  <h2>2026 im Detail</h2>
  <p class="note">Oben die Netto-Duration des Buchs, unten die korrigierte Netz-Dichte. Seit April ist das Netz dicht:
  Der Topologie-Schalter folgt dem (fallenden) Bund-Trend, das Buch ist flach bis leicht short.</p>
  <div class="chart"><img src="data:image/png;base64,{IMGS['detail_2026']}" alt="2026 Detail"></div>

  <h2>Performance</h2>
  <p class="note">Links das laufende Jahr gegen die Benchmark BERP10 (als Excess Return gegen €STR, damit der
  Vergleich mit dem unfinanzierten Future-Buch fair ist). Rechts der Backtest seit 2007.</p>
  <div class="grid2">
    <div class="chart"><img src="data:image/png;base64,{IMGS['ytd']}" alt="YTD"></div>
    <div class="chart"><img src="data:image/png;base64,{IMGS['backtest']}" alt="Backtest"></div>
  </div>

  <h2>Die vier Richtungs-Faktoren seit 2007</h2>
  <p class="note">Blau = long Duration, rostrot = short. RV (Faktor 5) steuert Spread-Bücher und hält die Netto-Duration bei null.</p>
  <div class="chart"><img src="data:image/png;base64,{IMGS['hist_lg']}" alt="LG"></div>
  <div class="chart"><img src="data:image/png;base64,{IMGS['hist_ts']}" alt="TS"></div>
  <div class="chart"><img src="data:image/png;base64,{IMGS['hist_rev']}" alt="REV"></div>
  <div class="chart"><img src="data:image/png;base64,{IMGS['hist_fuel']}" alt="FUEL"></div>
  <div class="chart"><img src="data:image/png;base64,{IMGS['hist_net']}" alt="NET"></div>

  <h2>Risiko-Instrumente</h2>
  <div class="grid2">
    <div class="chart"><img src="data:image/png;base64,{IMGS['radius']}" alt="Radius"></div>
    <div class="chart"><img src="data:image/png;base64,{IMGS['radius_quintile']}" alt="Radius-Quintile"></div>
  </div>
  <div class="chart"><img src="data:image/png;base64,{IMGS['fire_map']}" alt="Feuer-Karte"></div>

  <footer>Quelle: Refinitiv, Bloomberg, Fed H.10, eigene Berechnungen · Stand 14.08.2026 ·
  Methodik: fünf gleichgewichtete Faktoren, ±1-Begrenzung, eine Woche Ausführungsverzögerung, 1&thinsp;bp Kosten (RV 2&thinsp;bp) ·
  Nur zur internen Information; keine Anlageempfehlung. © Commerzbank AG 2026</footer>
</div></body></html>"""

open(f"{BASE}/output/duration_overlay_dashboard_DE.html", "w", encoding="utf-8").write(html)
print("Dashboard geschrieben:", len(html) // 1024, "KB")
