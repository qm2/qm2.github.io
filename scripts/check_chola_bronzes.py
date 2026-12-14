"""Verify intake coverage, identity-sensitive facts and generated local links."""
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit,unquote
from check_pala_stone import Page
import json,re
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/chola-bronzes'
load=lambda n:json.loads((BASE/'data'/f'{n}.json').read_text())
ws=load('catalogue');by={w['id']:w for w in ws};media=load('media');sources=load('sources');ms=load('museums')
total=sum(w['object_count'] for w in ws)
assert len(ws)==len(by) and len(ws)>=39 and total>=41
originals=sum(m.get('is_original',True) for m in media.values())
counts=Counter(str(n) for w in ws for n in w['photos'])
numbered={n:c for n,c in counts.items() if n.isdecimal()}
assert len(numbered)>=75 and set(numbered.values())=={1}
assert counts['noma_three_buddhas_case']==2
assert originals>=96
assert by['c05']['collection']==by['c06']['collection']=='休斯顿美术馆'
assert len(load('places'))==10 and len(load('essays'))==3
assert load('chapters')[-1]['title']=='同一片土地，不同的修行'
assert load('comparisons')[0]['feature']=='nataraja'
assert by['c37']['accession']=='2021.98' and by['c37']['group']=='core'
assert by['c38']['group']=='pre_chola' and by['c38']['accession'] is None
for k,m in media.items():
 if not m.get('is_original',True):assert m['derived_from']=='noma_three_buddhas_case' and all(v['width']<=m['width'] for v in m['variants'])
assert set(media)=={str(x) for x in counts};assert set(w['viewing_museum_id'] for w in ws)==set(m['museum_id'] for m in ms)
assert by['c02']['viewing_museum_id']=='mfah' and by['c02']['collection']=='费城艺术博物馆'
assert by['c04']['accession']=='62.265' and by['c17']['accession']=='1969.117'
assert by['c20']['photos']==[3352] and by['c20']['photo']==3352 and by['c20']['label'] is None
assert by['c20']['source_ids']==['CMA-PAIR']
assert {k for k,m in media.items() if m.get('source_folder','').startswith('C20_')}=={'3352'}
approved_labels={media[str(v['photo'])]['original_url'] for v in sources.values() if v.get('photo')}
assert approved_labels<={m['original_url'] for m in media.values() if m['role'] in ('label','label_crop')}
source_page=Page((BASE/'sources/index.html').read_text())
assert {url for url in source_page.links if 'images.mertonmuseum.com' in url}==approved_labels
assert sources['CMA-PAIR']['url'] in source_page.links
pair=(BASE/'c20/index.html').read_text()
assert pair.count('data-photo')==1 and media['3352']['original_url'] in pair
assert '其余现场照片' not in pair and '现场近照' not in pair
assert by['c29']['ownership_status']=='returned_to_india_on_loan'
assert by['c24']['group']==by['c35']['group']=='extension'
assert all(not w['visit_date'] for w in ws if w['id']<'c39')
assert by['c39']['group']=='modern' and by['c39']['visit_date']=='2026-12-11'
assert [w['id'] for w in ws if w['viewing_museum_id']=='mfah' and w['id']<='c39']==['c02','c05','c06','c39']
assert sum(w['group']=='core' for w in ws)>=35
assert len({m['sha256'] for m in media.values() if m.get('is_original',True)})==originals
for key,num,n in [('c05','2007.1295',4),('c06','73.77',7),('c39','2025.227',7)]:
 w=by[key];assert w['accession']==num and sum(a['accession']==num for a in ws)==1
 ids=[f'mfah-{num}-{i:02}' for i in range(1,n+1)]
 assert w['photo']==ids[0] and w['photos'][-n:]==ids
 if key!='c39':assert w['revisits'][0]['photos']==ids
 page=(BASE/key/'index.html').read_text()
 for pid in w['photos']:assert media[str(pid)]['original_url'] in page,(key,pid)
for w in ws:assert w['photo'] in w['photos'] and (w['label'] in w['photos'] or (w['id']=='c20' and w['label'] is None))
for name in ['readings','stories','history','essays','places','events','comparisons']:
 for key in re.findall(r'\[\[([A-Z0-9-]+)\]\]',json.dumps(load(name),ensure_ascii=False)):assert key in sources,key
for d in load('details'):
 assert d['photo'] in by[d['work']]['photos']
 for v in d['variants']:assert v['width']<=d['width']
gallery=load('gallery')
assert len(gallery['themes'])==6 and [f['slug'] for f in gallery['features']]==['nataraja','parvati']
order=[item['id'] for t in gallery['themes'] for item in t['items']]
assert {w['id']:w['theme'] for w in load('atlas-index')}=={i['id']:t['id'] for t in gallery['themes'] for i in t['items']}
for f in gallery['features']:
 ids=f['works']+f['compare']
 assert len(set(ids))==len(ids) and set(ids)<=by.keys()
 assert all(by[k]['group']=='core' for k in f['works'])
 page=(BASE/f['slug']/'index.html').read_text()
 cover=by[f['cover']]
 photo=f.get('cover_photo',cover['photo'])
 assert cover['id']==f['works'][0] and photo in cover['photos']
 assert '<meta property="og:image" content="'+media[str(photo)]['variants'][-1]['url']+'">' in page
 if f['slug']=='parvati':
  assert 'c20' not in ids and '3352-' not in page and 'c14' in f['compare']
  assert photo=='mfah-2007.1295-03'
 assert re.findall(r'<article class="object-card cb-work" id="([^"]+)"',page)==ids
 assert all(f'href="/museum-notes/chola-bronzes/{k}/"' in page for k in ids)
 assert 'chola-bronzes/'+f['slug']+'/' in (ROOT/'museum-notes/index.html').read_text()
 assert 'chola-bronzes/'+f['slug']+'/' in (ROOT/'sitemap.xml').read_text()
 assert 'chola-bronzes/'+f['slug']+'/' in (ROOT/'museum-notes/south-asian-art/index.html').read_text()
 assert 'data-works="'+' '.join(f['works'])+'"' in page
 assert set(re.findall('data-stop="([^"]+)"',page))=={by[k]['viewing_museum_id'] for k in f['works']}
 for key in ids:
  for m in by[key].get('measurements',[]):
   assert m['source'] in sources and sources[m['source']].get('url')
   if m['kind'] in ('overall','figure'):assert str(m['cm'][0])+'厘米' in page
assert 'c39' in gallery['features'][0]['compare']
dance=(BASE/'dance/index.html').read_text()
assert re.findall('data-dance="([^"]+)"',dance)==gallery['features'][0]['works']
assert 'data-dance="c03"' in dance and '七尊舞王' not in dance
assert '湿婆舞王' not in ''.join(p.read_text() for p in BASE.rglob('index.html'))
assert '已归还印度，长期借展华盛顿' in (BASE/'nataraja/index.html').read_text()
assert 'c18' not in gallery['features'][1]['works']
assert set(gallery['features'][1]['works'])>={'c05','c13','c27','c30','c34'}

assert len(order)==len(by) and set(order)==by.keys()
assert [item['id'] for item in load('atlas-index')]==order
home=(BASE/'index.html').read_text()
assert re.findall(r'<article class="object-card cb-work" id="([^"]+)"',home)==order
assert home.count('class="cb-read"')==len(order)
for key in order:
 assert f'id="{key}-record"' in home and f'href="/museum-notes/chola-bronzes/{key}/"' in home
assert all(f'id="{ch["id"]}"' in home for ch in load('chapters'))
cache={};nlinks=0
for p in BASE.rglob('index.html'):
 parsed=Page(p.read_text());assert len(parsed.ids)==len(set(parsed.ids)),p
 for im in parsed.images:
  if im.get('id')=='large-photo':continue
  assert im.get('alt') and im.get('width') and im.get('height'),(p,im)
  assert im['src'].startswith('https://images.mertonmuseum.com/museum-notes/chola-bronzes/'),im['src']
 for url in parsed.links:
  u=urlsplit(url)
  if u.scheme or u.netloc:continue
  target=(ROOT/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (p.parent/unquote(u.path)) if u.path else p
  target=target.resolve()
  if target.is_dir():target=target/'index.html'
  assert target.exists(),(p,url,target)
  if u.fragment and target.suffix=='.html':
   if target not in cache:cache[target]=set(Page(target.read_text()).ids)
   assert unquote(u.fragment) in cache[target],(p,url)
  nlinks+=1
pages=len(list(BASE.rglob('index.html')))
assert pages==len(ws)+6+len(load('essays'))+len(gallery['features'])
for parent in ['index.html','south-asian-art/index.html']:assert 'chola-bronzes/' in (ROOT/'museum-notes'/parent).read_text()
print(f'PASS: {len(ws)} groups, {total} objects, {originals} originals (one shared display photo), {len(ms)} museums, {pages} pages, {nlinks} local links; source and crop references valid.')
