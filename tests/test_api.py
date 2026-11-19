"""API 与核心业务逻辑的单元测试。"""
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_list_canteens_and_dishes():
    c = client.get("/api/canteens")
    assert c.status_code == 200 and len(c.json()) >= 3
    d = client.get("/api/dishes")
    assert d.status_code == 200 and len(d.json()) >= 10


def test_recommendations_exclude_allergies():
    """学生 3 对辣过敏，推荐结果中不能出现带“辣”标签的菜。"""
    r = client.get("/api/recommendations/3?top_k=10")
    assert r.status_code == 200
    items = r.json()["items"]
    assert 1 <= len(items) <= 10
    for it in items:
        assert "辣" not in it["tags"]


def test_recommendations_prefer_matching_tags():
    """学生 2 偏好清淡/素食，前 3 条应至少有一条命中偏好标签。"""
    items = client.get("/api/recommendations/2?top_k=3").json()["items"]
    assert any(("清淡" in it["tags"]) or ("素食" in it["tags"]) for it in items)


def test_recommendation_unknown_student_404():
    assert client.get("/api/recommendations/999").status_code == 404


def test_recommendation_top_k_validation():
    assert client.get("/api/recommendations/1?top_k=0").status_code == 400


def test_create_order_updates_popularity():
    before = {d["id"]: d["popularity"] for d in client.get("/api/dishes").json()}
    r = client.post("/api/orders", json={"student_id": 1, "dish_id": 1})
    assert r.status_code == 201
    after = {d["id"]: d["popularity"] for d in client.get("/api/dishes").json()}
    assert after[1] == before[1] + 1


def test_create_order_invalid_dish():
    assert client.post("/api/orders", json={"student_id": 1, "dish_id": 9999}).status_code == 404


def test_queue_current_and_forecast():
    now = client.get("/api/queue/1")
    assert now.status_code == 200
    assert {"ts", "queue_len", "wait_min"} <= set(now.json())

    fc = client.get("/api/queue/1/forecast?horizon=30")
    assert fc.status_code == 200
    body = fc.json()
    assert len(body["points"]) == 3
    for p in body["points"]:
        assert p["predicted_queue"] >= 0
        assert p["predicted_wait_min"] >= 0


def test_forecast_horizon_validation():
    assert client.get("/api/queue/1/forecast?horizon=5").status_code == 400


def test_report_queue_appends_log():
    r = client.post("/api/queue/1/report", json={"queue_len": 12})
    assert r.status_code == 200
    now = client.get("/api/queue/1").json()
    assert now["queue_len"] == 12


def test_queue_unknown_canteen_404():
    assert client.get("/api/queue/999").status_code == 404
