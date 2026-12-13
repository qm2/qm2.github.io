"""Actual Chromium checks of desktop/mobile reading, photo views and complete inscriptions."""
import functools,http.server,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/images-and-vows'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def copyfile(self,*args):
  try:super().copyfile(*args)
  except (BrokenPipeError,ConnectionResetError):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start();root=f'http://127.0.0.1:{server.server_port}/museum-notes/';url=root+'images-and-vows/'
works=json.loads((BASE/'data/works.json').read_text());errors=[];bad=[]
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--no-sandbox']);page=b.new_page()
 page.on('pageerror',lambda err:errors.append(str(err)))
 page.on('response',lambda r:bad.append((r.status,r.url)) if r.status>=400 and r.url.startswith(root) else None)
 def overflow():assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),page.url
 def imagecheck(im):
  im.scroll_into_view_if_needed();im.evaluate('(im)=>Promise.race([im.decode(),new Promise((_,r)=>setTimeout(()=>r(new Error(im.src)),12000))])')
  box=im.bounding_box();cap=im.locator('xpath=ancestor::figure').locator('figcaption').bounding_box()
  assert abs(box['x']-cap['x'])<2 and abs(box['width']-cap['width'])<2,(page.url,box,cap)
  assert 0<=cap['y']-box['y']-box['height']<15
  ratio=im.evaluate('(im)=>im.naturalWidth/im.naturalHeight');assert abs(box['width']/box['height']-ratio)<.015
 def lightbox(a):
  a.click();expect(page.locator('#art-lightbox')).to_be_visible();page.locator('#large-photo').evaluate('(im)=>im.decode()')
  page.locator('#zoom-toggle').click();expect(page.locator('#zoom-toggle')).to_have_attribute('aria-pressed','true')
  page.keyboard.press('Escape');expect(page.locator('#art-lightbox')).not_to_be_visible();expect(a).to_be_focused()
 atlas=json.loads((BASE/'atlas/catalogue.json').read_text())
 for width,columns in [(1440,4),(900,3),(650,2),(390,1),(320,1)]:
  page.set_viewport_size({'width':width,'height':950});page.goto(url);overflow()
  expect(page.locator('.iv-entry')).to_have_count(len(atlas['works']))
  expect(page.locator('.iv-panel:visible,.iv-chapter[open]')).to_have_count(0)
  for group in atlas['groups']:
   grid=page.locator('#'+group['id']+' .iv-plates-grid')
   expected=sorted((w for w in atlas['works'] if w['group']==group['id']),key=lambda w:w['inscription']['order'])
   assert grid.locator('.iv-entry').evaluate_all('els=>els.map(el=>el.id)')==[w['id'] for w in expected]
   assert grid.evaluate('el=>getComputedStyle(el).gridTemplateColumns.split(" ").length')==columns
  page.locator('.iv-entry>summary img').evaluate_all('imgs=>Promise.all(imgs.map(im=>{im.loading="eager";return im.decode()}))')
  page.screenshot(path=f'/tmp/vows-home-{width}.png')
  first=page.locator('#na-494-yin>summary')
  before=page.locator('#met-495-dipankara').evaluate('el=>el.offsetTop')
  first.click();panel=page.locator('#panel-na-494-yin');expect(panel).to_be_visible()
  page.wait_for_url('**/#na-494-yin')
  if columns>1:assert abs(page.locator('#met-495-dipankara').evaluate('el=>el.offsetTop')-before)<2
  focus=panel.locator('.iv-plates>figure img');imagecheck(focus)
  assert '1866-' in focus.get_attribute('src')
  panel.locator('img').evaluate_all('imgs=>Promise.all(imgs.map(im=>{im.loading="eager";return im.decode()}))')
  panel.scroll_into_view_if_needed()
  page.evaluate('el=>el.scrollIntoView({behavior:"instant"})',panel.element_handle())
  page.screenshot(path=f'/tmp/vows-panel-{width}.png')
  lightbox(panel.locator('.iv-plates>figure a'))
  panel.locator('.iv-notes summary').click();expect(panel.locator('.iv-transcription')).to_be_visible();overflow()
  page.locator('#met-495-dipankara>summary').press('Enter')
  expect(page.locator('.iv-panel:visible')).to_have_count(2)
  panel.locator('[data-fold]').click()
  expect(panel).not_to_be_visible();expect(first).to_be_focused()
  page.locator('.iv-index a[href="#southern"]').click()
  page.wait_for_url('**/#southern')
  page.goto(url+'#mfah-526-faxing')
  expect(page.locator('#panel-mfah-526-faxing')).to_be_visible()
  page.locator('#panel-mfah-526-faxing a[href="faxing-526/"]').click();expect(page.locator('h1')).to_have_text('法兴造释迦三尊像');overflow()
  if width in (900,650):continue
  for slug in ['faxing-526','na-494-yin','cd-490-fahai','na-537-lotus','met-528-yiyi','met-543-yiyi','penn-575-c429']:
   print('Viewport',width,slug,flush=True);page.goto(url+slug+'/');overflow();gallery=page.locator('.iv-gallery');tabs=gallery.locator('.iv-gallery-tabs button')
   for tab in tabs.all():
    tab.press('Enter');imagecheck(gallery.locator('.iv-figure:visible img'));lightbox(gallery.locator('.iv-figure:visible a[data-photo]'));overflow()
   multiple=gallery.locator('.iv-figure').count()>1
   if multiple:
    gallery.locator('[data-all]').click();expect(gallery.locator('[data-all]')).to_have_attribute('aria-expanded','true')
   for im in gallery.locator('.iv-figure img').all():imagecheck(im)
   if multiple:gallery.locator('[data-all]').click()
   expect(gallery.locator('.iv-figure:visible')).to_have_count(1)
   for anchor in ['inscription-terms','inscription-variants']:
    if page.locator('#'+anchor).count():
     page.locator('.iv-reading-nav a[href="#'+anchor+'"]').click();expect(page.locator('#'+anchor)).to_have_attribute('open','');overflow()
   if page.locator('.iv-photo-links a').count():
    link=page.locator('.iv-photo-links a').last;target=link.get_attribute('href');link.click()
    expect(page.locator(target)).to_be_visible();imagecheck(page.locator(target+' img'))
    # Selecting another gallery view must not break a repeat link to the same hash.
    tabs.first.click();link.click();expect(page.locator(target)).to_be_visible()
   if slug=='na-494-yin':
    page.locator('#inscription-passage-1').scroll_into_view_if_needed();page.screenshot(path=f'/tmp/vows-passage-{width}.png')
   if page.locator('#full-inscription').count():
    page.goto(url+slug+'/#full-inscription');expect(page.locator('#full-inscription')).to_have_attribute('open','');page.wait_for_function('Math.abs(document.getElementById("full-inscription").getBoundingClientRect().top)<80');overflow()
    if slug=='met-543-yiyi':page.screenshot(path=f'/tmp/vows-transcription-{width}.png')
   if slug=='faxing-526':
    page.goto(url+slug+'/#photo-1841');expect(page.locator('#photo-1841')).to_be_visible();imagecheck(page.locator('#photo-1841 img'));page.screenshot(path=f'/tmp/vows-inscription-photo-{width}.png')
  page.goto(url+'#north-south');page.wait_for_function('Math.abs(document.getElementById("north-south").getBoundingClientRect().top)<80');overflow()
  for im in page.locator('#north-south .iv-figure img').all():imagecheck(im)
  page.locator('#north-south .iv-comparison').scroll_into_view_if_needed();page.screenshot(path=f'/tmp/vows-comparison-{width}.png')
 # The two views publish identical sets and the same photographs, with no duplicates per item.
 page.goto(url)
 for w in atlas['works']:
  key=w['id'];page.goto(url+'#'+key)
  panel=page.locator('#panel-'+key);expect(panel).to_be_visible()
  assert panel.locator('a[data-photo]').count()==len(w['photos'])
  ins=w['inscription']
  assert panel.locator('.iv-notes blockquote').count()==int(ins['status']=='text' or 'excerpt' in ins)
  if 'excerpt' in ins:expect(panel.locator('.iv-notes blockquote')).to_have_text(ins['excerpt']['text'])
  assert panel.locator('a:text("阅读完整研究")').count()==int(bool(w['reading_url']))
  panel.locator('img').evaluate_all('imgs=>Promise.all(imgs.map(im=>{im.loading="eager";return im.decode()}))')
  overflow()
 for chapter in ['parents','community','buddha-worlds','north-south','journeys']:
  page.goto(url+'#'+chapter);expect(page.locator('#'+chapter)).to_have_attribute('open','')
 page.locator('#parents a.iv-cite').first.click();expect(page.locator('#sources')).to_have_attribute('open','')
 # All fifteen pages and every published artwork / label image decode, including rotated labels.
 page.set_viewport_size({'width':390,'height':844})
 for w in works:
  print('Checking',w['slug'],flush=True);page.goto(url+w['slug']+'/');overflow()
  if len(w['photos'])>1:page.locator('[data-all]').click()
  page.locator('.iv-facts summary').click()
  for im in page.locator('.iv-figure:visible img').all():imagecheck(im)
  for a in page.locator('.iv-facts a[data-photo]').all():lightbox(a)
 page.goto(root);page.locator('a[href="images-and-vows/"]').click();expect(page.locator('h1')).to_have_text('造像与发愿')
 page.goto(root+'chinese-buddhist-art/');page.locator('a.issue-link[href="../images-and-vows/"]').click();expect(page.locator('h1')).to_have_text('造像与发愿')
 page.goto(root+'xuzhou/x24/');page.locator('a[href="../../images-and-vows/faxing-526/"]').click();expect(page.locator('h1')).to_have_text('法兴造释迦三尊像')
 page.locator('.iv-crosslink a').click();assert page.url.endswith('/xuzhou/x24/')
 plain=b.new_page(java_script_enabled=False,viewport={'width':390,'height':844});plain.goto(url+'na-494-yin/');expect(plain.locator('.iv-gallery .iv-figure:visible')).to_have_count(5)
 if plain.locator('#full-inscription').get_attribute('open') is None:plain.locator('#full-inscription summary').click()
 expect(plain.locator('.iv-transcription')).to_be_visible()
 assert not errors,errors;assert not bad,bad;b.close()
server.shutdown()
print('PASS: desktop 1440, mobile 390/320; full photos and aligned captions, every view and label, full inscriptions, galleries, lightbox zoom/Escape/focus, curated grid, anchors, reciprocal navigation and no-JS reading.')
