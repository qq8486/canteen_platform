"""校园食堂菜品推荐与排队预测平台 —— 后端 API 入口。

启动：uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.database import connect, init_db
from app.services import queue as queue_service
from app.services import recommend as recommend_service

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="校园食堂菜品推荐与排队预测平台",
              description="菜品推荐 + 排队查询与短时预测", version="1.0.0")

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

# 模块加载即初始化数据库（幂等：CREATE TABLE IF NOT EXISTS + 种子数据去重）
init_db()


def get_conn():
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


# ---------------- 基础数据 ----------------
@app.get("/api/health")
def health():
    return {"status": "ok", "time": datetime.now().isoformat(timespec="seconds")}


@app.get("/api/canteens")
def list_canteens(conn: sqlite3.Connection = Depends(get_conn)):
    rows = conn.execute("SELECT id, name, location, open_hours FROM canteens").fetchall()
    return [dict(r) for r in rows]


@app.get("/api/dishes")
def list_dishes(canteen_id: int | None = None, conn: sqlite3.Connection = Depends(get_conn)):
    if canteen_id is None:
        rows = conn.execute(
            "SELECT d.*, c.name AS canteen FROM dishes d JOIN canteens c ON c.id = d.canteen_id"
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT d.*, c.name AS canteen FROM dishes d JOIN canteens c ON c.id = d.canteen_id "
            "WHERE d.canteen_id = ?", (canteen_id,)
        ).fetchall()
    return [dict(r) for r in rows]


@app.get("/api/students")
def list_students(conn: sqlite3.Connection = Depends(get_conn)):
    rows = conn.execute("SELECT id, name, preferences, allergies FROM students").fetchall()
    return [dict(r) for r in rows]


# ---------------- 推荐 ----------------
@app.get("/api/recommendations/{student_id}")
def recommendations(student_id: int, top_k: int = 5,
                    conn: sqlite3.Connection = Depends(get_conn)):
    if top_k < 1 or top_k > 20:
        raise HTTPException(status_code=400, detail="top_k 需在 1~20 之间")
    stu = conn.execute("SELECT id, name FROM students WHERE id = ?", (student_id,)).fetchone()
    if stu is None:
        raise HTTPException(status_code=404, detail="学生不存在")
    return {"student": dict(stu),
            "items": recommend_service.recommend(conn, student_id, top_k)}


# ---------------- 下单 ----------------
class OrderIn(BaseModel):
    student_id: int
    dish_id: int
    rating: float | None = Field(default=None, ge=0, le=5)


@app.post("/api/orders", status_code=201)
def create_order(payload: OrderIn, conn: sqlite3.Connection = Depends(get_conn)):
    if conn.execute("SELECT 1 FROM students WHERE id = ?", (payload.student_id,)).fetchone() is None:
        raise HTTPException(status_code=404, detail="学生不存在")
    if conn.execute("SELECT 1 FROM dishes WHERE id = ?", (payload.dish_id,)).fetchone() is None:
        raise HTTPException(status_code=404, detail="菜品不存在")
    cur = conn.execute(
        "INSERT INTO orders (student_id, dish_id, created_at, rating) VALUES (?,?,?,?)",
        (payload.student_id, payload.dish_id,
         datetime.now().isoformat(timespec="seconds"), payload.rating),
    )
    conn.execute("UPDATE dishes SET popularity = popularity + 1 WHERE id = ?", (payload.dish_id,))
    conn.commit()
    return {"order_id": cur.lastrowid, "status": "created"}


@app.get("/api/orders")
def list_orders(student_id: int | None = None, conn: sqlite3.Connection = Depends(get_conn)):
    if student_id is None:
        rows = conn.execute(
            "SELECT o.id, o.student_id, o.dish_id, o.created_at, o.rating, d.name AS dish "
            "FROM orders o JOIN dishes d ON d.id = o.dish_id ORDER BY o.id DESC LIMIT 50"
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT o.id, o.student_id, o.dish_id, o.created_at, o.rating, d.name AS dish "
            "FROM orders o JOIN dishes d ON d.id = o.dish_id WHERE o.student_id = ? "
            "ORDER BY o.id DESC LIMIT 50", (student_id,)
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------- 排队 ----------------
@app.get("/api/queue/{canteen_id}")
def queue_now(canteen_id: int, conn: sqlite3.Connection = Depends(get_conn)):
    if conn.execute("SELECT 1 FROM canteens WHERE id = ?", (canteen_id,)).fetchone() is None:
        raise HTTPException(status_code=404, detail="食堂不存在")
    data = queue_service.current(conn, canteen_id)
    if data is None:
        raise HTTPException(status_code=404, detail="暂无排队数据")
    return data


@app.get("/api/queue/{canteen_id}/forecast")
def queue_forecast(canteen_id: int, horizon: int = 30,
                   conn: sqlite3.Connection = Depends(get_conn)):
    if horizon < 10 or horizon > 120:
        raise HTTPException(status_code=400, detail="horizon 需在 10~120 分钟之间")
    if conn.execute("SELECT 1 FROM canteens WHERE id = ?", (canteen_id,)).fetchone() is None:
        raise HTTPException(status_code=404, detail="食堂不存在")
    return {"canteen_id": canteen_id, "step_min": queue_service.STEP_MIN,
            "points": queue_service.forecast(conn, canteen_id, horizon)}


class QueueReportIn(BaseModel):
    queue_len: int = Field(ge=0, le=500)


@app.post("/api/queue/{canteen_id}/report")
def report_queue(canteen_id: int, payload: QueueReportIn,
                 conn: sqlite3.Connection = Depends(get_conn)):
    if conn.execute("SELECT 1 FROM canteens WHERE id = ?", (canteen_id,)).fetchone() is None:
        raise HTTPException(status_code=404, detail="食堂不存在")
    now = datetime.now()
    conn.execute(
        "INSERT INTO queue_logs (canteen_id, ts, queue_len, wait_min) VALUES (?,?,?,?)",
        (canteen_id, now.strftime("%Y-%m-%d %H:%M"), payload.queue_len,
         int(round(payload.queue_len * 0.8))),
    )
    conn.commit()
    return {"status": "reported", "queue_len": payload.queue_len}


# 静态前端（放在最后，避免覆盖 /api 路由）
if STATIC_DIR.exists():
    app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
