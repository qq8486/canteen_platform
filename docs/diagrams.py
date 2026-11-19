"""生成项目所需 UML 图（matplotlib 绘制，等价于 Rose 图）。"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).parent / "images"
OUT.mkdir(parents=True, exist_ok=True)


def new_fig(w=10, h=6):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc="#eef2ff", ec="#4338ca", fs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6",
                                fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def ell(ax, cx, cy, w, h, text, fs=8.5):
    ax.add_patch(Ellipse((cx, cy), w, h, fc="#e0f2fe", ec="#0369a1", lw=1.2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs)


def actor(ax, x, y, label, fs=9):
    ax.add_patch(Ellipse((x, y + 7), 3.2, 3.2, fc="white", ec="black", lw=1.2))
    ax.plot([x, x], [y + 5.4, y + 1.0], color="black", lw=1.2)
    ax.plot([x - 2.2, x + 2.2], [y + 4.2, y + 4.2], color="black", lw=1.2)
    ax.plot([x, x - 2.0], [y + 1.0, y - 1.8], color="black", lw=1.2)
    ax.plot([x, x + 2.0], [y + 1.0, y - 1.8], color="black", lw=1.2)
    ax.text(x, y - 5, label, ha="center", va="center", fontsize=fs)


def arrow(ax, x1, y1, x2, y2, style="-|>", ls="-", color="#374151", text=None):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color, lw=1.3,
                                linestyle=ls, shrinkA=2, shrinkB=2))
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.5, text, ha="center",
                fontsize=7.5, color="#4b5563")


# ---------------- 1. 业务用例图 ----------------
def usecase_business():
    fig, ax = new_fig(11, 7)
    ax.add_patch(Rectangle((24, 10), 52, 78, fc="none", ec="#9ca3af", ls="--", lw=1.2))
    ax.text(50, 86, "校园食堂服务平台（业务边界）", ha="center", fontsize=10, color="#374151")

    uses = [(50, 72, "浏览菜品信息"), (50, 58, "查看排队情况"),
            (50, 44, "获取菜品推荐"), (50, 30, "提交订餐"),
            (50, 18, "维护菜品与排队数据")]
    for cx, cy, t in uses:
        ell(ax, cx, cy, 26, 9, t)

    actor(ax, 10, 55, "学生")
    actor(ax, 90, 55, "食堂管理员")

    for cy in (72, 58, 44, 30):
        ax.plot([13, 37], [55, cy], color="#374151", lw=1.0, ls="-")
    ax.plot([87, 63], [55, 18], color="#374151", lw=1.0)
    ax.plot([87, 64], [62, 18], color="#374151", lw=1.0)

    fig.savefig(OUT / "usecase_business.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


# ---------------- 2. 业务流程图（活动图） ----------------
def activity_flow():
    fig, ax = new_fig(9, 8)
    steps = [
        (50, 92, "开始：学生进入食堂/打开平台"),
        (50, 80, "选择食堂与就餐时段"),
        (50, 68, "查看排队人数与预测等待时间"),
        (50, 56, "浏览菜品列表"),
        (50, 44, "获取个性化推荐（口味/忌口）"),
        (50, 32, "选择菜品并提交订单"),
        (50, 20, "记录订单，更新菜品热度"),
        (50, 8, "结束"),
    ]
    for x, y, t in steps:
        box(ax, x - 20, y - 4.5, 40, 9, t, fs=8.5)
    for i in range(len(steps) - 1):
        arrow(ax, 50, steps[i][1] - 4.5, 50, steps[i + 1][1] + 4.5)

    # 判定节点
    ax.add_patch(Polygon([[60, 62], [68, 56], [60, 50], [52, 56]], closed=True,
                         fc="#fef3c7", ec="#b45309", lw=1.2))
    ax.text(60, 56, "等待\n可接受?", ha="center", va="center", fontsize=7.5)
    arrow(ax, 56, 62, 52, 60.5, text=None)
    ax.annotate("", xy=(70, 44), xytext=(68, 56),
                arrowprops=dict(arrowstyle="-|>", color="#b45309", lw=1.2,
                                connectionstyle="arc3,rad=-0.3"))
    ax.text(74, 48, "否：换食堂", fontsize=7.5, color="#b45309")
    ax.text(64, 63, "是", fontsize=7.5, color="#b45309")

    fig.savefig(OUT / "activity_flow.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


# ---------------- 3. 系统用例图 ----------------
def usecase_system():
    fig, ax = new_fig(11, 7)
    ax.add_patch(Rectangle((26, 8), 50, 82, fc="none", ec="#9ca3af", ls="--", lw=1.2))
    ax.text(51, 88.5, "食堂推荐与排队预测系统", ha="center", fontsize=10)

    cases = [(51, 76, "查询菜品"), (51, 63, "获取推荐"),
             (51, 50, "提交订单"), (51, 37, "查看排队与预测"),
             (51, 24, "上报排队人数"), (51, 12, "维护菜品")]
    for cx, cy, t in cases:
        ell(ax, cx, cy, 24, 8.5, t)

    actor(ax, 10, 52, "学生")
    actor(ax, 92, 40, "食堂管理员")

    for cy in (76, 63, 50, 37):
        ax.plot([13, 39], [52, cy], color="#374151", lw=1.0)
    for cy in (24, 12):
        ax.plot([87, 63], [40, cy], color="#374151", lw=1.0)
    # 管理员也能查看排队
    ax.plot([87, 63], [46, 37], color="#374151", lw=1.0)

    # include 关系
    ax.annotate("", xy=(51, 67.5), xytext=(51, 59),
                arrowprops=dict(arrowstyle="-|>", ls="--", color="#6b7280", lw=1.0))
    ax.text(53, 62, "<<include>>\n读取菜品库", fontsize=7, color="#6b7280")

    fig.savefig(OUT / "usecase_system.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


# ---------------- 4. 架构图 ----------------
def architecture():
    fig, ax = new_fig(10, 6.5)
    layers = [
        (72, "表现层（静态前端：HTML + CSS + 原生 JS）", "#dbeafe", "#1d4ed8"),
        (54, "接口层（FastAPI 路由：/api/dishes、/api/recommendations、/api/queue）", "#dcfce7", "#15803d"),
        (36, "服务层（recommend 推荐服务、queue 排队预测服务）", "#fef3c7", "#b45309"),
        (18, "数据层（SQLite：canteens / dishes / students / orders / queue_logs）", "#f3e8ff", "#7e22ce"),
    ]
    for y, text, fc, ec in layers:
        box(ax, 10, y, 80, 12, text, fc=fc, ec=ec, fs=9)
    for i in range(len(layers) - 1):
        y1 = layers[i][0]
        y2 = layers[i + 1][0] + 12
        arrow(ax, 50, y1, 50, y2, style="<|-|>", text="HTTP / 函数调用")
    ax.text(50, 94, "系统分层架构（MVC / BCE 混合视图）", ha="center", fontsize=12)
    fig.savefig(OUT / "architecture.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


# ---------------- 5. 类图 ----------------
def class_diagram():
    fig, ax = new_fig(11, 8)

    def cls(x, y, w, h, name, attrs, methods):
        ax.add_patch(Rectangle((x, y), w, h, fc="white", ec="#111827", lw=1.3))
        ax.plot([x, x + w], [y + h - 8, y + h - 8], color="#111827", lw=1.0)
        ax.text(x + w / 2, y + h - 4, name, ha="center", va="center",
                fontsize=9, weight="bold")
        ty = y + h - 12
        for a in attrs:
            ax.text(x + 2, ty, a, fontsize=7.2, va="top")
            ty -= 5.2
        ty -= 1.5
        for m in methods:
            ax.text(x + 2, ty, m, fontsize=7.2, va="top")
            ty -= 5.2

    cls(4, 58, 30, 38, "Canteen 食堂",
        ["- id: int", "- name: str", "- location: str", "- openHours: str"],
        ["+ listDishes(): List<Dish>"])
    cls(38, 58, 30, 38, "Dish 菜品",
        ["- id: int", "- canteenId: int", "- name: str", "- price: float",
         "- tags: List<str>", "- rating: float", "- popularity: int"],
        ["+ matchTags(prefs): float"])
    cls(72, 58, 26, 38, "Student 学生",
        ["- id: int", "- name: str", "- preferences: List<str>", "- allergies: List<str>"],
        ["+ hasAllergy(tag): bool"])

    cls(4, 22, 30, 28, "Order 订单",
        ["- id: int", "- studentId: int", "- dishId: int", "- createdAt: datetime", "- rating: float"],
        ["+ create(): Order"])
    cls(38, 22, 30, 28, "QueueLog 排队日志",
        ["- id: int", "- canteenId: int", "- ts: datetime", "- queueLen: int", "- waitMin: int"],
        ["+ toDict(): dict"])
    cls(72, 22, 26, 28, "Service 服务",
        ["(RecommendService)", "(QueueService)"],
        ["+ recommend(studentId, k)", "+ forecast(canteenId, horizon)"])

    # 关系
    ax.plot([19, 19], [58, 50], color="#111827", lw=1.1)   # Canteen - Order（简化）
    ax.annotate("", xy=(19, 50), xytext=(19, 58),
                arrowprops=dict(arrowstyle="-", color="#111827", lw=1.1))
    ax.text(21, 54, "1..*", fontsize=7)

    arrow(ax, 34, 77, 38, 77, style="-|>")      # Canteen -> Dish
    ax.text(34.5, 79, "含", fontsize=7)
    arrow(ax, 68, 77, 72, 77, style="-|>")      # Dish <- Student（使用）
    ax.text(68.5, 79, "偏好", fontsize=7)

    arrow(ax, 19, 58, 19, 50, style="-")        # 简化占位
    arrow(ax, 34, 36, 38, 36, style="-|>")      # Order -> QueueLog? 改：Order 关联 Dish
    ax.text(34.5, 37.5, "关联", fontsize=7)
    arrow(ax, 68, 36, 72, 36, style="-|>")
    ax.text(68.5, 37.5, "调用", fontsize=7)

    ax.text(50, 4, "类图（核心实体与服务）", ha="center", fontsize=12)
    fig.savefig(OUT / "class_diagram.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    usecase_business()
    activity_flow()
    usecase_system()
    architecture()
    class_diagram()
    print("diagrams saved to", OUT)
