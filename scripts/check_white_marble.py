"""Validate the one-page catalogue, canonical links and photo accounting."""
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'museum-notes/white-marble'
works = json.loads((BASE/'data/catalog.json').read_text())
photos = json.loads((BASE/'data/photos.json').read_text())
page = html.fromstring((BASE/'index.html').read_text())
ids = page.xpath('//@id')
assert len(ids) == len(set(ids)), 'Duplicate anchor'
expected = ['cleveland-fang', 'shanxi-foguang', 'seattle-buddha', 'freer-double-pensive',
            'guimet-stele', 'cleveland-stele', 'freer-zhou', 'portland-bodhisattva',
            'nelson-buddha', 'nelson-pensive', 'nelson-torso', 'nelson-sui', 'nelson-pair',
            'cernuschi-amitabha', 'cernuschi-head', 'cleveland-tang', 'freer-pensive', 'freer-tang']
assert [w['slug'] for w in works] == expected
assert page.xpath('//article/@id') == expected
assert len(works) == 18
assert sum(p['role'] in ('work', 'label') for p in photos.values()) == 52
assert {p['role'] for p in photos.values()} <= {'work', 'label', 'reference', 'detail'}
assert len(page.xpath('//details[@class="work-details"]')) == 18
assert not page.xpath('//details[@open]')
assert {p for w in works for p in w['photos']+w['labels']} == set(photos)
assert set(page.xpath('//a/@data-photo')) == set(photos)
for w in works:
    assert w['cover'] in w['photos'] and w['cover'] not in w['labels']
    sids = {s['id'] for s in w['sources']}
    assert all(set(s.get('sources', [])) <= sids for s in w['sections'])
    assert set(w['related']) <= set(expected)
    assert all(photos[p]['work'] == w['slug'] for p in w['photos']+w['labels'])
for a in page.xpath('//a[@data-photo]'):
    p = photos[a.get('data-photo')]
    assert a.get('href') == p['original']
    assert a.get('data-full') == p['full']
    img = a.find('img')
    assert img.get('alt') and img.get('srcset') and img.get('loading')
    assert img.get('width') == str(p['width'])
    assert img.get('height') == str(p['height'])
    if p['role'] == 'reference':
        assert p['source_url'] and p['credit'] and p['rights']
        assert 'Merton现场摄影' not in img.get('alt')
    elif p['role'] == 'detail':
        assert p['parent_photo'] in photos
        assert p['original'] == photos[p['parent_photo']]['original']
        assert '局部' in p['caption']
    for v in p['variants']:
        assert v['url'].endswith(f'-{v["width"]}.webp')
for href in page.xpath('//a/@href') + page.xpath('//script/@src') + page.xpath('//link[@rel="stylesheet"]/@href'):
    url = urlsplit(href)
    if url.scheme or url.netloc:
        continue
    path = (BASE/unquote(url.path)).resolve() if url.path else BASE/'index.html'
    if path.is_dir():
        path /= 'index.html'
    assert path.is_file(), href
    if url.fragment:
        assert unquote(url.fragment) in html.fromstring(path.read_text()).xpath('//@id'), href
for relative in ['museum-notes/index.html', 'museum-notes/chinese-buddhist-art/index.html']:
    p = html.fromstring((ROOT/relative).read_text())
    assert len(p.xpath('//a[contains(@href,"white-marble/")]')) == 1, relative
assert 'https://qm2.github.io/museum-notes/white-marble/' in (ROOT/'sitemap.xml').read_text()
print('PASS: 18 ordered entries; 52 camera photographs plus attributed supporting images; native disclosures; source, internal and navigation links; sitemap.')
