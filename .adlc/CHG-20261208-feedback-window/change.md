# CHG-20261208-feedback-window

Intent / baseline: published Buffer pilot IDs remain scheduled with null published_at in canonical SocialMarket. Run48021180521/job147322368571 at2026-12-08T08:36Z deferred feedback because the runner wall clock was not06UTC. Top10048021105885/job147322123895 collected0published records and skipped its send step; neither is reconciliation proof.

Spec / plan: partition the existing hourly45-minute cron into06UTC and complementary hours, preserving24hourly executions and the sole publisher/concurrency/auth/content gates. Select daily feedback by event.schedule rather than runner time, so a delayed daily event remains eligible. Keep manual dispatch behavior. Enable pipefail so tee cannot hide sync failure. No new workflow/provider/permissions, credentials, post creation, timing edits or SQL writes.

Validation / review: five local regression tests execute the actual Bash step with isolated Python stubs; cover delayed daily event, non-daily deferral, manual sync, failure propagation and complementary hourly schedule. All5passed. Existing application tests remain for CI. Scope review: unchanged publisher bodies, OIDC, Buffer IDs, reconcile exact-ID/sentAt validation and bounded reads. Existing continue-on-error remains; dashboard health must not be inferred from CI.

Authorization: user authorizes routine reversible workflow repairs within this project. Rollback: restore .github/workflows/social-scheduler.yml from66cff7b4279b8648476b9737da9114356593a3b2 and remove new tests.

Production signal: UNVERIFIED. The three canonical records remain open pending actual provider readback and persisted published_at. Daily schedule delivery itself may still be dropped by GitHub; this fix handles delayed starts, not guaranteed cron delivery. No duplicate publication or feed/embedding rerun.
