import re
"""Validate generated Egyptian pages, public records and local navigation."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
from collections import Counter
import json
from html.parser import HTMLParser
class Element(dict):
 def __init__(self,tag,attrs,parent=None):
  super().__init__(attrs);self.tag=tag;self.parent=parent
 def find_parent(self,tag,class_=None):
  node=self.parent
  while node is not None:
   if node.tag==tag and (class_ is None or class_ in node.get('class','').split()):return node
   node=node.parent
  return None
class Document(HTMLParser):
 def __init__(self,text):
  super().__init__();self.nodes=[];self.stack=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  n=Element(tag,attrs,self.stack[-1] if self.stack else None);self.nodes.append(n)
  if tag not in {'img','input','link','meta','br','hr','source','area','wbr'}:self.stack.append(n)
 def handle_endtag(self,tag):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i].tag==tag:self.stack=self.stack[:i];break
 def select(self,selector):
  result=[]
  for pattern in selector.split(','):
   tag,_,condition=pattern.strip().partition('[');condition=condition.rstrip(']')
   attr,eq,value=condition.partition('=');value=value.strip('"')
   result.extend(n for n in self.nodes if (not tag or n.tag==tag) and (not attr or attr in n and (not eq or n[attr]==value)))
  return result
 def find(self,id):return next((n for n in self.nodes if n.get('id')==id),None)
ROOT=Path(__file__).resolve().parents[1]
TOPIC=ROOT/'museum-notes/ancient-egypt/coffins'
load=lambda n:json.loads((TOPIC/'data'/f'{n}.json').read_text())
works,photos,editorial,museums=(load(n) for n in ['works','photos','editorial','museums'])
ids=[w['id'] for w in works];assert len(ids)==len(set(ids))
assert not {'E04','E08','E20'} & set(ids)
assert 'E07' in ids and next(w for w in works if w['id']=='E07')['sensitive']
assert next(w for w in works if w['id']=='E11')['owner']=='大都会艺术博物馆'
assert next(w for w in works if w['id']=='E23')['publication_mode']=='group_only'
assert {'3884','3885','3898'}.isdisjoint(photos)
mid={m['id'] for m in museums};used=set()
for w in works:
 assert w['museum_id'] in mid
 assert w['start']<=w['end']
 if w["visit_date"] is not None:
  from datetime import date
  date.fromisoformat(w["visit_date"])
 for pid in [w['main']]+w['labels']+w['extras']:
  assert pid in photos,(w['id'],pid)
  used.add(pid)
additional=load('collection')
all_mid=mid | {m['id'] for m in load('other_museums')}
assert all_mid=={w['museum_id'] for w in works+additional}
assert all(w['start']<=w['end'] for w in additional)
all_works=works+additional
assert len(all_works)==len({w['id'] for w in all_works})
for w in all_works:
 for pid in [w['main']]+w['labels']+w['extras']:
  assert pid in photos
  used.add(pid)
 for key in w.get('refs',[]):assert key in editorial['sources']
assert all(p in used for p in photos if p.startswith(('h','n')))
for pid,p in photos.items():
 assert p['width']>0 and p['height']>0
 assert p['variants'] and len({x['width'] for x in p['variants']})==len(p['variants'])
 for v in p['variants']:
  assert v['width']<=p['width']
  assert v['url'].endswith(f"-{v['width']}.webp") or re.search(r"/images/slam-2026/[0-9]+-[0-9a-f]{12}\.webp$",v["url"])
  assert v['url'].startswith(tuple('https://images.mertonmuseum.com/museum-notes/ancient-egypt/'+prefix for prefix in ('coffins/', 'images/mfah/', 'images/hmns/', 'images/visits/', 'images/meret/', 'images/slam-2026/')))
 assert p['original_url'].endswith('.jpg') or p['original_url']==p['variants'][-1]['url'] or (
  (pid=='3880' or p.get('source_photo')=='3880') and
  p['original_url']=='https://images.mertonmuseum.com/museum-notes/ancient-egypt/images/meret/3880-clean-full.webp')
 if p['kind']=='detail':assert p['source_photo'] in used
gallery=editorial['gallery']
assert sorted(wid for g in gallery['groups'] for wid in g['works'])==sorted(ids)
assert len(gallery['picks'])==len(set(gallery['picks']))
for w in works:
 if w['id'] in gallery['picks']:
  cover=gallery['covers'].get(w['id'],w['main'])
  assert cover in [w['main']]+w['extras']
  assert photos[cover]['kind']=='personal'
assert set(gallery['picks'])<=set(ids)
# Relations drive shared learning pages; reject orphaned or duplicate IDs.
knowledge=load('knowledge')
for group in ['periods','types','icons','sites','discoveries']:
 group_ids=[entry['id'] for entry in knowledge[group]]
 assert len(group_ids)==len(set(group_ids)),group
for work in works:
 for field,group in [('period_ids','periods'),('type_ids','types'),('icon_ids','icons'),('discovery_ids','discoveries')]:
  assert set(work[field])<={entry['id'] for entry in knowledge[group]},(work['id'],field)
 assert {link['id'] for link in work['site_links']}<={entry['id'] for entry in knowledge['sites']}
for group in ['periods','types','beliefs','texts','icons','sites','discoveries']:
 for entry in knowledge[group]:
  for source in entry.get('refs',[]) + ([entry['source']] if entry.get('source') else []):
   assert source in editorial['sources'],(group,entry['id'],source)
  if entry.get('photo'):assert entry['photo'] in photos
  if entry.get('work'):assert entry['work'] in ids
  assert set(entry.get('works',[]))<=set(ids)
# This specimen is Ptolemaic, despite its formal resemblance to Late Period stone coffins.
assert next(w for w in works if w['id']=='E11')['period_ids']==['ptolemaic']
assert 'details[open] summary span{transform' not in (ROOT/'museum-notes/museum.css').read_text()

pages=list((ROOT/'museum-notes/ancient-egypt').rglob('index.html'))
cache={}
def soup(path):
 if path not in cache:cache[path]=Document(path.read_text())
 return cache[path]
parent=soup(TOPIC.parent/'index.html')
assert {x['id'] for x in parent.select('details[data-search]')}=={w['id'] for w in all_works if w['period']!='comparison'}
catalogue={w['id'] for w in all_works if w['period']!='comparison'}
assert set(parent.find('all')['data-full'].split())==catalogue
groups=Counter()
for tab in parent.select('button[data-picks]'):
 chosen=tab['data-picks'].split()
 full=tab['data-full'].split()
 assert set(chosen)<=set(full)<=catalogue
 assert len(chosen)==len(set(chosen))
 if tab['id']!='highlights':groups.update(full)
assert groups==Counter(catalogue)
assert {i for tab in parent.select('button[data-about]') for i in tab.get('data-full','').split()}==catalogue
from build_egypt_names import TERMS, CATALOGUE_NAMES
assert set(CATALOGUE_NAMES)<=catalogue
assert parent.find('names') and parent.find('term')
assert len(parent.select('span[class="eg-english"]'))==len(catalogue)
for w in all_works:
 assert w['english'].strip() and w['title'].strip()
for key,variants in {'P14':['哈伦海布','Horemheb','Haremhab','霍朗赫布'],
                     'P02':['阿肯那顿','埃赫纳吞','Akhenaten'],
                     'P09':['辛努塞尔特一世','Senusret I','Senwosret I'],
                     'D05':['塞赫迈特','塞赫麦特','Sekhmet','Sakhmet'],
                     'E16':['Wah','瓦赫'],'P08':['Wah','瓦赫']}.items():
 for name in variants:assert name in parent.find(key)['data-search'],(key,name)
assert 'Ankh-Hapy' not in parent.find('A19')['data-search']
assert 'Neskhons' not in parent.find('E23')['data-search']
links=0
for path in pages:
 s=soup(path)
 anchors=[x['id'] for x in s.select('[id]')]
 assert len(anchors)==len(set(anchors)),(path,'duplicate IDs')
 assert not any(x in path.read_text() for x in ['/home/qingxi','待上传','占位页面'])
 for im in s.select('img'):
  if im.get('id')=='large-photo':continue
  assert im.get('alt') and im.get('width') and im.get('height'),path
 for a in s.select('a[href],script[src],link[href]'):
  href=a.get('href',a.get('src'));u=urlsplit(href)
  if u.scheme or u.netloc:continue
  dest=(ROOT/unquote(u.path.lstrip('/'))) if u.path.startswith('/') else (path.parent/unquote(u.path)) if u.path else path
  if dest.is_dir():dest=dest/'index.html'
  assert dest.exists(),(path,href)
  if u.fragment and dest.suffix=='.html':assert soup(dest).find(id=unquote(u.fragment)),(path,href,'missing anchor')
  links+=1
for r in editorial['readings']:
 assert set(r['works'])<=set(ids)
 assert (TOPIC/r['slug']/'index.html').exists()
 s=soup(TOPIC/r['slug']/'index.html')
 assert s.select(f'a[data-photo="{r["photo"]}"]'),r['slug']
for path in pages:
 assert not any(text in path.read_text() for text in ['eg-sensitive','eg-text-thumb','含人类遗存','照片另行展开']),path
for path in [TOPIC/'index.html',TOPIC/'atlas/index.html']:
 doc=soup(path)
 for w in works:
  wid=w['id']
  cover=gallery['covers'].get(wid,w['main'])
  pictures=[a for a in doc.select('a[data-photo]') if a.find_parent('details',class_='eg-object') is doc.find(wid)]
  assert any(a.find_parent('summary') is not None and a['data-photo']==cover for a in pictures),wid
  for pid in [w['main']]+w['extras']:
   assert any(a['data-photo']==pid and a.find_parent('summary') is None and a.find_parent('details') is doc.find(wid) for a in pictures),(wid,pid)
print(f'PASS: {len(all_works)} records including comparisons, {len(used)} source photos, {len(all_mid)} museums, {len(pages)} pages, {links} local links; source/photo ownership and inline photography.')
