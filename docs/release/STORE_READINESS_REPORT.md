# SkinAI Store Readiness Report

**Audit date:** 2026-11-27  
**Verdict:** **NOT READY** for Apple App Store or Google Play submission  
**Scope:** Flutter application, backend, platform configuration, dependency manifests, assets, and the Android release bundle. Official store policies were checked on the audit date. This is a technical readiness assessment, not legal advice or a guarantee of store approval.

## Status and severity

- **PASS** — evidence supports compliance for the stated scope.
- **FIXED** — a code/configuration issue was corrected and the relevant check passed.
- **FAIL** — an actual release blocker remains.
- **NEEDS-HUMAN** — requires an owner, legal, account, production environment, or store-console decision.
- **Blocker / High / Medium / Low** — release impact, not a legal conclusion.

## Executive summary

The app has a real Flutter client and FastAPI backend. Skin analysis is implemented through Ivy AI / ScanSkinAI; medication references use openFDA with a DailyMed fallback. Gemini is not implemented. SkinAI does not currently make a Gemini request. The active medical assessment asks for affirmative external-processing consent before upload, and the backend rejects missing consent. User-facing screening disclaimers are present.

The submission is blocked by placeholder bundle/application identifiers, Android release signing with the debug key, a local HTTP/localhost backend default, missing public privacy and account-deletion resources/flows, unencrypted local scan history, disabled-by-default Sign in with Apple despite Google sign-in, and the absence of an iOS privacy manifest. Production Ivy credentials and the actual production HTTPS backend are not verified. App Store Connect and Play Console declarations, store listing content, and legal text have not been completed.

## Phase 1 — project inventory

### Toolchain and platform configuration

| Area | Observed |
|---|---|
| Flutter / Dart | Flutter 3.41.7; Dart 3.11.5 |
| Dart constraint | `>=3.6.0 <4.0.0` (`pubspec.yaml:5-7`) |
| Android | Gradle 8.14; Android Gradle Plugin 8.11.1; Kotlin plugin 2.4.0; Java 21.0.12 |
| Android package/version | `com.example.flutter_application_1`; version `1.0.0+1`; release uses debug signing (`android/app/build.gradle.kts:9,21,27,34`) |
| Android SDK | Built AAB manifest: min API 24, target API 36 (`build/app/intermediates/merged_manifests/release/processReleaseManifest/AndroidManifest.xml:5-9`) |
| iOS | Deployment target 13.0; device families iPhone and iPad; bundle ID `com.example.flutterApplication1` (`ios/Runner.xcodeproj/project.pbxproj:437,460,640`) |
| iOS submission SDK | Apple requires Xcode 26 or later with an iOS 26 SDK since 2026-04-28. This Windows environment has no `xcodebuild`, so an archive/upload build was not run. |
| App version | `1.0.0+1` (`pubspec.yaml:3-4`) |
| Signing | Android release signing is explicitly the debug config. No production signing configuration is present in `android/app/build.gradle.kts`. |

### Direct Flutter dependencies

Constraints shown are from `pubspec.yaml`. `flutter pub outdated` reported 15 dependencies constrained below a resolvable newer version and 4 locked behind newer versions. No bulk upgrade was made because several available updates are major-version changes and require compatibility work.

| Group | Direct packages |
|---|---|
| Flutter/localization | `flutter`, `flutter_localizations` |
| UI | `cupertino_icons ^1.0.8`, `flutter_markdown_plus ^1.0.12` |
| Network/files/images | `http ^1.2.0`, `http_parser ^4.0.2`, `image_picker ^1.0.7`, `file_picker ^8.1.7` |
| Local storage | `shared_preferences ^2.2.2` |
| Firebase/auth | `firebase_core ^5.1.0`, `firebase_auth ^7.0.1`, `cloud_firestore ^7.1.0`, `google_sign_in ^6.2.1`, `sign_in_with_apple ^6.0.1` |
| Documents/media/notifications | `pdf ^3.12.0`, `printing ^5.14.3`, `video_player ^2.11.1`, `flutter_local_notifications ^22.3.3`, `timezone ^0.11.2`, `flutter_timezone ^5.1.1`, `home_widget 0.10.0` |
| Other | `crypto ^3.0.8`, `url_launcher ^6.3.3`, `package_info_plus ^8.3.1` |
| Dev | `flutter_test`, `flutter_lints ^4.0.0`, `flutter_launcher_icons ^0.13.1` |

Python backend requirements are FastAPI, Uvicorn, `python-multipart`, HTTPX, Firebase Admin, Pillow, `python-dotenv`, and (backend only) `cryptography>=50,<51` (`requirements.txt`, `backend/requirements.txt`). Pillow is constrained to `>=13,<14`. The prior `pip-audit` run found no known Python dependency advisories; a prior OSV scan reported no advisories for 141 resolved Dart packages. Re-run dependency/security checks immediately before release.

### Permissions and platform access

- Android app manifest declares `INTERNET`, `RECEIVE_BOOT_COMPLETED`, and `POST_NOTIFICATIONS` (`android/app/src/main/AndroidManifest.xml:3-5`). Notification permission is requested in-app (`lib/routines/routine_controller.dart:103-115,437-442`). No location, microphone, contacts, or broad media-storage permission is declared in the source manifest.
- iOS declares camera and photo-library read purpose strings (`ios/Runner/Info.plist:11-14`). No photo-library-add purpose string is present. The app uses the system image picker.
- The generated iOS AppIcon includes a 1024×1024 RGB, non-alpha PNG. The launch-image asset set exists. Store screenshots and Play feature graphics were not found in the repository.

### Services, network calls, and user data

- **Firebase:** client-side Firebase Authentication (email/password, Google, and implemented-but-disabled Apple sign-in) and Firestore-backed application features. The backend also verifies Firebase ID tokens.
- **Ivy AI / ScanSkinAI:** active skin-screening provider, called by the backend. Skin images are converted and sent to the documented HTTPS provider endpoint. Current local `.env` has `MOCK_API` disabled, but `IVYAI_API_KEY` is absent, so a live authenticated Ivy request was not possible.
- **openFDA / DailyMed:** conditional backend medication-reference lookup. Medication names can be sent to openFDA and, where needed, DailyMed. A live openFDA no-key query succeeded; the configured local openFDA key was not tested.
- **Gemini:** no SDK/client, endpoint, model, key variable, or feature call found. The Gemini-named MP4 is a static asset, not a Gemini API integration. SkinChat uses deterministic/refusal logic.
- **Other outbound URL:** Gravatar avatar URL (`lib/main.dart:1292-1293`).
- **AI/API base URL:** `AI_API_URL` may be supplied at build time, but the fallback is localhost over HTTP (`lib/main.dart:1249-1257`).
- **Collected/processed information:** account name/email and Firebase user ID; skin and medication images; age, sex, symptoms, allergies, medical history, pregnancy/breastfeeding status, medication details, examination findings and uploaded reports; assessment outputs and scan history; doctor/appointment/chat data; preferences and notification settings. The medical-assessment flow separates external-processing consent from optional encrypted record/file storage consent.
- **Local storage:** language/theme/settings and up to 100 local scan records are stored in `SharedPreferences`. The scan records are JSON keyed by user email and are not application-encrypted (`lib/main.dart:1380-1395`).
- **Server storage:** medical records and attachments have an optional storage-consent path and encrypted storage implementation. Retention periods and downstream processor retention still require owner/legal confirmation.
- No advertising or analytics package is declared in `pubspec.yaml`; review Firebase/platform SDK defaults and every transitive SDK before publishing privacy forms.

## Phase 2 — health, medical, and AI compliance

| ID | Status | Severity | Policy | Evidence and disposition |
|---|---|---:|---|---|
| MED-01 | PASS | Medium | Apple App Review 1.4.1; Google Play Health Content and Services | The app labels outputs as screening estimates, not diagnoses, and directs users to a healthcare professional (`lib/localization/translations/en.dart:264-269,418-420,626,672,1079`; corresponding `ar.dart`, `ku.dart`, `bad.dart`). No “100% accurate” or cure claim was found in the reviewed user-facing copy. Keep these limitations visible on all result screens and in store descriptions. |
| MED-02 | FIXED | High | Apple 5.1.2(i); Google Play User Data — Prominent Disclosure & Consent | The medical-assessment screen shows an affirmative third-party-processing disclosure before submission (`lib/medical_assessment/medical_assessment_screen.dart:351-378`), sends the consent field (`:432`), and backend validation rejects missing consent (`backend/medical_ai/patient_assessment_service.py:81`; `backend/ai_service.py:117-125`). Optional storage consent is separate. Consent appears at each submission rather than relying on an old blanket acceptance. |
| MED-03 | NEEDS-HUMAN | High | Google Play Health Content and Services; Apple 1.4.1, 2.3.1 | Play requires health apps’ store description to state that the app is not a medical device and does not diagnose, treat, cure, or prevent a condition, unless regulated-device requirements apply. Store metadata is not in this repository. Owner must decide intended regulatory status and publish an accurate disclaimer; no clearance is evidenced here. |
| MED-04 | NEEDS-HUMAN | Medium | Google Play AI-Generated Content; Apple 1.2 where applicable | SkinAI has an external AI skin-screening result and summary, while Gemini/chat generation is absent. Confirm with Google policy review whether provider-generated summaries are “AI-generated content” under the policy definition. If in scope, add in-app report/flag and moderation handling before submission. No such output reporting flow was found. |
| MED-05 | PASS | Medium | Apple 1.4.1; Google Play Health Content and Services | API/provider failures are returned as errors rather than fabricated clinical results. Provider response validation and sanitized error handling exist; mock mode is disabled in local `.env` and `.env.example` (`backend/ai_service.py:32,109-152`; `backend/ivy_ai_provider.py:59-172,204`; `API_INTEGRATION_AUDIT.md`). Test the production service and store-review account before submission. |
| MED-06 | NEEDS-HUMAN | Medium | Apple 1.4.1; Google Play Health Content and Services | Medication references identify openFDA/DailyMed in the in-app privacy disclosure (`lib/localization/translations/en.dart:659-660`). Confirm that each displayed medication result includes a source, date/label limitation, and a visible pharmacist/clinician consultation message in every supported locale and in exported reports. |
| MED-07 | PASS | Low | Google Play AI-Generated Content | Gemini is not implemented; deterministic SkinChat refuses diagnosis requests (`backend/skinchat_ai.py:82-88,190-206`). This finding does not remove MED-04’s separate classification question for Ivy’s returned summaries. |

## Phase 3 — privacy and security

| ID | Status | Severity | Policy | Evidence and disposition |
|---|---|---:|---|---|
| PRIV-01 | FAIL | Blocker | Apple 5.1.1(i); Google Play User Data and Health Content and Services | No public, active privacy-policy URL is configured or linked. Settings displays localized explanatory text rather than an externally accessible policy (`lib/main.dart:8288-8292`; `lib/localization/translations/en.dart:657-660`). Sign-up shows an agreement checkbox but no working policy links (`lib/main.dart:3670`). Publish lawyer-reviewed policy text, link it in-app and in both store consoles, and include processors, data types, purpose, retention/deletion, contact, and child-data terms. |
| PRIV-02 | FAIL | Blocker | Apple 5.1.1(v); Google Play User Data — Account Deletion Requirement | No user-facing self-service account deletion or public web deletion request resource was found. The backend deletion-request route is administrator-only (`backend/admin_users.py:749-760`) and is not a substitute. Implement a discoverable in-app request/deletion flow, public web path, identity confirmation, processor deletion, completion notices, and legally required retention handling. |
| PRIV-03 | FAIL | High | Apple 1.6, 5.1.1; Google Play User Data — Personal and Sensitive User Data | Local health-related scan results are serialized as plaintext JSON into `SharedPreferences` (`lib/main.dart:1380-1395`). Use platform-backed encrypted storage or remove local sensitive result persistence after a product/retention decision. Android `allowBackup` and data-extraction behavior are not explicitly configured in `android/app/src/main/AndroidManifest.xml`; verify iOS backup behavior as well. |
| PRIV-04 | PASS | High | Apple 5.1.2(i); Google Play User Data — Prominent Disclosure & Consent | External processing is disclosed and affirmatively consented before the active medical-assessment upload; server-side validation prevents bypass. Keep the specific processor names/current purposes in the consent and privacy policy. |
| PRIV-05 | NEEDS-HUMAN | High | Apple 5.1.1(i), 5.1.3; Google Play User Data | Retention and deletion periods for server records, local history, Firebase data, Ivy, openFDA/DailyMed requests, and hosting logs are not fully established. A root `scan_log.jsonl` was present during the audit and was not inspected because it may contain health data. The owner/privacy counsel must determine its contents, lawful retention, access, and secure purge procedure; do not retain it by default. |
| PRIV-06 | NEEDS-HUMAN | High | Apple App Privacy; Google Play Data safety | App Store privacy labels and Play Data safety answers are not present in the repository and cannot be inferred solely from code. Complete them using the data-flow inventory above and the data practices of Firebase, backend hosting, Ivy, and any bundled SDK. |
| PRIV-07 | PASS | Medium | Apple 5.1.2, 5.1.3; Google Play User Data | No analytics/ad SDK dependency or advertising flow was identified in the declared direct dependencies. Confirm transitive Firebase/platform SDK collection and declare it accurately. Do not use health data for advertising or tracking. |
| PRIV-08 | FAIL | High | Apple 4.8 Login Services | Google sign-in is offered, while Apple sign-in is disabled by default (`lib/main.dart:3155-3158,3754`; implementation exists in `lib/auth/social_auth_service.dart:59-80`). Enable and configure Sign in with Apple as an equivalent option, or remove Google sign-in after an approved product decision. |
| PRIV-09 | NEEDS-HUMAN | Medium | Apple 5.1.1(ix) | Apple says apps in highly regulated fields such as healthcare should be submitted by the legal entity providing the service. Confirm the developer account is that legal entity and provide correct legal/contact/support information. |
| PRIV-10 | NEEDS-HUMAN | Medium | Apple 5.1.1(i); Google Play User Data | Consent proof is sent with assessment data, but the code does not establish a separate, durable consent-audit record independent of optional assessment storage. Decide with counsel whether the consent event, wording/version, timestamp, and withdrawal state must be retained, and implement only the required minimal audit record. |
| PRIV-11 | FIXED | Medium | Apple 1.6, 5.1.1; Google Play User Data | Flutter diagnostic `debugPrint` calls, including stack-trace logging, are now guarded by `kDebugMode` and do not emit in release builds (`lib/main.dart:104-131,1816-1927,2703-2713,4762`; `lib/auth/social_auth_service.dart:156`; `lib/routines/home_widget_bridge.dart:48-56`; `lib/routines/routine_controller.dart:494-551`). No patient image or assessment payload logging was identified. Flutter analysis and tests passed after the change. |

## Phase 4 — iOS

| ID | Status | Severity | Policy | Evidence and disposition |
|---|---|---:|---|---|
| IOS-01 | FAIL | Blocker | Apple 2.1, 2.3.1 | App and widget bundle IDs remain `com.example.flutterApplication1...` (`ios/Runner.xcodeproj/project.pbxproj:460,640,663`). Assign unique production identifiers and configure Firebase, URL schemes, capabilities, and provisioning consistently. |
| IOS-02 | FAIL | High | Apple 5.1.1, 2.5.1; Apple Privacy Manifest requirements | No `PrivacyInfo.xcprivacy` was found in the iOS project. Add the app privacy manifest and audit required-reason APIs and every SDK’s own manifest in an Xcode archive. |
| IOS-03 | PASS | Low | Apple 5.1.1(ii) | Camera and photo-library usage strings clearly describe skin-photo capture/selection (`ios/Runner/Info.plist:11-14`). No add-to-library purpose string is declared because the app does not appear to save photos to the user library. Reconfirm permissions in the archived app. |
| IOS-04 | PASS | Medium | Apple upcoming requirements | iOS deployment target is 13.0 (`ios/Runner.xcodeproj/project.pbxproj:437,564,615`), meeting Apple’s current minimum. |
| IOS-05 | NEEDS-HUMAN | Blocker | Apple SDK minimum requirements; 2.1, 2.4.1 | Xcode 26 / iOS 26 SDK is required for uploads as of 2026-04-28. Xcode is unavailable on this Windows machine; no iOS archive, latest-iOS launch, iPad, Dynamic Type, safe-area, permission, or release-signing test was possible. Run these on a current macOS/Xcode CI runner. |
| IOS-06 | PASS | Low | Apple 2.3.8 | Generated App Store icon source is 1024×1024 RGB with no alpha (`ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png`). Launch image assets exist. Store screenshots and App Store Connect metadata remain outstanding. |
| IOS-07 | NEEDS-HUMAN | Medium | Apple Export Compliance / App Store Connect | Complete export-compliance questions based on the shipped app’s actual encryption and distribution. Do not infer the answer solely from backend `cryptography`; confirm with the legal/account owner. |

## Phase 5 — Android

| ID | Status | Severity | Policy | Evidence and disposition |
|---|---|---:|---|---|
| AND-01 | FAIL | Blocker | Google Play App Integrity / 2.1 | Application ID is the placeholder `com.example.flutter_application_1` (`android/app/build.gradle.kts:9,21`). Choose the permanent production ID before publishing. |
| AND-02 | FAIL | Blocker | Google Play App Integrity / 2.1 | `release` explicitly signs with `signingConfigs.getByName("debug")` (`android/app/build.gradle.kts:32-35`). Configure production signing and Play App Signing; never upload the debug-signed AAB. |
| AND-03 | PASS | Low | Google Play Target API Level Requirements | Rebuilt AAB manifest targets API 36 and min API 24. API 36 meets the new-app/update requirement effective 2026-08-31. |
| AND-04 | PASS | Low | Google Play 16 KB page-size requirement; Android Developers 16 KB page sizes | Rebuilt AAB contains 12 native libraries; all 34 ELF `PT_LOAD` segments have alignment of at least 16,384 bytes. Current artifact passes the 16 KB ELF-alignment check. Re-test after native SDK updates and on a 16 KB emulator/device. |
| AND-05 | PASS | Low | Google Play Permissions; User Data | Source manifest declares only Internet, boot-completed, and notification permissions (`android/app/src/main/AndroidManifest.xml:3-5`). Notification requests are user initiated and permission-aware (`lib/routines/routine_controller.dart:103-115,437-442`). Confirm merged release manifest and runtime flows on Android 13+. |
| AND-06 | NEEDS-HUMAN | High | Google Play Health apps declaration; Data safety | Complete the Health apps declaration and Data safety form in Play Console. Skin care/conditions, medical reference, medication information, and doctor/appointment functionality may map to multiple declaration categories; owner must choose only those actually offered. |
| AND-07 | NEEDS-HUMAN | High | Google Play User Data — Account Deletion Requirement | Provide both in-app account deletion and a working public web deletion request path. Declare the same in Data safety and the store listing. |
| AND-08 | NEEDS-HUMAN | Medium | Google Play Data safety; Android Auto Backup documentation | `allowBackup` and explicit backup/data-extraction rules are not set in the app manifest. Decide whether user records/history should be backed up; do not back up unencrypted sensitive health data. |
| AND-09 | NEEDS-HUMAN | Medium | Google Play Personal Developer Account Testing Requirements | If this is a personal developer account created after 2023-11-13, Play requires a closed test with at least 12 testers opted in continuously for 14 days before applying for production access. Account type/creation date is unknown. |
| AND-10 | NEEDS-HUMAN | Medium | Google Play Content Rating, Target Audience, Ads, Health declarations | Complete Play Console content rating, target-audience/children, ads, app-access, and health declarations from the actual product and account data. No store-console state was available to inspect. |
| AND-11 | NEEDS-HUMAN | Medium | Google Play Store Listing / 2.1 | A release AAB was built successfully (`build/app/outputs/bundle/release/app-release.aab`, 57.9 MB), but it is debug-signed. Store screenshots, feature graphic, listing copy, and reviewer instructions were not found in the project. |

## Phase 6 — functionality and quality

| ID | Status | Severity | Policy | Evidence and disposition |
|---|---|---:|---|---|
| QA-01 | PASS | Medium | Apple 2.1; Google Play Functionality, Content, and User Experience | Flutter analyze passed and the full Flutter suite passed: 146 tests. Backend suite passed: 98 passed, 1 skipped. Profile menu, localization, sign-out/history behavior, API parsing, and consent checks have focused tests. |
| QA-02 | PASS | Medium | Apple 1.4.1; Google Play Health Content and Services | Medical screening limitations and doctor-consultation language are localized in English, Arabic, Kurdish Sorani, and Badini. Flutter localization/RTL tests passed; store listing disclaimers are still a human task. |
| QA-03 | NEEDS-HUMAN | High | Apple 2.1; Google Play Functionality, Content, and User Experience | Production offline, timeout, 429/503/504 behavior and live Ivy integration were not exercised because no newly rotated Ivy key/production backend was available. API errors are surfaced without fabricated results; validate retry/recovery UX in staging. |
| QA-04 | FAIL | Blocker | Apple 2.1; Google Play Functionality, Content, and User Experience | If `AI_API_URL` is omitted, the client uses `http://127.0.0.1:8000` or Android emulator `http://10.0.2.2:8000` (`lib/main.dart:1249-1257`). This is not a production endpoint and cleartext transport is not suitable for release. Require a configured HTTPS production backend in release builds and reject local defaults. |
| QA-05 | NEEDS-HUMAN | Medium | Apple 2.1, 2.4.1; Google Play accessibility/functionality | No real iOS device or iPad test was possible; perform VoiceOver/TalkBack, text scaling, contrast, safe-area, and responsive-layout review on supported devices before submission. |
| QA-06 | NEEDS-HUMAN | Medium | Google Play AI-Generated Content; Apple 1.2 when applicable | Determine whether Ivy’s result summary triggers AI-generated-content reporting requirements. If it does, provide an in-app report/flag route and a moderation/response process. |

## API provider status

| Provider | Status | Evidence |
|---|---|---|
| Ivy AI / ScanSkinAI | **Implemented and active in code; live service not currently verifiable.** Local `MOCK_API` is disabled, but local `IVYAI_API_KEY` is missing. Do not switch providers. Obtain a newly rotated server-side Ivy key and run the gated live test. |
| openFDA | **Implemented and conditionally used.** A no-key live medication-label query succeeded. A local `OPENFDA_API_KEY` is present but its value/validity was not tested; rotate/remove it after the chat exposure. |
| Gemini | **Not implemented / not used.** No Gemini configuration, model, endpoint, or token tracking exists; do not claim Gemini capability in store metadata. |
| API details | See the existing [`API_INTEGRATION_AUDIT.md`](../../API_INTEGRATION_AUDIT.md). It documents endpoint/request formats, response parsing, limits, and live-test constraints. |

## Phase 7 — required submission deliverables

The companion documents in this folder are:

- [`APPLE_SUBMISSION_CHECKLIST.md`](./APPLE_SUBMISSION_CHECKLIST.md)
- [`GOOGLE_PLAY_SUBMISSION_CHECKLIST.md`](./GOOGLE_PLAY_SUBMISSION_CHECKLIST.md)
- [`PRIVACY_POLICY_DRAFT.md`](./PRIVACY_POLICY_DRAFT.md)
- [`MEDICAL_DISCLAIMER_TEXT.md`](./MEDICAL_DISCLAIMER_TEXT.md)
- [`SECRETS_AND_ROTATION.md`](./SECRETS_AND_ROTATION.md)

## Final verdict and blockers

**NOT READY.** Do not submit until all Blocker findings are closed. Minimum blockers:

1. Assign permanent Android/iOS bundle identifiers.
2. Replace Android debug signing with production signing and Play App Signing.
3. Configure and enforce an HTTPS production backend; remove release localhost/HTTP fallback.
4. Publish and link a complete privacy policy; implement in-app and public-web account deletion.
5. Add an iOS privacy manifest and validate it with a current Xcode 26/iOS 26 archive.
6. Enable/configure Sign in with Apple or remove Google sign-in after product approval.
7. Decide and implement encrypted local scan-history storage or a safe alternative.
8. Configure production Ivy credentials through a secret manager, rotate exposed credentials, and test the live provider.
9. Complete medical-device/regulatory classification, store disclaimers, privacy labels/Data safety, health declaration, ratings, target audience, and review access.
10. Resolve historical scan-log retention, privacy/legal review, and all outstanding platform/device tests.

## Official sources checked on 2026-11-27

- Apple [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) — 1.2, 1.4.1, 2.1, 2.3, 2.4.1, 4.8, 5.1.1(i),(ii),(v),(ix), 5.1.2(i), 5.1.3.
- Apple [upcoming submission requirements](https://developer.apple.com/news/upcoming-requirements/) — Xcode 26/iOS 26 SDK effective 2026-04-28; iOS 13 minimum effective 2026-09-09.
- Apple [privacy manifests](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files) and [App Store Connect privacy labels](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy/).
- Apple [account deletion requirement](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion).
- Google Play [Health Content and Services](https://support.google.com/googleplay/android-developer/answer/16679511), [Health apps declaration](https://support.google.com/googleplay/android-developer/answer/14738291), [User Data](https://support.google.com/googleplay/android-developer/answer/10144311), [Data safety](https://support.google.com/googleplay/android-developer/answer/10787469), and [account deletion](https://support.google.com/googleplay/android-developer/answer/13327111).
- Google Play [AI-Generated Content](https://support.google.com/googleplay/android-developer/answer/13985936), [target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878), and [new personal-account testing](https://support.google.com/googleplay/android-developer/answer/14151465).
- Android Developers [16 KB page sizes](https://developer.android.com/guide/practices/page-sizes).
