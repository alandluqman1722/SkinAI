# Apple App Store Submission Checklist

**Status:** Not ready. Complete every unchecked item in App Store Connect and on a current macOS/Xcode environment. Policy source checked 2026-11-27. Have legal counsel review regulated-health, privacy, and export-compliance decisions.

## App identity and build

- [ ] Replace `com.example.flutterApplication1` and widget bundle IDs with permanent unique production identifiers (`ios/Runner.xcodeproj/project.pbxproj:460,640,663`).
- [ ] Configure the production Apple Developer team, signing, provisioning profiles, capabilities, URL schemes, and Firebase bundle configuration.
- [ ] Build/archive with Xcode 26 or later and the iOS 26 SDK, as required since 2026-04-28.
- [x] Deployment target is iOS 13.0, meeting Apple’s current minimum.
- [ ] Build and test a release archive on physical iPhone and iPad devices. Confirm startup, auth, camera/photo picker, notifications, safe areas, orientation, Dynamic Type, VoiceOver, dark mode, and offline/error paths.
- [ ] Add `PrivacyInfo.xcprivacy` for the app. Inspect all embedded frameworks/SDKs for their privacy manifests and required-reason API declarations.
- [x] Generated App Store icon source is 1024×1024 and has no alpha. Confirm icon and launch screen in the final archive.
- [ ] Upload a production-signed archive; do not use Android’s debug signing configuration as an equivalent release setup.

## App Store Connect metadata

- [ ] Confirm legal seller/developer identity and that the submitting account is the legal entity providing this healthcare-related service (Guideline 5.1.1(ix)).
- [ ] Enter accurate app name, subtitle, category, age rating answers, copyright, support URL, marketing URL (if any), and review contact.
- [ ] Publish a public, active privacy-policy URL. The current Settings privacy view is informational text, not a public policy URL (`lib/main.dart:8288-8292`).
- [ ] Prepare required iPhone and iPad screenshots showing actual functionality; no store screenshots were found in the repository.
- [ ] Ensure store copy accurately describes screening and medication-reference features. Do not claim diagnosis, treatment, guaranteed accuracy, cures, or regulatory clearance.
- [ ] Include a visible medical disclaimer in the store description, with legal review and an accurate regulatory-status decision.
- [ ] Confirm ownership/licensing for all icons, screenshots, images, and video assets.

## App Privacy answers (draft only — verify against production SDK and backend behavior)

Apple requires answers to cover the app and integrated third-party partners. Do not submit these as final without validating Firebase, the hosting provider, Ivy, openFDA/DailyMed, and every transitive SDK.

- [ ] **Data collected:** likely contact information (name/email), user ID, user content (skin/medication images, reports, chat/appointment content), and health/medical data (symptoms, allergies, history, medication, assessment outputs). Verify exact fields and account-linkage.
- [ ] **Purposes:** app functionality, account/authentication, analysis, medication references, storage when consented, support/security. Select only actual purposes.
- [ ] **Linked to the user:** determine per data type; authenticated Firebase UID/account records and saved assessments are account-linked.
- [ ] **Tracking:** no ad/analytics SDK was identified in the direct dependency list. Confirm every SDK and answer tracking questions accurately; do not request ATT unless actual tracking requires it.
- [ ] **Third parties:** disclose Firebase, backend hosting, Ivy AI/ScanSkinAI, Google Gemini, and the openFDA/DailyMed data flow as applicable. Gemini receives only the current typed general-skincare question after consent; it does not receive images, scan results, account/profile details, or prior messages. openFDA receives medication search terms, not skin images.
- [ ] Publish the App Privacy responses and privacy-policy URL in App Store Connect.

## Health, AI, and privacy review

- [ ] Confirm whether the product is a regulated medical device in every distribution region. If it is, provide required regulatory evidence and documentation to App Review.
- [ ] Keep the non-diagnostic limitation and “consult a healthcare professional” message visible in onboarding, results, medication references, and exports.
- [ ] Confirm that external-processing consent identifies the third-party processor and data shared before each relevant transfer. The app obtains affirmative consent before medical-assessment submission and the first SkinChat message; the backend enforces both.
- [ ] Confirm SkinChat consent is stored in local app preferences and can be revoked in Settings. Revocation must block future sends until consent is granted again and must not imply that prior saved conversations are deleted.
- [ ] Verify Gemini API account tier, data-use, retention, and deletion terms before publication. Do not make unverified claims about Gemini retaining or using submitted text.
- [ ] Define retention, deletion, and processor deletion commitments. Review the existing `scan_log.jsonl` under an approved privacy/retention process; it was not inspected during this audit because it may contain health data.
- [ ] Implement a discoverable in-app account-deletion request/flow and delete associated data unless legally retained. A backend administrator-only deletion-request endpoint is not sufficient.
- [ ] Add a public web deletion resource and include its URL in the app if a web step is required.
- [ ] Enable and configure Sign in with Apple as an equivalent option while Google sign-in is available (Guideline 4.8), or remove Google sign-in only after product approval.
- [ ] Confirm user data is not used for advertising, marketing, or unrelated profiling (Guidelines 5.1.2 and 5.1.3).
- [ ] Have counsel review the Privacy Policy and Medical Disclaimer drafts before publishing.

## App Review access and notes

- [ ] Provide App Review with a working demo account or approved full-featured demo mode.
- [ ] Keep production/staging backend and provider services live throughout review.
- [ ] Add clear review notes describing sign-in, SkinChat's text-only Gemini processing and consent, image-analysis, medication-reference sources, saved-record consent, and any feature needing special navigation.
- [ ] If the app is regulated, attach the required approval/clearance evidence and intended-use documentation.
- [ ] Provide contact details and respond to reviewer questions.

## Export compliance, age rating, and business

- [ ] Complete export-compliance/encryption questions based on the actual shipped binary and distribution. Do not infer the answer from backend encryption alone; consult the account owner/legal counsel.
- [ ] Answer the current App Store age-rating questionnaire in App Store Connect.
- [ ] Confirm there are no active subscriptions or digital purchases requiring StoreKit. No in-app-purchase implementation was identified; unused localization strings mention “planned” plans and are not currently referenced.
- [ ] If monetization is added later, use the appropriate Apple payment flow and provide pricing, terms, privacy, and restore/cancellation behavior before release.

## Policy references

- [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/): 1.4.1, 2.1, 2.3.1, 2.4.1, 4.8, 5.1.1(i),(ii),(v),(ix), 5.1.2(i), 5.1.3.
- [Offering account deletion](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion).
- [App Store privacy answers](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy/).
- [Privacy manifest files](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files).
- [Current submission SDK requirements](https://developer.apple.com/news/upcoming-requirements/).
