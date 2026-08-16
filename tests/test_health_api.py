"""Health check endpoint tests."""

import allure
import pytest


@allure.feature("健康检查")
@allure.story("GET /api/health")
class TestHealthApi:
    """Smoke tests for the health endpoint."""

    @allure.title("服务健康检查返回 ok")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_health(self, client):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"
        assert body["service"] == "ci-demo-api"

    @allure.title("??????? JSON")
    def test_health_content_type(self, client):
        resp = client.get("/api/health")
        assert resp.headers["Content-Type"].startswith("application/json")
