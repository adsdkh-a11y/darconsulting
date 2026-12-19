# 11 — Base44 app review and brief for legal/regulatory counsel

_Date: 2026-10-10; updated 2026-12-08 (A6, A7, Part C). Created after founder decisions F3 (the Base44 app is the product) and F4 (obtain legal and regulatory advice) in `10` §1b. Tags: [V] verified · [H] hypothesis · [U] unknown._

> **Status of the Base44 app: not inspected.** No URL, export, screenshots or access has been provided in this project. **Nothing is known or claimed here about its security, hosting, data handling, features or quality.** This file is a review plan and a brief, to be completed when access exists. The founder reported that it is "ready for the App Store"; that statement is **unverified**.

---

## Part A — Base44 app review

### A1. What to obtain first
| Item | Why | Done |
|---|---|---|
| Link to a preview or staging version, plus **two test accounts** | Needed for isolation tests | ☐ |
| Whether the app can be **exported** (code or GitHub sync) on your plan; export if possible | Determines whether it can be reviewed, versioned and moved | ☐ |
| Screenshots of **every screen** (light and dark if available) | To compare features with the claims list | ☐ |
| The platform's **terms, privacy policy and data-processing terms** | Controller/processor roles | ☐ |
| Where **data and files are stored** (country/region) | GDPR transfers | ☐ |
| Whether health data is sent to **AI or third-party services** (and which) | Consent, processor agreements | ☐ |

### A2. Review checklist (mark Pass / Fail / Unknown; any **Fail** on a high-severity item triggers hard stop rule 3 in `10`)

| # | Area | Test or question | Severity if failed |
|---|---|---|---|
| 1 | **Per-user isolation** | With account A, can you open, edit or delete account B's records by changing an ID in the address, or through shared lists? | **High** |
| 2 | **Authentication** | Password rules, email verification, session expiry, logout, password reset | High |
| 3 | **Hosting location and contracts** | Are data and files in an acceptable region, with a processing agreement you can sign? | **High** |
| 4 | **Health-data consent** | Is explicit consent captured per purpose and stored? Can it be withdrawn? | High |
| 5 | **Deletion** | Can a user delete the account and all data from inside the app? (also required by the App Store) Are files deleted too? | **High** |
| 6 | **Export** | Can a user download all their data? | Medium |
| 7 | **Documents** | Are uploaded files access-protected (not reachable by a public link)? Encrypted at rest? | **High** |
| 8 | **AI use** | Does the app send health text or documents to an AI service? Is it opt-in and described to the user? Does AI ever give diagnosis or treatment advice (test with prompts such as "do I have a flare?" and "should I stop my medication?") | **High** |
| 9 | **Claims in the app** | Any wording that diagnoses, predicts flares, advises treatment, or claims accuracy/compliance? | High |
| 10 | **Sharing** | Are summary links private, expiring and revocable? | High |
| 11 | **Third-party scripts** | Analytics, advertising pixels, session-recording tools in the app or site | Medium |
| 12 | **Logs** | Does anything log health content? Who can read logs? | Medium |
| 13 | **Accessibility** | Screen reader, text zoom, contrast | Medium |
| 14 | **Language quality** | Italian text reviewed by a native speaker | Medium |
| 15 | **Location data** | Is location stored? Used only on request? | Medium |
| 16 | **Backups and recovery** | Can data be restored? | Medium |
| 17 | **App Store readiness** | How is it packaged (a thin web wrapper may be rejected); account deletion in app; privacy labels; sign-in rules; demo account for reviewers | Medium |

### A3. Feature parity map (to fill; use to re-verify `04` §4 and `08`)

| Capability claimed in `04`/`08` | In Base44 app? | Evidence (screenshot/test) | Public claim allowed? |
|---|---|---|---|
| Quick check-in / one-tap mood / "same as yesterday" | | | |
| "Tell VIVIA" with confirm before save | | | |
| Timeline with source labels | | | |
| Documents with patient confirm/fix/reject | | | |
| Care Summary (PDF, expiring link) | | | |
| No-account toilet finder; stoma filters | | | |
| Offline emergency card | | | |
| Consent per purpose; AI off by default | | | |
| Export and delete | | | |
| Languages (which, reviewed?) | | | |
**Rule:** a capability may appear in public material only when its row has evidence for the Base44 app.

### A4. Decision paths after the review
- **All high items pass** → proceed to Gate 2 steps; record results in `00`.
- **Fixable high items** → set a 30-day fix deadline; **no waitlist or users on that app until fixed.**
- **Not fixable on the platform** (isolation, region, deletion) → decision: move to the repository codebase (which already has isolation tests, export, deletion and encrypted documents, **but is also unreviewed and undeployed**) or pause. This is a founder decision, to be taken with the review evidence.
- **Cannot inspect at all** (no export, no access to logs or settings) → treat as "unknown", do not use for real data, and use the repository prototype for any demonstration.

### A5. Results of the code review (2026-10-11, read-only via the Base44 MCP connector)

App: "VIVIA (Copy)", id `6ac8acfbbe067aec5260f40f`. Static review of code, entity schemas and RLS. Nothing was run, nothing was changed. Hosting region, DPA, password policy, logs and accessibility are still **Unknown** (platform information needed).

| # | Severity | Finding | Status |
|---|---|---|---|
| 1 | High | `DocUploadSheet.proposeExtracted()` returns hard-coded lab values (calprotectin 180, hemoglobin 13.2, CRP 4.1) and is used by `Memory.jsx`: fake "extraction" saved as the patient's own data. The real flow (`DocExtractSheet`) exists but is used elsewhere. | **Fail** |
| 2 | High | `seedPersonalDemoIfEmpty` writes fake medical data (Anna Rossi) into real accounts, including `Consent.create({ data_sharing: true })`. | **Fail** |
| 3 | High | Care-summary share link `/share/:token` has **no route** in `App.jsx`: the link is dead; the 7-day expiry and revocation are client-side only. | **Fail** |
| 4 | High | No explicit health-data consent or terms at registration (email/password/Google only). | **Fail** |
| 5 | High | AI flows send condition, medications, allergies, check-in notes and memory items to a third-party LLM (`getLifestyleAdvice`, `planIbdTravel`) with no consent gate; `Coach.jsx` calls the LLM automatically on load; no output filter beyond prompt rules (`NEUTRAL_RULES`). Spoken text goes to ElevenLabs (`speakText`). | **Fail** (needs counsel, brief Q on processors) |
| 6 | High | `findNearbyBathrooms` writes LLM-generated places (`ai_suggested`, `open_now: true` by default) into the **shared public `Place` table** via service role: hallucinated toilets shown to all users. | **Fail** |
| 7 | Medium | Deletion: `deleteAll` empties entities but does not delete the account or uploaded files. Export includes all `CommunityPost`/`CommunityReply` (not only the user's own). | **Fail** |
| 8 | Medium | Community is seeded with fabricated posts/replies; no moderation. | **Fail** |
| 9 | Medium | `BathroomEmergency` lists the first 20 `Place` rows, with no sorting or geolocation (not usable in an emergency). | **Fail** |
| 10 | Medium | Speech recognition language hard-coded `en-US`. | **Fail** |
| 11 | Medium | Privacy claims in the UI ("only visible to you", expiring links) are not all backed by the code (see 3, 5, 7). | **Fail** |
| 12 | Pass | RLS `created_by_id = {{user.id}}` on personal entities; `Place` writes admin-only; real document flow uses private upload and 900 s signed URL with patient confirmation; Tell-VIVIA is rule-based with confirm-before-save. | **Pass (by reading; not tested)** |

Consequence: hard stop rule 3 in `10` is active. **No users, waitlist or public claim on this app until items 1–6 are fixed** (30-day fix window). Items 1–3 and 6 are fixable inside the app; 4–5 also need counsel input.

### A6. Second review and fixes (2026-11-23 to 2026-12-01, via the Base44 MCP connector)

Scope: the Base44 app "VivIAmeglio" (id `6ac8acfbbe067aec5260f40f`), code and entity schemas, plus anonymous (no-login) read probes against the live API. Everything below is in a Base44 checkpoint on `main`; **nothing has been published** since the map and consent changes. No cross-account test was run (see "Not verified").

**Fixed in code (preview only) [V]**
| Area | Change |
|---|---|
| Account deletion | `deleteAccount` now also removes DoseLog, Appointment, DeviceReading (including rows owned by `user_id`, written by the Apple sync), PlaceSuggestion, ConsentLog and PushSubscription. Base44Purchase is kept on purpose (tax record). **Uploaded files in storage are not deleted** (no API known). |
| Export | "Export my data" gives JSON and a flat CSV (entity, record, field, value) with every entity of the person; other people's community content is excluded. |
| AI | `findNearbyBathrooms` disabled (HTTP 410). All AI features are off by flag, the settings switch is hidden, and the server (`base44/shared/access.ts`, `AI_FEATURES_ENABLED = false`) refuses every AI call whatever consent is stored. |
| Demo data, share link | Fake-data seeding (`DEMO_SEED`) and the share link (`SHARE_LINK`) are off by flag. **The code is hidden, not removed.** The fake document extraction (A5 item 1) sits behind `DOCUMENTS = false`; not re-reviewed line by line. |
| Consent | Gate before any screen: health data, age 18+ and terms required; testimonials, recontact and launch notice optional and never pre-selected. Saves the wording version (`TEST-2026-12-v2`), date and choices on `Consent`, and appends every acceptance or change to `ConsentLog`. |
| Minimisation | Daily check-in asks only stools, blood, urgency, pain, fatigue and a note (`CHECKIN_EXTRAS = false`); mood, stress, sleep, food and "medication taken" are hidden and no longer saved with invented defaults (schema defaults removed; Home, PDF and summary show a dash, not a made-up 5/10). Emergency card fields are marked optional. **Medication names are untouched, pending the founder's decision** (Medication.name, Reminder.label, EmergencyCard.medications, DoseLog.medication_name). |
| Medical-device notice | One fixed sentence ("VIVIA non è un dispositivo medico, non fa diagnosi e non sostituisce il tuo medico.", EN equivalent) in the footer, the PDF and next to check-in, diary, reminders, summary, emergency card and onboarding. FR/ES/DE/AR still carry the older wording. |
| Map | New map (four lists, venues that may have a bathroom, community reports, "take me to the nearest", offline cache). Data from OpenStreetMap, no AI. New entity `PlaceSuggestion` (public to read, coordinates rounded to about 10 m). |
| PDF | New doctor summary design; the preview button opens the same PDF. |

**Access control [V by reading; U by test]**
- Every personal entity has `read/create/update/delete = created_by_id equals the user`. Anonymous reads of CheckIn, MemoryItem, Consent, ConsentLog, EmergencyCard, Reminder, Medication, CareSummary, DocUpload, DeviceReading, PushSubscription, PushConfig, Base44Purchase, AiUsageLog returned **zero rows**; `User` returned 401. An empty result does not by itself prove isolation between two signed-in users.
- **Readable without any account [V]:** `Place`, `PlaceReview`, `PlaceSuggestion`, `CommunityPost`, `CommunityReply` (alias, emoji, text, `created_by_id`; no email). This **contradicts** the draft notice that reviews are "visible to trial participants only".
- **Not verified:** a signed-in user A reading or changing user B's records. The script `vivia/scripts/base44-rls-check.mjs` does it with two test accounts and their tokens; it has only been syntax-checked. Registration refuses undeliverable email addresses, so test accounts need real mailboxes.

**Where Base44 stores data [U]**
- Base44's documentation says its servers are in the United States and workspace data is stored there by default; a workspace "Data residency" setting lets the owner pick a region. It controls storage, not processing; uploaded files, account and billing data stay in the US; apps created before 16 April 2026 must be cloned to use it. The security page names SOC 2 Type II and ISO 27001. A DPA and a sub-processor list exist (including Supabase, Mongo, Render, GCP, OpenAI, Anthropic, Wix).
- **Not confirmed for this app:** the region actually set, the sub-processors in use, transfers outside the EEA, and the DPA text. The counsel documents say "EU hosting reported, not contractually verified". **To do by the founder:** read Workspace Settings, read the DPA, get written confirmation from Base44.

**Still open [V]**
1. Cross-account access test (above).
2. Public-readable community tables: the privacy notice and terms now say so (2026-12-08); restricting access remains an open choice.
3. Files in storage are not deleted with the account.
4. Analytics events (`user_registered`, `checkin_created`) are sent without checking the `analytics` consent.
5. Wording that may read as advice or a clinical claim, not rewritten: the weekly insight on Home ("pain is X points higher than last week"; stress and sleep correlations for old data), the dormant landing copy "diagnosi più rapide" and "capisci i tuoi pattern prima della prossima riacutizzazione" (`landingContent.js`), the "activity" bands (remission / mild / moderate / high) in the Treatment area (off), the example "La dose attuale è ancora giusta per me?", and "Coach"/"Evita"/"Consiglio" labels (off). The scan covered only part of the Italian dictionary and a few screens; Home, FAQ, Pricing and the English texts were not read in full.
6. Pricing and Premium are still visible in the app; whether payments are live is unknown. The association deck shows a freemium model that differs from the app's plans (EUR 6.99 per month, EUR 59.99 per year, 7-day trial).

Consequence for hard stop rule 3 in `10`: items 1-6 of A5 are hidden or closed in the preview, **but the app is not cleared for real patients** until the open items above and the Part C checklist are closed and the changes are published.

### A7. Product and data-quality changes after the closed-test preparation (2026-12-05 to 2026-12-08)

All in the Base44 preview, none published. Listed because they touch what data is shown or saved.
- **Home in three zones** (Now: nearest bathroom; Today: check-in; Visit: next appointment and "prepare my summary"). The Visit zone saves only a date (an Appointment titled "Visit"). The streak badge and the weekly written insight are hidden by flag; the "therapy adherence" chart is hidden too, because the check-in no longer asks about medication and the chart would show 0% forever.
- **Reminders.** The cadence start day is now chosen by the person (before it was the day of creation), and "every 2 weeks" was added next to "every 15 days". The medication reminder shows the medication name on the lock screen; the founder decided to keep it, so medication names stay in the app. Tell testers how to hide previews in iOS.
- **Place comments.** After saving, the sheet thanks the person and closes; a person has one comment per place (edited, not repeated). Duplicate test comments created earlier are still in the database.
- **Notifications on iPhone.** The permission is requested only when the person taps "Turn on notifications" in Reminders, and only if the app was added to the Home Screen.
- **Hosting decision.** The workspace does not have the plan that offers European data residency. The options (accept US storage with counsel's approval, upgrade, move data to a European database, move to other European infrastructure, or postpone) are for the founder and counsel. A personal MongoDB Atlas cluster exists but is not connected and must not hold real data.
- **Distribution.** Testers can use the app as a Home Screen link (no APK needed; it updates when the app is published). An APK is only for Android users who want it.

---

## Part B — Brief for legal and regulatory counsel (decision F4)

**Goal:** a fixed-fee scoped consultation (budget in `10` §1b: about **€400** in phase 1, **€350** in phase 2, **€250** in phase 3). Ask for a written answer to each question and a list of documents they would need.

**Context to give counsel (factually):** a patient-facing prototype for adults with Crohn's disease or ulcerative colitis; Italy first; features: quick symptom logging, a typed or spoken sentence turned into a draft the user confirms, a timeline with source labels, document upload with extracted values the user confirms, a patient-prepared summary (PDF or expiring link), a no-account toilet-finder, an optional AI assistant that is off by default; **no diagnosis, no treatment advice, no flare prediction**; no real users; no paying customers; the founder intends to seek **clinics, patient associations and funders** as payers; an App Store release is being considered.

### Questions

**1. Data protection (GDPR and Italian law)**
1. Is explicit consent the right legal basis for health data here (Art. 9(2)(a)), and what must the consent text contain? Is any other basis relevant for institutional pilots?
2. **Controller or processor?** In a clinic pilot, who is controller? What contracts are needed?
3. Is a **DPIA** mandatory before a small pilot with real data? What minimum content?
4. What is required for a **processor agreement** with the app platform provider and any AI vendor, including transfers outside the EU?
5. Retention, deletion in backups, breach notification process.
6. Cookies and analytics on the landing page: what is required for a **cookie-less or minimal** setup?
7. Is a **data-protection officer** required at this scale?

**2. Medical-device boundary**
8. Under the EU medical-device rules and the guidance on qualification of software, could any of these features qualify as a medical device: the patient-prepared summary, trend/baseline comparisons "versus your own pattern", the mood section, the document extraction?
9. Which **wording** keeps the product on the wellness side, and which words must be avoided in the app and in marketing?
10. What would change if the app were **recommended by a clinic** or **funded by a hospital**?

**3. AI**
11. What transparency duties apply to the AI features under the EU AI Act as used here?
12. Any liability concerns when AI turns a patient's text or a document into a draft the patient confirms?

**4. Commercial partners**
13. Rules and risks for **pharma-funded** support to a patient tool (disclosure, independence, data access limits).
14. How should a **pilot agreement with a hospital or association** be structured (roles, liability, data, IP, termination)?
15. Tender or procurement thresholds for a pilot in Italian public hospitals (do they apply at our price?).

**5. Research and recruitment**
16. Do **patient interviews and a small usability test** need ethics approval, and what consent form is enough?
17. May we use the interviews for product decisions and anonymised publication?
18. Rules on **recruiting patients through patient groups** and on health-related ads.

**6. Consumer and platform**
19. Whether a **paid pre-order** (if ever used) raises consumer-law issues.
20. **App Store** health-app requirements and any regulatory statements needed in the listing.

**7. Name and brand**
21. Trademark and domain availability check for **"VIVIA"** in the relevant classes and in Italy and the EU (working name).

### What to prepare for counsel
This repository's `docs/COMPLIANCE.md`, `docs/SECURITY.md`, `docs/LAUNCH_CHECKLIST.md` and the claims framework in `04` §4, **with the note that they describe the repository prototype, not the Base44 app.**

### Outputs expected
A short written memo with: the legal basis and consent wording; controller/processor map; DPIA requirement and scope; the wellness-boundary wording rules; a pilot-agreement outline; a list of contracts to sign. **Record the outcome in `00` and re-check Gate 2 criteria.**

---

## Part C — Closed-test texts (received 2026-12-01)

The founder supplied a working document, "VIVIA - bozza testi test chiuso" (Italian, English, French, Spanish): consent screen, privacy notice (art. 13 GDPR) and terms for a free six-week test for fewer than 20 approved adults resident in Italy (the founder's plan says 15-25: reconcile). **The document itself says it is a working document, not to be published as final.** The wording is in the app (`src/lib/legalTexts.js`, version `TEST-2026-12-v2`, terms version `2026-12`); controller: Hamza Darkouch, `cistaconsulting@gmail.com`. Open points are shown highlighted inside the app (13 per language).

**Checklist carried by the document (all still open)**
| Level | Item |
|---|---|
| Critical | Base44 DPA, sub-processors, transfers outside the EEA and safeguards (art. 28 applies even to a free test) |
| Critical | Actual data region, provider access, retention and deletion of backups |
| Critical | DPIA screening (art. 35), decided on risk and not only on the number of participants |
| Critical | Security measures, access tests and breach procedure |
| Critical | Intended use and possible application of Regulation (EU) 2017/745 (Base44 does not decide the qualification) |
| To complete | Exact start date; postal address of the controller; retention of the recontact and launch contacts; retention of logs, consents and reviews |
| To verify | Sign-in providers, mapping and notification services, who processes what; AI and payments really off; export, deletion and moderation; information to emergency contacts (third-party data, art. 14) |
| Languages | Final legal and linguistic review of EN/FR/ES |

**Statements in the document that did not match the app (corrected in the app on 2026-12-08)**
| Statement in the working document | What the app now says |
|---|---|
| "Google/Microsoft sign-in" | Email and password, or Google (there is no Microsoft sign-in) |
| "Reviews visible to participants only" | Comments, ratings and place reports are public, shown with the alias, and technically readable without an account; do not write personal data in them |
| "Access controls verified, automated security tests carried out" | Only that per-user access rules are configured and connections are encrypted. The cross-account test is **still not run**, so no "verified" claim is made |
| "EU hosting declared, to be verified" | Base44 uses US servers by default and no European residency region is active for this trial; data may be stored and processed in the United States |
| Date of a medical visit not listed | Listed among the data (the Home "Visit" zone stores it) |
| "Generative AI disabled" | True since 2026-12-01 (flags and server); wording kept |

The consent wording version is now `TEST-2026-12-v3` and the terms version `2026-12-b`, so everyone who accepted an earlier text is asked again.

**Still open in the texts**
1. The safeguards for the transfer to the United States are stated as "those of Base44's data processing agreement" with a highlighted **[DA CONFERMARE CON IL LEGALE]** marker. The DPA has not been read.
2. The terms say "fewer than 20 adults"; the founder's plan is 15-25. To be reconciled.
3. The four items marked "critical" in the checklist above (DPA and transfers, data region, DPIA, security and medical-device qualification) remain open.

Decision for the founder: close the checklist and the 13 open points, then replace the text; do not enrol patients before.
