from __future__ import annotations

import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException

from backend.skinchat_service import NewMessage, send_message


class _Snapshot:
    def __init__(self, data=None, document_id=None):
        self.exists = data is not None
        self._data = data or {}
        self.id = document_id

    def to_dict(self):
        return dict(self._data)


class _Document:
    def __init__(self, collection, document_id):
        self._collection = collection
        self.id = document_id

    def get(self):
        return _Snapshot(self._collection.records.get(self.id), self.id)

    def set(self, data):
        self._collection.records[self.id] = dict(data)


class _Query:
    def __init__(self, collection):
        self._collection = collection

    def limit(self, _limit):
        return self

    def stream(self):
        return [
            _Snapshot(record, document_id)
            for document_id, record in self._collection.records.items()
        ]


class _Messages:
    def __init__(self):
        self.records = {}

    def document(self, document_id):
        return _Document(self, document_id)

    def order_by(self, *_args, **_kwargs):
        return _Query(self)


class _ConversationReference:
    def __init__(self):
        self.messages = _Messages()
        self.updated = {}

    def collection(self, name):
        if name != "messages":
            raise AssertionError("Unexpected subcollection.")
        return self.messages

    def update(self, record):
        self.updated.update(record)


class SkinChatServiceTests(unittest.TestCase):
    def test_missing_external_consent_is_rejected_before_storage_or_limits(self):
        request = NewMessage(content="How can I care for oily skin?")
        provider = AsyncMock()
        with (
            patch("backend.skinchat_service._check_rate_limit") as rate_limit,
            patch("backend.skinchat_service._conversation") as conversation,
            patch(
                "backend.skinchat_service.GeminiProvider",
                return_value=provider,
            ),
        ):
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(
                    send_message(
                        "conversation-1",
                        request,
                        {"uid": "test-user"},
                    )
                )

        self.assertEqual(raised.exception.status_code, 403)
        self.assertEqual(
            raised.exception.detail,
            "Explicit Gemini processing consent is required.",
        )
        rate_limit.assert_not_called()
        conversation.assert_not_called()
        provider.generate_answer.assert_not_awaited()

    def test_general_question_sends_only_current_text_to_gemini(self):
        question = "How can I care for oily skin?"
        reference = _ConversationReference()
        scan_context = {
            "detected_condition": "private scan context",
            "summary": "private summary",
        }
        provider = AsyncMock()
        provider.generate_answer.return_value = "Use a gentle cleanser."
        request = NewMessage(
            content=question,
            client_message_id="message-1",
            language="en",
            external_processing_consent=True,
        )

        with (
            patch("backend.skinchat_service._check_rate_limit"),
            patch(
                "backend.skinchat_service._conversation",
                return_value=(reference, {"scan_context": scan_context}),
            ),
            patch("backend.skinchat_service._reserve_daily_message"),
            patch(
                "backend.skinchat_service.GeminiProvider",
                return_value=provider,
            ),
        ):
            response = asyncio.run(
                send_message(
                    "conversation-1",
                    request,
                    {"uid": "test-user"},
                )
            )

        provider.generate_answer.assert_awaited_once_with(question)
        self.assertEqual(
            response["reply"]["content"],
            "Use a gentle cleanser.",
        )
        self.assertNotIn("private scan context", repr(response))

    def test_emergency_and_diagnosis_replies_do_not_call_gemini(self):
        for question in (
            "I have difficulty breathing",
            "Can you diagnose this spot from my photo?",
        ):
            with self.subTest(question=question):
                reference = _ConversationReference()
                provider = AsyncMock()
                request = NewMessage(
                    content=question,
                    client_message_id="message-1",
                    language="en",
                    external_processing_consent=True,
                )
                with (
                    patch("backend.skinchat_service._check_rate_limit"),
                    patch(
                        "backend.skinchat_service._conversation",
                        return_value=(reference, {}),
                    ),
                    patch("backend.skinchat_service._reserve_daily_message"),
                    patch(
                        "backend.skinchat_service.GeminiProvider",
                        return_value=provider,
                    ),
                ):
                    response = asyncio.run(
                        send_message(
                            "conversation-1",
                            request,
                            {"uid": "test-user"},
                        )
                    )

                provider.generate_answer.assert_not_awaited()
                self.assertTrue(response["reply"]["content"])


if __name__ == "__main__":
    unittest.main()
