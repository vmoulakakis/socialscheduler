# CHG-20261205-buffer-recovery — production signal

Status: PARTIAL / BLOCKED. SocialMarket PR107 merged as 20a1093197e4d5aaa2dc6985ff4c0c5617aed866 after CI 47509183181 and Merchant CI 47509183346 succeeded. Follow-up privilege hardening and pending-draft policy PR108 merged as 194559556c148758397d4b80a55b8f85978010c8 after CI47511793030 and Merchant CI47511793059 succeeded. Scheduler PR25 head a466d14d9b7c698c7a8c1339d130286d8a3f79f4 has successful CI 47509137946; intentionally held until database/edge contract is deployed.

Supabase apply_migration returned confirmation expired twice; no migration, edge rollout, seed insert or Buffer live create was completed. Do not bypass this approval with execute_sql or a different channel. Current credential is valid (dry run 47507527513). Queue remains underfilled; do not claim the end-to-end chain is healthy.

PR107 scanning review 4810489224 identifies missing explicit EXECUTE hardening for fresh databases. Actual live privileges: mark_assets_ready anon=false/authenticated=false/service_role=true; refill likewise; snapshot refresh anon=true/authenticated=true/service_role=true. Restrict all three to service_role in the staged migration; existing GitHub OIDC is unchanged. The live mark-ready RPC is already protected.

The ten editorial articles are drafts. Their exporter now writes critic_status=pending; do not seed or publish them to hide missing commercial supply. They need a genuine SocialMarket content decision. No previous published post was reset or old failed promotion blindly retried.

Local validation before environment transition: 55 unittest and 63 pytest checks passed; representative Greek cards inspected; ffprobe actual clip: H.264, 1080x1920, yuv420p, 18 seconds. These generated previews were temporary; rerender from approved inputs when deploying.
