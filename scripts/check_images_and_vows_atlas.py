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
assert len(photos)==sum(p['work_id'] in by for p in all_photos.values())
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
