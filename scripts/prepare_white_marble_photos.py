"""Make display copies; preserve all 52 camera files byte for byte outside Git.

Usage: python3 scripts/prepare_white_marble_photos.py PACK_DIRECTORY STAGING_DIRECTORY
Upload the resulting manifest with the existing museum R2 workflow before publishing.
"""
from pathlib import Path
import hashlib
import json
import shutil
import sys
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://images.mertonmuseum.com/museum-notes/white-marble/'
# Camera held sideways: correct display copies only. Originals remain unchanged.
ROTATE = {'3971', '3978', '3980', '3991', '3999', '4002'}

def prepare(source, stage):
    catalog = json.loads((source / 'catalog.json').read_text())
    out = ROOT / 'museum-notes/white-marble/data'
    previous = json.loads((out / 'photos.json').read_text()) if (out / 'photos.json').exists() else {}
    photos, uploads = {}, []
    for work in catalog:
        for role, files in [('work', work['photos']), ('label', work['labels'])]:
            for rel in files:
                src = source / rel
                key = src.stem
                assert key not in photos, key
                original = Path('originals') / work['slug'] / src.name
                dest = stage / original
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dest)
                im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
                rotation = 90 if key in ROTATE else 0
                if rotation:
                    im = im.rotate(rotation, expand=True)
                sizes = sorted({min(n, im.width) for n in (400, 900, 1600)})
                variants = []
                for width in sizes:
                    resized = im.resize((width, round(im.height * width / im.width)), Image.Resampling.LANCZOS)
                    path = Path('images') / f'{key}-{width}.webp'
                    (stage / path).parent.mkdir(parents=True, exist_ok=True)
                    resized.save(stage / path, 'WEBP', quality=88, method=6)
                    variants.append({'url': BASE + path.as_posix(), 'width': width, 'height': resized.height})
                full = BASE + original.as_posix()
                if rotation:
                    # Viewer can read the label upright; separate original link stays untouched.
                    path = Path('images') / f'{key}-upright.webp'
                    im.save(stage / path, 'WEBP', quality=94, method=6)
                    full = BASE + path.as_posix()
                photos[key] = dict(id=key, work=work['slug'], role=role, source_file=rel,
                    original=BASE + original.as_posix(), full=full, width=im.width, height=im.height,
                    rotation=rotation, variants=variants, sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                    caption=previous.get(key, {}).get('caption', work['title'] + (' · 现场展签' if role == 'label' else ' · 现场照片')))
    for path in sorted(stage.rglob('*')):
        if path.is_file() and path.suffix.lower() in ('.jpg', '.jpeg', '.webp'):
            uploads.append(dict(source=str(path.resolve()), key='museum-notes/white-marble/' + path.relative_to(stage).as_posix(),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(), size=path.stat().st_size,
                content_type='image/webp' if path.suffix == '.webp' else 'image/jpeg'))
    assert len(photos) == 52
    # Historical references and explicitly cropped details have separate provenance.
    # Rebuilding the camera-file inventory must not discard these additions.
    photos.update({k: p for k, p in previous.items() if p['role'] in ('reference', 'detail')})
    out.mkdir(parents=True, exist_ok=True)
    (out / 'photos.json').write_text(json.dumps(photos, ensure_ascii=False, indent=2) + '\n')
    (stage / 'upload-manifest.json').write_text(json.dumps(uploads, indent=2) + '\n')
    print(f'52 originals preserved; {len(uploads)} assets ready for R2; {len(photos)-52} supporting image records retained.')

if __name__ == '__main__':
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
