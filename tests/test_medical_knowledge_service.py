from __future__ import annotations

import asyncio
import base64
import os
import unittest
from unittest.mock import patch

import httpx

import backend.medical_ai.medical_knowledge_service as medical_knowledge

_OPENFDA_RESPONSE = {
    "results": [
        {
            "indications_and_usage": ["Pain reliever."],
            "openfda": {
                "generic_name": ["ACETAMINOPHEN"],
                "product_type": ["HUMAN OTC DRUG"],
                "substance_name": ["ACETAMINOPHEN"],
            },
        }
    ]
}


class MedicalKnowledgeServiceTests(unittest.TestCase):
    def _lookup(self, api_key: str) -> tuple[dict[str, object] | None, httpx.Request]:
        seen: dict[str, httpx.Request] = {}

        def responder(request: httpx.Request) -> httpx.Response:
            seen["request"] = request
            return httpx.Response(200, json=_OPENFDA_RESPONSE)

        transport = httpx.MockTransport(responder)
        original_client = medical_knowledge.httpx.AsyncClient

        def client_factory(*args, **kwargs):
            return original_client(*args, transport=transport, **kwargs)

        with (
            patch.dict(os.environ, {"OPENFDA_API_KEY": api_key}),
            patch.object(
                medical_knowledge.httpx,
                "AsyncClient",
                side_effect=client_factory,
            ),
        ):
            result = asyncio.run(
                medical_knowledge.MedicalKnowledgeService()._openfda_label(
                    "acetaminophen"
                )
            )
        return result, seen["request"]

    def test_reads_category_from_openfda_annotation(self):
        result, _ = self._lookup("")

        if result is None:
            self.fail("Expected an openFDA label result.")
        self.assertEqual(result["category"], "HUMAN OTC DRUG")
        self.assertEqual(result["active_ingredients"], ["ACETAMINOPHEN"])
        self.assertEqual(result["intended_uses"], ["Pain reliever."])

    def test_api_key_uses_basic_auth_not_url_parameters(self):
        api_key = "unit-test-openfda-key"
        with self.assertLogs(
            "backend.medical_ai.provider_telemetry",
            level="INFO",
        ) as captured:
            result, request = self._lookup(api_key)

        expected_auth = base64.b64encode(f"{api_key}:".encode()).decode()
        self.assertEqual(request.headers["authorization"], f"Basic {expected_auth}")
        self.assertNotIn(api_key, str(request.url))
        self.assertNotIn("api_key", request.url.params)
        self.assertNotIn(api_key, repr(result))
        self.assertNotIn(api_key, "\n".join(captured.output))

    def test_openfda_lookup_works_without_an_api_key(self):
        result, request = self._lookup("")

        if result is None:
            self.fail("Expected an openFDA label result without authentication.")
        self.assertNotIn("authorization", request.headers)
