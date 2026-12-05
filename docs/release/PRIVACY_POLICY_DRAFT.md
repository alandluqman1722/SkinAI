# SkinAI Privacy Policy — Editable Draft

> **DRAFT ONLY — HAVE A LAWYER REVIEW BEFORE PUBLICATION.** This draft intentionally contains unresolved placeholders. It is not a statement that the current production service has implemented the listed retention, deletion, or processor controls. Do not publish until every placeholder is completed and the text matches production behavior.

**Effective date:** [DATE]  
**App/service operator:** [FULL LEGAL ENTITY NAME]  
**Registered address:** [BUSINESS ADDRESS]  
**Privacy contact:** [PRIVACY CONTACT EMAIL]  
**Public privacy URL:** [PUBLIC HTTPS URL]  
**Data-protection contact / representative, if required:** [NAME AND CONTACT]

## 1. Scope and operator

This policy describes how **[FULL LEGAL ENTITY NAME]** (“SkinAI,” “we,” “us”) handles information when you use the SkinAI mobile application and related services. SkinAI provides AI-assisted skin-image screening and educational/medication-reference features. SkinAI is not a substitute for professional medical care. Its exact regulatory status and intended use must be confirmed by the operator before publication.

## 2. Information we handle

Depending on the features you choose, SkinAI may handle:

- **Account information:** name, email address, authentication identifiers, and sign-in provider information.
- **Health and assessment information:** age, sex, skin concerns, symptoms, body location, allergies, medical history, pregnancy/breastfeeding status, medication names and use, examination findings, reports, and assessment results.
- **Images and files:** skin images, medication images, and files/reports you choose to upload.
- **Appointments and communication:** appointment details, doctor-directory interactions, and messages or other content you choose to submit.
- **App and preference information:** language, theme, notification and routine preferences, and local scan history.
- **Technical and security information:** [DESCRIBE ACTUAL REQUEST LOGS, ERROR LOGS, DEVICE/SDK DATA, AND RETENTION]. Do not include health content or access tokens in logs.

Do not submit information about another person unless you are authorized to do so and have any legally required permission.

## 3. How information is used and shared

- **Account and app operation:** Firebase Authentication and related account services are used to sign in and maintain app features. [IDENTIFY THE FIREBASE PROJECT/PROCESSOR AND REGIONS AS VERIFIED.]
- **Skin screening:** when you choose to submit an assessment and affirmatively consent, the image and the necessary request data are sent to the SkinAI backend and then to **Ivy AI / ScanSkinAI** for screening. The app should not claim that image analysis is performed locally.
- **SkinChat:** after you affirmatively consent before sending a message, only the current typed question is sent by the SkinAI backend to **Google Gemini** for a general skincare reply. The app does not add images, scan results, diagnoses, profile details, or other personal data to the Gemini request; do not include personal information in your question. Emergency, diagnosis, and out-of-scope questions receive local safety responses instead. SkinAI stores messages and replies in the authenticated conversation history. The Gemini consent choice is stored in local app preferences on this device; there is no separate account-level Gemini consent record. You can revoke consent in Settings; revocation blocks future message sends until you consent again, but does not delete previously saved conversations. Do not publish until the selected Gemini API tier's data-use and retention terms are verified; do not claim that Gemini does not retain or use submitted text unless confirmed for the production account.
- **Medication references:** when you enter a medication name, the backend may query **openFDA** and/or **NIH DailyMed**. Skin images are not sent to openFDA for medication-name lookups.
- **Optional record storage:** assessment records or selected files are retained only when you separately choose the applicable storage option. [STATE EXACT DATA, ENCRYPTION, RETENTION PERIOD, AND DELETION PROCESS.]
- **Service providers:** [NAME BACKEND HOSTING, DATABASE, STORAGE, EMAIL, AND OTHER PROCESSORS; STATE PURPOSES/REGIONS/RETENTION.]
- **Legal and safety reasons:** information may be used or disclosed where required by applicable law, to protect users, or to enforce the service terms, with appropriate safeguards.

We do not sell health information. We do not use health information for advertising or unrelated profiling. [Verify these statements against every SDK, processor, and production configuration before publication.]

## 4. Consent and choices

Before a supported assessment upload, the app presents a disclosure and asks for an affirmative choice to send the relevant information to external processing providers. Declining prevents that upload. Saving an assessment or selected files is a separate choice.

Before the first SkinChat message (and again after revocation), the app explains that only the current typed question is sent to Google Gemini and asks for affirmative consent. The app does not add images, scan results, diagnoses, profile details, or other personal data; users are instructed not to include personal information in their question. Declining prevents the message from being sent, and saved conversation history remains available. The choice is stored locally on the device and can be revoked in Settings. Revoking prevents future sends until consent is granted again; it does not delete prior saved conversation history. There is no separate account-level Gemini consent record. The app handles emergency and diagnosis questions locally.

You can choose not to provide optional information or not to use an upload feature. You may manage notification permissions in your device settings. [DESCRIBE HOW USERS WITHDRAW CONSENT AND HOW WITHDRAWAL AFFECTS EXISTING RECORDS.]

## 5. Retention

We retain each category only for as long as needed for the purposes above or as required by law:

| Information | Proposed retention — operator must complete |
|---|---|
| Account/authentication data | [PERIOD / DELETION TRIGGER] |
| Assessment records and reports | [PERIOD; INCLUDE OPTIONAL STORAGE CONSENT] |
| Original images and attachments | [PERIOD; INCLUDE PROCESSOR RETENTION] |
| SkinChat messages and replies | [FIREBASE RETENTION; VERIFY GEMINI API DATA-USE/RETENTION TERMS FOR THE PRODUCTION TIER] |
| Local scan history | [PERIOD / USER CONTROL / DEVICE BACKUP BEHAVIOR] |
| Security and service logs | [PERIOD; CONFIRM THEY CONTAIN NO HEALTH CONTENT OR TOKENS] |
| Consent records | Gemini consent state is stored in local app preferences on this device; withdrawal affects future Gemini requests and does not delete existing chat history. No account-level consent record is currently stored. |

Do not publish this policy until retention settings for SkinAI, Firebase, Ivy, the backend host, and any other processor are confirmed.

## 6. Account and data deletion

To request deletion, use **[IN-APP SETTINGS PATH]** or visit **[PUBLIC WEB DELETION REQUEST URL]**. The process must be usable without reinstalling the app. We will verify the request, explain the expected completion time, delete the account and associated information from our systems and request deletion by relevant service providers, except information we are legally required to retain.

**Deletion completion time:** [PERIOD]  
**Data retained and legal basis, if any:** [DETAILS]  
**Support for deletion requests:** [CONTACT]

This section must remain a draft until the in-app flow, web resource, processor deletion process, and response timelines actually work.

## 7. Security

We use appropriate technical and organizational safeguards, including HTTPS for network transmission and access controls. [DESCRIBE VERIFIED AT-REST ENCRYPTION, KEY MANAGEMENT, BACKUPS, AND INCIDENT RESPONSE.] Do not claim encrypted local storage for scan history until it is implemented and tested.

No method of storage or transmission is completely secure. We will notify affected users and authorities where required by applicable law.

## 8. Children

**Intended age group:** [OPERATOR TO DECIDE AND ENTER]  
**Children’s data practices:** [DESCRIBE AGE SCREENING, PARENTAL CONSENT, COLLECTION LIMITS, AND DELETION PROCESS AS REQUIRED BY EACH MARKET.]

Do not state “not intended for children” unless the product, store target-audience declaration, and actual behavior support that statement. Obtain legal review for COPPA and other applicable child-privacy requirements.

## 9. International processing and rights

Information may be processed in [COUNTRIES/REGIONS TO CONFIRM]. Depending on your location, you may have rights to access, correct, export, restrict, object to, or delete information. To exercise a right, contact [PRIVACY CONTACT EMAIL] or use [PRIVACY RIGHTS URL]. We will respond as required by applicable law.

## 10. Changes and contact

We will update this policy when practices change and identify the effective date above. For privacy questions or complaints, contact:

**[FULL LEGAL ENTITY NAME]**  
**[POSTAL ADDRESS]**  
**[PRIVACY CONTACT EMAIL]**  
**[PUBLIC SUPPORT URL]**

---

### Publication gate

- [ ] Lawyer reviewed for all launch jurisdictions.
- [ ] All bracketed placeholders completed with verified facts.
- [ ] Matches app, Firebase, backend, Ivy, openFDA/DailyMed, hosting, logs, backups, and actual retention.
- [ ] Public HTTPS URL is active, non-geofenced, non-editable, and linked from the app and both store listings.
- [ ] In-app and web account deletion are live and tested.
