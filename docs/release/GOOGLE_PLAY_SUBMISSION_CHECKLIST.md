# Google Play Submission Checklist

**Status:** Not ready. Complete the unchecked items in Play Console and run production tests. Policy sources checked 2026-11-27. Legal and store declarations must be confirmed by the account owner.

## Build and identity

- [ ] Replace `com.example.flutter_application_1` with a permanent production application ID (`android/app/build.gradle.kts:9,21`).
- [ ] Configure a production release signing key and Play App Signing. The current release build explicitly uses the debug signing config (`android/app/build.gradle.kts:32-35`) and must not be uploaded.
- [x] A release AAB was built successfully at `build/app/outputs/bundle/release/app-release.aab` (57.9 MB).
- [x] AAB manifest is target API 36 / min API 24. API 36 meets the current new-app and update requirement effective 2026-08-31.
- [x] Rebuilt AAB has 12 native libraries; 34/34 ELF `PT_LOAD` segments are aligned at 16 KB or greater.
- [ ] Rebuild and recheck signing, target API, permissions, native alignment, startup, and install after configuring production identity/signing.
- [ ] Confirm version code/name and upload the production-signed AAB.

## App content and policy forms

- [ ] Complete the **Health apps declaration** in Play Console. Evaluate the actual skin-care/conditions, medical-reference/education, medication information, and doctor/appointment features; do not select “no health features.”
- [ ] Complete the **Data safety** form, including third-party SDK collection, server-to-server sharing, health data, images, account identifiers, saved records, messages, and deletion practices. Data transmitted for ephemeral processing still needs to be considered when answering.
- [ ] Complete the Data deletion questions. Account creation requires both an in-app account-deletion path and an external web resource users can use without reinstalling the app.
- [ ] Enter a public, active, non-geofenced privacy-policy URL in Play Console and link the policy in-app. Current Settings shows only a text summary, not a public URL (`lib/main.dart:8288-8292`; `lib/localization/translations/en.dart:657-660`).
- [ ] Complete the content-rating questionnaire, target-audience/children declaration, ads declaration, app-access instructions, and any other applicable App content forms.
- [ ] If the developer account is personal and was created after 2023-11-13, complete a closed test with at least 12 opted-in testers continuously for 14 days, then apply for production access.
- [ ] Confirm the developer account type and creation date. If the account is in a highly regulated domain, use the correct legal entity and account details.

## Medical and AI disclosures

- [ ] Confirm the product’s regulatory status and intended use with counsel. Do not claim that SkinAI diagnoses, treats, cures, prevents, or replaces medical care unless the required clearance exists.
- [ ] Add to the **store description** the required health disclaimer that the app is not a medical device and does not diagnose, treat, cure, or prevent any medical condition, unless regulated-device requirements apply.
- [ ] Keep “screening estimate, not diagnosis” and “consult a healthcare professional” notices visible in onboarding, skin results, medication references, and exports.
- [ ] Ensure the privacy policy and Data safety form explain that the user’s skin image is sent through SkinAI’s backend to Ivy AI/ScanSkinAI for analysis; medication names may be sent to openFDA/DailyMed; and, after consent, only the current typed general-skincare question is sent to Google Gemini.
- [ ] Consent to external processing is affirmative and checked by the backend before assessment uploads and the first SkinChat message. Confirm the consent copy remains accurate and localized.
- [ ] Confirm the Gemini consent preference is stored locally, visible and revocable in Settings, and that revocation triggers the consent prompt before the next message. Explain that revocation does not delete saved conversation history.
- [ ] Verify the production Gemini API tier's data-use, retention, and deletion terms before making privacy claims or submitting store disclosures.
- [ ] Confirm whether the Ivy result summary qualifies as AI-generated content under the current policy definition. If it does, add an in-app report/flag feature and a moderation response process.
- [ ] Disclose Google Gemini as the text-only SkinChat processor. Do not imply that images, scan context, account details, or conversation history are sent to Gemini.

## Privacy, security, and deletion

- [ ] Implement account deletion in-app and a public web request resource. Ensure account-associated Firebase/backend data and processor copies are deleted unless a clearly disclosed legal retention exception applies.
- [ ] Rotate the credentials pasted into the conversation and the configured local openFDA key; keep new provider credentials on the server only.
- [ ] Configure a production HTTPS backend. The app currently falls back to localhost over HTTP when `AI_API_URL` is omitted (`lib/main.dart:1249-1257`); release configuration must reject this fallback.
- [ ] Decide and enforce encrypted local health-history storage or remove sensitive local persistence after a product decision. Scan records currently use JSON in `SharedPreferences` (`lib/main.dart:1380-1395`).
- [ ] Review Android Auto Backup/data-extraction behavior. `allowBackup` is not explicitly set in the app manifest; do not back up unencrypted health records.
- [ ] Define retention periods and review historical `scan_log.jsonl` only under an approved privacy/retention procedure.
- [ ] Confirm all permission declarations and merged-manifest entries correspond to actual features and runtime prompts.

## Store listing and testing track

- [ ] Create accurate title, short/full descriptions, support contact, screenshots, feature graphic, and other required assets. No Play store screenshots or feature graphic were found in the repository.
- [ ] Include the medical disclaimer in the public listing and avoid unsupported diagnostic/accuracy claims.
- [ ] Provide review access and ensure backend/provider services remain available during review.
- [ ] If a new personal developer account, schedule 12 testers and a continuous 14-day closed test before seeking production access.
- [ ] Run Play pre-launch report and test on current Android versions, Android 13+ notification permission flow, and a 16 KB page-size environment.

## Official references

- [Health Content and Services](https://support.google.com/googleplay/android-developer/answer/16679511).
- [Health apps declaration form](https://support.google.com/googleplay/android-developer/answer/14738291).
- [User Data policy](https://support.google.com/googleplay/android-developer/answer/10144311).
- [Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469).
- [Account deletion requirements](https://support.google.com/googleplay/android-developer/answer/13327111).
- [AI-Generated Content policy](https://support.google.com/googleplay/android-developer/answer/13985936).
- [Target API level requirements](https://support.google.com/googleplay/android-developer/answer/11926878).
- [Testing requirements for new personal developer accounts](https://support.google.com/googleplay/android-developer/answer/14151465).
- [Android 16 KB page-size guidance](https://developer.android.com/guide/practices/page-sizes).
