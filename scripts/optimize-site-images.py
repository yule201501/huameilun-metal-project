"""Generate WebP renditions of the site's own photos (the PNG sources stay in place).
Usage: python scripts/optimize-site-images.py
Each rendition keeps its pixels per inch: smaller widths are for smaller slots, picked by the browser via srcset.
Quality is fixed at 88. These renders carry fine high-frequency texture, so PSNR against the source stays at 32-42 dB at
every quality and cannot rank them; 100% crops compared side by side (runtime/image-audit/compare) show no visible
difference from quality 80 upward, and 88 keeps a margin above that. Sources, hashes, sizes and the measured PSNR are
recorded in assets/site-images/webp-manifest.json.
"""
from pathlib import Path
import hashlib, io, json, math
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'frontend/site/public'
MANIFEST = ROOT / 'assets/site-images/webp-manifest.json'
# public path of the source (without /public), widths to render; the first source keeps its own width as the largest
SOURCES = [
    ('/media/bending-worker-hero-ai.png', [1903, 960]),
    ('/media/headquarters-ai-refined.png', [1926, 1280]),
    ('/media/equipment/laser-cutting-ai-refined.png', [1536, 1120, 640]),
    ('/media/equipment/grooving-ai-refined.png', [1536, 1120, 640]),
    ('/media/equipment/press-brake-ai-refined.png', [1536, 1120, 640]),
    ('/media/equipment/wire-cutting-ai-refined.png', [1536, 1120, 640]),
    ('/media/equipment/material-storage-ai-refined.png', [1536, 1120, 640]),
]
QUALITY = 88


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def psnr(a, b):
    """Peak signal-to-noise ratio in decibels between two same-size RGB images."""
    pixels = a.size[0] * a.size[1]
    bands = [sum(count * value * value for value, count in enumerate(ImageChops.difference(a.getchannel(i), b.getchannel(i)).histogram())) / pixels for i in range(3)]
    mse = sum(bands) / 3
    return math.inf if mse == 0 else 10 * math.log10(255 * 255 / mse)


def encode(im, quality, method):
    buffer = io.BytesIO()
    im.save(buffer, 'WEBP', quality=quality, method=method)
    return buffer.getvalue()


def main():
    rows = []
    for source, widths in SOURCES:
        path = PUBLIC / source.lstrip('/')
        with Image.open(path) as opened:
            im = opened.convert('RGB')
        assert widths[0] == im.size[0], (source, widths[0], im.size)
        row = {'source': source, 'sourceSha256': sha(path), 'sourceBytes': path.stat().st_size, 'width': im.size[0], 'height': im.size[1], 'renditions': []}
        for width in widths:
            reference = im if width == im.size[0] else im.resize((width, round(im.size[1] * width / im.size[0])), Image.LANCZOS)
            quality = QUALITY
            target = path.with_name(f'{path.stem}-{width}.webp')
            target.write_bytes(encode(reference, quality, 6))
            with Image.open(target) as check:
                assert check.size == reference.size and check.format == 'WEBP'
                measured = round(psnr(reference, check.convert('RGB')), 2)
            row['renditions'].append({'file': target.relative_to(ROOT).as_posix(), 'width': width, 'height': reference.size[1], 'quality': quality,
                                      'bytes': target.stat().st_size, 'psnrDb': measured, 'sha256': sha(target)})
            print(f'{target.name}: {target.stat().st_size // 1024} KB, quality {quality}, PSNR {measured} dB', flush=True)
        rows.append(row)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps({'generatedBy': 'scripts/optimize-site-images.py', 'quality': QUALITY, 'images': rows}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('source total %.2f MB, largest renditions total %.2f MB' % (
        sum(r['sourceBytes'] for r in rows) / 1048576, sum(r['renditions'][0]['bytes'] for r in rows) / 1048576))


if __name__ == '__main__': main()
