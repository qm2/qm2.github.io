"""Validate canonical identities, photo integrity, local links and generated coverage."""
from pathlib import Path
import json,hashlib
from urllib.parse import urlsplit,unquote
from html.parser import HTMLParser
class Tags(HTMLParser):
 def __init__(self,text):
  super().__init__(); self.tags=[]; self.feed(text)
 def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
def parse(path):return Tags(path.read_text()).tags
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/japanese-zen'
load=lambda n:json.loads((BASE/'data'/n).read_text())
works=load('works.json');photos=load('photos.json');ed=load('editorial.json')
assert len(works)==21 and len(photos)==51
assert len({w['id'] for w in works})==len(works)
assert sorted(w['id'] for w in works)==sorted(x for g in ed['groups'] for x in g['works'])
assert sum(bool(w['inscription_original']) for w in works)==8
assert {w['id']:w['visit_date'] for w in works if w['visit_date']}=={'j21':'2026-12-19'}
assert next(w for w in works if w['id']=='j21')['accession']=='2021.233'
front=parse(BASE/'index.html')
ids={a.get('id') for t,a in front}
for w in works:
 assert {w['id'],w['id']+'-record',w['id']+'-labels'}<=ids
 assert {w['id']+'-ref-'+sid for sid in w['source_ids']}<=ids
assert all(w['museum'] for w in works)
for w in works:
 assert len(w['labels'])==1
 for n in w['photos']+w['labels']:assert photos[str(n)]['work_id']==w['id']
 assert (BASE/w['id']/'index.html').exists()
assert next(w for w in works if w['id']=='j20')['accession']=='1979.49'
assert 'j20' in next(w for w in works if w['id']=='j13')['related']
for w in works:
 assert set(w.get('paragraph_photos',{}).values()).issubset(w['photos'][1:])
for p in photos.values():
 if 'original' not in p:
  for v in p['variants']:
   assert v['file'].startswith('https://images.mertonmuseum.com/museum-notes/japanese-zen/images/')
   assert len(v['sha256'])==64
   assert any(a.get('href')==v['file'] or v['file'] in a.get('srcset','') for t,a in front)
  continue
 assert hashlib.sha256((BASE/p['original']).read_bytes()).hexdigest()==p['sha256']
 assert all((BASE/v['file']).exists() for v in p['variants'])
assert photos['1732']['rotation']==90
paths=list(BASE.rglob('*.html'))+[ROOT/'museum-notes/japanese-art/index.html']
for path in paths:
 tags=parse(path);ids=[a['id'] for t,a in tags if 'id' in a];assert len(ids)==len(set(ids)),path
 for tag,attrs in tags:
  if tag=='img' and attrs.get('id')!='large-photo':assert attrs.get('alt')
  for key in ['href','src']:
   if key not in attrs:continue
   value=attrs[key];u=urlsplit(value)
   if u.scheme or u.netloc:continue
   dest=ROOT/unquote(u.path).lstrip('/') if u.path.startswith('/') else (path.parent/unquote(u.path) if u.path else path)
   if dest.is_dir():dest=dest/'index.html'
   assert dest.exists(),(path,value)
   if u.fragment and dest.suffix=='.html':assert unquote(u.fragment) in [a.get('id') for t,a in parse(dest)],(path,value)
for w in works:
 path=BASE/w['id']/'index.html';tags=parse(path)
 assert sum(t=='a' and 'data-photo' in a for t,a in tags)==len(w['photos'])+len(w['labels'])
 assert ('纸上的文字' in path.read_text())==bool(w['inscription_original'])
assert len(list((BASE/'images/originals').glob('*.jpg')))==sum('original' in p for p in photos.values())
print('PASS: 21 works, 51 photographs, 8 inscriptions, inline sources, local images, links and anchors.')
