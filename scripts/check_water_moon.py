"""Structural/data regression checks for the water-moon split and shared cards."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'museum-notes/water-moon-guanyin'
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__();self.ids=[];self.works=[];self.images=[];self.links=[];self.map_links=[];self.map_targets=[];self.feed(path.read_text())
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='article' and 'object-card' in a.get('class','').split():self.works.append(a['id'])
        if tag=='img' and a.get('id')!='lightbox-image':self.images.append(a);assert a.get('alt'),a
        if tag=='a' and 'href' in a:self.links.append(a['href'])
        if 'data-museum-link' in a:self.map_links.append(a['data-museum-link']);self.map_targets.append(a['href'])
g=json.loads((BASE/'data/guide.json').read_text());archive=json.loads((ROOT/'museum-notes/buddhist-sculpture/data/objects.json').read_text());by_id={o['id']:o for o in archive['objects']}
parsed={p:Page(p) for p in [BASE/'index.html',BASE/'extended/index.html']}
main,ext=parsed.values()
assert main.works==[f'object-{n}' for n in g['core_ids']]
assert ext.works==[f'object-{n}' for n in g['extended_ids']]
assert set(main.works).isdisjoint(ext.works)
assert {m['museum_id'] for m in g['map']['museums']}=={by_id[w]['museum'] for w in main.works}
assert set(main.map_links)=={m['museum_id'] for m in g['map']['museums']}
assert '13—14世纪' in by_id['object-255']['date']
for d in g['dealers']:
    assert d['records']
    for r in d['records']:
        assert f'object-{r["work"]}' in main.works+ext.works
        assert all(r.get(k) for k in ['source','role','date','text'])
for path,page in parsed.items():
    assert len(page.ids)==len(set(page.ids)),f'Duplicate IDs: {path}'
    for a in page.images:
        if not urlsplit(a['src']).scheme:assert (path.parent/unquote(a['src'])).resolve().is_file(),a['src']
    for href in page.links:
        url=urlsplit(href)
        if url.scheme or url.netloc:continue
        target=(path.parent/unquote(url.path)).resolve() if url.path else path
        if target.is_dir():target/= 'index.html'
        assert target.is_file(),(path,href)
        if url.fragment:
            linked=parsed.get(target) or Page(target)
            assert unquote(url.fragment) in linked.ids,(path,href)
for n in g['extended_ids']:
    assert f'object-{n}' in main.ids, 'Legacy fragment fallback missing'
metadata=json.loads((ROOT/'museum-notes/buddhist-sculpture/data/topics.json').read_text())
topic=next(t for t in metadata['topics'] if t['id']=='water-moon-guanyin')
assert topic['ids']==g['core_ids']+g['extended_ids']
assert topic['core_ids']==g['core_ids']
assert all(by_id[w]['photo'] in (BASE/('index.html' if w in main.works else 'extended/index.html')).read_text() for w in main.works+ext.works)
print(f'PASS: {len(main.works)} main / {len(ext.works)} extension; canonical photos, museum map, provenance edges, local images, links, anchors and metadata.')

assert 'object-199' not in main.works+ext.works
assert by_id['object-194480']['museum']=='bma'
assert by_id['object-241']['museum']!='bma'
for page in parsed.values():assert 'object-199' in page.ids
photos=json.loads((BASE/'data/bma-1944-80-photos.json').read_text())['photos']
assert len(photos)==6 and len({p['source_photo'] for p in photos})==6
assert all(p['original_url'].startswith('https://images.mertonmuseum.com/') for p in photos)
assert sum(p['role']=='main' for p in photos)==1
assert sum(p['role']=='archived_alternate' for p in photos)==1
print('PASS: BMA / Walters distinct, six photos accounted for, Guimet old anchors preserved.')

assert len(main.works) == len(g['core_ids']) and len(ext.works)==len(g['extended_ids'])
assert 'object-slam-110-1947' in main.works
for key, href in zip(main.map_links, main.map_targets):
    assert href.startswith('#object-') and href[1:] in main.works
    assert by_id[href[1:]]['museum'] == key
    assert 'museum-'+key in main.ids
assert set(main.map_targets) == {'#'+w for w in main.works}
assert all(main.map_links.count(m['museum_id']) >= 2 for m in g['map']['museums'])
src=(BASE/'index.html').read_text()
assert {'215','slam-110-1947'} <= g['viewing_notes'].keys()
for key,account in g['viewing_notes'].items():
    paragraphs=account['paragraphs']
    work='object-'+key
    assert work in main.works+ext.works and paragraphs
    page=src if work in main.works else (BASE/'extended/index.html').read_text()
    card=page.split(f'id="{work}"',1)[1].split('</article>',1)[0]
    notes=card.split('</summary><div class="notes">',1)[1]
    body=''.join(f'<p>{escape(p)}</p>' for p in paragraphs)
    assert notes.startswith(f'<section class="personal-note"><h4>我的观看</h4>{body}</section>'),work
    assert page.count(body)==1,work
    assert (escape(by_id[work]['story']) in notes) != bool(account.get('incorporates_story')),work
slam_notes=src.split('id="object-slam-110-1947"',1)[1].split('</article>',1)[0]
assert '2026年年底' in slam_notes and '12月15日' not in slam_notes
assert '</section><section class="note-section"><h4>1947年入藏圣路易斯</h4>' in slam_notes
print('PASS: personal viewing notes lead the expanded entries, before the shared records.')
assert 'wm-museum-result' not in src and 'data-museum-panel' not in src
assert '九尊' not in src and 'NINE WOOD' not in src and '九尊' not in (BASE/'extended/index.html').read_text()
slam=by_id['object-slam-110-1947']
assert slam['accession']=='110:1947' and slam['height'] > slam['width']
assert '110-1947-front-' in slam['photo']
assert '4711-' in slam['related_photos'][0]['photo']
assert any('110-1947-gallery-' in img['photo'] for img in slam['related_photos'])
assert all(t in src for t in ['1947年','6月4日','6月6日','卢芹斋公司',slam['url']])
assert main.works[-1]=='object-243'
assert 'object-243' in ext.ids and 'object-243' not in ext.works
assert '../#object-243' in ext.links
assert by_id['object-243']['url']=='https://collections.penn.museum/collections/object/179391'
assert by_id['object-243']['date']=='金或元'
dealer_works={d['id']:{r['work'] for r in d['records']} for d in g['dealers']}
assert {215,243,241,'slam-110-1947'} <= dealer_works['loo']
assert {247,226,235} <= dealer_works['yamanaka'] and 195 in dealer_works['houo']
assert all(len(dealer_works[d['id']]) == len(d['records']) for d in g['dealers'])
assert any(r['work']=='slam-110-1947' and r['source']==slam['url'] for d in g['dealers'] if d['id']=='loo' for r in d['records'])
assert not any('www.penn.museum/collections/object/179391' in href for page in parsed.values() for href in page.links)
print('PASS: Penn main/legacy route, canonical URL, uncertain date and provenance groups. Saint Louis cover, acquisition and map links verified.')

sdma=by_id['object-sdma-1957-440']
assert sdma['accession']=='1957.440' and sdma['museum']=='sdma'
assert sdma['url'].endswith('#page=61') and not sdma['label_photos']
assert sdma['id'] in main.works and 'museum-sdma' in main.ids
assert all(p in src for p in g['preface']) and not any(x in src for x in ['各馆题名有','波特兰像的展签定为'])
photos=[sdma]+sdma['related_photos']
assert len({p['photo'] for p in photos})==6
assert [p['view'] for p in photos[1:3]]==['right','left']
assert all(sum(img['src']==p['photo'] for img in main.images)==(2 if p is sdma else 1) for p in photos)
for section in g['work_notes']['sdma-1957-440']:
    assert section['title'] in src
    if section.get('after_photo'):
        pic=next(p for p in photos if p.get('view')==section['after_photo'])
        assert src.index(pic['photo']) < src.index(section['title'])
if 'selected_count' in metadata:
    assert metadata['selected_count']==len({n for t in metadata['topics'] for n in t['ids']})+sum(t['core_count'] for t in metadata['external_topics'])
print('PASS: San Diego photos, museum, digital label, study links and preface.')

# The two postures classify the existing works without adding catalogue IDs.
import re
groups=g['postures']['groups']
works=[n for group in groups for n in group['works']]
assert len(set(works))==len(works) and set(works)==set(g['core_ids']+g['extended_ids'])
assert 'postures' in main.ids and '#postures' in main.links
assert '#object-sdma-1957-440' in main.links
assert not any(term in ''.join(g['preface']) for term in ('虚舟','圣地亚哥','加州'))
assert all(term not in src for term in ('从右侧拍','Daderot','水月观音也有盘腿坐的吗','暗暗使力'))
section=src.split('id="postures"')[1].split('id="dealers"')[0]
assert len(groups)==section.count('class="wm-dealer wm-pose"')==2
assert ' open' not in section and 'id="posture-dunhuang"' in section
assert g['postures']['research']['title'] in section
for note in g['postures']['research']['sections']:
    assert note['title'] in section and all(s['url'] in section for s in note['sources'])
for group in groups:
    key='posture-'+group['id']
    assert key in main.ids
    block=section.split('id="'+key+'"',1)[1].split('</details>',1)[0]
    assert group['title'] in block and block.count('class="wm-mini"')==len(group['works'])
    expected=[('' if n in g['core_ids'] else 'extended/')+f'#object-{n}' for n in group['works']]
    assert re.findall(r'<a href="([^"]+)"><img ',block)==expected
    assert re.findall(r'<h3><a href="([^"]+)">',block)==expected
    assert re.findall(r'data-work="([^"]+)"',block)==list(map(str,group['works']))
    assert all(by_id[f'object-{n}']['photo'] in img for n,img in zip(group['works'],re.findall(r'<img [^>]*>',block)))
print('PASS: two folded galleries, canonical thumbnails, work links, counts and research notes.')

ming=by_id['object-sdma-1957-459']
assert ming['museum']=='sdma' and ming['accession']=='1957.459' and ming['material']=='铁、铜'
assert ming['id'] in ext.works and ming['id'] not in main.works
assert 'sdma-1957-459' in next(p['works'] for p in groups if p['id']=='pendent')
assert all(p['height']>p['width'] and any(a['src']==p['photo'] for a in ext.images)
           for p in [ming]+ming['related_photos'])
assert any(p['kind']=='label' for p in ming['related_photos'])
assert '自在坐和游戏坐有区别吗' not in section and 'Bing Huang' not in section
print('PASS: Ming Guanyin in the extension and pendant-leg group, with the photograph and label.')

norton=by_id['object-norton-2002-180']
assert norton['museum']=='norton' and norton['accession']=='2002.180'
assert norton['material_group']=='ceramic' and norton['original_title']=='Seated Bodhisattva Guanyin'
assert norton['id'] in ext.works and norton['id'] not in main.works
assert 'norton-2002-180' in next(p['works'] for p in groups if p['id']=='folded')
assert any(p['kind']=='label' for p in norton['related_photos'])
assert all(p['height']>p['width'] and any(a['src']==p['photo'] for a in ext.images)
           for p in [norton]+norton['related_photos'])
print('PASS: Norton Dehua porcelain, on-site label and folded-leg comparison.')
