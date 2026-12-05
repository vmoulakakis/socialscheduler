#!/usr/bin/env python3
"""Package approved SocialMarket visuals. No copy generation or product substitution."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
import qrcode

SUPABASE_URL = os.getenv('SUPABASE_URL', 'https://gqpbskssrvpfjtujwezc.supabase.co').rstrip('/')
SUPABASE_ANON_KEY = os.getenv('SUPABASE_ANON_KEY', 'sb_publishable_Kcat2PHVjGn32ubiefotfA_iJjCU-B2')
LIMIT = max(1, min(int(os.getenv('ASSET_LIMIT', '30')), 80))
OUT = Path(os.getenv('ASSET_DIR', 'assets/generated'))
RENDER_VERSION = 'approved-native-v5'


def font(size, bold=False):
    path = '/usr/share/fonts/truetype/dejavu/DejaVuSans' + ('-Bold' if bold else '') + '.ttf'
    return ImageFont.truetype(path, size)


def fetch_rows():
    query = urllib.parse.urlencode({'select': '*', 'order': 'created_at.asc', 'limit': LIMIT})
    req = urllib.request.Request(f'{SUPABASE_URL}/rest/v1/socialscheduler_public_asset_feed?{query}', headers={'apikey': SUPABASE_ANON_KEY, 'Authorization': f'Bearer {SUPABASE_ANON_KEY}'})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def lines(draw, text, fnt, width):
    result, current = [], ''
    for word in str(text).split():
        trial = f'{current} {word}'.strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] > width:
            if not current or draw.textbbox((0, 0), word, font=fnt)[2] > width:
                raise ValueError('approved_text_contains_unrenderable_word')
            result.append(current)
            current = word
        else:
            current = trial
    if current:
        result.append(current)
    return result


def block(draw, text, xy, width, size, max_height, fill, bold=False):
    x, y = xy
    for candidate in range(size, 27, -2):
        fnt = font(candidate, bold)
        wrapped = lines(draw, text, fnt, width)
        step = round(candidate * 1.4)
        if len(wrapped) * step <= max_height:
            for line in wrapped:
                draw.text((x, y), line, font=fnt, fill=fill)
                y += step
            return y
    raise ValueError('approved_copy_exceeds_visual_area')


def fetch_product_image(url):
    parsed = urllib.parse.urlsplit(str(url or ''))
    if parsed.scheme != 'https' or not parsed.hostname or not parsed.hostname.endswith(('.alicdn.com', '.aliexpress-media.com', '.supabase.co')):
        raise ValueError('approved_product_image_host_required')
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'SocialScheduler/5'}), timeout=20) as response:
        raw = response.read(8_000_001)
    if len(raw) > 8_000_000:
        raise ValueError('product_image_too_large')
    im = Image.open(BytesIO(raw)).convert('RGB')
    return ImageOps.contain(im, (790, 470), Image.Resampling.LANCZOS)


def canvas(row, video=False, page=0):
    h = 1920 if video else 1350
    im = Image.new('RGB', (1080, h), '#101d2d')
    d = ImageDraw.Draw(im)
    accent, white, muted = '#83ead5', '#f7f9fc', '#c4cfdf'
    d.rectangle((72, 152, 1008, 159), fill=accent)
    d.text((72, 87), str(row.get('brand_name') or 'AI στην πράξη'), font=font(31, True), fill=accent)
    brief = row.get('visual_brief') or {}
    is_editorial = row.get('content_kind') == 'editorial'
    title = str(row.get('title') or '').strip()
    if not title:
        raise ValueError('approved_title_required')
    if is_editorial:
        steps = brief.get('steps') or []
        if not (1 <= len(steps) <= 3) or not all(isinstance(s, str) and s.strip() for s in steps):
            raise ValueError('approved_editorial_steps_required')
        if video:
            d.text((72, 280), f'{page + 1:02d} / {len(steps):02d}', font=font(38, True), fill=accent)
            block(d, title, (72, 395), 920, 76, 400, white, True)
            block(d, steps[page], (72, 900), 910, 60, 570, muted)
            block(d, str(row.get('cta') or ''), (72, 1430), 850, 38, 160, accent, True)
        else:
            block(d, title, (72, 218), 920, 69, 300, white, True)
            for i, step in enumerate(steps):
                y = 560 + 183 * i
                d.text((72, y), f'{i + 1:02d}', font=font(38, True), fill=accent)
                block(d, step, (170, y), 820, 40, 155, muted)
            block(d, str(row.get('cta') or ''), (72, 1160), 920, 36, 110, accent, True)
    else:
        if video:
            raise ValueError('product_video_requires_approved_storyboard')
        product = fetch_product_image(row.get('source_media_url'))
        im.paste(product, ((1080 - product.width) // 2, 440))
        block(d, title, (72, 205), 920, 62, 220, white, True)
        tracking = str(row.get('tracking_url') or '')
        if not tracking.startswith('https://'):
            raise ValueError('exact_approved_tracking_url_required')
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4)
        qr.add_data(tracking); qr.make(fit=True)
        modules = qr.modules_count + 8
        scale = 360 // modules
        if scale < 3:
            raise ValueError('approved_tracking_url_too_dense_for_readable_qr')
        qr.box_size = scale
        qr_image = qr.make_image(fill_color='black', back_color='white').convert('RGB')
        im.paste(qr_image, (1008 - qr_image.width, 930))
        block(d, str(row.get('cta') or 'Δες το προϊόν'), (72, 1000), 520, 38, 200, accent, True)
    return im


def make_poster(row):
    OUT.mkdir(parents=True, exist_ok=True)
    cid = str(row['content_item_id'])
    video = row.get('platform') == 'tiktok'
    suffix = '.mp4' if video else '.png'
    dest = OUT / (cid + suffix)
    poster = canvas(row, video=video)
    poster.save(OUT / (cid + '.png'), optimize=True)
    if video:
        with tempfile.TemporaryDirectory() as td:
            for i in range(len(row['visual_brief']['steps'])):
                canvas(row, video=True, page=i).save(Path(td) / f'{i:02d}.png')
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', '1/6', '-i', f'{td}/%02d.png', '-vf', 'fps=25,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '22', '-movflags', '+faststart', str(dest)], check=True, timeout=120)
    return {'content_item_id': cid, 'status': 'rendered', 'path': str(dest), 'url': row['expected_media_url'], 'render_version': RENDER_VERSION, 'sha256': hashlib.sha256(dest.read_bytes()).hexdigest()}


def main():
    manifest = []
    for row in fetch_rows():
        try:
            manifest.append(make_poster(row))
        except Exception as exc:
            manifest.append({'content_item_id': str(row.get('content_item_id')), 'status': 'error', 'error': type(exc).__name__ + ': ' + str(exc)[:180]})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'manifest.json').write_text(json.dumps({'generated_at': datetime.now(timezone.utc).isoformat(), 'render_version': RENDER_VERSION, 'items': manifest}, ensure_ascii=False, indent=2))
    errors = sum(x['status'] == 'error' for x in manifest)
    print(json.dumps({'rows': len(manifest), 'rendered': len(manifest) - errors, 'errors': errors}))
    if errors:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
