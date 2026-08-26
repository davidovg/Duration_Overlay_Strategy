# -*- coding: utf-8 -*-
"""
Refinitiv-Downloader v6 — volle Historie ab 2004 fuer den kompletten Neuaufbau.
Schreibt 3 CSVs (bitte alle 3 hochladen):
  rft_daily_all.csv   -> 23-Knoten-Netzwerk + FX-Vols + Futures (Dichte, kappa,
                         S, Feuer-Karte, Radius, LG, TS, TREND, REV)
  rft_daily_fuel.csv  -> FUEL-Beine (CESI, CRB, 5y5y, Euribor) — offiziell
  yields_true.csv     -> echte Renditen (B_YLD_1) fuer Carry + RV-Buecher
"""

import lseg.data as ld
import pandas as pd

ld.open_session()
START, END = "2004-01-01", None


def fetch(rics, fields=None, label=""):
    print(f"... {label}: {len(rics)} RICs")
    df = ld.get_history(universe=rics, fields=fields, start=START, end=END, interval="daily")
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]
    for c in df.columns:
        s = pd.to_numeric(df[c], errors="coerce").dropna()
        if len(s) and s.max() > 19000000:
            print(f"    WARNUNG {c}: Werte sehen wie Datumszahlen aus -> pruefen!")
    print(f"    {df.shape[0]} Zeilen, letzte: {df.index.max()}")
    return df


NET = [
    "DE2YT=RR",
    "DE5YT=RR",
    "DE10YT=RR",
    "DE30YT=RR",
    "US2YT=RR",
    "US10YT=RR",
    "GB10YT=RR",
    "JP10YT=RR",
    "IT10YT=RR",
    "FR10YT=RR",
    "ES10YT=RR",
    "CH10YT=RR",
    "FGBLc1",
    "FGBMc1",
    "FGBSc1",
    "FLGc1",
    "JGBc1",
    ".SPX",
    ".GDAXI",
    ".STOXX50E",
    ".VIX",
    ".V2TX",
    "EUR=",
    "EURJPY=R",
    "EURGBP=R",
    "EURCHF=R",
    "EURSEK=R",
    "EURNOK=R",
    "EURAUD=R",
    "EURCAD=R",
    "EUR3MO=R",
    "EURJPY3MO=R",
    "EURGBP3MO=R",
    "EURCHF3MO=R",
    "EURSEK3MO=R",
    "EURNOK3MO=R",
    "EURAUD3MO=R",
    "EURCAD3MO=R",
    "EURIBOR3MD=",
    "EONIA=",
    "EUROSTR=",
]
fetch(NET, label="Netzwerk + Radius + Futures").to_csv("rft_daily_all.csv")

FUEL = [".CESIEUR", ".TRCCRB", "EUIL5YF5Y=R", "USIL5YF5Y=R", "FEIc1", "FEIc4"]
fetch(FUEL, label="FUEL").to_csv("rft_daily_fuel.csv")

YLD = [
    "DE2YT=RR",
    "DE5YT=RR",
    "DE10YT=RR",
    "DE30YT=RR",
    "US2YT=RR",
    "US10YT=RR",
    "GB10YT=RR",
    "JP10YT=RR",
    "IT10YT=RR",
    "FR10YT=RR",
    "ES10YT=RR",
    "CH10YT=RR",
]
fetch(YLD, fields=["B_YLD_1"], label="Renditen (B_YLD_1)").to_csv("yields_true.csv")

print("\nFertig. Bitte hochladen: rft_daily_all.csv, rft_daily_fuel.csv, yields_true.csv")
ld.close_session()
