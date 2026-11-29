"""Verify x17's full-frame photographs, Gandharan comparisons and existing viewer."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
origin=(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8774').rstrip('/')
url=origin+'/museum-notes/xuzhou/x17/'
out=Path('/tmp/x17-review');out.mkdir(exist_ok=True)
with sync_playwright() as p:
 browser=p.chromium.launch();errors=[]
 for width in (1440,768,390):
  page=browser.new_page(viewport={'width':width,'height':950})
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.style.scrollBehavior='auto')")
  assert page.goto(url).status==200
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  page.locator('.xz-main-photo img').evaluate('(i)=>i.decode()');page.screenshot(path=str(out/f'opening-{width}.png'))
  page.locator('[data-next]').click();assert page.locator('#photo-1012').is_visible()
  page.locator('[data-prev]').click();assert page.locator('#photo-1011').is_visible()
  page.locator('[data-show-all]').click();assert page.locator('.slide:visible').count()==2
  for sel in ('.xz-main-photo','#photo-1010','#photo-1011','#photo-1012','#met-2003-593-2','#met-48-66ab'):
   fig=page.locator(sel);fig.scroll_into_view_if_needed();img=fig.locator('img');img.evaluate('(i)=>i.decode()')
   ir=img.bounding_box();cr=fig.locator('figcaption').bounding_box()
   assert abs(ir['x']-cr['x'])<2,(width,sel,'caption alignment')
   assert 0<=cr['y']-ir['y']-ir['height']<18,(width,sel,'caption gap')
   assert img.evaluate('(i)=>Math.abs(i.clientWidth/i.clientHeight-i.naturalWidth/i.naturalHeight)<.015')
   fig.locator('a.photo-open').click();page.locator('.zoom-viewport img').evaluate('(i)=>i.decode()')
   assert page.locator('#painting-lightbox').is_visible()
   page.locator('#zoom-toggle').click();assert page.locator('#zoom-toggle').get_attribute('aria-pressed')=='true'
   page.keyboard.press('Escape');assert not page.locator('#painting-lightbox').is_visible()
  page.locator('#gandhara-comparisons').scroll_into_view_if_needed();page.screenshot(path=str(out/f'comparisons-{width}.png'),full_page=True)
  for sel in ('#label details',):
   node=page.locator(sel);node.locator('summary').click();node.locator('img').evaluate('(i)=>i.decode()');node.locator('a.photo-open').click();page.locator('.zoom-viewport img').evaluate('(i)=>i.decode()');page.keyboard.press('Escape');node.locator('summary').click()
  page.goto(url+'#photo-1012');assert page.locator('#photo-1012').is_visible()
  page.goto(url+'#label');assert page.locator('#label details').get_attribute('open') is not None
  page.locator('#references summary').focus();page.keyboard.press('Enter');assert page.locator('#references details').get_attribute('open') is not None
  assert page.locator('main a[href="../x16/"]').count()==1
  assert page.locator('#photo-1010').count()==1
  assert page.locator('.xz-provenance li').count()==7
  assert 'Falk' in page.locator('.xz-note-quote + p').inner_text()
  assert page.locator('a[href="../../images-and-vows/"]').count()==1
  assert page.locator('.xz-study-table tbody tr').count()==4
  assert '28.2 × 9 × 7.4' in page.locator('.xz-facts').inner_text()
  assert '名称与其收藏史有关' in page.locator('.xz-work-heading').inner_text()
  assert page.locator('.xz-work-heading .source a').count()==2
  assert 'Cat.5' in page.locator('#gandhara-comparisons > .source').inner_text()
  assert 'Met 26.123' in page.locator('#portable-buddha').inner_text()
  assert page.locator('#study-notes details').count()==4
  if width<650:
   table_width=page.locator('.xz-study-table').bounding_box()['width']
   assert page.locator('.xz-study-table caption').bounding_box()['width']>=table_width-2
   for heading in page.locator('.xz-study-table tbody th').all():
    assert heading.bounding_box()['width']>=table_width-2
  for detail in page.locator('#study-notes details').all():
   detail.locator('summary').click();assert detail.get_attribute('open') is not None
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  page.locator('#kreitman-history').scroll_into_view_if_needed();page.screenshot(path=str(out/f'eyes-{width}.png'))
  print('PASS',width,'full frames, captions, both gallery slides, five personal photographs/labels and two museum references, zoom, keyboard and anchors',flush=True)
  page.close()
 ctx=browser.new_context(java_script_enabled=False);page=ctx.new_page();page.goto(url);assert page.locator('.slide:visible').count()==2;assert page.locator('.xz-study-images figure').count()==2;ctx.close()
 assert not errors,errors
 browser.close();print('PASS no JavaScript errors; no-JS images and comparisons remain readable.')
