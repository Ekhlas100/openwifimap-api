import asyncio
import unittest

import httpx

from src.main import app


class PropertySearchTests(unittest.TestCase):
    def request(self, path: str) -> httpx.Response:
        async def make_request():
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app),
                base_url="http://testserver",
            ) as client:
                return await client.get(path)

        return asyncio.run(make_request())

    def test_returns_all_sample_properties_by_default(self):
        response = self.request("/api/search")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_found"], 5)

    def test_filters_by_property_type(self):
        response = self.request("/api/search?property_type=کرایه")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_found"], 2)
        self.assertTrue(
            all(item["type"] == "کرایه" for item in response.json()["properties"])
        )

    def test_returns_empty_list_for_city_without_sample_data(self):
        response = self.request("/api/search?city=Herat")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_found"], 0)
        self.assertEqual(response.json()["properties"], [])


if __name__ == "__main__":
    unittest.main()
