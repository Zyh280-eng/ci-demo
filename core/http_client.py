"""HTTP client wrapper based on `requests`, with Allure reporting."""

import json
import logging

import allure
import requests

logger = logging.getLogger(__name__)


class HttpClient:
    """A thin `requests` wrapper that attaches traffic details to Allure."""

    def __init__(self, base_url: str, timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "ci-demo-api-tests"})

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        """Send a request and attach request/response details to Allure."""
        url = f"{self.base_url}{path}"
        with allure.step(f"{method.upper()} {url}"):
            self._attach_request(method, url, kwargs)
            response = self.session.request(method, url, **kwargs)
            self._attach_response(response)
            logger.info("%s %s -> %s", method.upper(), url, response.status_code)
            return response

    def get(self, path: str, **kwargs) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self.request("DELETE", path, **kwargs)

    @staticmethod
    def _attach_request(method: str, url: str, kwargs: dict) -> None:
        body = kwargs.get("json") if kwargs.get("json") is not None else kwargs.get("data")
        lines = [f"{method.upper()} {url}"]
        if kwargs.get("params"):
            lines.append(f"params: {json.dumps(kwargs['params'], ensure_ascii=False)}")
        if body is not None:
            text = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)
            lines.append(f"body: {text}")
        allure.attach("\n".join(lines), name="Request", attachment_type=allure.attachment_type.TEXT)

    @staticmethod
    def _attach_response(response: requests.Response) -> None:
        try:
            payload = json.dumps(response.json(), ensure_ascii=False, indent=2)
        except ValueError:
            payload = response.text or "(empty body)"
        allure.attach(
            f"status: {response.status_code}\nreason: {response.reason}\n\n{payload}",
            name="Response",
            attachment_type=allure.attachment_type.TEXT,
        )
