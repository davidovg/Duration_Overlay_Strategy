# -*- coding: utf-8 -*-
"""Baut das Notebook aus den drei Zellen-Teilen und fuehrt es aus."""
import nbformat as nbf
from nbclient import NotebookClient
import sys, runpy

g1 = runpy.run_path("notebook/build_nb_part1.py")
g2 = runpy.run_path("notebook/build_nb_part2.py")
g3 = runpy.run_path("notebook/build_nb_part3.py")
CELLS = list(g1["CELLS_1"]) + list(g2["CELLS_2"])

# Zusatz: Gesamtueberblick aller Faktoren + Wochen-Wasserfall, vor dem Score-Kapitel einschieben
EXTRA = [
("md", r"""### Zwischenstand: alle vier Richtungs-Faktoren nebeneinander (volle Historie)"""),
("code", r"""fig, axs = plt.subplots(4, 1, figsize=(11, 8), sharex=True)
for ax, (nm, s_, col) in zip(axs, [("LG", LG, TEAL), ("TS", TS, PETROL), ("REV", REV, TAN), ("FUEL", FUEL.reindex(ret.index), RUST)]):
    seg_ = s_.loc["2007":]
    ax.fill_between(seg_.index, 0, seg_, where=seg_ >= 0, color=TEAL, alpha=0.45, lw=0)
    ax.fill_between(seg_.index, 0, seg_, where=seg_ < 0, color=RUST, alpha=0.45, lw=0)
    ax.plot(seg_, color=col, lw=0.5); ax.axhline(0, color="#999", lw=0.5)
    ax.set_ylim(-1.1, 1.1)
    ax.set_title(f"{nm}  (aktuell {s_.loc[STICHTAG]:+.2f})", loc="left", fontweight="bold", color=PETROL, fontsize=9.5)
plt.tight_layout(); plt.show()"""),
]
CELLS += EXTRA + list(g3["CELLS_3"])

# Wasserfall der Wochen-Beitraege direkt nach der Score-Tabelle (Index: nach der 2. Zelle von Teil 3)
WATERFALL = ("code", r"""# Wasserfall: wie die fuenf Faktoren den Score dieser Woche ergeben
contrib = {"LG": LG.loc[STICHTAG] * (1 - 0.25 * fire_w.loc[STICHTAG]) / 5, "TS": TS.loc[STICHTAG] / 5,
           "REV": REV.loc[STICHTAG] / 5, "FUEL": FUELw.loc[STICHTAG] / 5, "RV": 0.0}
fig, ax = plt.subplots(figsize=(9, 3.2))
run, xs, tops, bots, cols_ = 0.0, [], [], [], []
for k, v in contrib.items():
    xs.append(k); bots.append(min(run, run + v)); tops.append(abs(v)); cols_.append(TEAL if v >= 0 else RUST)
    run += v
ax.bar(xs, tops, bottom=bots, color=cols_, width=0.55)
ax.bar(["Score"], [abs(run)], bottom=[min(0, run)], color=PETROL, width=0.55)
for i, (k, v) in enumerate(contrib.items()):
    ax.annotate(f"{v:+.3f}", (i, bots[i] + tops[i] + 0.004), ha="center", fontsize=9, color="#333")
ax.annotate(f"{run:+.3f}\n= {run*20:+.1f}J", (len(contrib), max(0, run) + 0.004), ha="center", fontsize=10, fontweight="bold", color=PETROL)
ax.axhline(0, color="#999", lw=0.7)
ax.set_title(f"Beitraege zum Score, Woche {STICHTAG.date()} (je Faktor/5; LG nach FIRE-Bremse)", loc="left", fontweight="bold", color=PETROL)
plt.tight_layout(); plt.show()""")
# einfuegen nach der Zelle mit "Die Rechnung dieser Woche"
idx_ins = next(i for i, (t, s) in enumerate(CELLS) if t == "code" and "Die Rechnung dieser Woche" in s) + 1
CELLS.insert(idx_ins, WATERFALL)

nb = nbf.v4.new_notebook()
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
               "language_info": {"name": "python", "version": "3.11"}}
for typ, src in CELLS:
    nb.cells.append(nbf.v4.new_markdown_cell(src) if typ == "md" else nbf.v4.new_code_cell(src))
print(f"Notebook: {len(nb.cells)} Zellen. Fuehre aus ...")

client = NotebookClient(nb, timeout=1800, kernel_name="python3",
                        resources={"metadata": {"path": "/home/claude/bund-overlay"}})
client.execute()
out = "/home/claude/bund-overlay/output/duration_overlay_signale_schritt_fuer_schritt.ipynb"
nbf.write(nb, out)
nerr = sum(1 for c in nb.cells if c.cell_type == "code"
           for o in c.get("outputs", []) if o.get("output_type") == "error")
print(f"geschrieben: {out} | Fehler-Zellen: {nerr}")
