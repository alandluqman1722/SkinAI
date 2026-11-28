# Secrets and Rotation Record

**Audit date:** 2026-11-27  
**Rule:** This file intentionally contains no credential values. Do not paste secrets into source control, issue trackers, logs, screenshots, build arguments, or client bundles.

## Credentials requiring action

| Credential | Observed location/status | Required action |
|---|---|---|
| Gemini API key | A Gemini credential was pasted into the conversation. No Gemini integration or environment key is configured in the app/backend. | Revoke/rotate the exposed credential in its provider console. Do not add it to Flutter. Only configure a backend secret if Gemini is later approved and implemented. |
| Ivy AI API key | An Ivy credential was pasted into the conversation. `IVYAI_API_KEY` is missing from the current local `.env`; a live Ivy request was not made. | Revoke/rotate the exposed credential. Configure only a newly rotated key in the production backend secret manager, then run the gated live test. Do not include it in Flutter or `.env.example`. |
| openFDA API key | An openFDA credential was pasted into the conversation. The local root `.env` has an `OPENFDA_API_KEY` configured; its value and validity were not printed or tested. | Rotate/revoke the exposed credential. Consider removing it: official openFDA endpoints can be called without a key within the published lower quota. If retained, keep it backend-only and send it using the documented authentication mechanism. |

The conversation-exposed values should be treated as compromised even if a repository scanner does not find them. Rotate them with the providers; do not reuse the pasted values.

## Runtime configuration observed (names/status only)

- `MOCK_API`: disabled in the current local `.env`; `.env.example` defaults to disabled.
- `IVYAI_API_KEY`: absent from the current local `.env`.
- `OPENFDA_API_KEY`: present in the current local `.env`.
- `GEMINI_API_KEY`: absent from the current local `.env`.
- `AI_API_URL`: no production URL in the local `.env`; the Flutter app has a localhost HTTP fallback.

No secret values are included here. `.env` is local configuration and must remain excluded from Git. Verify ignore status and deployment secret injection before every release.

## Code and build handling

- Keep Ivy/openFDA/Gemini provider credentials only in a server-side secret manager or protected environment configuration.
- Do not put provider keys in Dart source, Firebase client configuration, app assets, AAB/IPA build arguments, or store metadata.
- Firebase client identifiers/API keys required by client SDKs are not equivalent to service-account private keys, but are public client configuration: restrict them to the intended application IDs, APIs, and domains.
- Never log patient data, images, prompts, access tokens, API keys, medication names, or assessment payloads. Keep production errors sanitized and review crash/telemetry SDK defaults.
- Use HTTPS for the app-to-backend and backend-to-provider requests. Do not enable cleartext exceptions to make localhost work in release.
- Rotate any corresponding CI, cloud, developer, or backup copies after revocation.

## Scan scope and follow-up

- A value-suppressed scan of current tracked/untracked project files, assets, local root `.env`, and the release AAB completed. Pattern matches were limited to:
  - `.env`: populated `OPENFDA_API_KEY` (local secret; ignored by Git).
  - `.env.example`: example/configuration-shaped content; verify placeholders remain non-secret.
  - `README.md`: `IVYAI_API_KEY` placeholder, not a live value.
  - `android/app/google-services.json` and `how to run.txt`: Google/Firebase client API-key-shaped configuration. These are client identifiers, not provider secret keys; restrict them to the intended Firebase app/APIs and do not treat them as Gemini credentials.
- A value-suppressed scan of 822 objects reachable from local Git refs also completed. Pattern matches were confined to the same example/configuration paths; no live Ivy or Gemini provider credential was identified. The scan does not cover dangling/unreachable objects, remote-only refs, forks, or CI artifacts.
- Historical `scan_log.jsonl` content was excluded from matching because it may contain health information. The file requires a separate owner-approved retention review.
- The final AAB was scanned for the same credential patterns; no provider-secret match was reported.
- Scan results identify only paths, field names, and detector categories; matched strings are never printed.
- Also scan non-local GitHub branches/forks, deployment dashboards, build logs, and CI artifacts before submission.
- If any credential appears in source/history/artifacts, remove it from active code, revoke it, and follow the hosting provider’s history/artifact cleanup process. Do not treat history rewriting as a substitute for rotation.
- Re-run a scanner after remediation and attach its path-only result to the release record.

## Rotation checklist

- [ ] Revoke/rotate all three values pasted into the conversation.
- [ ] Replace any matching server-side environment value and verify only presence/status, not value, in logs.
- [ ] Configure the new Ivy key in a production secret manager and run a live Ivy request.
- [ ] Remove the openFDA key if no longer necessary; otherwise rotate it and keep it server-only.
- [ ] Keep Gemini disabled until product/privacy approval and backend implementation exist.
- [ ] Confirm `.env`, service-account files, signing keys, and provider secrets are ignored and absent from commits and build artifacts.
- [ ] Scan local tracked/untracked/ignored files, Git history, AAB/IPA, CI artifacts, and remote repository refs with values suppressed.
- [ ] Review Firebase API key restrictions and Google/Apple OAuth client configuration.
