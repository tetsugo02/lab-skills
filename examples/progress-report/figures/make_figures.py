"""架空の例の図を作る．実行: uv run --no-project --with matplotlib python make_figures.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "skills/research-progress-report/scripts"))
from figstyle import *  # noqa: E402,F403

setup()

fig, ax = canvas("double", 1.45)
box(ax, 1.3, 1.05, "Front camera", w=1.3)
box(ax, 1.3, 0.4, "Wrist camera", w=1.3, ours=True)
box(ax, 3.6, 0.725, "Policy", w=1.0)
box(ax, 5.8, 0.725, "Fold cloth", w=1.2)
arrow(ax, (1.95, 1.05), (2.5, 1.05), (2.5, 0.8), (3.1, 0.8))
arrow(ax, (1.96, 0.4), (2.5, 0.4), (2.5, 0.65), (3.1, 0.65))
arrow(ax, (4.1, 0.725), (5.2, 0.725))
badge(ax, 0.42, 1.05, 1), badge(ax, 0.42, 0.4, 2)
save(fig, HERE / "fig1_overview.png")

fig, ax = new_fig("single", 1.3)
names, wins = ["Front (50)", "Front (100)", "Front + wrist (50)"], [8, 9, 14]
ax.barh(names, wins, color=[BASE, BASE, OURS], height=0.55)
for i, v in enumerate(wins):
    ax.text(v + 0.3, i, f"{v}/20", va="center")
ax.invert_yaxis(), ax.set_xlim(0, 20), ax.set_xticks([0, 5, 10, 15, 20]), ax.set_xlabel("Successful trials")
ax.tick_params(axis="y", length=0)
save(fig, HERE / "fig2_success.png")
