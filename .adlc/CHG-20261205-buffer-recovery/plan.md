# CHG-20261205-buffer-recovery — rollout

1. Test source/asset/provider changes; review diff and rollback.
2. Merge SocialMarket contract and Scheduler through CI. Apply additive SQL; keep existing grants/auth. Deploy same-OIDC gateway.
3. Keep the editorial pack pending. Do not insert or approve drafts to fill a supply gap; preserve all old 37 published records.
4. Exercise SQL rejection/idempotency fixtures inside rollback transaction.
5. Render/commit source-approved assets. Inspect representative images and ffprobe actual clip.
6. Run live scheduler and verify exact Buffer readback and canonical ACKs. Repeat only to resolve observed errors.
7. Use genuine newly approved SocialMarket intents when available. Never auto-approve drafts or unverified commercial products to meet a queue quota.

Rollback: restore previous scheduler commit; disable publisher schedule during incident; SocialMarket rollback.sql restores prior functions. No automatic deletion or reversal of accepted posts.
