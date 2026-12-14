"""Validate source-photo accounting, stable links and catalogue interactions."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import json,sys
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/van-gogh'
class Page(HTMLParser):
 def __init__(self,text):super().__init__();self.ids=[];self.links=[];self.photos=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='a' and 'href' in a:self.links.append(a['href'])
  if 'data-photo' in a:self.photos.append(a['data-photo'])
def static():
 load=lambda n:json.loads((BASE/'data'/f'{n}.json').read_text())
 works=load('works');media=load('media');manifest=load('photo-manifest');visits=load('visits');ids={w['id'] for w in works}
 ed=load('editorial')
 assert len(ids)==len(works) and ids
 assert {v['work_id'] for v in visits}==ids
 assert len(ed['selection'])==len(set(ed['selection'])) and set(ed['selection'])<=ids
 assert all(m['photo_kind']!='detail' for m in works if m['id'] in ed['selection'])
 assert {w['period'] for w in works}<={p['id'] for p in ed['periods']}
 photos={k:m for k,m in media.items() if m['kind']=='personal'}
 assert len({r['source_filename'] for r in manifest})==len(manifest)==len(photos)
 for r in manifest:
  photo=photos['p%03d'%r['source_number']]
  assert photo['source_filename']==r['source_filename'] and set(r['record_ids'])<=ids
 assert {r['work_id'] for r in visits if r['institution_key']=='MFAH'}=={'vg-001','vg-003','vg-005','vg-007','vg-009'}
 assert not any(v['institution_key'] in ['Hammer','LACMA'] for v in visits)
 pages={p:Page(p.read_text()) for p in BASE.rglob('index.html')};catalogue=pages[BASE/'catalogue/index.html']
 home=pages[BASE/'index.html']
 assert ids<=set(catalogue.ids) and ids<=set(home.ids)
 assert set(home.photos)==set(media)
 assert all('reading-'+t['id'] in home.ids for t in ed['topics'])
 assert all('period-'+str(p['id']) in home.ids for p in ed['periods'])
 assert set(catalogue.photos)==set(media)
 assert media['p046']['record_ids']==['vg-044','vg-045']
 assert sum(p=='p046' for p in catalogue.photos)==2
 for path,doc in pages.items():
  assert len(doc.ids)==len(set(doc.ids)),str(path)+' duplicate IDs'
  for link in doc.links:
   u=urlparse(link)
   if u.scheme or u.netloc:continue
   target=(path.parent/unquote(u.path)).resolve() if u.path else path
   if target.is_dir():target/='index.html'
   assert target.exists(),str(target)
   if u.fragment and target.suffix=='.html':
    targetdoc=pages.get(target) or Page(target.read_text());assert unquote(u.fragment) in targetdoc.ids,(link,str(path))
 print(f'PASS: {len(ids)} stable IDs, {len(photos)} originals, {len(media)-len(photos)} supplements, all local links and fragments resolve.')
def browser(base):
 from playwright.sync_api import sync_playwright
 out=ROOT/'../museum/van-gogh-review';out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  u=base.rstrip('/')+'/museum-notes/van-gogh/'
  page.goto(u+'catalogue/',wait_until='networkidle')
  count=lambda:page.locator('.vg-work:visible').count()
  works=json.loads((BASE/'data/works.json').read_text())
  assert count()==len(works)
  paris=[w for w in works if w['period']==3]
  page.select_option('#vg-period','3');assert count()==len(paris)
  page.select_option('#vg-collection','VGM');assert count()==sum(w['collection_key']=='VGM' for w in paris)
  page.go_back();assert count()==len(paris)
  page.locator('button[type=reset]').click();page.wait_for_timeout(100);assert count()==len(works)
  page.fill('#vg-search','Irises');page.wait_for_timeout(500);assert count()==2
  page.reload();assert count()==2
  page.locator('button[type=reset]').click();page.wait_for_timeout(100)
  page.locator('.vg-more-filters').click();page.select_option('#vg-viewing','MFAH');assert count()==5
  page.goto(u+'catalogue/?period=2#vg-144',wait_until='networkidle');assert page.locator('#vg-144').is_visible()
  page.locator('#vg-144 .vg-evidence summary').click();page.locator('#vg-144 [data-photo="cma-1958.31"]').click()
  assert page.locator('#art-lightbox').evaluate('(d)=>d.open')
  assert '馆方完整图' in page.locator('#lightbox-caption').inner_text()
  page.locator('#photo-prev').click();assert '现场局部' in page.locator('#lightbox-caption').inner_text()
  page.locator('#photo-next').click();page.locator('#photo-next').click();assert '现场展签' in page.locator('#lightbox-caption').inner_text()
  assert page.locator('#large-photo').get_attribute('src').endswith('3813_19.jpg')
  page.locator('#zoom-toggle').click();assert page.locator('#photo-stage').evaluate('(n)=>n.classList.contains("is-zoomed")')
  page.keyboard.press('Escape');assert not page.locator('#art-lightbox').evaluate('(d)=>d.open')
  page.goto(u+'#reading-flowers',wait_until='networkidle');assert page.locator('#reading-flowers').is_visible() and count()==4
  page.locator('#vg-073 summary').click()
  assert page.locator('#vg-073 .vg-info').is_visible()
  page.locator('[data-set="period-3"]').click();assert count()==len(paris)
  page.go_back();assert count()==4
  page.goto(u+'catalogue/?q=nonexistent');assert count()==0 and page.locator('#vg-empty').is_visible()
  for width,height in [(1440,1000),(820,1100),(390,844),(320,740)]:
   page.set_viewport_size({'width':width,'height':height})
   for path,name in [('', 'home'),('catalogue/','catalogue'),('places/','places')]:
    page.goto(u+path,wait_until='networkidle');page.evaluate('document.documentElement.style.scrollBehavior="auto";window.scrollTo(0,0)');page.wait_for_timeout(100)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
    assert not page.locator('img:not([alt])').count()
    assert not page.evaluate('[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.id!=="large-photo").length')
    if width!=320:page.screenshot(path=str(out/f'{name}-{width}.png'))
   page.goto(u+'#flowers',wait_until='networkidle');page.evaluate('document.documentElement.style.scrollBehavior="auto";document.getElementById("flowers").scrollIntoView()');page.wait_for_timeout(200);page.evaluate('document.activeElement.blur()')
   if width!=320:page.locator('#vg-selection').screenshot(path=str(out/f'flowers-{width}.png'))
   page.goto(u+'catalogue/#vg-140',wait_until='networkidle');page.locator('#vg-140').screenshot(path=str(out/f'cma-{width}.png'))
  assert not errors,errors
  b.close();print('PASS: desktop/tablet/390px/320px; filters, URL/back, anchors, labels, CC0/personal lightbox, zoom and Escape; no JS errors or overflow.')
if __name__=='__main__':
 static()
 if len(sys.argv)>1:browser(sys.argv[1])
