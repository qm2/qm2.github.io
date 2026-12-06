"""Validate the four objects, ten distinct originals and generated links."""
from pathlib import Path
import json
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1];P=R/'museum-notes/money-trees'
w=json.loads((P/'data/works.json').read_text());p=json.loads((P/'data/photos.json').read_text())
assert len(w)==4 and len(p)==10
assert [x['accession'] for x in w]==['2007.12','2004.114.9','1999-79','TJ-5707']
assigned=[pid for x in w for pid in x['photo_ids']]
assert len(assigned)==len(set(assigned))==10 and set(assigned)==set(p)
assert len({x['sha256'] for x in p.values()})==10
assert sum(x['role']=='label' for x in p.values())==4
assert all(x['visit_date'] is None for x in w)
for x in p.values():
 assert len(x['sha256'])==64 and x['original_url'].startswith('https://images.mertonmuseum.com/museum-notes/money-trees/originals/')
 assert all(v['width']<=x['width'] and abs(v['height']-x['height']*v['width']/x['width'])<1 for v in x['variants'])
class Links(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.href=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if 'href' in a:self.href.append(a['href'])
h=(P/'index.html').read_text();a=Links();a.feed(h);assert len(a.ids)==len(set(a.ids))
for href in a.href:
 if href.startswith('#') and len(href)>1:assert href[1:] in a.ids,href
assert h.count('class="mt-work"')==4
assert all('id="label-'+x['id']+'"' in h for x in w)
assert '左为同柜陶马，右为摇钱树。' in h
assert '作为四川人，我对这些汉代摇钱树总多一分亲近。' in h and '四位逝者' not in h
assert '树冠饰片' in h and '铅锡焊料' in h
assert all(r['url'].replace('&','&amp;') in h for r in json.loads((P/'data/research.json').read_text()).values())
assert (R/'museum-notes/index.html').read_text().count('<!-- money-trees-entry -->')==1
print('PASS: four works, ten unique original photographs, four labels; dimensions, source mapping, empty visit dates, anchors and homepage entrance.')
