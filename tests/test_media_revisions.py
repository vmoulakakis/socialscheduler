import copy
import unittest
from datetime import datetime, timezone
from unittest.mock import Mock
from src.buffer_client import BufferClient, BufferAPIError
from src.media_revisions import reconcile_media_revisions

URL='https://raw.githubusercontent.com/vmoulakakis/socialscheduler/main/assets/generated/full.png'
OLD='https://raw.githubusercontent.com/vmoulakakis/socialscheduler/main/assets/generated/old.mp4'
NOW=datetime(2026,12,5,tzinfo=timezone.utc)


class MediaRevisionsTests(unittest.TestCase):
    def setUp(self):
        self.row={'id':'job','status':'scheduled','provider_key':'buffer','platform':'tiktok',
            'format':'photo','media_url':URL,'external_post_id':'post','scheduled_for':'2026-12-06T16:30:00+00:00',
            'caption':'Approved caption','hashtags':['#AI'], 'metadata':{'critic_status':'approved',
            'media_edit':{'revision':'photo-1','approved':True,'kind':'image','url':URL,'expected_source':OLD}}}
        self.post={'id':'post','status':'scheduled','channelId':'tt','text':'Approved caption\n\n#AI',
            'dueAt':'2026-12-06T16:30:00.000Z','assets':[{'source':OLD,'mimeType':'video/mp4'}]}
        self.snapshot={'posts':[self.post]};self.channels={'tiktok':{'id':'tt'}}
        self.outbox=Mock();self.outbox.provider_reconcile_candidates.return_value=[self.row]
        self.client=Mock(); updated=copy.deepcopy(self.post);updated['assets']=[{'source':URL,'mimeType':'image/png'}]
        self.client.edit_post_image.return_value=updated

    def run_revision(self,mode='live'):
        return reconcile_media_revisions(self.client,self.outbox,self.snapshot,self.channels,mode=mode,now=NOW)

    def test_edit_preserves_identity_caption_and_schedule(self):
        result=self.run_revision()
        self.client.edit_post_image.assert_called_once_with('post',URL)
        self.assertEqual(result[0]['status'],'media_verified')
        self.outbox.ack.assert_called_once()
        self.assertEqual(self.post['dueAt'],'2026-12-06T16:30:00.000Z')
        self.assertEqual(self.post['id'],'post')

    def test_dry_run_never_edits_or_acks(self):
        self.assertEqual(self.run_revision('dry-run')[0]['status'],'would_edit_media')
        self.client.edit_post_image.assert_not_called();self.outbox.ack.assert_not_called()

    def test_lost_ack_recovers_by_observing_asset_without_second_edit(self):
        self.post['assets']=[{'source':URL,'mimeType':'image/png'}]
        self.run_revision();self.client.edit_post_image.assert_not_called();self.outbox.ack.assert_called_once()

    def test_completed_revision_is_not_reapplied(self):
        self.row['metadata']['media_edit_applied']='photo-1'
        self.assertEqual(self.run_revision(),[]);self.client.edit_post_image.assert_not_called()

    def test_guard_drift_terminal_state_and_unsafe_input(self):
        for field,value in [('text','User manually changed caption'),('channelId','other'),
                            ('dueAt','2026-12-06T17:30:00Z'),('status','sent')]:
            with self.subTest(field=field):
                original=self.post[field];self.post[field]=value
                self.assertEqual(self.run_revision()[0]['status'],'blocked');self.post[field]=original
        self.row['metadata']['media_edit']['approved']='true'
        self.assertEqual(self.run_revision()[0]['status'],'blocked')
        self.client.edit_post_image.assert_not_called();self.outbox.ack.assert_not_called()

    def test_unexpected_provider_asset_is_not_overwritten(self):
        self.post['assets']=[{'source':'https://example.com/manual.png'}]
        self.assertEqual(self.run_revision()[0]['reason'],'provider_asset_changed')
        self.client.edit_post_image.assert_not_called()

    def test_changed_schedule_in_edit_response_never_acked(self):
        self.client.edit_post_image.return_value['dueAt']='2026-12-06T17:30:00Z'
        with self.assertRaises(BufferAPIError):self.run_revision()
        self.outbox.ack.assert_not_called()

    def test_buffer_edit_payload_has_only_id_and_asset_and_no_retry(self):
        client=BufferClient('not-a-real-key')
        client.execute=Mock(return_value={'editPost':{'post':{'id':'post'}}})
        client.edit_post_image('post',URL)
        args,kwargs=client.execute.call_args
        self.assertEqual(set(args[1]['input']),{'id','assets'})
        self.assertFalse(kwargs['retry_transient'])
        self.assertIn('EditPostInput',args[0])
