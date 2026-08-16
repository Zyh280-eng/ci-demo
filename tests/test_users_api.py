"""User management endpoint tests (data-driven from data/users.json)."""

import json
import os

import allure
import pytest

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "users.json")


def load_users() -> list[dict]:
    """Load test data for user cases."""
    with open(DATA_FILE, encoding="utf-8") as fh:
        return json.load(fh)["users"]


@allure.feature("用户管理")
class TestUsersApi:
    """Tests for the /api/users endpoints."""

    @allure.story("GET /api/users")
    @allure.title("获取用户列表")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_list_users(self, client):
        resp = client.get("/api/users")
        assert resp.status_code == 200
        users = resp.json()["data"]
        names = {u["name"] for u in users}
        assert {"Alice", "Bob", "Carol"} <= names

    @allure.story("GET /api/users/{id}")
    @allure.title("按 id 查询用户")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("user", load_users(), ids=lambda u: f"{u['id']}-{u['name']}")
    def test_get_user_by_id(self, client, user):
        resp = client.get(f"/api/users/{user['id']}")
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["id"] == user["id"]
        assert data["name"] == user["name"]
        assert data["role"] == user["role"]

    @allure.story("GET /api/users/{id}")
    @allure.title("查询不存在的用户返回 404")
    @pytest.mark.parametrize("user_id", [999, 1000])
    def test_get_user_not_found(self, client, user_id):
        resp = client.get(f"/api/users/{user_id}")
        assert resp.status_code == 404
        assert resp.json()["code"] == 404

    @allure.story("POST /api/users")
    @allure.title("创建新用户")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_user(self, client):
        resp = client.post("/api/users", json={"name": "Dave", "role": "developer"})
        assert resp.status_code == 201
        user = resp.json()["data"]
        assert user["name"] == "Dave"
        assert user["role"] == "developer"
        assert resp.headers["Location"] == f"/api/users/{user['id']}"

    @allure.story("POST /api/users")
    @allure.title("缺少 name 时创建用户返回 400")
    @pytest.mark.parametrize("payload", [{"role": "admin"}, {}], ids=["no-name", "empty-body"])
    def test_create_user_missing_name(self, client, payload):
        resp = client.post("/api/users", json=payload)
        assert resp.status_code == 400
        assert "name is required" in resp.json()["message"]
