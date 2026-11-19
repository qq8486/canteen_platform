"""生成第 6.4 节的数据图：模块代码量、缺陷分布、人机耗时对比。"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).parent / "images"

modules = ["数据层", "服务层", "接口层", "前端", "测试"]
loc = [133, 125, 165, 276, 92]
defects = [1, 0, 0, 0, 1]

fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))

b = axes[0].bar(modules, loc, color=["#93c5fd", "#86efac", "#fcd34d", "#c4b5fd", "#fca5a5"])
for rect, v in zip(b, loc):
    axes[0].text(rect.get_x() + rect.get_width() / 2, v + 5, str(v), ha="center", fontsize=9)
axes[0].set_ylabel("代码行数")
axes[0].set_title("各模块代码量（合计 791 行）")
axes[0].grid(axis="y", alpha=0.3)
axes[0].set_ylim(0, max(loc) * 1.18)

bars = axes[1].bar(modules, defects, color="#ef4444")
for rect, v in zip(bars, defects):
    axes[1].text(rect.get_x() + rect.get_width() / 2, v + 0.05, str(v), ha="center", fontsize=9)
axes[1].set_ylabel("缺陷数")
axes[1].set_title("缺陷按模块分布（共 2 个）")
axes[1].set_ylim(0, 1.35)
axes[1].grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(OUT / "analysis_defect_loc.png", dpi=160)
plt.close(fig)

# 人机耗时对比
stages = ["业务分析", "需求建模", "系统设计", "编码实现", "测试与修复"]
human = [3.0, 3.5, 4.0, 8.0, 3.0]
ai = [1.0, 1.2, 1.5, 2.5, 1.5]
x = range(len(stages))
w = 0.36
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.bar([i - w/2 for i in x], human, width=w, label="人工独立完成（估算）")
ax.bar([i + w/2 for i in x], ai, width=w, label="AI 协作（本次实际）")
ax.set_xticks(list(x)); ax.set_xticklabels(stages)
ax.set_ylabel("耗时（小时）")
ax.set_title("各阶段人机耗时对比（估算值）")
ax.legend(fontsize=8)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / "analysis_time.png", dpi=160)
plt.close(fig)

print("analysis charts saved")
