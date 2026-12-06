# CHG-20261205-buffer-recovery — production signal

Status: PUBLISHING EXECUTION VERIFIED; CONTENT SUPPLY PARTIAL. On2026-12-05 Supabase migration was approved and applied. Publishing-outbox version3 ACTIVE matches reviewed source from SocialMarket194559556c148758397d4b80a55b8f85978010c8. All three privileged RPCs reject anon/authenticated and allow service_role. Transactional fixtures verified one valid intent, rejected pending/tracking-mismatch/invalid-date/commercial-mismatch/scalar-steps cases, idempotent refill and asset snapshot contract; rollback left zero fixtures.

SocialScheduler PR25 merged2010e6b63a88c4e215c4737212f2a5880406641a; CI47512435590 passed. First actual asset run47513458855 found FFmpeg absent on hosted runner. PR26 installed FFmpeg conditionally, CI47514107090 passed, mergea267c1a088dee2d850be57fc9938a60889504ca0. Fresh Asset Studio run47514201539 succeeded, generated/committed three real assets (commitd7ac2cd52b54f5d43e775b438c20e9867b1e7deb), and acknowledged their URLs. Automatic workflow_run publisher47514254901, job145656137010, succeeded with scheduled_this_run3 and scheduled_archived3.

Provider readback independently confirmed three customScheduled posts without errors, exact canonical times:
- Facebook6b13f44c0b7acc2b3aa337a8 —2026-12-06T10:15:00+02:00, PNG1080x1350.
- Instagram6b13f44c1761efaf0026e8c1 —2026-12-06T12:15:00+02:00, PNG1080x1350.
- TikTok6b13f44d4720f9280133b792 —2026-12-06T18:30:00+02:00, video/mp4 H.264 duration18000ms.
Canonical outbox IDs e1319c00-0000-4000-8000-000000000001/2/3 are scheduled with those exact provider IDs; last_error is null. Scheduled is NOT published. Keep publication reconciliation based on future real provider evidence.

The pilot is a genuinely reviewed educational AI-for-SMEs theme already within the user's approved topics, with original practical guidance, no commercial offer, affiliate URL or outcome claim. It is an independent content decision, not a bulk approval of the draft pack or a substitute for verified commercial supply. Other draft articles remain unapproved/unseeded. The old37 consumed records were preserved.

Queue truth remains1/10 per channel,3/30 overall; dashboard correctly remains CRITICAL for supply underfill. Commercial portfolio eligibility and offer/merchant checks have NOT been declared healthy or bypassed. Asset rendering and Buffer-only scheduling now run hourly; maintenance must improve genuine approved supply without duplicate/filler posts. No further credential is needed for the verified flow.

## 2026-12-06 — Facebook publication verified

Provider readback at 2026-12-06 10:37 Europe/Athens confirms Facebook post `6b13f44c0b7acc2b3aa337a8` is `sent`, `error=null`, `sentAt=2026-12-06T08:15:18.921Z` (10:15:18 Athens), with the approved caption and 1080x1350 PNG. Permalink: https://www.facebook.com/122133268209480494/posts/122133433503480494 . Source remains outbox `e1319c00-0000-4000-8000-000000000001`; no post was recreated or rescheduled.

Publication itself: ΕΠΙΒΕΒΑΙΩΜΕΝΑ ΛΥΘΗΚΕ. Canonical lifecycle reconciliation: ΜΕΡΙΚΩΣ — SQL readback still reports `scheduled`, `published_at=null`, exact same external ID. Existing `scripts.sync_buffer_metrics` reconciles only provider `sent` evidence through the canonical gateway; scheduled runs defer metrics outside UTC hour 06. No direct SQL override was applied. Instagram (12:15 Athens) and TikTok photo (18:30 Athens) are not yet due at this observation and remain open for actual publication readback. Content supply remains partial; publication does not certify commercial eligibility or queue fullness.

## 2026-12-06 — Instagram publication verified

Provider readback at 12:25 Europe/Athens confirms Instagram post `6b13f44c1761efaf0026e8c1` is `sent`, `error=null`, `sentAt=2026-12-06T10:15:13.737Z` (12:15:13 Athens), correct channel `68a864cf8e37dc1a589afa8b`, approved unchanged caption and PNG1080x1350. Public permalink: https://www.instagram.com/p/DgmncQKlhvM/ . Publication: ΕΠΙΒΕΒΑΙΩΜΕΝΑ ΛΥΘΗΚΕ. No create/edit/reschedule was issued.

SQL readback for canonical outbox IDs ending 001/002/003 still has scheduled/published_at=null and the original external IDs. Provider publication evidence for FB/IG is confirmed; canonical reconciliation remains ΜΕΡΙΚΩΣ until the existing feedback workflow persists it. TikTok photo is not due until 18:30 Athens and remains open for publication verification. No change to content approvals, commercial eligibility or budgets. Gmail official-domain/subject searches and relevant sent search returned no new messages.

## 2026-12-06 — TikTok photo publication verified

Provider readback at 19:41 Europe/Athens confirms same TikTok post `6b13f44d4720f9280133b792` is `sent`, `error=null`, `sentAt=2026-12-06T16:32:21.518Z` (18:32:21 Athens), dueAt unchanged16:30Z/18:30Athens. Asset remains ImageAsset image/png1080x1350, approved caption unchanged, correct channel `6a7c20eab2d9d57743615efa`. Permalink: https://tiktok.com/@billmtiktoker_ai/video/7716229455781317927 . The /video/ permalink returned by provider does not change the verified image asset type. Publication: ΕΠΙΒΕΒΑΙΩΜΕΝΑ ΛΥΘΗΚΕ. No new post/edit/reschedule was issued.

All three original pilot posts now have independent provider sent/sentAt/permalink evidence. SQL readback still shows canonical outbox001/002/003 scheduled/published_at=null with exact original IDs; canonical lifecycle reconciliation remains ΜΕΡΙΚΩΣ until the existing feedback workflow persists provider truth. No direct SQL override, new content approval or commercial eligibility claim. Known PISIPOUK/Commerce email threads unchanged; no new technical mail or relevant sent message.
