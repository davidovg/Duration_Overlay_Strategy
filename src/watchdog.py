# -*- coding: utf-8 -*-
"""Sensor-Watchdog: erkennt eingefrorene oder driftende Zustandsgroessen.

Hintergrund (DECISIONS.md #sensor): Ende Dezember 2025 fror eine
Eingangsserie der Netzwerk-Rechnung (Netz-Dichte) ein und lief 20 Wochen
als rein mechanische Drift von exakt +0.02 je Woche weiter. Eine echte
Marktserie bewegt sich unregelmaessig — der Watchdog schlaegt daher an,
wenn eine Zustandsgroesse laenger als ``params.WATCHDOG_MAX_MONOTONE_WEEKS``
Wochen monoton in dieselbe Richtung laeuft.

Ein Alarm ist ein PRUEF-Auftrag, kein automatischer Verwerfungsgrund:
Auch echte Regimewechsel koennen laengere monotone Laeufe erzeugen
(z. B. kappa im Fruehjahr 2026). Der Alarm verlangt einen Blick in die
Rohdaten, nichts weiter.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import params as P

#: Zustandsgroessen aus ``recovery_signals.csv``, die ueberwacht werden.
MONITORED_COLUMNS = ("z_den", "z_gr", "CARRY", "LG")


def monotone_run_length(series: pd.Series, tol: float = P.WATCHDOG_TOL) -> pd.Series:
    """Laenge des aktuellen monotonen Laufs je Woche.

    Ein Lauf ist eine Folge von Wochenaenderungen mit konstantem Vorzeichen;
    Aenderungen unterhalb ``tol`` gelten als Stillstand und setzen den
    Zaehler zurueck (ein exakt eingefrorener Sensor faellt dadurch NICHT
    durch — er wird ueber die Drift des Rollfensters monoton sichtbar).
    """
    diff = series.diff().dropna()
    signs = np.sign(diff.where(diff.abs() > tol, 0))
    runs = pd.Series(0, index=diff.index, dtype=int)
    run, previous = 0, 0
    for i, value in enumerate(signs):
        if value != 0 and value == previous:
            run += 1
        elif value != 0:
            run = 1
        else:
            run = 0
        previous = value if value != 0 else previous
        runs.iloc[i] = run
    return runs


def check_state_series(signals: pd.DataFrame) -> list[str]:
    """Alle ueberwachten Serien pruefen; Alarme drucken und zurueckgeben."""
    alarms: list[str] = []
    for column in MONITORED_COLUMNS:
        if column not in signals.columns:
            continue
        runs = monotone_run_length(signals[column].dropna())
        if runs.empty:
            continue
        current = int(runs.iloc[-1])
        if current > P.WATCHDOG_MAX_MONOTONE_WEEKS:
            alarms.append(
                f"WATCHDOG-ALARM: '{column}' laeuft seit {current} Wochen monoton "
                f"(Schwelle {P.WATCHDOG_MAX_MONOTONE_WEEKS}) — Rohdaten pruefen!"
            )
        else:
            print(f"Watchdog ok: {column} (Monotonie-Lauf {current} Wochen)")
    for alarm in alarms:
        print(alarm)
    return alarms
