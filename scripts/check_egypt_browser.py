from playwright.sync_api import sync_playwright
from pathlib import Path
import json,os,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
OUT=Path(os.environ.get('EGYPT_QA_OUTPUT','/tmp/egypt-browser-qa'));OUT.mkdir(exist_ok=True)
base=os.environ.get('EGYPT_PREVIEW_URL')
server=None
if not base:
 class QuietHandler(SimpleHTTPRequestHandler):
  def log_message(self,*args):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(Path(__file__).resolve().parents[1])))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 base=f'http://127.0.0.1:{server.server_port}/museum-notes/ancient-egypt/'
report=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']);page=browser.new_page();errors=[];page.on('pageerror',lambda x:errors.append(str(x)))
 for width in [1440,820,390,320]:
  page.set_viewport_size({'width':width,'height':950 if width>650 else 844})
  for route in ['','coffins/','coffins/old-kingdom-mummy/','coffins/middle-kingdom/','coffins/three-coffins/','coffins/black-stone/','coffins/meret-it-es/','coffins/lady-of-the-vatican/','coffins/guide/','coffins/atlas/','coffins/types/','coffins/beliefs/','coffins/sites/','coffins/research/','coffins/yellow-coffins/']:
   page.goto(base+route,wait_until='networkidle');page.wait_for_timeout(150)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,route,'overflow')
   if width in [1440,390] and route in ['coffins/','coffins/old-kingdom-mummy/','coffins/meret-it-es/','coffins/atlas/','coffins/lady-of-the-vatican/']:
    page.locator('img[src]').evaluate_all("els=>els.forEach(e=>e.loading='eager')")
    page.wait_for_function("Array.from(document.querySelectorAll('img[src]')).filter(e=>e.id!=='large-photo').every(e=>e.complete&&e.naturalWidth>0)", timeout=60000)
    page.screenshot(path=str(OUT/(str(width)+'-'+(route.replace('/','-') or 'index')+'.png')),full_page=True)
   report.append({'width':width,'route':route,'overflow':False})
 page.set_viewport_size({'width':390,'height':844});page.goto(base+'coffins/atlas/',wait_until='networkidle')
 total=len(json.loads((Path(__file__).resolve().parents[1]/'museum-notes/ancient-egypt/coffins/data/works.json').read_text()))
 assert page.locator('.eg-object').count()==total
 assert page.locator('.eg-map a').count()==page.locator('.eg-museum-list a').count()==12
 page.locator('#map>summary').click()
 page.locator('.eg-museum-list [data-museum="carlos"]').click();assert page.locator('.eg-object:not([hidden])').count()==5
 assert 'museum=carlos' in page.url
 page.locator('button[type=reset]').click();page.wait_for_timeout(100);assert page.locator('.eg-object:not([hidden])').count()==total
 page.go_back();page.wait_for_timeout(100);assert page.locator('.eg-object:not([hidden])').count()==5
 page.go_forward();page.wait_for_timeout(100)
 page.locator('#eg-type').select_option('石棺');assert page.locator('.eg-object:not([hidden])').count()==3
 page.locator('button[type=reset]').click();page.wait_for_timeout(100)
 page.locator('#years>summary').click();page.locator('#eg-next').click();page.wait_for_timeout(600);pos=page.locator('.eg-ribbon').evaluate('e=>({x:e.scrollLeft,max:e.scrollWidth-e.clientWidth})');assert 100<pos['x']<pos['max']-100,pos
 page.goto(base+'coffins/',wait_until='domcontentloaded')
 for group,count in [('picks',11),('wood',15),('stonework',3),('masks',8),('portraits',5)]:
  page.locator('#'+group).click()
  assert page.locator('.eg-selection .eg-object:visible').count()==count
 page.go_back();page.wait_for_timeout(120)
 assert page.locator('#masks').get_attribute('aria-current')=='true'
 page.locator('#picks').click()
 page.locator('#E29 .eg-card-copy').click()
 assert page.locator('#E29 .eg-object-photos img').count()==9
 page.locator('#E29 .eg-overview a[data-photo]').click()
 page.keyboard.press('ArrowRight')
 assert '4665-full.jpg' in page.locator('#large-photo').get_attribute('src')
 page.keyboard.press('Escape')
 page.locator('#E29 .eg-note summary').click()
 page.locator('#E29 a[data-photo="4675"]').click()
 assert '4675-full.jpg' in page.locator('#large-photo').get_attribute('src')
 page.keyboard.press('Escape')
 page.goto(base+'coffins/#cosmos',wait_until='domcontentloaded')
 assert page.locator('#cosmos').evaluate('el=>el.open')
 page.goto(base+'coffins/atlas/?museum=mfah#catalogue',wait_until='domcontentloaded')
 assert page.locator('.eg-object:visible').count()==6
 page.goto(base+'coffins/atlas/#E21',wait_until='networkidle');assert page.locator('#E21').get_attribute('open') is not None
 page.locator('#E21 a[data-photo="3886"]').click();page.wait_for_timeout(200);assert page.locator('#art-lightbox').evaluate('e=>e.open');assert '/full/3886.jpg' in page.locator('#large-photo').get_attribute('src')
 page.locator('#zoom-toggle').click();assert page.locator('#photo-stage').get_attribute('class')=='is-zoomed';page.keyboard.press('Escape');assert not page.locator('#art-lightbox').evaluate('e=>e.open')
 labels=page.locator('#E21 .eg-note').last;labels.locator('summary').click();labels.locator('a[data-photo="3887"]').click();assert '/full/3887.jpg' in page.locator('#large-photo').get_attribute('src');page.keyboard.press('Escape')
 page.goto(base+'coffins/beliefs/#nut',wait_until='networkidle');assert page.locator('#nut').get_attribute('open') is not None
 page.locator('[data-knowledge-search]').fill('杰德');assert page.locator('#djed').is_visible()
 page.goto(base+'coffins/sites/#saqqara',wait_until='networkidle');assert page.locator('#saqqara').get_attribute('open') is not None
 page.locator('.eg-nile a[href="#thebes"]').click();assert page.locator('#thebes').get_attribute('open') is not None
 page.goto(base+'coffins/types/#nested',wait_until='networkidle');assert page.locator('#nested').get_attribute('open') is not None
 page.goto(base+'coffins/guide/#intermediate',wait_until='networkidle');assert page.locator('#intermediate').get_attribute('open') is not None
 assert page.locator('#intermediate summary strong').evaluate('e=>getComputedStyle(e).transform')=='none'
 page.goto(base+'coffins/old-kingdom-mummy/',wait_until='networkidle')
 assert page.locator('a[data-photo="3851"]').is_visible()
 page.locator('a[data-photo="3851"] img').scroll_into_view_if_needed()
 page.wait_for_function("document.querySelector('a[data-photo=\"3851\"] img').naturalWidth>0", timeout=30000)
 page.screenshot(path=str(OUT/'390-old-kingdom-inline.png'),full_page=True)
 page.locator('a[data-photo="3851"]').click();assert '/full/3851.jpg' in page.locator('#large-photo').get_attribute('src');page.keyboard.press('Escape')
 page.goto(base+'coffins/atlas/#E07',wait_until='networkidle')
 assert page.locator('#E07').get_attribute('open') is not None
 assert page.locator('#E07 .eg-overview a[data-photo="3851"]').is_visible()
 for wid in ['E10','E12','E13']:
  assert page.locator(f'#{wid} summary img').is_visible()
 page.locator('#E07 .eg-note summary').last.click()
 page.locator('#E07 a[data-photo="3852"]').click();assert '/full/3852.jpg' in page.locator('#large-photo').get_attribute('src');page.keyboard.press('Escape')
 page.goto(base+'coffins/#wood',wait_until='domcontentloaded')
 for wid in ['E07','E12','E13']:
  assert page.locator(f'#{wid} summary img').is_visible()
 page.locator('#E21 .eg-card-copy').click()
 assert page.locator('#E21 a[data-photo="3894"]').is_visible()
 page.locator('#masks').click()
 assert page.locator('#E10 summary img').is_visible()
 # All disclosure text, labels and image wrappers stay upright in both states.
 for route in ['coffins/guide/','coffins/atlas/','coffins/beliefs/','coffins/types/','coffins/sites/']:
  page.goto(base+route,wait_until='networkidle')
  for opened in [True,False]:
   page.locator('details').evaluate_all('(els,state)=>els.forEach(e=>e.open=state)',opened)
   page.wait_for_timeout(200)
   rotated=page.locator('summary span,summary strong,summary small').evaluate_all("els=>els.filter(e=>getComputedStyle(e).transform!=='none').map(e=>e.textContent.slice(0,80))")
   assert not rotated,(route,rotated)
 assert not errors,errors
 browser.close()
if server:server.shutdown()
(OUT/'browser-results.json').write_text(json.dumps({'pages':report,'interactions':'pass','errors':errors},indent=2))
print('PASS: 60 viewport/page checks; map, reset/back, filters, short-step ribbon, deep links, label/full lightbox and zoom.')
