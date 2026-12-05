from __future__ import annotations

import json
import logging
import threading
import time
from typing import Any

_logger = logging.getLogger(__name__)
_status_lock = threading.Lock()
_last_provider_calls: dict[str, dict[str, int | str | None]] = {}
_ERROR_CATEGORIES = {
    "auth_failed",
    "bad_request",
    "network",
    "not_configured",
    "quota_exceeded",
    "timeout",
    "unavailable",
}
_ERROR_CATEGORY_ALIASES = {
    "credentials_rejected": "auth_failed",
    "invalid_key": "auth_failed",
    "invalid_image": "bad_request",
    "invalid_request": "bad_request",
    "rate_limited": "quota_exceeded",
    "transport_error": "network",
    "transport": "network",
    "connect_timeout": "timeout",
    "read_timeout": "timeout",
    "provider_error": "unavailable",
    "http_error": "unavailable",
    "invalid_json": "unavailable",
    "invalid_response": "unavailable",
    "oversized_response": "unavailable",
    "not_found": "unavailable",
    "no_match": "unavailable",
}


def normalize_error_category(category: str | None) -> str | None:
    if category is None:
        return None
    if category in _ERROR_CATEGORIES:
        return category
    return _ERROR_CATEGORY_ALIASES.get(category, "unavailable")


def provider_call_status(provider: str) -> dict[str, int | str | None]:
    with _status_lock:
        return dict(
            _last_provider_calls.get(
                provider,
                {"last_status": None, "last_error_category": None},
            )
        )


def log_provider_call(
    *,
    provider: str,
    stage: str,
    status_code: int | None,
    started_at: float,
    error_category: str | None = None,
    prompt_tokens: int | None = None,
    output_tokens: int | None = None,
    total_tokens: int | None = None,
) -> None:
    elapsed_ms = round((time.perf_counter() - started_at) * 1000)
    normalized_category = normalize_error_category(error_category)
    event: dict[str, Any] = {
        "event": "medical_provider_call",
        "provider": provider,
        "stage": stage,
        "http_status": status_code,
        "elapsed_ms": elapsed_ms,
        "error_category": normalized_category,
    }
    if prompt_tokens is not None:
        event["prompt_tokens"] = prompt_tokens
    if output_tokens is not None:
        event["output_tokens"] = output_tokens
    if total_tokens is not None:
        event["total_tokens"] = total_tokens
    with _status_lock:
        _last_provider_calls[provider] = {
            "last_status": status_code,
            "last_error_category": normalized_category,
        }
    _logger.log(
        logging.WARNING if normalized_category else logging.INFO,
        json.dumps(event, separators=(",", ":"), sort_keys=True),
    )
