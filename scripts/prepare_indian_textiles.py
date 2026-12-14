"""Import a curator's pack, keeping the working files and unpublished works off the site.

python3 scripts/prepare_indian_textiles.py PACK_DIRECTORY R2_STAGING_DIRECTORY
The manifest contains web editions only. Do not run this as part of a normal build.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv
import hashlib
import json
import sys

from PIL import Image, ImageOps

CATALOGUE = Path(__file__).resolve().parents[1] / 'museum-notes/indian-textiles/data/catalogue.json'


def prepare(pack, stage):
    data = json.loads((pack / 'catalogue.json').read_text())
    with (pack / 'photos.csv').open(encoding='utf-8-sig') as stream:
        index = {int(row['序号']): row for row in csv.DictReader(stream)}
    entries = [(item, photo) for item in data['items'] for photo in item['photos'] + item['labels']]
    assert sorted(p['seq'] for _, p in entries) == sorted(index)
    for item, photo in entries:
        row = index[photo['seq']]
        assert row['条目ID'] == item['id'] and row['分组后路径'] == photo['path']
        assert hashlib.sha256((pack / photo['path']).read_bytes()).hexdigest() == row['SHA256']

    def encode(photo):
        with Image.open(pack / photo['path']) as src:
            picture = ImageOps.exif_transpose(src).convert('RGB')
        # Display rotations in the input are clockwise; Pillow angles are counterclockwise.
        if angle := photo.pop('displayRotationDegrees', 0):
            picture = picture.rotate(-angle, expand=True)
        photo['width'], photo['height'] = picture.size
        key = Path(photo.pop('path')).stem
        photo['file'] = key
        variants = sorted({min(w, picture.width) for w in (480, 900, picture.width)})
        photo['widths'] = variants
        files = []
        for width in variants:
            height = round(picture.height * width / picture.width)
            resized = picture.resize((width, height), Image.Resampling.LANCZOS)
            path = stage / f'{key}-{width}.webp'
            resized.save(path, 'WEBP', quality=92 if width == picture.width else 86, method=5)
            files.append(dict(source=str(path.resolve()), key='museum-notes/indian-textiles/' + path.name,
                              size=path.stat().st_size, content_type='image/webp',
                              sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        return files

    data['items'] = [item for item in data['items'] if item['publish']]
    public_ids = {item['id'] for item in data['items']}
    for key in ('featured', 'allOrder'):
        data[key] = [slug for slug in data[key] if slug in public_ids]
    for item in data['items']:
        for key in ('order', 'review'):
            item.pop(key, None)
        if 'related' in item:
            item['related'] = [slug for slug in item['related'] if slug in public_ids]
    images = [photo for item, photo in entries if item['publish']]
    stage.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        manifest = [row for batch in pool.map(encode, images) for row in batch]
    assert len(set(row['key'] for row in manifest)) == len(manifest)
    (stage / 'upload-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    CATALOGUE.parent.mkdir(exist_ok=True, parents=True)
    CATALOGUE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    print(f'{len(index)} originals checked, {len(images)} published photos, {len(manifest)} renditions')


if __name__ == '__main__':
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
