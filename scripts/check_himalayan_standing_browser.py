"""Browser checks for the small selection and complete map results. Photos stay remote."""
import functools,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/himalayan-art'
selection=json.loads((BASE/'data/selections.json').read_text());nav=json.loads((BASE/'data/navigation.json').read_text())
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def copyfile(self,*args):
  try:super().copyfile(*args)
  except (BrokenPipeError,ConnectionResetError):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/museum-notes/himalayan-art/'
out=Path('/tmp/standing-bodhisattvas-qa');out.mkdir(exist_ok=True);errors=[];bad=[]
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000})
 page.on('pageerror',lambda x:errors.append(str(x)))
 page.on('response',lambda r:bad.append((r.status,r.url)) if r.status>=400 and (r.url.startswith(url) or 'images.mertonmuseum.com/museum-notes/himalayan-art/standing/' in r.url) else None)
 def overflow():assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),page.url
 def decode(sel):page.locator(sel).evaluate_all('xs=>Promise.all(xs.map(x=>{x.loading="eager";return x.decode()}))')
 def shot(name):page.screenshot(path=str(out/(name+'.png')))
 def light(link):
  href=link.get_attribute('href');link.click();expect(page.locator('#art-lightbox')).to_be_visible();decode('#large-photo')
  assert page.locator('#large-photo').get_attribute('src').endswith(href.lstrip('../')) or page.locator('#large-photo').get_attribute('src')==href
  page.locator('#zoom-toggle').click();expect(page.locator('#zoom-toggle')).to_have_attribute('aria-pressed','true');page.keyboard.press('Escape');expect(page.locator('#art-lightbox')).to_be_hidden();expect(link).to_be_focused()
 for width in [1440,820,390]:
  page.set_viewport_size({'width':width,'height':1000 if width>650 else 844})
  page.goto(url+'bronzes/');page.wait_for_url('**/#pick-sculpture')
  decode('#pick-sculpture img')
  for mode in ['mixed','painting','ritual','sculpture']:
   page.locator('[data-select='+mode+']').click()
   cards=page.locator('.ha-pick-set:visible article')
   expect(cards).to_have_count(len(selection[mode]))
   assert cards.evaluate_all('els=>els.map(e=>e.dataset.choice)')==selection[mode]
   assert cards.locator('a').evaluate_all('els=>els.map(e=>e.getAttribute("href"))')==[wid+'/' for wid in selection[mode]]
   assert page.locator('.ha-pick-set:visible img').evaluate_all('els=>els.every(el=>getComputedStyle(el).objectFit==="contain")')
   overflow()
  shot(f'new-{width}-collection')
  for wid in ['w3913','w3919','w1544','w1565','w1587','w1552']:
   page.goto(url+wid+'/');decode('main > .ha-figure img');overflow()
   page.locator('#labels summary').click();decode('#labels img');light(page.locator('#labels [data-photo]').first)
   for im in page.locator('.ha-details img').all():im.scroll_into_view_if_needed();im.evaluate('i=>i.decode()')
   if wid in ['w3913','w1587','w1552']:
    page.locator('.ha-details').scroll_into_view_if_needed();shot(f'{wid}-{width}-details')
  # Large results in each map mode, then back/reset and an intersection.
  def home(query):page.goto(url+query);page.wait_for_selector('.ha-filters:not([hidden])',state='attached')
  for query,expected in [
   ('?region=nepal#places',[w for w in nav['works'] if any(r in ['kathmandu-valley','nepal-broad'] for r in w['region_ids'])]),
   ('?museum=cleveland#places',[w for w in nav['works'] if w['display_museum_id']=='cleveland']),
   ('?collection=cleveland&view=collections#places',[w for w in nav['works'] if w['collection_museum_id']=='cleveland'])]:
   assert len(expected)>8;home(query);expect(page.locator('#ha-matches > a')).to_have_count(8)
   expect(page.locator('#ha-visible-count')).to_have_text(f'已显示 8 / 共 {len(expected)} 件')
   page.locator('#ha-show-all').focus();page.keyboard.press('Enter');expect(page.locator('#ha-matches > a')).to_have_count(len(expected))
   got=page.locator('#ha-matches > a').evaluate_all('es=>es.map(e=>e.getAttribute("href").replace("/",""))');assert set(got)=={w['work_id'] for w in expected} and len(got)==len(set(got))
   if query.startswith('?museum'):page.locator('#ha-map-result').scroll_into_view_if_needed();shot(f'map-{width}-expanded')
   page.select_option('#ha-museum','oberlin');expect(page.locator('#ha-show-all')).to_have_attribute('aria-expanded','false')
   page.go_back();expect(page.locator('#ha-matches > a')).to_have_count(8)
   page.locator('#places [data-reset]').first.click();expect(page.locator('#ha-map-result')).to_be_hidden();overflow()
  for query in ['?museum=oberlin&view=museums#places','?collection=oberlin&view=collections#places']:
   home(query);expect(page.locator('#ha-matches > a')).to_have_count(2);expect(page.locator('#ha-show-all')).to_be_hidden()
   assert set(page.locator('#ha-matches > a').evaluate_all('xs=>xs.map(x=>x.getAttribute("href"))'))=={'w3913/','w3919/'}
  for region,wid in [('guge','w3913'),('kathmandu-valley','w3919')]:
   home('?region='+region+'&museum=oberlin#places');expect(page.locator('#ha-matches > a')).to_have_count(1);expect(page.locator('#ha-matches > a')).to_have_attribute('href',wid+'/')
  home('?work=w1705#places');expect(page.locator('#ha-count')).to_contain_text('1 /');assert not next(w for w in nav['works'] if w['work_id']=='w1705')['collection_museum_id']
  home('');page.locator('[data-select=sculpture]').click()
  for wid in selection['sculpture']:
   href=wid+'/'
   link=page.locator('#pick-sculpture a[href="'+href+'"]')
   link.click();page.wait_for_url('**/'+href)
   page.locator('a[href="../#pick-sculpture"]').click();page.wait_for_url('**/#pick-sculpture')
  page.goto(url+'u25/');assert 'h3940' in page.locator('main > .ha-figure img').get_attribute('src');overflow()
 for old in ['favorites','bodhisattvas']:
  assert page.request.get(url+old+'/').status==404,old
 assert not errors,errors;assert not bad,bad
 b.close()
server.shutdown();print('PASS: desktop/tablet/390px, three selections and legacy links, labels/original zoom/focus, all map modes and complete result sets, filter reset/back, Oberlin linked regions, stable objects, retired URLs return 404; no console or image errors.')
