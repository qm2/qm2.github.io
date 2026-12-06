from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
origin=(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8774').rstrip('/');url=origin+'/museum-notes/money-trees/'
out=Path('/tmp/money-trees-review');out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch();errors=[]
 for width in (1440,768,390):
  page=b.new_page(viewport={'width':width,'height':950});page.on('pageerror',lambda e:errors.append(str(e)))
  page.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.style.scrollBehavior='auto')")
  assert page.goto(url).status==200
  for img in page.locator('.mt-index img').all():img.evaluate('(i)=>i.decode()')
  page.screenshot(path=str(out/f'opening-{width}.png'))
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  for id in ('san-antonio','portland','princeton','tokyo'):
   section=page.locator('#'+id);section.scroll_into_view_if_needed()
   pid={'san-antonio':'san-antonio-whole','portland':'portland-whole-profile','princeton':'princeton-whole','tokyo':'tokyo-whole'}[id]
   fig=section.locator('#photo-'+pid);img=fig.locator('img');img.evaluate('(i)=>i.decode()');ir=img.bounding_box();cr=fig.locator('figcaption').bounding_box()
   assert abs(ir['x']-cr['x'])<2 and 0<=cr['y']-ir['y']-ir['height']<18
   assert img.evaluate('(i)=>Math.abs(i.clientWidth/i.clientHeight-i.naturalWidth/i.naturalHeight)<.01')
   fig.locator('.photo-open').click();page.locator('.zoom-viewport img').evaluate('(i)=>i.decode()');assert page.locator('#painting-lightbox').is_visible()
   page.locator('#zoom-toggle').click();assert page.locator('#zoom-toggle').get_attribute('aria-pressed')=='true';page.keyboard.press('Escape')
   detail=section.locator('details');detail.locator('summary').focus();page.keyboard.press('Enter');assert detail.get_attribute('open') is not None
   detail.locator('img').evaluate('(i)=>i.decode()');detail.locator('.photo-open').click();page.locator('.zoom-viewport img').evaluate('(i)=>i.decode()');page.locator('#zoom-close').click();detail.locator('summary').click()
  page.goto(url+'#portland')
  pair=page.locator('.mt-pair-images')
  assert page.locator('#portland > header + .mt-portland-pair').count()==1
  figs=pair.locator('figure');assert figs.count()==2
  assert [f.get_attribute('id') for f in figs.all()]==['photo-portland-whole-profile','photo-portland-whole-oblique']
  for img in pair.locator('img').all():img.evaluate('(i)=>i.decode()')
  first,second=[f.bounding_box() for f in figs.all()]
  assert abs(first['width']-second['width'])<2
  if width>650:assert abs(first['y']-second['y'])<2 and second['x']>first['x']+first['width']
  else:assert abs(first['x']-second['x'])<2 and 15<=second['y']-first['y']-first['height']<=28
  for pid in ('portland-whole-profile','portland-whole-oblique','portland-crown-detail'):
   fig=page.locator('#photo-'+pid);img=fig.locator('img');img.evaluate('(i)=>i.decode()')
   assert img.evaluate('(i)=>Math.abs(i.clientWidth/i.clientHeight-i.naturalWidth/i.naturalHeight)<.01')
   original=fig.locator('a').get_attribute('href');fig.locator('a').click()
   page.locator('.zoom-viewport img').evaluate('(i)=>i.decode()')
   assert page.locator('.zoom-viewport img').get_attribute('src')==original
   assert page.locator('#zoom-original').get_attribute('href')==original
   page.locator('#zoom-toggle').click();assert page.locator('#zoom-toggle').get_attribute('aria-pressed')=='true'
   page.keyboard.press('Escape')
  page.evaluate('document.activeElement.blur()');page.locator('#portland').evaluate('(e)=>e.scrollIntoView({block:"start"})');page.screenshot(path=str(out/f'portland-opening-{width}.png'))
  page.locator('#portland').screenshot(path=str(out/f'portland-full-{width}.png'))
  for id in ('san-antonio','portland','princeton','tokyo'):
   page.locator('#compare-left').select_option(id);assert id in page.locator('#compare-pictures figcaption a').first.get_attribute('href')
  page.locator('#compare-left').select_option('princeton');page.locator('#compare-right').select_option('tokyo')
  page.locator('.mt-compare-photo').first.click();assert page.locator('#painting-lightbox').is_visible();page.keyboard.press('Escape')
  page.locator('#compare').scroll_into_view_if_needed();page.screenshot(path=str(out/f'compare-{width}.png'))
  page.locator('#map').scroll_into_view_if_needed();page.screenshot(path=str(out/f'map-{width}.png'))
  assert page.locator('.mt-markers a').count()==4
  page.locator('.mt-markers a[href="#portland"]').click();assert page.url.endswith('#portland')
  page.goto(url+'#label-tokyo');assert page.locator('#label-tokyo').get_attribute('open') is not None
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  page.goto(origin+'/museum-notes/');assert page.locator('a.issue-link[href="money-trees/"]').count()==1
  print('PASS',width,'photos, captions, labels, zoom, comparison controls, map links, deep anchors and homepage',flush=True);page.close()
 ctx=b.new_context(java_script_enabled=False);page=ctx.new_page();page.goto(url);assert page.locator('.mt-work').count()==4;assert page.locator('.mt-markers a').count()==4;page.locator('#label-san-antonio summary').click();assert page.locator('#label-san-antonio img').is_visible();ctx.close()
 assert not errors,errors;b.close();print('PASS no JavaScript errors; no-JS works, map and labels accessible.')
