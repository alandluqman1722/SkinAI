from __future__ import annotations

import asyncio
import os
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

import app as skinai_api
from backend.firebase_auth import require_admin
from backend.medical_ai.provider_telemetry import (
    normalize_error_category,
    provider_call_status,
    log_provider_call,
)


class ProviderDiagnosticsTests(unittest.TestCase):
    def tearDown(self):
        skinai_api.app.dependency_overrides.clear()

    def _get(self, path: str) -> httpx.Response:
        async def request() -> httpx.Response:
            transport = httpx.ASGITransport(app=skinai_api.app)
            async with httpx.AsyncClient(
                transport=transport,
                base_url="http://test",
            ) as client:
                return await client.get(path)

        return asyncio.run(request())

    def test_provider_diagnostics_requires_admin_authentication(self):
        skinai_api.app.dependency_overrides.clear()
        response = self._get("/diagnostics/providers")

        self.assertEqual(response.status_code, 401)

    def test_admin_diagnostics_exposes_status_only_and_no_credentials(self):
        skinai_api.app.dependency_overrides[require_admin] = (
            lambda: {"uid": "admin-test"}
        )
        with (
            patch.dict(
                os.environ,
                {
                    "IVYAI_API_KEY": "",
                    "GEMINI_API_KEY": "",
                    "OPENFDA_API_KEY": "",
                },
            ),
            patch(
                "app.get_firebase_app",
                return_value=SimpleNamespace(project_id="test-project"),
            ),
        ):
            response = self._get("/diagnostics/providers")

        self.assertEqual(response.status_code, 200)
        providers = response.json()["providers"]
        self.assertFalse(providers["ivy_ai"]["configured"])
        self.assertEqual(
            providers["ivy_ai"]["last_error_category"],
            "not_configured",
        )
        self.assertFalse(providers["gemini"]["configured"])
        self.assertTrue(providers["openfda"]["configured"])
        self.assertTrue(providers["firebase_admin"]["configured"])
        self.assertNotIn("prompt", response.text.lower())
        self.assertNotIn("test-api-key", response.text)

    def test_error_categories_are_normalized_and_last_status_is_safe(self):
        started_at = time.perf_counter()
        log_provider_call(
            provider="Category test",
            stage="unit_test",
            status_code=429,
            started_at=started_at,
            error_category="rate_limited",
        )

        self.assertEqual(normalize_error_category("credentials_rejected"), "auth_failed")
        self.assertEqual(normalize_error_category("read_timeout"), "timeout")
        self.assertEqual(
            provider_call_status("Category test"),
            {
                "last_status": 429,
                "last_error_category": "quota_exceeded",
            },
        )


if __name__ == "__main__":
    unittest.main()
