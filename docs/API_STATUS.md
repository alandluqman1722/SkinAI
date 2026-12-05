# API and Provider Status

Status from local verification after restarting the backend with
`backend\.venv\Scripts\python.exe` on `http://127.0.0.1:8000`.
No secret values, prompts, images, or patient data are recorded here.

## Provider checks

| Feature | Provider | Status | Last result / error category | Configuration |
| --- | --- | --- | --- | --- |
| Skin image screening | Ivy AI | NOT CONFIGURED | Expected missing-key response: HTTP 503 / `not_configured`; no real image request was sent | `IVYAI_API_KEY` is missing from `.env` |
| SkinChat | Gemini | NOT CONFIGURED | Expected missing-key response: HTTP 503 / `not_configured`; no real chat request was sent | `GEMINI_API_KEY` is missing from `.env` |
| Medication lookup | openFDA | WORKING | Real search returned HTTP 200 and parsed 12 result fields | `OPENFDA_API_KEY` is present; key is optional |
| Medication lookup | DailyMed | NOT VERIFIED | No live request was made | Public endpoint; no API key is required |
| Backend Firebase Admin | Firebase | WORKING | Admin SDK initialized; credential file exists and project IDs match | `FIREBASE_PROJECT_ID` and `GOOGLE_APPLICATION_CREDENTIALS` are present |
| Firebase user/admin authorization | Firebase Auth | NOT VERIFIED | A real user ID token and admin claim were not tested | Requires a valid user token with the required Firebase claim |

The Ivy AI endpoint, `X-API-KEY` authentication header, multipart image field,
and response fields were checked against the provider documentation and match
the current backend implementation. A live image request was not attempted:
the key is missing, and the authenticated route also requires a valid Firebase
user ID token. The Gemini model configured in code is
`gemini-3.5-flash-lite`, listed as stable in Google's model documentation.

## Runtime and web checks

- The backend loads `.env` using a path derived from the project root, not the
  shell's current directory.
- `MOCK_API=0` selects real provider mode. The restarted server reports
  `mock_mode=false`; provider failures do not fall back to fabricated results.
- The server returned HTTP 200 from `/health` at `127.0.0.1:8000`.
- Flutter web CORS preflight for an authenticated multipart request returned
  HTTP 200. Authorization/content-type headers are allowed, and
  `X-SkinAI-Error-Category` is exposed to the client.
- `.env` and `service-account.json` are ignored by Git.

## Environment variables read by the backend

Statuses below describe names only; values are intentionally omitted.

| Feature | Variable names | Status / use |
| --- | --- | --- |
| Skin image screening | `IVYAI_API_KEY`, `MOCK_API`, `SKINAI_IMAGE_STORAGE_DIR` | `IVYAI_API_KEY` is missing; the other two are present |
| SkinChat | `GEMINI_API_KEY`, `SKINCHAT_FREE_DAILY_LIMIT`, `SKINCHAT_PAID_DAILY_LIMIT` | `GEMINI_API_KEY` is missing; limits are optional and have code defaults |
| Medication | `OPENFDA_API_KEY` | Present and optional; keyless public access is supported |
| Firebase | `FIREBASE_PROJECT_ID`, `GOOGLE_APPLICATION_CREDENTIALS`, `FIREBASE_SERVICE_ACCOUNT_PATH` | Project ID and credentials path are present; the latter is an optional fallback |
| Medical assessment and encryption | `MEDICAL_ASSESSMENT_ENABLED`, `SKINAI_MEDICAL_ENCRYPTION_KEY`, `SKINAI_MEDICAL_STORAGE_DIR` | All are present; the encryption key was not changed |
| Admin and identity protection | `EMAIL_BLOCK_HMAC_KEY` | Present; admin authorization uses Firebase claims |
| Optional storage and integrations | `SKINAI_DOCTOR_STORAGE_DIR`, `MEDICINE_RECOGNITION_URL`, `MEDICINE_REFERENCE_URL`, `VERIFIED_DOCTOR_DIRECTORY_URL`, `SKIN_ASSISTANT_URL` | Missing; these are optional integration/storage settings |

`ADMIN_ALLOWED_UIDS` is present in `.env` but is not read by the backend.
Admin-only routes use Firebase custom claims instead.
`.env.example` contains blank placeholders for `IVYAI_API_KEY` and
`GEMINI_API_KEY`; add their values privately to `.env` to enable those
providers. No differently named Ivy or Gemini key was found in `.env`.

## Changes made

- Made the dotenv loader resolve the project-root `.env` independent of the
  launch directory.
- Added Gemini-backed educational SkinChat responses. Only the current typed
  question is sent to Gemini; images, scan context, identity, and prior
  messages are excluded. Explicit first-use consent is enforced by the client
  and backend. Local safety, diagnosis-refusal, and emergency responses remain
  local.
- Added bounded timeout/retry behavior, safe provider error categories, and
  localized English, Arabic, and Kurdish Sorani error messages.
- Added an admin-protected provider diagnostics endpoint that reports
  configuration status and safe last-call metadata only.
- Confirmed the Ivy request contract; did not change provider or fabricate
  results.
- Sanitized the working copy of `.env.example`; `.env` and service-account
  credentials were not edited.

## Git-history audit

The available 19 relevant commits across local and remote-tracking refs were
checked without printing secret values. No `.env` or service-account file
paths, and no non-empty API/HMAC/encryption-key assignments in historical
`.env.example` files, were found. A historical non-empty
`GOOGLE_APPLICATION_CREDENTIALS` path setting was present; it did not include
the credential file contents. Deleted or unreachable remote history could not
be covered by this local audit.

## Remaining actions and limits

1. Add `IVYAI_API_KEY` and `GEMINI_API_KEY` privately to `.env`, then restart
   the backend. Do not send either value in chat.
2. After adding them, run real authenticated Ivy image and SkinChat requests.
   Neither provider could be integration-tested without its key and a valid
   Firebase user token.
3. Before enabling Gemini for users, review the data-use terms for the chosen
   account tier. Google's model documentation distinguishes free-tier and
   paid-tier data use; no user prompt was sent during this verification.
4. Rotate any API/HMAC credentials previously exposed in chat through their
   providers/secure operations. Do not change
   `SKINAI_MEDICAL_ENCRYPTION_KEY`; changing it without a data migration can
   make existing encrypted records unreadable.

## Validation

- Backend: `114 passed, 1 skipped, 33 subtests passed`.
- Flutter: `flutter analyze` reported no issues; `flutter test` passed all
  `149` tests.
- Provider error-category, retry/timeout, configuration, privacy-boundary,
  consent, diagnostics authorization, and Ivy request-contract tests use
  mocked responses; they are not substitutes for live Ivy or Gemini checks.
- Real image-to-result integration: **not passed**; blocked by missing
  `IVYAI_API_KEY`.
- Real SkinChat integration: **not run**; blocked by missing
  `GEMINI_API_KEY`.

## References

- [Ivy AI](https://www.ivyai.hk/)
- [Gemini API models](https://ai.google.dev/gemini-api/docs/models)
- [openFDA API](https://open.fda.gov/apis/)
- [DailyMed services](https://dailymed.nlm.nih.gov/dailymed/app-support-web-services.cfm)
