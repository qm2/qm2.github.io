"""Validate object identities, complete intake accounting and public photo derivatives."""
from pathlib import Path
import csv, hashlib, json
from collections import Counter
from PIL import Image
from museum_assets import sama_media

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'museum-notes/images-and-vows'
load=lambda p:json.loads(p.read_text())
data=load(BASE/'atlas/catalogue.json')
works=data['works'];photos=data['photos'];by={w['id']:w for w in works}
audit=load(ROOT/'docs/images-and-vows/atlas-photo-audit.json')
excluded=load(ROOT/'docs/images-and-vows/atlas-excluded-works.json')
manifest=list(csv.DictReader((ROOT/'docs/images-and-vows/intake-manifest.csv').open()))
assert len(by)==len(works)
assert {p['number'] for p in audit}=={int(p['photo_number']) for p in manifest}
assert len(audit)==len(manifest)
assert len({p['number'] for p in audit})==len(audit)
assigned=Counter(p['number'] for w in works for p in w['photos'])
assert all(n==1 for n in assigned.values())
assert set(assigned)==set(map(int,photos))
policy=load(BASE/'data/inscriptions.json')['records']
all_photos=load(BASE/'data/atlas-photos.json')
all_records={w['id']:w for w in load(BASE/'data/atlas-extras.json')+load(BASE/'data/works.json')}
assert set(by)=={k for k,r in policy.items() if r['status'] in ('text','recorded','later')}
assert set(policy)==set(all_records)=={p['work_id'] for p in all_photos.values()}
archived={str(n) for w in all_records.values() for n in w.get('archived_photos',[])}
assert all(all_photos[str(n)]['work_id']==w['id'] for w in all_records.values() for n in w.get('archived_photos',[]))
assert set(photos)=={k for k,p in all_photos.items() if p['work_id'] in by}-archived
assert all(p==all_photos[k] for k,p in photos.items())
assert len(data['museums'])==len({w['museum_id'] for w in works})
assert data['stats']['readings']==sum(bool(w['reading_url']) for w in works)
assert data['stats']['transcriptions']==sum(w['inscription']['status']=='text' for w in works)
assert by['penn-551-c404']['date_kind']=='retrospective'
assert 'cle-570s-dual' not in by and 'other-1801' in by
intake={p['number']:p for p in audit if p['disposition']=='published_work'}
assert set(intake)==set(map(int,all_photos))&{p['number'] for p in audit}
assert all(all_photos[str(k)]['work_id']==v['work_id'] for k,v in intake.items())
assert {w['id'] for w in excluded}.isdisjoint(by)
assert all(w['period']!='唐' and w['scope']=='main' for w in works)
assert {p['work_id'] for p in audit if p['work_id']}=={p['work_id'] for p in intake.values()}|{w['id'] for w in excluded}
assert all_records['mfa-1843']['museum_id']=='noma' and all_records['mfa-1843']['accession']=='2014.39'
assert {p['number'] for p in by['penn-551-c404']['photos']}=={1891,1892}
assert not {1891,1892}&{p['number'] for p in by['penn-575-c429']['photos']}
assert by['penn-1893']['museum_id']=='princeton'
assert by['museum-1848']['year_start']==565
assert len(by['museum-1848']['photos'])==9
batch=list(csv.DictReader((ROOT/'docs/images-and-vows/chengdu-oberlin.csv').open()))
assert len(batch)==len({r['sha256'] for r in batch})==30
assert len({p['sha256'] for p in all_photos.values()})==len(all_photos)
for row in batch:
 n=row['number']
 if row['disposition']=='archive_only':
  assert row['work_id']=='cd-buddha-head-1784' and n not in all_photos
  continue
 p=all_photos[n]
 assert (n in photos)==(n not in archived)
 assert (p['work_id'],p['original_filename'],p['sha256'])==(row['work_id'],row['original_filename'],row['sha256'])
assert by['oberlin-1946-39']['date_kind']=='period' and 'era' not in by['oberlin-1946-39']['inscription']
assert by['oberlin-1946-39']['inscription']['status']=='recorded'
sc=list(csv.DictReader((ROOT/'docs/images-and-vows/sichuan-museum.csv').open()))
assert len(sc)==len({r['original_number'] for r in sc})==31
assert len({r['object_slug'] for r in sc})==8
for r in sc:
 w=by[r['object_slug']];n=r['original_number'];p=photos[n]
 assert w['museum_id']=='sichuan' and p['work_id']==w['id']
 assert (p['original_filename'],p['sha256'])==(r['original_filename'],r['sha256'])
 assert (w['hero']==int(n))==(r['cover']=='yes')
 if '背面拓片' in r['role']:assert p['role']=='rubbing' and '拓片' in p['caption']
assert len(by['sichuan-0483-xuansong']['photos'])==12
assert by['sichuan-0529-standing-buddha']['hero']==4128
zhao=by['sichuan-0562-0565-yuwen-zhao']
assert (zhao['date_kind'],zhao['year_start'],zhao['year_end'],zhao['track'])==('range',562,565,'北朝')
assert by['sichuan-0567-seated-bodhisattva']['inscription']['excerpt']['text']=='天和二□……'
for key,year,front in [('scu-532-sengzhen',532,4210),('scu-549-ding-wenluan',549,4207)]:
 w=by[key]
 assert w['museum_id']=='scu' and w['group']=='southern' and w['hero']==front
 assert w['date_kind']=='exact' and w['year_start']==w['year_end']==year
 assert w['inscription']['status']=='text' and w['inscription']['translation']
 for n,role in enumerate(('front','rubbing','label'),front):
  assert photos[str(n)]['role']==role and photos[str(n)]['work_id']==key
 assert '拓片' in photos[str(front+1)]['caption']
for w in works:
 for topic in w['inscription'].get('topics',[]):
  if topic.get('compare'):
   assert topic['url'].startswith('#') and topic['url'][1:] in by and topic['url'][1:]!=w['id']
for key,y in [('cd-495-faming',495),('cd-551-ashoka',551)]:
 w=by[key]
 assert w['group']=='southern' and w['date_kind']=='exact' and w['year_start']==w['year_end']==y
 assert w['inscription']['status']=='text' and w['inscription']['translation']
 assert not any(p['role'] in ('back','inscription') for p in w['photos'])
for core in load(BASE/'data/works.json'):
 assert (BASE/core['slug']/'index.html').exists()
 if core['id'] not in by:
  assert policy[core['id']]['status'] in ('pending','absent')
  continue
 w=by[core['id']]
 assert w['reading_url']=='../'+core['slug']+'/'
 assert {p['number'] for p in w['photos']}==set(core['photos']+core['labels'])
for w in works:
 assert w['museum_id'] in {m['id'] for m in data['museums']}
 assert w['hero'] in {p['number'] for p in w['photos']}
 assert (w['sources'] or any(p['role']=='label' for p in w['photos']) or w['hero']==1784)
 assert w['year_start']<=w['year_end']
 assert w['visit_date'] is None
 for p in w['photos']:assert photos[str(p['number'])]['work_id']==w['id']
for key,p in all_photos.items():
 if p.get('remote_asset'):
  assert p['sha256']==sama_media()[p['remote_asset']]['sha256']; continue
 if p['original'].startswith('https://'):
  prefix='https://images.mertonmuseum.com/museum-notes/images-and-vows/'
  assert p['original'].startswith(prefix) and p['original'].endswith('/'+p['original_filename'])
  assert p['caption'] and p['width']>0 and p['height']>0
  assert p['file'] in {v['file'] for v in p['variants']}
  for v in p['variants']:
   assert v['file'].startswith(prefix) and v['file'].endswith(f'/{key}-{v["width"]}.webp')
   assert 0<v['width']<=p['width']
  continue
 original=(BASE/'atlas'/p['original']).resolve()
 assert hashlib.sha256(original.read_bytes()).hexdigest()==p['sha256']
 if int(key) in intake:assert p['sha256']==intake[int(key)]['sha256']
 assert p['width']>0 and p['height']>0 and p['caption']
 for v in p['variants']:
  im=Image.open(BASE/'atlas'/v['file'])
  assert im.width==v['width']<=p['width']
  assert abs(im.width/im.height-p['width']/p['height'])<.015
archived_names={p['original_filename'] for p in audit if p['disposition']!='published_work'}
assert not archived_names&{p.name for p in (BASE/'atlas/images/originals').iterdir()}
assert data['stats']['works']==len(works) and data['stats']['photos']==len(photos)
assert data['stats']['museums']==len({w['museum_id'] for w in works})
print('PASS: archive identities, public set, readings, custody and derivative hashes',data['stats'])
