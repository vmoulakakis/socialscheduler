import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import generate_missing_assets_v2 as studio
from src.scheduler import SocialScheduler


class NativeAssetsTests(unittest.TestCase):
    def row(self):
        return {'content_item_id':'test', 'platform':'instagram', 'content_kind':'editorial',
            'title':'AI στην επιχείρηση: ξεκίνα από μία δουλειά','cta':'Κράτησέ το για την επόμενη δοκιμή.',
            'visual_brief':{'steps':['Διάλεξε μία επαναλαμβανόμενη εργασία με σαφή είσοδο και αποτέλεσμα.',
                'Δοκίμασε σε ανώνυμα παραδείγματα και κράτησε τις διορθώσεις.',
                'Μέτρησε χρόνο, λάθη και κόστος πριν αποφασίσεις τη συνέχεια.']}}

    def test_platform_dimensions_and_greek_copy(self):
        self.assertEqual(studio.canvas(self.row()).size,(1080,1350))
        self.assertEqual(studio.canvas(self.row(),video=True,page=2).size,(1080,1920))

    def test_overflow_is_rejected_without_truncating_claims(self):
        row=self.row(); row['title']='Δοκιμή ' * 500
        with self.assertRaisesRegex(ValueError,'exceeds_visual_area'):
            studio.canvas(row)

    def test_commercial_asset_never_falls_back_to_unrelated_poster(self):
        row=self.row(); row['content_kind']='commercial'; row['source_media_url']=None
        with self.assertRaisesRegex(ValueError,'product_image_host_required'):
            studio.canvas(row)

    def test_mp4_uses_buffer_video_asset(self):
        from datetime import datetime
        settings={'timezone':'Europe/Athens'}
        scheduler=SocialScheduler(None,settings,{},[])
        from types import SimpleNamespace
        ex=SimpleNamespace(channel_id='tt',text='approved',campaign_id='p',service='tiktok',
            media_url='https://raw.githubusercontent.com/org/repo/main/assets/p.mp4',idea_id=None,format='video')
        with patch.object(scheduler,'_url_works',return_value=True):
            data=scheduler._post_input(ex,datetime.fromisoformat('2099-01-01T10:00:00+02:00'))
        self.assertEqual(data['assets'],[{'video':{'url':ex.media_url}}])
        self.assertEqual(data['mode'],'customScheduled')

    def test_png_remains_image(self):
        from datetime import datetime
        from types import SimpleNamespace
        scheduler=SocialScheduler(None,{'timezone':'Europe/Athens'},{},[])
        ex=SimpleNamespace(channel_id='ig',text='approved',campaign_id='p',service='instagram',
            media_url='https://raw.githubusercontent.com/org/repo/main/assets/p.png',idea_id=None,format='post')
        with patch.object(scheduler,'_url_works',return_value=True):
            data=scheduler._post_input(ex,datetime.fromisoformat('2099-01-01T10:00:00+02:00'))
        self.assertIn('image',data['assets'][0])
