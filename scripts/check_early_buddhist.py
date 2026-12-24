"""Check object/photo integrity, map semantics and generated local routes."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from PIL import Image
import json,hashlib,re
from museum_assets import sama_media
ROOT=Path(__file__).resolve().parents[1];B=ROOT/'museum-notes/early-buddhist-art'
read=lambda f:json.loads((B/'data'/f).read_text())
works=read('works.json');by={w['id']:w for w in works};units=read('readings.json');photos=read('photos.json');geo=read('map.json');deriv=read('derivatives.json')
assert len(works)==len(by)==93 and len(units)==18 and len(photos)==192
assert len({w['id'] for w in works if w['accession']=='1979.6'})==1
assert len({w['id'] for w in works if w['accession']=='45-15'})==1
assert by['w1343']['photos']==['1343','1464']
assert {'N03','1436'}<=set(by['w1436']['photos'])
assert by['wn01']['accession']=='39-19' and by['wn05']['accession']=='1943.278'
assert by['wn07']['date_range']==[591,591] and by['wn07']['place']=='north-india'
assert by['w1351']['collection_museum'] is None and by['w1351']['museum_map']=='met'
assert by['w1367']['place']=='gandhara' and by['w1367']['accession']=='1985.31'
assert by['w1432']['place']=='gummadidurru' and by['w1432']['findspot_known']
assert by['w1381']['accession']=='1969.61' and by['w1381']['photo']=='1381'
assert [by['w1382-'+str(i)]['accession'] for i in range(1,4)]==['1930.328.1','1930.328.2','1930.328.3']
assert by['w1417']['accession']=='F1994.17' and by['w1405']['accession']=='25.266' and by['w1451']['accession']=='44-13'
used={n for w in works for n in w['photos']+w['labels']}
assert not used.intersection({'1347','1348','1438','1439','1453'})
remote={p['asset_id']:p for p in photos if p.get('web_url')}
assert len(remote)==30 and remote.keys()<=used
for p in photos:
 if p.get('web_url'):
  assert p['web_url'].startswith('https://images.mertonmuseum.com/museum-notes/early-buddhist-art/images/')
  assert p['sha256'][:12] in p['web_url']
  m=deriv[p['asset_id']]
  assert (p['sha256'],p['width'],p['height'],p['web_url'])==(m['sha256'],m['width'],m['height'],m['full'])
  continue
 if p.get('remote_asset'):
  assert p['sha256']==sama_media()[p['remote_asset']]['sha256']; continue
 if p['asset_id'] in used:
  path=B/'images/originals'/p['original_filename'];assert hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256'],path
for n,m in deriv.items():
 for v in m['variants']:
  assert v['width']<=m['width']
  if v['path'].startswith('https://'):
   if n in remote:assert v['path']==remote[n]['web_url']
   else:assert m==sama_media()[n]
  else: assert Image.open(B/v['path']).size==(v['width'],v['height'])
for w in works:
 assert w['date_range'] is None or w['date_range'][0]<=w['date_range'][1]
 assert w['photo'] in w['photos'];assert w['labels'] or w['sources']
 for uid in w['units']:assert w['id'] in next(u for u in units if u['id']==uid)['works']
for r in units:
 assert 250<=sum(len(p) for p in r['paragraphs'])<=900
 assert all(w in by for w in r['works'])
 for group in r.get('detail_groups',[]):
  assert 0<=group['after_paragraph']<len(r['paragraphs'])
  assert all(d['photo'] in deriv and d['caption'] for d in group['photos'])
  assert not group.get('source') or group['source'] in r['sources']
 for i,keys in r.get('paragraph_sources',{}).items():
  assert 0<=int(i)<len(r['paragraphs']) and set(keys)<=set(r['sources'])
for crop in read('crops.json'):
 assert crop['source_photo'] in used
 x1,y1,x2,y2=crop['box'];assert 0<=x1<x2<=1 and 0<=y1<y2<=1
 assert deriv[crop['id']]['source_photo']==crop['source_photo']
rivers=read('rivers.geojson')
assert {f['properties']['name'] for f in rivers['features']}=={'Indus','Ganges','Krishna'}
for f in rivers['features']:
 assert f['geometry']['type']=='MultiLineString'
 for line in f['geometry']['coordinates']:
  assert len(line)>1 and all(60<lon<92 and 9<lat<41 for lon,lat in line)
home=(B/'index.html').read_text();preface=read('introduction.json')['preface']
themes=read('display.json')
assert [t['id'] for t in themes]==['gandhara','mathura','gupta','stupa','bronzes']
galleries={t['id']:t for t in themes}
for tid,ids in [('mathura',['w1458','w1397','w1327','w1454']),('stupa',['w1419','w1420','w1432','w1434'])]:
 t=galleries[tid]
 assert t['groups'][0]['works'][:4]==ids and set(t['highlights'])==set(ids)
assert galleries['bronzes']['groups'][0]['works']==['w-met-38965','w1361','w1424','w1451','wn07']
met=by['w-met-38965']
assert [w for w in works if w['accession']=='69.222']==[met]
assert met['place']=='bihar' and not met['findspot_known'] and met['museum_map']=='met'
assert met['photo'] in remote and set(met['labels'])<=remote.keys()
assert 'w-met-38965' in galleries['bronzes']['highlights']
met_card=home.split('<article id="w-met-38965"',1)[1].split('</article>',1)[0]
assert met_card.count('<details><summary>作品资料与展签</summary>')==1
assert met_card.index('<details>')<met_card.index('eb-study-views')<met_card.index('eb-study-text')<met_card.index('</details>')
assert set(met['sources'])<=read('sources.json').keys() and len(met['sources'])>=6
assert next(p for p in geo['places'] if p['id']=='bihar')['coordinate'] is None
assert all(home.count(f'data-focus="focus-w-met-38965-{i}"')==1 for i in range(len(met['study']['details'])))
assert 'href="../#w-met-38965"' in (B/'u18/index.html').read_text()
assert by['w1353']['accession']=='2016.701'
assert '单件裁切' not in home and '裁剪' not in home
assert {w['accession'] for w in works if w['photo']=='eb-andhra'}=={'28.31','28.105','30.29','33.25','2008.503'}
for key,acc in [('monk','1967.41'),('lay','1967.40'),('buddha','1967.39')]:
 w=by['w1371-'+key]
 assert w['accession']==acc and w['photo']=='eb-hadda-'+key
for w in works:
 if w.get('companion'):
  other=by[w['companion']]
  assert other['companion']==w['id'] and other['photo']==w['photo']
 for key in ('frame','label_frame'):
  if key not in w:continue
  x,y,width,height=w[key];m=deriv[w['photo']]
  assert 0<=x<x+width<=m['width'] and 0<=y<y+height<=m['height']
  name='focus-'+w['id']+('-label' if key=='label_frame' else '')
  assert home.count('data-focus="'+name+'"')==1 and m['full']+'#'+name in home
ordered=[wid for t in themes for g in t['groups'] for wid in g['works']]
assert len(ordered)==len(set(ordered)) and set(ordered)==set(by)
assert ordered==re.findall(r'data-work="([^"]+)"',home)
assert home.index('id="collection"') < home.index('id="readings"') < home.index('id="places"')
for t in themes:
 members=[wid for g in t['groups'] for wid in g['works']]
 assert t['highlights'] and set(t['highlights'])<=set(members)
 assert all(t['highlights'].values())
 for group in t['groups']:
  seen_crop=False
  for wid in group['works']:
   w=by[wid]
   cropped='frame' in w or 'source_photo' in deriv[w.get('catalogue_photo',w['photo'])]
   assert not (cropped and wid in t['highlights']),wid
   # The existing Mathura head follows a pair of shared views. Preserve that order.
   after_pair=wid=='w-slam-4774' and group['works'][-3:]==['w1353','w-met-38599',wid]
   assert not seen_crop or cropped or after_pair, f"Keep cropped views at the end of each group: {wid}"
   seen_crop=cropped
 assert f'id="{t["id"]}-all"' in home
assert set(re.findall(r'data-work="([^"]+)" data-highlight',home))=={wid for t in themes for wid in t['highlights']}
assert all(f'id="reading-{u["id"]}"' in home for u in units)
assert all(f'id="chapter-{c["id"]}"' in home for c in read('chapters.json'))
for paragraph in preface.split('\n\n'):
 assert home.count(paragraph)==1 and home.index('eb-hero')<home.index(paragraph)<home.index('id="places"')
for p in geo['places']:
 if p['coordinate']:
  lon,lat=p['coordinate'];assert 62<lon<90 and 9<lat<40
 assert p['coordinate']!=[0,0]
assert sum(p['id']=='mathura' for p in geo['places'])==1
class Page(HTMLParser):
 def __init__(self,text):super().__init__();self.ids=[];self.links=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  for key in ['href','src']:
   if a.get(key):self.links.append(a[key])
  if a.get('srcset'):self.links.extend(v.strip().split()[0] for v in a['srcset'].split(','))
  if tag=='img' and a.get('id')!='large-photo':assert a.get('alt') and a.get('width') and a.get('height')
cache={};errors=[]
for path in B.rglob('*.html'):
 page=Page(path.read_text());assert len(page.ids)==len(set(page.ids)),path
 for link in page.links:
  u=urlsplit(link)
  if u.scheme or u.netloc:continue
  target=(ROOT/unquote(u.path).lstrip('/') if u.path.startswith('/') else path.parent/unquote(u.path)).resolve() if u.path else path
  if target.is_dir():target=target/'index.html'
  if not target.exists():errors.append((str(path.relative_to(ROOT)),link,'missing'));continue
  if u.fragment and target.suffix=='.html':
   if target not in cache:cache[target]=set(Page(target.read_text()).ids)
   if unquote(u.fragment) not in cache[target]:errors.append((str(path.relative_to(ROOT)),link,'fragment'))
assert not errors,errors[:30]
assert len(list(B.rglob('index.html')))==19
for path in [ROOT/'museum-notes/index.html',ROOT/'museum-notes/south-asian-art/index.html']:
 assert path.read_text().count('<!-- early-buddhist-')==1
print(f'PASS: {len(works)} canonical records; 18 readings; original hashes; crop provenance; temporal and geographic distinctions; all 19 pages and local links.')
