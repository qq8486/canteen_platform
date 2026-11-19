"""排队预测服务：基于历史同时段均值的短时预测。

思路：把历史排队日志按「一天中的 10 分钟粒度」聚合成基准曲线，
再用「当前实际排队人数 / 当前时段基准值」得到实时缩放系数，
最后用基准曲线 × 缩放系数外推未来若干分钟。
这样既保留了食堂的时段规律（午/晚高峰），又能跟当前实际排队情况对齐。
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

STEP_MIN = 10


def _minute_of_day(ts: str) -> int:
    dt = datetime.strptime(ts, "%Y-%m-%d %H:%M")
    return dt.hour * 60 + dt.minute


def _bucket(minute: int) -> int:
    return (minute // STEP_MIN) * STEP_MIN


def profile(conn: sqlite3.Connection, canteen_id: int) -> dict[int, float]:
    rows = conn.execute(
        "SELECT ts, queue_len FROM queue_logs WHERE canteen_id = ?", (canteen_id,)
    ).fetchall()
    acc: dict[int, list[int]] = {}
    for r in rows:
        acc.setdefault(_bucket(_minute_of_day(r["ts"])), []).append(r["queue_len"])
    return {b: sum(v) / len(v) for b, v in acc.items()}


def latest(conn: sqlite3.Connection, canteen_id: int):
    return conn.execute(
        "SELECT ts, queue_len, wait_min FROM queue_logs WHERE canteen_id = ? "
        "ORDER BY ts DESC LIMIT 1", (canteen_id,)
    ).fetchone()


def current(conn: sqlite3.Connection, canteen_id: int) -> dict | None:
    row = latest(conn, canteen_id)
    if row is None:
        return None
    return {"ts": row["ts"], "queue_len": row["queue_len"], "wait_min": row["wait_min"]}


def forecast(conn: sqlite3.Connection, canteen_id: int,
             horizon_min: int = 30, step_min: int = STEP_MIN) -> list[dict]:
    """返回未来 horizon_min 分钟（每 step_min 分钟一个点）的排队预测。"""
    row = latest(conn, canteen_id)
    if row is None:
        return []

    prof = profile(conn, canteen_id)
    now_dt = datetime.strptime(row["ts"], "%Y-%m-%d %H:%M")
    now_min = now_dt.hour * 60 + now_dt.minute
    base_now = prof.get(_bucket(now_min), row["queue_len"])
    scale = (row["queue_len"] / base_now) if base_now > 0 else 1.0
    scale = max(0.2, min(3.0, scale))          # 防止异常放大

    out = []
    for k in range(1, horizon_min // step_min + 1):
        future = now_dt + timedelta(minutes=k * step_min)
        fmin = (future.hour * 60 + future.minute) % (24 * 60)
        base = prof.get(_bucket(fmin))
        if base is None:                        # 历史无该时段数据：按当前值缓慢衰减
            base = row["queue_len"] * (0.85 ** k)
        pred = max(0.0, base * scale)
        out.append({
            "time": future.strftime("%H:%M"),
            "predicted_queue": round(pred, 1),
            "predicted_wait_min": int(round(pred * 0.8)),
        })
    return out
