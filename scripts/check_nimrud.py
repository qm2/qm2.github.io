"""Check historic photo identities and all published Nimrud viewing groups."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import json

from museum_assets import asset_url, sama_media

ROOT = Path(__file__).resolve().parents[1]
MUSEUM = ROOT / 'museum-notes'
BASE = MUSEUM / 'nimrud-guardians'
data = json.loads((BASE/'data/works.json').read_text())
manifest = json.loads((BASE/'data/intake.json').read_text())
html = (BASE/'index.html').read_text()
works = {w['id']: w for w in data['works']}
order = [key for r in data['rooms'] for key in r['works']]
assert len(works) == len(data['works']) and sorted(order) == sorted(works)
assert len(set(data['compare_pair'])) == 2 and set(data['compare_pair']) <= works.keys()


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.anchors, self.cards, self.options, self.images = [], [], [], [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'article':
            self.cards.append(a['id'])
        if tag == 'option':
            self.options.append(a['value'])
        if tag == 'details':
            assert 'open' not in a
        if 'data-full-src' in a:
            assert a['href'] == a['data-full-src']
            self.images.add(a['href'])
        if a.get('href', '').startswith('#') and a['href'] != '#':
            self.anchors.append(a['href'][1:])


page = Page()
page.feed(html)
assert len(set(page.ids)) == len(page.ids)
assert set(page.anchors) <= set(page.ids)
assert {'rooms', 'collection', 'compare', 'background', 'sources', 'room-s', 'room-l', 'eagle'} <= set(page.ids)
assert page.cards == order and page.options == order * 2
assert 'I-04' in html and 'Inv.14990' in html and 'S-10' in html and 'L-10' in html
assert html.count('class="ng-label"') == html.count('class="ng-notes"') == len(works)
assert (BASE/'nimrud.js').is_file() and 'src="nimrud.js"' in html

# Fixed accession checks are keyed by stable record IDs, independent of presentation order.
expected = {
    'mfah-80-53': ('80.53', 768, 769),
    'cleveland-1943-246': ('1943.246', 770, 771),
    'nelson-40-17': ('40-17', 772, 773),
    'sama-head': ('L.2024.4（现场借展号）', 2386, 2387),
    'kimbell-pair': ('AP 1981.04 a,b', 'kimbell-pair', 'kimbell-label'),
    'vatican-14990': ('Inv.14990', 'vatican-eagle', 'vatican-label'),
}
for key, values in expected.items():
    w = works[key]
    assert (w['accession'], w['photo'], w['label']) == values
    assert w['object_count'] == (2 if key == 'kimbell-pair' else 1)
for key in ['mfah-80-53', 'cleveland-1943-246']:
    assert works[key]['material'] == '石膏石（Gypsum）' and works[key]['date'] == '公元前883—859年'
assert works['nelson-40-17']['material'] == '石灰岩（Limestone）'
assert works['nelson-40-17']['date'] == '公元前884—860年'
assert works['sama-head']['extra_labels'] == [2388]
assert works['sama-head']['museum'] != works['sama-head']['venue']
assert all(works[k]['visit_date'] is None for k in ('kimbell-pair','vatican-14990'))

used = []
notes = [data['iconography'], data['location_note'], *data['rooms']]
for section in data['background'].values():
    notes.extend(section)
for key, w in works.items():
    assert w['object_count'] > 0 and w['look'] and w['notes']
    assert {key+'-notes', key+'-label'} <= set(page.ids)
    notes.extend(w['notes'] + w.get('research_notes', []))
    for n in [w['photo'], w['label'], *w.get('extra_labels', []), *(item['photo'] for item in w.get('details', []))]:
        used.append(str(n))
        photo = data['photos'][str(n)]
        assert photo.get('work', key) == key
        assert (photo.get('original_url') or asset_url('images/', photo['photo'])) in page.images
assert Counter(used) == Counter(data['photos'].keys())
for note in notes:
    assert note['text'] and set(note['sources']) <= data['sources'].keys()
for n, p in data['photos'].items():
    if p.get('remote_asset'):
        assert p['original_url'] == sama_media()[p['remote_asset']]['original']
    elif 'original_url' in p:
        assert p['original_url'].startswith('https://images.mertonmuseum.com/museum-notes/')
        assert len(p['sha256']) == 64 and p['variants']
        assert all(v['width'] <= p['width'] for v in p['variants'])
        if p.get('work') in ('kimbell-pair','vatican-14990'):
            assert len(p['variants']) == 3 and '/nimrud-kimbell-vatican/originals/' in p['original_url']
    else:
        assert p == manifest['photos'][n]
        assert hashlib.sha256((BASE/'images'/p['photo']).read_bytes()).hexdigest() == p['sha256']
        assert p['rotation'] == (-90 if n == '773' else 0)

home = (MUSEUM/'index.html').read_text()
parent = (MUSEUM/'ancient-west-asia/index.html').read_text()
assert home.count('<!-- nimrud-entry -->') == 1 and '../nimrud-guardians/' in parent
counts = f'亲见 {len(works)} 组 · 馆藏 {sum(w["object_count"] for w in works.values())} 件'
assert all(counts in page_html for page_html in (html, parent, home.split('<!-- nimrud-entry -->')[1].split('<!-- /nimrud-entry -->')[0]))
print(f'Nimrud OK: {counts}, {len(used)} photographs. Room order, links, sources and image identities verified.')
