# SkinAI External API Integration Audit

**Audit date:** 2026-11-27

## Executive summary

| Provider | Status in this repository | Runtime finding |
| --- | --- | --- |
| Ivy AI / ScanSkinAI | Implemented and called for skin screening | The live path is enabled (`MOCK_API=0`), but `IVYAI_API_KEY` is not configured in the local `.env` or process environment. Live requests therefore cannot authenticate and return a configuration error. |
| openFDA | Implemented and called conditionally for medication references | `OPENFDA_API_KEY` is configured server-side in `.env`. A live unauthenticated medication-label lookup also succeeded, so the endpoint can be used without that key within its published quota. |
| Gemini | Not implemented or configured | No Gemini client, endpoint, model, key configuration, or feature call was found. No Gemini request was attempted. |

No provider was changed or substituted. The three credentials pasted into the conversation were not used for testing. Because they have been exposed, revoke or rotate all three before relying on them.

## Ivy AI / ScanSkinAI

### Integration and request contract

The backend uses `IvyAIProvider` from both the skin-screening `/analyze` route and the medical-assessment flow. The configured URL is `https://scanskinai.aihealthpred.com/api/detect/`. Ivy AI's current product documentation describes that ScanSkinAI endpoint as its Skin Disease Detection API, version 2.0; it is not a second active provider.

The implementation:

- Converts uploaded images to JPEG before calling the provider.
- Sends `POST` multipart form data with the `input_image` file and an `X-API-KEY` header.
- Validates the returned `result`, `confidence` (0–100), and `summary` fields before returning them to the application.
- Applies bounded timeouts and maps provider/network failures to sanitized application errors. HTTP 429 is surfaced as rate limiting; there is no automatic retry.

The provider documents optional clinical-context form fields. SkinAI deliberately does **not** forward those fields: the localized consent text states that only the skin image is sent to Ivy AI and that entered details are used in a deterministic summary. This is an existing privacy boundary, not a dropped integration field, and it has been preserved.

### Configuration and verification

`MOCK_API=0` and `MEDICAL_ASSESSMENT_ENABLED=true` are set in the local configuration. `IVYAI_API_KEY` is absent from both `.env` and the current process environment. A live Ivy request was therefore not attempted; the supplied conversation credential was not copied into configuration or tested. With mock mode disabled, a real screening call requires a newly rotated server-side `IVYAI_API_KEY`.

The provider contract and error paths are covered by mocked tests. The opt-in live test requires both `RUN_REAL_IVYAI_TESTS=1` and a configured `IVYAI_API_KEY`; it was invoked but skipped by that credential gate, so no live Ivy request was made.

## openFDA

### Integration and request contract

Medication lookup is conditional: the assessment flow checks openFDA when the user has indicated current medication use and supplied a medication name. The backend queries `https://api.fda.gov/drug/label.json`, parses labeling sections and harmonized drug names, and falls back to DailyMed when openFDA has no matching result. Medication photos are not sent to openFDA.

`OPENFDA_API_KEY` is loaded server-side from the root `.env` by the backend. The request now sends the key using the Basic Authorization header instead of a URL query parameter, reducing the chance of exposure in URL-oriented logs. No key is placed in Flutter or in application telemetry. The response parser was corrected to read the category from `results[0].openfda.product_type`; it previously looked at the wrong response level.

The official openFDA authentication page publishes both limits: without a key, 240 requests/minute and 1,000/day per IP; with a key, 240 requests/minute and 120,000/day per key. A direct live lookup for acetaminophen succeeded without a key and returned the category `HUMAN OTC DRUG`. The configured key's validity was not tested.

## Gemini

No Gemini integration exists in the backend or Flutter application: no Gemini client/SDK, API endpoint, model name, or Gemini/Google API key configuration was found. The “Gemini-generated” video asset in the app is a static asset, not evidence of a Gemini API call.

SkinChat currently uses local deterministic policy responses and an explicit “cannot generate skincare answers right now” response. It does not call Gemini or fabricate a generated answer. Consequently, there is no configured model or key to validate, and no Gemini token usage, response metadata, quota, billing, timeout, retry, or HTTP 429/503/504 behavior to inspect. Google's current API reference documents response `usageMetadata` token counts; its rate limits are project-, model-, and tier-dependent and include RPM, TPM, and RPD. Account-specific limits and billing cannot be verified without a configured project/key, which were not tested.

## Changes and verification

- Fixed openFDA product-category extraction and accepted either a string or list in harmonized fields.
- Moved the configured openFDA key from the query string to documented Basic authentication.
- Added focused tests for category parsing, keyed header authentication, and unauthenticated requests.
- Ran `python -m pytest -q tests/test_medical_knowledge_service.py tests/test_ivy_ai_provider.py tests/test_ivy_ai_api.py tests/test_patient_assessments.py`: **42 passed**.
- Pylance diagnostics for the changed openFDA source and new tests: **no diagnostics**.
- Live no-key openFDA lookup: **successful**. Ivy live test: **skipped** (no configured key). Gemini live lookup: **not applicable** (no integration).

## Required follow-up

1. Revoke/rotate every API credential pasted into the conversation.
2. Configure a newly rotated `IVYAI_API_KEY` only on the backend, then run the opt-in live Ivy test.
3. Replace the exposed openFDA key in server configuration, or remove it if the published unauthenticated quota is sufficient.
4. Do not configure a Gemini key until Gemini usage is explicitly designed and implemented server-side with privacy-safe error and token-usage monitoring.

## Official documentation

- [Ivy AI Skin Disease Detection API](https://www.ivyai.hk/skin-disease-detection-api)
- [Ivy AI API documentation](https://www.ivyai.hk/docs)
- [openFDA authentication and rate limits](https://open.fda.gov/apis/authentication/)
- [openFDA drug labeling API](https://open.fda.gov/apis/drug/label/)
- [Gemini API models](https://ai.google.dev/gemini-api/docs/models)
- [Gemini API rate limits](https://ai.google.dev/gemini-api/docs/rate-limits)
- [Gemini API response and usage metadata](https://ai.google.dev/api/generate-content)
