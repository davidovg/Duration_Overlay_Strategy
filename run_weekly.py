# -*- coding: utf-8 -*-
"""Ein-Befehl-Wochenlauf (fuer Reviewer ohne Browser).

Kopiert optional neue Eingabedateien nach ``data/``, rechnet Signal und
Wochenreport und druckt den Score. Es werden ausschliesslich die
Review-Module aus ``src/`` aufgerufen.

Beispiele::

    python run_weekly.py                                  # mit den Dateien in data/
    python run_weekly.py --bbg ~/Downloads/bbg_daily_v2.csv --fx ~/Downloads/daily.csv
    python run_weekly.py --no-report                      # nur Signal
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "src")
DATA = os.path.join(BASE, "data")


def main() -> int:
    parser = argparse.ArgumentParser(description="Duration Overlay — Wochenlauf")
    parser.add_argument("--bbg", help="Bloomberg-Wochenabzug (bbg_daily_v2.csv)")
    parser.add_argument("--fx", help="Fed-H.10-Datei (fx_daily_raw.csv)")
    parser.add_argument("--futures", help="duration_futures.csv (RV, optional)")
    parser.add_argument("--curves", help="govt_curves.csv (RV, optional)")
    parser.add_argument("--rft", help="Refinitiv-FX-Bruecke (optional)")
    parser.add_argument("--no-report", action="store_true", help="nur Signal, kein Report")
    args = parser.parse_args()

    os.makedirs(DATA, exist_ok=True)
    for src, target in [
        (args.bbg, "bbg_daily_v2.csv"),
        (args.fx, "fx_daily_raw.csv"),
        (args.futures, "duration_futures.csv"),
        (args.curves, "govt_curves.csv"),
        (args.rft, "rft_daily_all.csv"),
    ]:
        if src:
            shutil.copy(src, os.path.join(DATA, target))
            print(f"uebernommen: {src} -> data/{target}")

    steps = ["signals.py"] + ([] if args.no_report else ["weekly_report.py"])
    for script in steps:
        print(f"\n=== {script} ===")
        proc = subprocess.run([sys.executable, os.path.join(SRC, script)], cwd=SRC)
        if proc.returncode != 0:
            print(f"ABBRUCH in {script}")
            return proc.returncode
    print(
        "\nfertig — Ausgaben in output/ (recovery_signals.csv, wochenreport.png, wochenreport_mail.txt)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
