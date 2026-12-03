"""Plot software-delay error against requested delay.

Run from this project folder:  python scripts/plot_delays.py
Needs: pip install pandas matplotlib
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

d = pd.read_csv("data/delay-measurements.csv")
floor = d.loc[d.method == "OUTTGL no delay", "high_mean_s"].item()
d = d[d.requested_s > 0].copy()
for col in ("mean", "min", "max"):
    d[f"err_{col}"] = (d[f"high_{col}_s"] - d.requested_s) / d.requested_s * 100

reg = d[d.method != "digitalWrite + delayMicroseconds"]
dw = d[d.method == "digitalWrite + delayMicroseconds"]

BLUE, ORANGE, GRAY, INK, MUTED = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRAY, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.labelcolor": INK})
fig, ax = plt.subplots(figsize=(7, 4.4), dpi=150)

x = np.logspace(-6, -1, 200)
ax.plot(x, floor / x * 100, ls="--", lw=1.2, color=GRAY,
        label=f"Fixed {floor*1e9:.0f} ns overhead (OUTTGL floor)")
ax.errorbar(reg.requested_s, reg.err_mean,
            yerr=[reg.err_mean - reg.err_min, reg.err_max - reg.err_mean],
            fmt="o-", color=BLUE, lw=2, ms=6, capsize=3, label="OUTTGL + delay (mean, min–max)")
ax.errorbar(dw.requested_s, dw.err_mean,
            yerr=[dw.err_mean - dw.err_min, dw.err_max - dw.err_mean],
            fmt="s", color=ORANGE, ms=7, capsize=3, label="digitalWrite + delayMicroseconds")

for _, r in reg.iterrows():
    ax.annotate(f"{r.err_mean:+.2f}%", (r.requested_s, r.err_mean), textcoords="offset points",
                xytext=(8, 6), fontsize=8.5, color=INK)

for _, r in dw.iterrows():
    ax.annotate(f"{r.err_mean:+.2f}%", (r.requested_s, r.err_mean), textcoords="offset points",
                xytext=(9, 2), fontsize=8.5, color=INK)

ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(5e-7, 2e-1); ax.set_ylim(1e-2, 1e2)
ax.set_xticks([1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1],
              ["1 µs", "10 µs", "100 µs", "1 ms", "10 ms", "100 ms"])
ax.set_yticks([0.01, 0.1, 1, 10, 100], ["0.01%", "0.1%", "1%", "10%", "100%"])
ax.set_xlabel("Requested delay")
ax.set_ylabel("High-time error (measured vs requested)")
ax.grid(True, which="major", color="#e6e6e6", lw=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Delay error falls from 12% at 1 µs to under 0.1% from 10 ms",
             loc="left", fontsize=11.5, color=INK, fontweight="bold")
ax.legend(frameon=False, fontsize=8.5, loc="upper right")
fig.text(0.01, 0.01, "Grand Central M4 (SAMD51, 120 MHz), pin D13; Analog Discovery 2, WaveForms statistics.",
         fontsize=7.5, color=MUTED)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig("images/delay-error.png")
print("saved images/delay-error.png")
