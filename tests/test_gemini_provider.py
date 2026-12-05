from __future__ import annotations

import asyncio
import json
import os
import unittest
from unittest.mock import AsyncMock, patch

import httpx
from fastapi import HTTPException

from backend.gemini_provider import GEMINI_MODEL, GeminiProvider

_QUESTION = "How can I care for oily skin?"
_ANSWER = "Use a gentle cleanser and avoid harsh scrubbing."
_VALID_RESPONSE = {
    "candidates": [
        {
            "content": {
                "parts": [{"text": _ANSWER}],
                "role": "model",
            }
        }
    ],
    "usageMetadata": {
        "promptTokenCount": 11,
        "candidatesTokenCount": 12,
        "totalTokenCount": 23,
    },
}


class GeminiProviderTests(unittest.TestCase):
    def _provider(self, responder, *, sleeper=None):
        transport = httpx.MockTransport(responder)
        return GeminiProvider(
            transport=transport,
            sleeper=sleeper or AsyncMock(),
        )

    def test_sends_only_current_question_and_parses_answer_and_usage(self):
        seen: dict[str, object] = {}

        def responder(request: httpx.Request) -> httpx.Response:
            seen["url"] = str(request.url)
            seen["headers"] = request.headers
            payload = json.loads(request.content)
            seen["payload"] = payload
            return httpx.Response(200, json=_VALID_RESPONSE)

        provider = self._provider(responder)
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-gemini-key"}):
            with self.assertLogs(
                "backend.medical_ai.provider_telemetry",
                level="INFO",
            ) as captured:
                answer = asyncio.run(provider.generate_answer(_QUESTION))

        payload = seen["payload"]
        self.assertEqual(answer, _ANSWER)
        self.assertIn(GEMINI_MODEL, str(seen["url"]))
        self.assertNotIn("test-gemini-key", str(seen["url"]))
        self.assertEqual(seen["headers"]["x-goog-api-key"], "test-gemini-key")
        self.assertEqual(
            payload["contents"],
            [{"role": "user", "parts": [{"text": _QUESTION}]}],
        )
        self.assertNotIn("history", payload)
        self.assertNotIn("scan_context", payload)
        self.assertNotIn("image", payload)
        logs = "\n".join(captured.output)
        self.assertIn('"prompt_tokens":11', logs)
        self.assertIn('"output_tokens":12', logs)
        self.assertIn('"total_tokens":23', logs)
        self.assertNotIn(_QUESTION, logs)
        self.assertNotIn(_ANSWER, logs)
        self.assertNotIn("test-gemini-key", logs)

    def test_missing_or_misnamed_key_is_not_configured(self):
        for environment in ({}, {"GEMINI_KEY": "wrong-name"}):
            with self.subTest(environment=tuple(environment)):
                provider = self._provider(
                    lambda _: self.fail("Provider must not be called.")
                )
                with patch.dict(os.environ, environment, clear=True):
                    with self.assertRaises(HTTPException) as raised:
                        asyncio.run(provider.generate_answer(_QUESTION))
                self.assertEqual(raised.exception.status_code, 503)
                self.assertEqual(
                    raised.exception.headers["X-SkinAI-Error-Category"],
                    "not_configured",
                )

    def test_transient_503_retries_once_with_backoff(self):
        attempts = 0
        sleeper = AsyncMock()

        def responder(_: httpx.Request) -> httpx.Response:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                return httpx.Response(503)
            return httpx.Response(200, json=_VALID_RESPONSE)

        provider = self._provider(responder, sleeper=sleeper)

        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-gemini-key"}):
            answer = asyncio.run(provider.generate_answer(_QUESTION))

        self.assertEqual(answer, _ANSWER)
        self.assertEqual(attempts, 2)
        sleeper.assert_awaited_once_with(0.25)

    def test_timeout_and_upstream_statuses_map_to_safe_categories(self):
        request = httpx.Request(
            "POST",
            "https://generativelanguage.googleapis.com/",
        )
        cases = (
            (httpx.Response(401), 503, "auth_failed"),
            (httpx.Response(429), 429, "quota_exceeded"),
            (httpx.Response(504), 504, "timeout"),
            (httpx.Response(400), 400, "bad_request"),
        )
        for outcome, expected_status, expected_category in cases:
            with self.subTest(category=expected_category):
                provider = self._provider(lambda _: outcome)
                with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
                    with self.assertRaises(HTTPException) as raised:
                        asyncio.run(provider.generate_answer(_QUESTION))
                self.assertEqual(raised.exception.status_code, expected_status)
                self.assertEqual(
                    raised.exception.headers["X-SkinAI-Error-Category"],
                    expected_category,
                )

        timeout_attempts = 0
        sleeper = AsyncMock()

        def timeout_responder(_: httpx.Request) -> httpx.Response:
            nonlocal timeout_attempts
            timeout_attempts += 1
            raise httpx.ReadTimeout("private timeout detail", request=request)

        provider = self._provider(timeout_responder, sleeper=sleeper)
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(provider.generate_answer(_QUESTION))
        self.assertEqual(timeout_attempts, 2)
        sleeper.assert_awaited_once_with(0.25)
        self.assertEqual(raised.exception.status_code, 504)
        self.assertEqual(
            raised.exception.headers["X-SkinAI-Error-Category"],
            "timeout",
        )
        self.assertNotIn("private timeout detail", raised.exception.detail)

    def test_invalid_provider_response_is_not_replaced_with_a_fake_answer(self):
        provider = self._provider(lambda _: httpx.Response(200, json={"candidates": []}))
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(provider.generate_answer(_QUESTION))
        self.assertEqual(raised.exception.status_code, 503)
        self.assertEqual(
            raised.exception.headers["X-SkinAI-Error-Category"],
            "unavailable",
        )


if __name__ == "__main__":
    unittest.main()
