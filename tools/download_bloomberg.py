# -*- coding: utf-8 -*-
"""Bloomberg-Datenabzug fuer das Duration Overlay (am Terminal ausfuehren).

Nutzt die Desktop-API (localhost:8194; mit laufender Terminal-Session aktiv).
Einmalig installieren::

    pip install blpapi --index-url https://blpapi.bloomberg.com/repository/releases/python/simple/

Dann::

    python tools/download_bloomberg.py

Ausgabe: ``./bbg_data/`` — eine breite CSV je Block plus ``bbg_daily_all.csv``
(Datum x Ticker). Die Bloecke entsprechen den Daten-Anforderungen der Pipeline
(siehe README, Abschnitt Daten).
"""

import datetime as dt
import os

import pandas as pd

try:
    import blpapi
except ImportError:
    raise SystemExit(
        "blpapi nicht installiert. Bitte:\n  pip install blpapi "
        "--index-url https://blpapi.bloomberg.com/repository/releases/python/simple/"
    )

START = "20040101"
END = dt.date.today().strftime("%Y%m%d")
OUTDIR = "bbg_data"
os.makedirs(OUTDIR, exist_ok=True)

#: Ticker-Universum, nach Themenbloecken (jede CSV = ein Block).
BLOCKS = {
    "yields": [
        "GDBR2 Index",
        "GDBR5 Index",
        "GDBR10 Index",
        "GDBR30 Index",
        "USGG2YR Index",
        "USGG10YR Index",
        "GUKG10 Index",
        "GJGB10 Index",
        "GBTPGR10 Index",
        "GFRN10 Index",
        "GSPG10YR Index",
        "GSWISS10 Index",
    ],
    "futures": [
        "RX1 Comdty",  # Bund
        "OE1 Comdty",  # Bobl
        "DU1 Comdty",  # Schatz
        "TY1 Comdty",  # US 10y Note
        "G 1 Comdty",  # Gilt
        "JB1 Comdty",  # JGB
    ],
    "equity_vol": [
        "SPX Index",
        "DAX Index",
        "SX5E Index",
        "VIX Index",
        "V2X Index",
        "MOVE Index",
    ],
    "fx_spot": [
        "EURUSD Curncy",
        "EURJPY Curncy",
        "EURGBP Curncy",
        "EURCHF Curncy",
        "EURSEK Curncy",
        "EURNOK Curncy",
        "EURAUD Curncy",
        "EURCAD Curncy",
    ],
    "fx_ivol": [
        "EURUSDV3M Curncy",
        "EURJPYV3M Curncy",
        "EURGBPV3M Curncy",
        "EURCHFV3M Curncy",
        "EURSEKV3M Curncy",
        "EURNOKV3M Curncy",
        "EURAUDV3M Curncy",
        "EURCADV3M Curncy",
    ],
    "money_market": [
        "EUR003M Index",
        "ESTRON Index",
    ],
}

FIELD = "PX_LAST"


def fetch_block(session, securities, field=FIELD, start=START, end=END):
    """Einen Block historischer Tagesdaten abrufen (HistoricalDataRequest)."""
    service = session.getService("//blp/refdata")
    request = service.createRequest("HistoricalDataRequest")
    for security in securities:
        request.getElement("securities").appendValue(security)
    request.getElement("fields").appendValue(field)
    request.set("startDate", start)
    request.set("endDate", end)
    request.set("periodicitySelection", "DAILY")
    request.set("nonTradingDayFillOption", "NON_TRADING_WEEKDAYS")
    request.set("nonTradingDayFillMethod", "NIL_VALUE")
    session.sendRequest(request)

    frames = {}
    while True:
        event = session.nextEvent(500)
        for message in event:
            if not message.hasElement("securityData"):
                continue
            data = message.getElement("securityData")
            ticker = data.getElementAsString("security")
            if data.hasElement("securityError"):
                print(f"  !! {ticker}: {data.getElement('securityError')}")
                continue
            rows = []
            field_data = data.getElement("fieldData")
            for i in range(field_data.numValues()):
                point = field_data.getValueAsElement(i)
                if point.hasElement(field):
                    rows.append(
                        (point.getElementAsDatetime("date"), point.getElementAsFloat(field))
                    )
            if rows:
                series = pd.Series(dict(rows), name=ticker)
                series.index = pd.to_datetime(series.index)
                frames[ticker] = series
        if event.eventType() == blpapi.Event.RESPONSE:
            break
    return pd.DataFrame(frames)


def main():
    """Alle Bloecke ziehen und als CSVs schreiben."""
    options = blpapi.SessionOptions()
    options.setServerHost("localhost")
    options.setServerPort(8194)
    session = blpapi.Session(options)
    if not session.start():
        raise SystemExit("Bloomberg-Session startet nicht — laeuft das Terminal?")
    if not session.openService("//blp/refdata"):
        raise SystemExit("//blp/refdata nicht verfuegbar")

    all_frames = []
    for name, securities in BLOCKS.items():
        print(f"Block: {name} ({len(securities)} Ticker)")
        frame = fetch_block(session, securities)
        frame.to_csv(os.path.join(OUTDIR, f"{name}.csv"))
        print(
            f"  -> {frame.shape[0]} Zeilen, {frame.shape[1]} Reihen "
            f"({frame.index.min().date()} .. {frame.index.max().date()})"
        )
        all_frames.append(frame)
    session.stop()

    combined = pd.concat(all_frames, axis=1).sort_index()
    combined.to_csv(os.path.join(OUTDIR, "bbg_daily_all.csv"))
    print("\nAbdeckung (Beobachtungen je Reihe):")
    print(combined.notna().sum().sort_values().to_string())
    print(
        f"\nGespeichert -> {OUTDIR}/bbg_daily_all.csv "
        f"({combined.shape[0]} x {combined.shape[1]})"
    )


if __name__ == "__main__":
    main()
