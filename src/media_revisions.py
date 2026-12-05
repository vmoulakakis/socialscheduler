"""Apply explicit source-approved image revisions without recreating or rescheduling posts."""
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

from .buffer_client import BufferAPIError
from .socialmarket_outbox import _merge_caption_and_hashtags


def instant(value):
    return datetime.fromisoformat(str(value).replace('Z', '+00:00'))


def reconcile_media_revisions(client, outbox, snapshot, channels, *, mode='live', now=None):
    now = now or datetime.now(timezone.utc)
    results = []
    for row in outbox.provider_reconcile_candidates('buffer', limit=100):
        meta = row.get('metadata') or {}
        edit = meta.get('media_edit') or {}
        revision = edit.get('revision')
        if not revision or meta.get('media_edit_applied') == revision:
            continue
        if len(results) >= 3:
            break
        post_id = row.get('external_post_id')
        service = row.get('platform')
        wanted = edit.get('url')
        parsed = urlsplit(str(wanted or ''))
        safe_url = (parsed.scheme == 'https' and parsed.netloc == 'raw.githubusercontent.com'
                    and parsed.path.startswith('/vmoulakakis/socialscheduler/')
                    and '/assets/generated/' in parsed.path and parsed.path.endswith('.png')
                    and not parsed.query and not parsed.fragment)
        if (row.get('status') != 'scheduled' or row.get('provider_key') != 'buffer'
            or edit.get('approved') is not True or edit.get('kind') != 'image'
            or meta.get('critic_status') != 'approved' or row.get('format') != 'photo'
            or not safe_url or row.get('media_url') != wanted or not post_id):
            results.append({'job_id':row.get('id'),'status':'blocked','reason':'invalid_approved_media_revision'})
            continue
        posts = (snapshot or {}).get('posts') or []
        post = next((p for p in posts if p.get('id') == post_id), None)
        expected_channel = (channels.get(service) or {}).get('id')
        if not post or not expected_channel or post.get('status') != 'scheduled' or post.get('channelId') != expected_channel:
            results.append({'job_id':row['id'],'status':'blocked','reason':'provider_post_not_safely_editable'})
            continue
        due = instant(row['scheduled_for'])
        caption = _merge_caption_and_hashtags(row['caption'], row.get('hashtags'))
        if instant(post['dueAt']) != due or post.get('text') != caption or due <= now + timedelta(minutes=5):
            results.append({'job_id':row['id'],'status':'blocked','reason':'schedule_or_caption_changed'})
            continue
        sources = [a.get('source') for a in post.get('assets') or []]
        if sources != [wanted] and sources != [edit.get('expected_source')]:
            results.append({'job_id':row['id'],'status':'blocked','reason':'provider_asset_changed'})
            continue
        if sources == [wanted] and not str((post.get('assets') or [{}])[0].get('mimeType','')).startswith('image/'):
            results.append({'job_id':row['id'],'status':'blocked','reason':'provider_asset_not_image'})
            continue
        if mode != 'live':
            results.append({'job_id':row['id'],'status':'would_edit_media','post_id':post_id})
            continue
        if sources != [wanted]:
            updated = client.edit_post_image(post_id, wanted)
            if (updated.get('id') != post_id or updated.get('channelId') != expected_channel
                or updated.get('status') != 'scheduled' or updated.get('text') != caption
                or instant(updated.get('dueAt')) != due
                or [a.get('source') for a in updated.get('assets') or []] != [wanted]
                or not str((updated.get('assets') or [{}])[0].get('mimeType','')).startswith('image/')):
                raise BufferAPIError('Media edit readback did not preserve post identity, caption, schedule and asset')
            post.update(updated)
        outbox.ack(row['id'], 'scheduled', external_post_id=post_id, scheduled_at=row['scheduled_for'],
                   metadata={'media_edit_applied':revision,'media_edit_verified_at':now.isoformat()})
        results.append({'job_id':row['id'],'status':'media_verified','post_id':post_id,'revision':revision})
    return results
