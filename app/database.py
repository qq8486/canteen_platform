"""SQLite 数据层：建表 + 种子数据（食堂、菜品、学生、排队日志）。"""
from __future__ import annotations

import os
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

_DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "canteen.db"
DB_PATH = Path(os.environ.get("CANTEEN_DB", _DEFAULT_DB))

SCHEMA = """
CREATE TABLE IF NOT EXISTS canteens (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, location TEXT, open_hours TEXT
);
CREATE TABLE IF NOT EXISTS dishes (
    id INTEGER PRIMARY KEY, canteen_id INTEGER NOT NULL, name TEXT NOT NULL,
    category TEXT, price REAL, tags TEXT, rating REAL, popularity INTEGER,
    FOREIGN KEY (canteen_id) REFERENCES canteens(id)
);
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    preferences TEXT, allergies TEXT
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER, dish_id INTEGER,
    created_at TEXT, rating REAL
);
CREATE TABLE IF NOT EXISTS queue_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT, canteen_id INTEGER,
    ts TEXT NOT NULL, queue_len INTEGER NOT NULL, wait_min INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_queue ON queue_logs(canteen_id, ts);
"""

CANTEENS = [
    (1, "第一食堂（西区）", "西区生活广场 1 层", "06:30-20:00"),
    (2, "第二食堂（东区）", "东区学生公寓旁", "06:30-19:30"),
    (3, "清真食堂（北区）", "北区 3 号楼", "07:00-19:00"),
]

# (id, canteen_id, 名称, 分类, 价格, 标签, 评分, 人气)
DISHES = [
    (1, 1, "红烧牛肉面", "面食", 12.0, "高蛋白,主食,热销", 4.7, 980),
    (2, 1, "番茄鸡蛋盖饭", "盖饭", 9.0, "素食,清淡,主食", 4.5, 760),
    (3, 1, "黄焖鸡米饭", "盖饭", 14.0, "高蛋白,辣,主食", 4.6, 890),
    (4, 1, "清炒时蔬", "小炒", 5.0, "素食,清淡", 4.2, 320),
    (5, 1, "紫菜蛋花汤", "汤品", 3.0, "清淡,素食", 4.1, 410),
    (6, 1, "香辣鸡腿堡", "小吃", 10.0, "辣,高蛋白", 4.3, 620),
    (7, 2, "麻辣香锅", "小炒", 18.0, "辣,热销", 4.8, 1120),
    (8, 2, "清蒸鲈鱼", "小炒", 16.0, "高蛋白,清淡", 4.6, 540),
    (9, 2, "扬州炒饭", "主食", 10.0, "主食,素食", 4.4, 700),
    (10, 2, "酸辣土豆丝", "小炒", 6.0, "素食,辣", 4.3, 580),
    (11, 2, "玉米排骨汤", "汤品", 7.0, "清淡,高蛋白", 4.5, 460),
    (12, 2, "肉夹馍", "小吃", 8.0, "主食,高蛋白", 4.2, 650),
    (13, 3, "手抓羊肉饭", "主食", 20.0, "高蛋白,热销", 4.7, 610),
    (14, 3, "大盘鸡拌面", "面食", 18.0, "辣,主食,高蛋白", 4.6, 720),
    (15, 3, "凉拌黄瓜", "凉菜", 4.0, "素食,清淡", 4.0, 290),
    (16, 3, "烤包子", "小吃", 6.0, "高蛋白", 4.4, 480),
    (17, 3, "酸奶", "饮品", 5.0, "清淡,素食", 4.3, 350),
    (18, 3, "羊肉汤", "汤品", 12.0, "高蛋白,清淡", 4.5, 400),
]

STUDENTS = [
    (1, "张三", "辣,高蛋白", ""),
    (2, "李四", "清淡,素食", ""),
    (3, "王五", "高蛋白,主食", "辣"),
    (4, "赵六", "清淡,汤品", ""),
    (5, "钱七", "辣,小吃", "素食"),
]

# 各食堂的人流强度系数，用于生成合成排队日志
_PEAK = {1: 1.0, 2: 1.2, 3: 0.7}


def _queue_len_at(canteen_id: int, dt: datetime) -> int:
    """按时间段生成排队人数：午高峰 11:30-13:00、晚高峰 17:00-18:30。"""
    h, m = dt.hour, dt.minute
    minute = h * 60 + m
    base = 2
    if 11 * 60 + 30 <= minute <= 13 * 60:
        base = 18
    elif 17 * 60 <= minute <= 18 * 60 + 30:
        base = 14
    elif 7 * 60 <= minute <= 8 * 60 + 30:
        base = 10
    elif 6 * 60 + 30 <= minute <= 9 * 60:
        base = 5
    elif 13 * 60 < minute <= 14 * 60:
        base = 6
    scale = _PEAK.get(canteen_id, 1.0)
    noise = random.randint(-min(3, base), min(3, base)) if base > 2 else 0
    value = int(base * scale) + noise
    return max(value, 0)


def seed(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.executemany("INSERT OR REPLACE INTO canteens VALUES (?,?,?,?)", CANTEENS)
    cur.executemany("INSERT OR REPLACE INTO dishes VALUES (?,?,?,?,?,?,?,?)", DISHES)
    cur.executemany("INSERT OR REPLACE INTO students VALUES (?,?,?,?)", STUDENTS)

    # 若已有排队日志则跳过，避免重复生成
    if cur.execute("SELECT COUNT(*) FROM queue_logs").fetchone()[0] > 0:
        conn.commit()
        return

    random.seed(42)
    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    start = now - timedelta(days=2)
    rows = []
    t = start
    while t <= now:
        if 6 <= t.hour <= 21:
            for cid in (1, 2, 3):
                q = _queue_len_at(cid, t)
                rows.append((cid, t.strftime("%Y-%m-%d %H:%M"), q, int(round(q * 0.8))))
        t += timedelta(minutes=10)
    cur.executemany("INSERT INTO queue_logs (canteen_id, ts, queue_len, wait_min) VALUES (?,?,?,?)", rows)
    conn.commit()


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = connect()
    conn.executescript(SCHEMA)
    seed(conn)
    conn.close()
