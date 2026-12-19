import asyncio
import unittest
from unittest.mock import patch

import httpx
from starlette.requests import Request

from src.main import app
from src.routes.ip_routes import get_current_ip_info

ASGIHttpClient = httpx.AsyncClient


def make_request(client_ip: str) -> Request:
    return Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/api/ip",
            "raw_path": b"/api/ip",
            "query_string": b"",
            "headers": [],
            "client": (client_ip, 12345),
            "server": ("localhost", 8000),
        }
    )


class FakeResponse:
    def __init__(self, data: dict):
        self.data = data

    def raise_for_status(self):
        return None

    def json(self):
        return self.data


class FakeClient:
    def __init__(self, response: FakeResponse):
        self.response = response
        self.requested_url = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return None

    async def get(self, url: str):
        self.requested_url = url
        return self.response


class IPInfoTests(unittest.TestCase):
    def test_api_ip_route_is_registered(self):
        client = FakeClient(
            FakeResponse(
                {
                    "success": True,
                    "country_code": "AF",
                    "city": "Kabul",
                }
            )
        )

        async def make_request():
            async with ASGIHttpClient(
                transport=httpx.ASGITransport(
                    app=app,
                    client=("8.8.8.8", 12345),
                ),
                base_url="http://testserver",
            ) as test_client:
                return await test_client.get("/api/ip")

        with patch("src.routes.ip_routes.httpx.AsyncClient", return_value=client):
            response = asyncio.run(make_request())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "found")

    def test_returns_kabul_location_for_public_kabul_ip(self):
        client = FakeClient(
            FakeResponse(
                {
                    "success": True,
                    "country_code": "AF",
                    "city": "Kabul",
                    "region": "Kabul",
                    "latitude": 34.52,
                    "longitude": 69.18,
                    "timezone": {"id": "Asia/Kabul"},
                }
            )
        )
        with patch("src.routes.ip_routes.httpx.AsyncClient", return_value=client):
            result = asyncio.run(get_current_ip_info(make_request("8.8.8.8")))

        self.assertEqual(result.status, "found")
        self.assertEqual(result.ip, "8.8.8.8")
        self.assertEqual(result.timezone, "Asia/Kabul")
        self.assertTrue(result.is_kabul)
        self.assertEqual(client.requested_url, "https://ipwho.is/8.8.8.8")

    def test_does_not_call_provider_for_private_ip(self):
        with patch("src.routes.ip_routes.httpx.AsyncClient") as async_client:
            result = asyncio.run(get_current_ip_info(make_request("127.0.0.1")))

        self.assertEqual(result.status, "not_found")
        async_client.assert_not_called()

    def test_returns_not_found_outside_afghanistan(self):
        client = FakeClient(
            FakeResponse(
                {
                    "success": True,
                    "country_code": "US",
                    "city": "Mountain View",
                }
            )
        )
        with patch("src.routes.ip_routes.httpx.AsyncClient", return_value=client):
            result = asyncio.run(get_current_ip_info(make_request("8.8.8.8")))

        self.assertEqual(result.status, "not_found")
        self.assertFalse(result.is_afghanistan)


if __name__ == "__main__":
    unittest.main()
