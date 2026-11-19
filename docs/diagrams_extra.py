"""补充图：产品功能结构图 + 用例顺序图。"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).parent / "images"
OUT.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, text, fc="#eef2ff", ec="#4338ca", fs=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5",
                                fc=fc, ec=ec, lw=1.1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def line(ax, x1, y1, x2, y2, color="#94a3b8", lw=1.1):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw)


# ---------------- 产品功能结构图 ----------------
def function_tree():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

    box(ax, 38, 88, 24, 8, "校园食堂推荐与排队预测平台", fc="#dbeafe", ec="#1d4ed8", fs=9.5)

    groups = [
        (8, "菜品浏览", ["按食堂筛选", "分类与价格", "评分与标签"]),
        (29, "智能推荐", ["偏好匹配", "忌口过滤", "热度加权"]),
        (50, "排队服务", ["实时排队", "30分钟预测", "等待估算"]),
        (71, "订餐管理", ["提交订单", "热度更新", "订单记录"]),
        (88, "后台维护", ["排队上报", "菜品维护"]),
    ]
    for x, name, children in groups:
        box(ax, x, 66, 12, 7, name, fc="#dcfce7", ec="#15803d", fs=9)
        line(ax, 50, 88, x + 6, 73)
        for i, c in enumerate(children):
            cy = 48 - i * 12
            box(ax, x - 1, cy, 14, 7, c, fc="#f8fafc", ec="#64748b", fs=7.8)
            line(ax, x + 6, 66, x + 6, cy + 7, color="#cbd5e1")

    ax.text(50, 3, "图：产品功能结构图", ha="center", fontsize=11)
    fig.savefig(OUT / "function_tree.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


# ---------------- 顺序图（通用绘制） ----------------
def sequence(names, messages, filename, title):
    """names: 参与者名称列表；messages: (from, to, text, dashed)。"""
    n = len(names)
    fig, ax = plt.subplots(figsize=(9, 6.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

    xs = [12 + i * (76 / max(n - 1, 1)) for i in range(n)]
    top = 88
    for x, name in zip(xs, names):
        box(ax, x - 9, top, 18, 7, name, fc="#dbeafe", ec="#1d4ed8", fs=8.5)
        ax.plot([x, x], [top - 2, 8], color="#94a3b8", ls="--", lw=1.0)

    y = top - 12
    for f, t, text, dashed in messages:
        x1, x2 = xs[f], xs[t]
        if abs(x1 - x2) < 1e-6:                     # 自调用
            ax.annotate("", xy=(x1 + 6, y - 4), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.2,
                                        connectionstyle="arc3,rad=-1.2"))
            ax.text(x1 + 7, y - 2, text, fontsize=7.8, color="#334155")
        else:
            ax.annotate("", xy=(x2, y), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.2,
                                        linestyle="--" if dashed else "-"))
            ax.text((x1 + x2) / 2, y + 1.6, text, ha="center", fontsize=7.8)
        y -= 10

    ax.text(50, 2, title, ha="center", fontsize=10.5)
    fig.savefig(OUT / filename, dpi=160, bbox_inches="tight")
    plt.close(fig)


def sequences():
    sequence(
        ["学生", "前端页面", "推荐服务", "数据库"],
        [(0, 1, "选择身份 / 切换学生", False),
         (1, 2, "GET /api/recommendations/{id}", False),
         (2, 3, "查询学生偏好与忌口", False),
         (3, 2, "返回 preferences / allergies", True),
         (2, 3, "查询全部菜品", False),
         (3, 2, "返回菜品列表", True),
         (2, 2, "打分排序 + 忌口过滤", False),
         (2, 1, "返回 top_k 及推荐理由", True),
         (1, 0, "渲染推荐列表", True)],
        "seq_recommend.png", "图：用例「获取推荐」顺序图",
    )
    sequence(
        ["学生", "前端页面", "订单接口", "数据库"],
        [(0, 1, "点击「下单」", False),
         (1, 2, "POST /api/orders", False),
         (2, 3, "校验学生与菜品存在", False),
         (3, 2, "存在性结果", True),
         (2, 3, "写入订单", False),
         (2, 3, "popularity + 1", False),
         (2, 1, "201 {order_id}", True),
         (1, 0, "提示下单成功", True)],
        "seq_order.png", "图：用例「提交订单」顺序图",
    )
    sequence(
        ["学生", "前端页面", "排队服务", "数据库"],
        [(0, 1, "选择食堂", False),
         (1, 2, "GET /api/queue/{id}", False),
         (2, 3, "读取最新排队日志", False),
         (3, 2, "queue_len / wait_min", True),
         (1, 2, "GET .../forecast?horizon=30", False),
         (2, 3, "读取历史同时段日志", False),
         (3, 2, "历史序列", True),
         (2, 2, "基准曲线 × 实时缩放", False),
         (2, 1, "未来 30 分钟预测点", True),
         (1, 0, "绘制折线图", True)],
        "seq_queue.png", "图：用例「查看排队与预测」顺序图",
    )
    sequence(
        ["食堂管理员", "前端页面", "排队接口", "数据库"],
        [(0, 1, "输入当前排队人数", False),
         (1, 2, "POST /api/queue/{id}/report", False),
         (2, 3, "写入排队日志", False),
         (2, 3, "更新等待时间", False),
         (2, 1, "200 {status: reported}", True),
         (1, 0, "提示上报成功", True)],
        "seq_report.png", "图：用例「上报排队人数」顺序图",
    )


if __name__ == "__main__":
    function_tree()
    sequences()
    print("extra diagrams saved to", OUT)
