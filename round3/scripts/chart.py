import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
names = ["bandit", "Claude\nplain review", "Claude\nsecurity audit", "Claude audit\n+ prove-it", "Claude\n4-reviewer swarm"]
found = [3, 15, 15, 14, 14.33]
decoys = [2, 0, 0, 0, 0]
fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
x = range(len(names))
b1 = ax.bar([i - 0.2 for i in x], found, 0.4, label="Planted bugs found (of 15, avg of runs)", color="#2f6fde")
b2 = ax.bar([i + 0.2 for i in x], decoys, 0.4, label="Safe decoys flagged as bugs (of 6)", color="#e0533d")
for bars in (b1, b2):
    for r in bars:
        h = r.get_height()
        ax.text(r.get_x() + r.get_width() / 2, h + 0.2, f"{h:g}", ha="center", fontsize=9)
ax.set_xticks(list(x)); ax.set_xticklabels(names, fontsize=9)
ax.set_ylim(0, 19); ax.set_title("agent-bug-hunt round 3: 10-file app, 15 planted bugs, 6 decoys", fontsize=11)
ax.legend(fontsize=8, loc="upper center", ncol=2, frameon=False); ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, "Claude runs: 3 each. Bug 1 (fallback secret key) is never used by the app; the prove-it checker and 2 of 3 swarm merges dropped it as harmless.", fontsize=7, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(__import__("sys").argv[1])
