"""Figures 2 and 3 of the "Creep or earthquakes" tutorial.

Run in examples/rate_and_state_friction after run_rsf_examples.py:
    python3 plot_cycles.py [OUTDIR]
It reads each case's monitor_point_0.csv and writes cycles-history.png and
cycles-event.png, and prints the numbers the tutorial quotes.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

YEAR = 365.2422 * 86400
CASES = (("ep_rsf_creep", "velocity strengthening", "#1f4e8c", "-"),
         ("ep_rsf_creep_largeDc", "velocity weakening, large $D_c$", "#4a86c8", "--"),
         ("ep_rsf_eq", "velocity weakening", "#c0392b", "-"))
plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "stix",
                     "font.serif": ["STIX Two Text", "STIXGeneral", "DejaVu Serif"],
                     "figure.dpi": 150})


def load(case):
    d = np.genfromtxt(Path(case) / "monitor_point_0.csv", delimiter=",", names=True)
    return {"t": d["time_s"], "step": d["step"],
            "speed": np.hypot(d["velocity_x"], d["velocity_z"]),
            "shear": np.abs(d["stress_2"]) / 1e6, "friction": d["dynamic_friction"],
            "state": d["state_variable"]}


def events(d, threshold=1e-3, gap=86400.0):
    """Groups of samples faster than 1 mm/s, less than a day apart."""
    hits = np.flatnonzero(d["speed"] >= threshold)
    if not len(hits):
        return []
    return np.split(hits, np.flatnonzero(np.diff(d["t"][hits]) > gap) + 1)


def history(data, out):
    fig, axes = plt.subplots(4, 1, figsize=(7.4, 8.4), sharex=True, layout="constrained")
    keys = (("speed", "speed (m/s)", "(a) Speed at P", True),
            ("shear", "shear stress (MPa)", "(b) Shear stress at P", False),
            ("friction", "friction coefficient", "(c) Friction coefficient at P", False),
            ("state", r"state $\theta$ (yr)", r"(d) State variable $\theta$ at P", True))
    for ax, (key, ylabel, title, log) in zip(axes, keys):
        for case, label, colour, style in CASES:
            d = data[case]
            y = d[key] / YEAR if key == "state" else d[key]
            ax.plot(d["t"] / YEAR, y, color=colour, ls=style, lw=1.1, label=label)
        if log:
            ax.set_yscale("log")
        ax.set_ylabel(ylabel)
        ax.set_title(title, loc="left", fontsize=11)
        ax.grid(alpha=.2)
    axes[0].axhline(1e-9, color="0.5", ls=":", lw=.8)
    axes[0].text(12, 2.5e-9, "loading rate", color="0.4", fontsize=9)
    axes[0].set_ylim(1e-12, 30)
    axes[0].legend(loc="center left", bbox_to_anchor=(0.02, 0.62), frameon=False)
    axes[-1].set_xlabel("time (yr)")
    fig.savefig(Path(out) / "cycles-history.png")
    plt.close(fig)


def event(d, out, before=400, after=320):
    first = events(d)[0]
    peak = first[np.argmax(d["speed"][first])]
    t = d["t"] - d["t"][peak]
    w = (t >= -before) & (t <= after)
    fig, axes = plt.subplots(3, 1, figsize=(6.5, 5.6), sharex=True, layout="constrained")
    colour = CASES[2][2]
    axes[0].semilogy(t[w], d["speed"][w], color=colour)
    axes[1].plot(t[w], d["shear"][w], color=colour)
    axes[2].plot(t[w], d["friction"][w], color=colour)
    for ax, (ylabel, title) in zip(axes, (("speed (m/s)", "(a) Speed at P"),
                                          ("shear stress (MPa)", "(b) Shear stress at P"),
                                          ("friction coefficient", "(c) Friction coefficient at P"))):
        ax.set_ylabel(ylabel)
        ax.set_title(title, loc="left", fontsize=11)
        ax.grid(alpha=.2)
    axes[-1].set_xlabel("time from peak speed (s)")
    axes[-1].set_xlim(-before, after)
    fig.savefig(Path(out) / "cycles-event.png")
    plt.close(fig)


def report(data):
    for case, label, _, _ in CASES:
        d = data[case]
        groups = events(d)
        print(f"{case}: {len(groups)} events; final shear {d['shear'][-1]:.1f} MPa; "
              f"max shear {d['shear'].max():.1f} MPa")
        for g in groups:
            peak = g[np.argmax(d["speed"][g])]
            i0, i1 = max(g[0] - 1, 0), g[-1] + 1
            settle = np.searchsorted(d["t"], d["t"][g[-1]] + 300)
            print(f"  {d['t'][peak] / YEAR:7.2f} yr  peak {d['speed'][peak]:.2f} m/s  "
                  f"> 1 mm/s for {d['t'][g[-1]] - d['t'][g[0]]:.1f} s  "
                  f"stress {d['shear'][i0]:.1f} -> {d['shear'][min(settle, len(d['t']) - 1)]:.1f} MPa  "
                  f"min friction {d['friction'][g].min():.3f}  steps {d['step'][i1] - d['step'][i0]:.0f}")
        dt = np.diff(d["t"]) / np.diff(d["step"])
        print(f"  dt {dt.min():.2g} .. {dt.max():.2g} s; {d['step'][-1]:.0f} steps")
    d = data["ep_rsf_creep"]
    loading = (d["t"] > 100 * YEAR) & (d["t"] < 500 * YEAR)
    print(f"loading: P moves at {np.median(d['speed'][loading]) / 1e-9:.2f} of the loading rate")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    data = {case: load(case) for case, *_ in CASES}
    history(data, out)
    event(data["ep_rsf_eq"], out)
    report(data)
