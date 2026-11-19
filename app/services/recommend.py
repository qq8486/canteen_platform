"""菜品推荐服务：基于口味标签匹配 + 评分 + 人气的内容推荐。"""
from __future__ import annotations

import sqlite3


def _split(s: str | None) -> set[str]:
    return {x.strip() for x in (s or "").split(",") if x.strip()}


def recommend(conn: sqlite3.Connection, student_id: int, top_k: int = 5) -> list[dict]:
    """给指定学生推荐菜品。

    打分 = 2.0 × 口味标签命中率 + 0.5 × 评分 + 0.001 × 人气
    过敏/忌口标签命中则直接排除（硬约束）。
    """
    stu = conn.execute(
        "SELECT id, name, preferences, allergies FROM students WHERE id = ?", (student_id,)
    ).fetchone()
    if stu is None:
        return []

    prefs = _split(stu["preferences"])
    allergies = _split(stu["allergies"])

    rows = conn.execute(
        "SELECT d.id, d.name, d.price, d.tags, d.rating, d.popularity, c.name AS canteen "
        "FROM dishes d JOIN canteens c ON c.id = d.canteen_id"
    ).fetchall()

    scored = []
    for r in rows:
        tags = _split(r["tags"])
        if tags & allergies:                       # 忌口/过敏：直接排除
            continue
        match = len(tags & prefs) / max(len(prefs), 1)
        score = 2.0 * match + 0.5 * r["rating"] + 0.001 * r["popularity"]
        scored.append({
            "dish_id": r["id"],
            "name": r["name"],
            "canteen": r["canteen"],
            "price": r["price"],
            "tags": r["tags"],
            "rating": r["rating"],
            "score": round(score, 4),
            "reason": _reason(tags, prefs),
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


def _reason(tags: set[str], prefs: set[str]) -> str:
    hit = tags & prefs
    if hit:
        return "符合口味：" + "、".join(sorted(hit))
    return "高分热门推荐"
