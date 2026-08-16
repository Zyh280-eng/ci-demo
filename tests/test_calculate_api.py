"""Calculator API endpoint tests."""

import allure
import pytest


@allure.feature("计算接口")
class TestCalculateApi:
    """Tests for the /api/calculate endpoints."""

    @allure.story("GET /api/calculate")
    @allure.title("GET 计算 {op}: {a} {op} {b} = {expected}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.parametrize(
        ("op", "a", "b", "expected"),
        [
            ("add", 2, 3, 5),
            ("subtract", 5, 3, 2),
            ("multiply", 4, 3, 12),
            ("divide", 9, 2, 4.5),
        ],
        ids=["add", "subtract", "multiply", "divide"],
    )
    def test_calculate_get(self, client, op, a, b, expected):
        resp = client.get("/api/calculate", params={"op": op, "a": a, "b": b})
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["op"] == op
        assert data["result"] == expected

    @allure.story("POST /api/calculate")
    @allure.title("POST 计算 {op}: {a} {op} {b} = {expected}")
    @pytest.mark.parametrize(
        ("op", "a", "b", "expected"),
        [("add", 1, 1, 2), ("divide", 10, 4, 2.5)],
        ids=["add", "divide"],
    )
    def test_calculate_post(self, client, op, a, b, expected):
        resp = client.post("/api/calculate", json={"op": op, "a": a, "b": b})
        assert resp.status_code == 200
        assert resp.json()["data"]["result"] == expected

    @allure.story("GET /api/calculate")
    @allure.title("除以零返回 400")
    @allure.severity(allure.severity_level.NORMAL)
    def test_divide_by_zero(self, client):
        resp = client.get("/api/calculate", params={"op": "divide", "a": 1, "b": 0})
        assert resp.status_code == 400
        assert "Cannot divide by zero" in resp.json()["message"]

    @allure.story("GET /api/calculate")
    @allure.title("不支持的操作符返回 400")
    def test_unsupported_op(self, client):
        resp = client.get("/api/calculate", params={"op": "mod", "a": 5, "b": 2})
        assert resp.status_code == 400
        assert "unsupported operation" in resp.json()["message"]

    @allure.story("POST /api/calculate")
    @allure.title("非法 JSON 请求体返回 400")
    def test_invalid_json(self, client):
        resp = client.post(
            "/api/calculate",
            data="{not json",
            headers={"Content-Type": "application/json"},
        )
        assert resp.status_code == 400
        assert "invalid JSON" in resp.json()["message"]

    @allure.story("未知路由")
    @allure.title("未知路由返回 404")
    def test_unknown_route(self, client):
        assert client.get("/api/nope").status_code == 404
        assert client.put("/api/nope").status_code == 404
        assert client.delete("/api/nope").status_code == 404
