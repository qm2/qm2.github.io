"""Actual browser acceptance at desktop/tablet/mobile widths, including map and shared viewer."""
from pathlib import Path
import sys,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];B=ROOT/'museum-notes/pala-stone';BASE=(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8774')+'/museum-notes/pala-stone/'
OUT=Path('/tmp/pala-refine/acceptance');OUT.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True);errors=[]
 for width in [1440,768,390]:
  page=browser.new_page(viewport={'width':width,'height':950});page.on('pageerror',lambda error:errors.append(str(error)))
  page.add_init_script("document.addEventListener('DOMContentLoaded',()=>{document.documentElement.style.scrollBehavior='auto'})")
  # The photo-led homepage keeps the complete research in native, independent disclosures.
  page.goto(BASE)
  assert page.locator('.ps-work').evaluate_all('(els)=>els.slice(0,6).map(e=>e.id)')==['w1510','w1698','w1579','w1649','w1488','w1662']
  assert page.locator('article.ps-work .ps-work-details').count()==30 and page.locator('.ps-work-details[open]').count()==0
  assert page.locator('#bronzes article.ps-work').count()==5 and page.locator('#before-pala .ps-work-details').count()==1
  assert page.locator('#buddhist .ps-work').count()==15 and page.locator('#hindu .ps-work').count()==8
  page.locator('.ps-index a[href="#hindu"]').click()
  assert page.url==BASE+'#hindu'
  page.locator('#hindu a[href="#buddhist"]').click()
  assert page.url==BASE+'#buddhist'
  page.goto(BASE+'#p3288-record')
  page.wait_for_function("location.pathname.endsWith('/p3288/') && location.hash==='#record'")
  page.wait_for_function("document.getElementById('record').open")
  page.goto(BASE)
  for wid in ['w1510','w1698']:
   page.locator(f'#{wid} .ps-work-photo img').evaluate('(i)=>i.decode()')
  a=page.locator('#w1510 .ps-work-photo').bounding_box();b=page.locator('#w1698 .ps-work-photo').bounding_box()
  if width>650:assert abs(a['y']-b['y'])<1 and abs(a['width']-b['width'])<1
  else:assert b['y']>a['y'] and abs(a['x']-b['x'])<1
  page.locator('#w1510').scroll_into_view_if_needed();page.screenshot(path=str(OUT/f'gallery-{width}.png'))
  page.locator('#w1510-details>summary').focus();page.keyboard.press('Enter')
  page.locator('#w1698-details>summary').click();assert page.locator('.ps-work-details[open]').count()==2
  assert page.locator('#w1510-details>summary').evaluate('(el)=>getComputedStyle(el).transform')=='none'
  page.locator('#w1510-details>summary').evaluate('(el)=>el.scrollIntoView({block:"start"})');page.screenshot(path=str(OUT/f'gallery-research-{width}.png'))
  page.locator('#w1698 .ps-detail a[data-photo]').first.click();page.locator('#large-photo').evaluate('(i)=>i.decode()');assert '局部' in page.locator('#lightbox-caption').inner_text();page.keyboard.press('Escape')
  page.locator('#w1698-record>summary').click();page.locator('#w1698-record a[data-photo]').click();page.locator('#large-photo').evaluate('(i)=>i.decode()');assert '3301' in page.locator('#large-photo').get_attribute('src');page.keyboard.press('Escape')
  page.goto(BASE+'#w1510-provenance');page.wait_for_function("document.getElementById('w1510-provenance').open&&document.getElementById('w1510-details').open");assert page.locator('#w1510-provenance li').count()==10
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  page.goto(BASE+'#w1510');page.wait_for_function("document.getElementById('w1510-details').open")
  page.locator('#w1510 .ps-close-reading').click();assert not page.locator('#w1510-details').evaluate('(el)=>el.open')
  page.locator('#w1510 .ps-work-topline a').click();page.wait_for_function("document.getElementById('w1510-details').open")
  page.goto(BASE+'#compassion');page.wait_for_function("document.getElementById('w1698-details').open")
  page.goto(BASE+'#map');page.wait_for_selector('[data-map-box]:not([hidden])')
  page.locator('[data-viewing-museum=met]').click();assert page.locator('#ps-map-selection .ps-card').count()==4
  page.locator('#ps-map-selection a[href="#w1510"]').click();page.wait_for_function("document.getElementById('w1510-details').open")
  assert page.url==BASE+'#w1510';page.go_back();assert page.url==BASE+'#map'
  page.goto(BASE.replace('pala-stone/','south-asian-art/'))
  for path in ['early-buddhist-art', 'khajuraho', 'pala-stone', 'chola-bronzes', 'indian-textiles']:
   assert page.locator(f'.notebook-index > .issue-link:is([href="../{path}/"], :has(a[href="../{path}/"]))').count()==1
  for selector in ['', ' > img', ' > div']:
   boxes=[el.bounding_box() for el in page.locator('.notebook-index > .issue-link'+selector).all()]
   assert max(v['x'] for v in boxes)-min(v['x'] for v in boxes)<1
   assert max(v['width'] for v in boxes)-min(v['width'] for v in boxes)<1
  routes=['','atlas/','compare/','guide/','journeys/','w1698/','w1510/','w1508/','stories/','p3280/','p3308/','p3294/']
  if width==1440:routes=[str(f.parent.relative_to(B))+'/' for f in B.rglob('index.html')];routes=[''if s=='./'else s for s in routes]
  for slug in routes:
   r=page.goto(BASE+slug,wait_until='domcontentloaded');assert r.status==200,(slug,r.status)
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1'),(width,slug)
   if page.locator('main img').count():
    im=page.locator('main img').first;im.scroll_into_view_if_needed();im.evaluate("(i)=>{i.loading='eager';return i.decode()}");assert im.evaluate('(i)=>i.naturalWidth>0')
   if slug in ['','p3280/','p3308/']:
    page.screenshot(path=str(OUT/f'{slug.strip("/") or "home"}-{width}.png'))
  page.goto(BASE+'p3308/');page.locator('a[data-photo]').first.click();assert page.locator('#art-lightbox').is_visible();page.locator('#large-photo').evaluate('(i)=>i.decode()');page.locator('#zoom-toggle').click();assert page.locator('#zoom-toggle').get_attribute('aria-pressed')=='true';page.locator('#zoom-toggle').click();page.locator('#photo-next').click();assert '局部' in page.locator('#lightbox-caption').inner_text();page.keyboard.press('Escape');assert not page.locator('#art-lightbox').is_visible()
  page.locator('#record summary').click();page.locator('#record a[data-photo]').click();page.locator('#large-photo').evaluate('(i)=>i.decode()');page.keyboard.press('Escape')
  page.goto(BASE+'atlas/');page.wait_for_selector('[data-map-box]:not([hidden])');assert page.locator('[data-record-id]:visible').count()==30
  # An atlas link opens its matching bronze without a separate reading page.
  page.locator('[data-record-id="w4591"] a.ps-card').click()
  page.wait_for_selector('#w4591-details[open] .ps-facts')
  assert page.url==BASE+'#w4591' and 'Sadhurakshita' in page.locator('#w4591-details').inner_text()
  page.locator('#w4591 .ps-bronze-views a[data-photo]').last.click()
  page.locator('#large-photo').evaluate('(i)=>i.decode()')
  assert 'h4593' in page.locator('#large-photo').get_attribute('src')
  page.keyboard.press('Escape')
  page.locator('#w4591 .ps-close-reading').click()
  for wid in ['w1522','w1524','w1581','w1709','w4591','before-pala']:
   article=page.locator('#'+wid)
   article.locator('.ps-work-details>summary').click()
   assert article.locator('.ps-facts').is_visible() and page.url==BASE+'#w4591'
   article.locator('.ps-close-reading').click()
  page.goto(BASE+'atlas/');page.wait_for_selector('[data-map-box]:not([hidden])')
  page.locator('#ps-search').fill('25.263');page.wait_for_function("document.querySelector('#ps-result-count').textContent.startsWith('当前1件')");assert page.locator('[data-record-id]:visible').count()==1
  page.locator('button[type=reset]').click();page.wait_for_function("document.querySelector('#ps-result-count').textContent.startsWith('当前30件')")
  page.locator('#ps-museum').select_option('mfah');assert page.locator('[data-record-id]:visible').count()==5
  page.locator('#ps-religion').select_option('印度教');assert page.locator('[data-record-id]:visible').count()==1
  page.go_back();assert page.locator('[data-record-id]:visible').count()==5;assert page.locator('#ps-religion').input_value()==''
  page.reload();page.wait_for_selector('[data-map-box]:not([hidden])');assert page.locator('#ps-museum').input_value()=='mfah'
  page.locator('button[type=reset]').click();page.wait_for_function("document.querySelector('#ps-result-count').textContent.startsWith('当前30件')")
  page.locator('#ps-sort').select_option('date');assert page.locator('[data-record-id]').first.get_attribute('data-record-id')=='p3276'
  page.locator('[data-map=hawaii]').click();assert page.locator('#ps-map [role=button]').count()==1;page.locator('#ps-map [role=button]').focus();page.keyboard.press('Enter');assert page.locator('#ps-museum').input_value()=='honolulu';assert page.locator('[data-record-id]:visible').count()==1
  page.locator('button[type=reset]').click();page.wait_for_function("document.querySelector('#ps-result-count').textContent.startsWith('当前30件')")
  page.locator('[data-map=mainland]').click();page.locator('[data-map-box]').scroll_into_view_if_needed();page.screenshot(path=str(OUT/f'map-{width}.png'))
  # A grouped marker can be expanded by keyboard to resolve nearby museums.
  clusters=page.locator('#ps-map [data-cluster]:not([data-museum])')
  if clusters.count():clusters.first.focus();page.keyboard.press('Enter');assert page.locator('#ps-map [data-museum]').count()>=1
  page.goto(BASE+'sources/#O3308');page.wait_for_function("document.getElementById('O3308').open");assert page.locator('#O3308').is_visible()
  page.goto(BASE+'p3294/');im=page.locator('.ps-full img');im.evaluate("(i)=>{i.loading='eager';return i.decode()}");box=im.bounding_box();cap=page.locator('.ps-full figcaption').bounding_box();assert abs(box['x']-cap['x'])<2 and abs(box['width']-cap['width'])<2;assert 0<=cap['y']-(box['y']+box['height'])<20
  page.goto(BASE+'guide/#place-nalanda');page.wait_for_function("document.getElementById('place-nalanda').open")
  page.locator('.ps-history-map a').first.focus();page.keyboard.press('Enter');page.wait_for_function("document.querySelector('.ps-place').open")
  page.locator('[data-time="印度教"]').click();assert 0<page.locator('[data-time-work]:visible').count()<31
  assert 'faith=' in page.url;page.reload();assert page.locator('[data-time="印度教"]').get_attribute('aria-pressed')=='true'
  page.locator('[data-time="佛教"]').click();page.go_back();assert page.locator('[data-time="印度教"]').get_attribute('aria-pressed')=='true'
  page.locator('[data-time=""]').click();assert page.locator('[data-time-work]:visible').count()==31
  page.goto(BASE+'guide/')
  track=page.locator('.ps-timeline')
  page.emulate_media(reduced_motion='reduce')
  page.evaluate("window.scrollTo(0,document.getElementById('ps-time-track').getBoundingClientRect().top+scrollY+350)")
  page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
  nav=page.locator('.ps-time-navigation');assert abs(nav.bounding_box()['y'])<2
  y=page.evaluate('scrollY');button=page.locator('#ps-time-next').bounding_box();page.mouse.click(button['x']+button['width']/2,button['y']+button['height']/2)
  page.wait_for_function("document.getElementById('ps-time-track').scrollLeft>0")
  assert abs(page.evaluate('scrollY')-y)<2
  page.locator('#ps-time-period').evaluate('(el)=>el.focus({preventScroll:true})');page.keyboard.press('End');page.keyboard.press('Enter')
  page.wait_for_function("document.getElementById('ps-time-next').disabled")
  assert abs(page.evaluate('scrollY')-y)<2
  page.screenshot(path=str(OUT/f'timeline-sticky-{width}.png'))
  page.locator('#ps-time-period').select_option('0')
  page.wait_for_function("document.getElementById('ps-time-prev').disabled")
  page.locator('#ps-time-next').focus();page.keyboard.press('Enter')
  page.wait_for_function("document.getElementById('ps-time-track').scrollLeft>0")
  page.locator('#ps-time-prev').click();page.wait_for_function("document.getElementById('ps-time-prev').disabled")
  track.evaluate('(el)=>el.scrollLeft=el.scrollWidth');assert track.evaluate('(el)=>el.scrollLeft>0')
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  page.goto(BASE+'w1698/');page.locator('.ps-detail a[data-photo]').first.click();page.locator('#large-photo').evaluate('(i)=>i.decode()');assert '局部' in page.locator('#lightbox-caption').inner_text();page.keyboard.press('Escape')
  page.locator('.ps-detail figcaption a').first.click();page.locator('#large-photo').evaluate('(i)=>i.decode()');assert 'originals/' in page.locator('#large-photo').get_attribute('src');page.keyboard.press('Escape')
  page.goto(BASE+'w1510/#boston');page.locator('.ps-research-comparison').scroll_into_view_if_needed()
  for im in page.locator('.ps-research-comparison img').all():im.evaluate("(i)=>{i.loading='eager';return i.decode()}")
  for f in page.locator('.ps-research-comparison figure').all():
   box,cap=f.evaluate("el=>['img','figcaption'].map(sel=>el.querySelector(sel).getBoundingClientRect().toJSON())")
   assert abs(box['x']-cap['x'])<2 and abs(box['width']-cap['width'])<2
   assert 0<=cap['y']-box['y']-box['height']<20
  page.screenshot(path=str(OUT/f'w1510-history-{width}.png'))
  page.locator('.ps-historical a[data-photo]').click();page.locator('#large-photo').evaluate('(i)=>i.decode()')
  assert '1922' in page.locator('#lightbox-caption').inner_text() and '非本站现场摄影' in page.locator('#lightbox-caption').inner_text()
  page.locator('#zoom-toggle').click();assert page.locator('#zoom-toggle').get_attribute('aria-pressed')=='true';page.keyboard.press('Escape')
  page.goto(BASE+'w1510/#provenance');page.wait_for_function("document.getElementById('provenance').open")
  assert page.locator('#provenance li').count()==10
  page.locator('#record summary').click();assert '原馆藏号' in page.locator('#record').inner_text() and '147.4' in page.locator('#record').inner_text()
  page.goto(BASE+'w1510/');page.locator('.ps-full img').evaluate('(i)=>i.decode()');page.screenshot(path=str(OUT/f'w1510-opening-{width}.png'))
  page.locator('.ps-detail-row').scroll_into_view_if_needed();page.locator('.ps-detail img').evaluate('(i)=>i.decode()');page.screenshot(path=str(OUT/f'w1510-detail-{width}.png'))
  page.goto(BASE+'compare/#lokanatha');assert page.locator('#lokanatha .ps-figure').count()==2
  page.goto(BASE+'atlas/');page.locator('#ps-search').fill('22.381');page.wait_for_function("document.querySelector('#ps-result-count').textContent.startsWith('当前1件')");assert page.locator('[data-record-id]:visible').get_attribute('data-record-id')=='w1510'
  print('PASS',width,'layouts, map/cluster, filter/back/reload, sort, original/label lightbox, captions and sources',flush=True);page.close()
 ctx=browser.new_context(java_script_enabled=False,viewport={'width':390,'height':844});page=ctx.new_page();page.goto(BASE);assert page.locator('article.ps-work').count()==30;page.locator('#w1510-details>summary').click();assert page.locator('#w1510-details').evaluate('(el)=>el.open');assert page.locator('#w1510 .ps-prose').first.is_visible();page.goto(BASE+'atlas/');assert page.locator('[data-record-id]').count()==30;assert page.locator('.ps-museum-buttons a').count()==12;ctx.close()
 page=browser.new_page();page.route('**/ne_110m_land.geojson',lambda route:route.abort());page.goto(BASE+'atlas/');page.wait_for_selector('#ps-filters:not([hidden])');assert page.locator('[data-record-id]').count()==30;assert page.locator('.ps-museum-buttons a').count()==12;page.close()
 assert not errors,errors;browser.close();print('PASS fallback without JS/basemap; no browser exceptions.')
