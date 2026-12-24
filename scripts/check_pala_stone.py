"""Validate the Pala notebook's shared identities, venue confirmations, photos and links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from collections import Counter
import json,sys,hashlib,re
from PIL import Image
from build_pala_stone import resolve,BASE,ROOT
class Page(HTMLParser):
 def __init__(self,text):super().__init__();self.ids=[];self.links=[];self.images=[];self.feed(text)
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
  if t=='a' and 'href' in d:self.links.append(d['href'])
  if t=='img':self.images.append(d)
def main():
 load=lambda n:json.loads((BASE/'data'/f'{n}.json').read_text())
 works=resolve();by={w['id']:w for w in works};assert len(by)==len(works)==24
 assert Counter(w['group'] for w in works)=={'core':20,'related':2,'earlier':2}
 assert sum('canonical_ref' in w for w in works)==9
 assert {w['id'] for w in works if w['viewing_museum_id']=='mfah'}=={'p3264','p3266','w1476','p3270'}
 assert by['p3276']['viewing_museum_id']=='met' and by['p3298']['viewing_museum_id']=='noma'
 museums=load('museums');assert len(museums)==12;assert set(w['viewing_museum_id'] for w in works)=={m['museum_id'] for m in museums}
 media=load('media');assert len(media)==48
 assert sorted([w[k] for w in works for k in ['photo','label']])==list(range(3264,3312))
 for n,p in media.items():
  assert p['original_url'].startswith('https://images.mertonmuseum.com/museum-notes/pala-stone/originals/')
  assert all(v['width']<=p['width'] and f'-{v["width"]}.webp' in v['url'] for v in p['variants'])
  assert all(abs(v['width']/v['height']-p['width']/p['height'])<.005 for v in p['variants'])
 assert set(load('readings'))==set(by)
 sources=load('sources')
 for w in works:
  assert all(k in sources for k in w['source_ids'])
  assert w.get('visit_date') is None
  if w.get('canonical_url'):
   target=ROOT/w['canonical_url'].lstrip('/')/'index.html';assert target.exists()
   assert f'/pala-stone/{w["id"]}/' in target.read_text()
 cache={};bad=[];pages=list(BASE.rglob('index.html'));assert len(pages)==31,len(pages)
 for p in pages:
  parsed=Page(p.read_text());assert len(parsed.ids)==len(set(parsed.ids)),p
  assert all(i.get('alt') and i.get('width') and i.get('height') for i in parsed.images if i.get("id")!="large-photo"),p
  for u in parsed.links:
   parts=urlsplit(u)
   if parts.scheme or parts.netloc:continue
   f=(ROOT/parts.path.lstrip('/') if parts.path.startswith('/') else p.parent/parts.path) if parts.path else p
   if f.is_dir():f=f/'index.html'
   if not f.exists():bad.append((str(p),u,'missing file'));continue
   if parts.fragment and f.suffix=='.html':
    key=str(f.resolve())
    if key not in cache:cache[key]=set(Page(f.read_text()).ids)
    if unquote(parts.fragment) not in cache[key]:bad.append((str(p),u,'missing anchor'))
 assert not bad,bad
 module=load('research-modules')['large-pala-guanyin']
 home=(BASE/'index.html').read_text()
 authority=json.loads((ROOT/'museum-notes/himalayan-art/data/works.json').read_text())
 migrated=[w for w in authority if w.get('catalogue_home')=='pala-stone' and w['work_id'] not in by]
 assert len(migrated)==7 and sum(w['pala_category']=='bronzes' for w in migrated)==5
 assert 'id="bronzes"' in home and all('id="'+w['work_id']+'"' in home for w in migrated)
 bronzes=load('bronzes')
 assert set(bronzes)=={w['work_id'] for w in migrated if w['pala_category']=='bronzes'}
 urls={w['id']:w['url'] for w in load('atlas-index')}
 for k,info in bronzes.items():
  block=home.split(f'<article class="ps-work" id="{k}"',1)[1].split('</article>',1)[0]
  assert info['lead'] in block and all('<h3>'+s[0]+'</h3>' in block for s in info['sections'])
  assert f'id="{k}-record"' in block and 'class="ps-facts"' in block
  assert urls[k]=='/museum-notes/pala-stone/#'+k
  assert not re.search(r'href="[^"]*/himalayan-art/(?:u|w)\d+/',block)
  assert block.count('data-photo ')==1+len(info['photos'])+int('label' in info)
 comparison=home.split('<aside id="before-pala"',1)[1].split('</aside>',1)[0]
 assert '前史对照' in comparison and '69.222' in comparison
 assert '../early-buddhist-art/#w-met-38965' in comparison and 'w-met-38965' not in urls
 assert '读这组作品的札记' not in home
 assert home.count('<article class="ps-work"')==30 and home.count('class="ps-work-details"')==31
 assert comparison.count('class="ps-work-details"')==1 and 'id="before-pala-record"' in comparison
 assert comparison.count('data-photo ')==5 and '查看现场展签' in comparison and 'ps-close-reading' in comparison
 assert 'id="before-pala"' not in (BASE/'atlas/index.html').read_text()
 met=next(w for w in json.loads((BASE.parent/'early-buddhist-art/data/works.json').read_text()) if w['id']=='w-met-38965')
 assert all('<h3>'+part[0]+'</h3>' in comparison for part in met['study']['sections'])
 assert comparison.count('<li>')==len(met['sources'])
 assert all(item['url'] in home and item['url'] in (BASE/'p3308/index.html').read_text() for item in load('revisit').values())
 assert load('display')['comparison_only']==['p3288']
 assert 'id="p3288"' not in home and 'id="p3288"' not in (BASE/'atlas/index.html').read_text()
 assert 'id="p3310"' in home and 'id="p3276"' in home
 assert '/pala-stone/p3288/' in (BASE/'compare/index.html').read_text()
 assert 'id="record"' in (BASE/'p3288/index.html').read_text()
 order=load('display')['order'];assert order[:6]==['w1510','w1698','w1579','w1649','w1488','w1662']
 assert order==[w['id'] for w in load('atlas-index')][:len(order)]
 assert set(w['id'] for w in load('atlas-index'))==set(order)|{w['work_id'] for w in migrated}
 assert [w['id'] for w in load('atlas-index')]==re.findall(r'<article class="ps-work" id="([^"]+)"',home)
 assert [by[k]['religion'] for k in order]==['佛教']*15+['印度教']*8
 assert set(order)==set(by)-{'p3288'}
 assert 'ps-chapter"' not in home and '从五条线索进入' not in home
 assert 'id="map"' in home and 'id="reading"' in home
 # Each old chapter deep link still has a destination; every work retains its label and research.
 assert all(f'id="{ch["id"]}"' in home for ch in load('chapters'))
 from html import escape
 for k in order:
  w=by[k]
  assert f'id="{w["id"]}-record"' in home and media[str(w['label'])]['original_url'] in home
  assert all('<h3>'+escape(s['title'])+'</h3>' in home for s in load('readings')[w['id']]['sections'])
  assert all('/sources/#'+k in home for k in w['source_ids'])
 assert 'id="w1510-large-pala-guanyin"' in home and 'id="w1510-provenance"' in home
 assert len(module['objects'])==7 and sum(o['kind']=='研究对照' for o in module['objects'])==5
 assert {o['key'] for o in module['objects'] if o['kind']=='研究对照'}.isdisjoint(by)
 assert [o['height_cm'] for o in module['objects']]==[147.4,124.9,139.1,125,137,275,110.5]
 for o in module['objects']:assert all(k in sources for k in o['sources'])
 for slug in ['w1510','compare']:
  html=(BASE/slug/'index.html').read_text();assert html.count('id="large-pala-guanyin"')==1 and html.count('data-scale-key=')==7
 assert not list(BASE.rglob('*.jpg'))
 details=load('details');assert len(details)==12
 for d in details:
  assert d['work'] in by and str(d['photo']) in media
  assert d['source_sha256']==media[str(d['photo'])]['sha256']
  assert d['width']<=media[str(d['photo'])]['width']
  for v in d['variants']:
   assert v['url'].startswith('https://images.mertonmuseum.com/museum-notes/pala-stone/images/details/')
   image=Path('/home/qingxi/museum/pala-stone-assets/images/details')/urlsplit(v['url']).path.split('/')[-1]
   if image.exists():
    assert hashlib.sha256(image.read_bytes()).hexdigest()==v['sha256']
    with Image.open(image) as im:assert im.size==(v['width'],v['height'])
   assert v['width']<=d['width'] and v['height']<=d['height']
 assert not list(BASE.rglob('*.webp'))
 assert by['w1510']['dimensions'].startswith('高147.4') and '22.381' in by['w1510']['former_accession']
 assert by['w1510']['accession'] is None and by['w1510']['viewing_museum_id']=='met'
 research=load('research-images');assert len(research)==1 and research[0]['source_id'] in sources
 assert research[0]['work']=='w1510' and 'Public domain' in research[0]['rights']
 assert all(v['width']<=research[0]['width'] for v in research[0]['variants'])
 assert len([r for r in load('provenance-routes') if r['work']=='w1510'])==1
 assert {w for c in load('comparisons') for w in c['works']}<=set(by)
 assert 'w1510' not in next(p for p in load('history-places') if p['id']=='vikramashila')['works']
 for place in load('history-places'):
  assert set(place['works'])<=set(by) and place['source'] in sources and place['coordinate_source'] in sources
 timeline=Page((BASE/'guide/index.html').read_text())
 assert (BASE/'guide/index.html').read_text().count('data-time-work=')==len(by)+len(migrated)
 print(f'PASS {len(pages)} pages, 30 gallery works + 1 historical comparison, 48 stone source photos, 12 venues, 16 shared identities; all internal links and source anchors.')
 print('Museum counts:',Counter(w['viewing_museum_id'] for w in load('atlas-index')))
if __name__=='__main__':main()
