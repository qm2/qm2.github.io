from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
O=Path('/tmp/chola-refinement');O.mkdir(exist_ok=True)
url=(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765')+'/museum-notes/chola-bronzes/'
with sync_playwright() as p:
 b=p.chromium.launch()
 for width in [1440,768,390]:
  page=b.new_page(viewport={'width':width,'height':1000});page.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.style.scrollBehavior='auto')")
  page.goto(url,wait_until='networkidle');page.screenshot(path=str(O/f'after-cover-{width}.png'))
  page.locator('.cb-hero a[href="#collection"]').click()
  units=page.locator('.cb-gallery>.cb-work')
  assert units.count()==38 and not page.locator('.cb-work-details[open]').count()
  columns={1440:3,768:2,390:1}[width]
  assert page.locator('.cb-gallery').evaluate('g=>getComputedStyle(g).gridTemplateColumns.split(" ").length')==columns
  assert units.evaluate_all("""cards=>cards.every(el=>{
   const img=el.querySelector('.cb-portrait img');
   return ['contain','scale-down'].includes(getComputedStyle(img).objectFit) &&
     el.querySelector('.cb-work-details .cb-facts') && el.querySelector('.cb-work-details .cb-prose section') &&
     el.querySelector('.cb-notes img') && el.querySelector('.cb-work-end a').pathname.endsWith('/'+el.id+'/');
  })""")
  assert units.evaluate_all("""(cards,n)=>cards.every((el,i)=>{
   const top=a=>a.querySelector('summary').getBoundingClientRect().top;
   return Math.abs(top(el)-top(cards[i-i%n]))<1;
  })""",columns)
  page.wait_for_function("Math.abs(document.getElementById('collection').getBoundingClientRect().top)<80")
  page.locator('#c37').evaluate('el=>el.scrollIntoView({behavior:"instant"})')
  image=page.locator('#c37 .cb-portrait img')
  image.evaluate('i=>{i.loading="eager";return i.decode()}')
  assert image.bounding_box()['width']<=164
  if columns>1:assert abs(page.locator('#c37 h3').bounding_box()['y']-page.locator('#c31 h3').bounding_box()['y'])<1
  page.screenshot(path=str(O/f'faiths-{width}.png'))
  page.locator('#c37 .cb-portrait a').click();page.locator('#large-photo').evaluate('(i)=>i.decode()');assert 'noma_three_buddhas_case.jpg' in page.locator('#large-photo').get_attribute('src');page.keyboard.press('Escape')
  for key in ['c20','c27']:
   page.locator('#'+key+' .cb-work-details>summary').focus()
   page.keyboard.press('Enter')
  assert page.locator('.cb-work-details[open]').count()==2
  page.locator('#c20 .cb-prose .cb-figure a').click()
  page.locator('#large-photo').evaluate('i=>i.decode()')
  assert '3387' in page.locator('#large-photo').get_attribute('src')
  page.keyboard.press('Escape')
  page.locator('#c20 [data-collapse]').click()
  assert page.locator('#c27 .cb-work-details[open]').count()==1 and not page.locator('#c20 .cb-work-details[open]').count()
  page.locator('#c20 .permalink').click();page.wait_for_selector('#c20 .cb-work-details[open]')
  page.locator('#c20 .cb-related a').first.click();page.wait_for_selector('#c14 .cb-work-details[open]')
  page.go_back();page.wait_for_url(url+'#c20')
  page.goto(url+'#c29-record');page.wait_for_selector('#c29-record[open]')
  assert page.locator('#c29 .cb-work-details[open]').count()==1
  page.locator('#c29-record a[data-photo]').first.click()
  page.locator('#large-photo').evaluate('i=>i.decode()');page.keyboard.press('Escape')
  page.goto(url+'#beyond');page.wait_for_selector('#c31 .cb-work-details[open]')
  page.goto(url+'#map');page.wait_for_selector('#cb-map [data-museum=seattle]')
  page.locator('#cb-map [data-museum=seattle]').focus();page.keyboard.press('Enter')
  page.locator('#cb-map-selection a[href="#c25"]').click()
  page.wait_for_selector('#c25 .cb-work-details[open]')
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  for slug,selector in [('c37/','.cb-full'),('guide/#buddhist-port','#buddhist-port'),('atlas/?religion=%E4%BD%9B%E6%95%99#catalogue','#catalogue'),('c38/','.cb-section:has(.cb-grid)'),('guide/#tamil-map','#tamil-map')]:
   page.goto(url+slug,wait_until='networkidle');el=page.locator(selector).first;el.scroll_into_view_if_needed();el.locator('img:visible').evaluate_all('(imgs)=>Promise.all(imgs.map(i=>{i.loading="eager";return i.decode()}))');page.screenshot(path=str(O/f'{slug.split("/")[0]}-{selector.replace("#", "").replace(".", "").replace(":", "_").replace("(", "").replace(")", "")}-{width}.png'))
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  for slug in ['saints/','dance/','afterlives/']:
   page.goto(url+slug,wait_until='domcontentloaded');assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1');page.locator('main img').first.evaluate('(i)=>i.decode()')
  page.goto(url+'guide/#place-nagapattinam');page.wait_for_function("document.getElementById('place-nagapattinam').open");assert page.locator('#place-nagapattinam a[href$="c37/"]').count()==1
  page.goto(url+'guide/#tamil-map');assert page.locator('.cb-history-map').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1');mark=page.locator('.cb-history-map a[href="#place-thanjavur"]');mark.focus();page.keyboard.press('Enter');page.wait_for_function("document.getElementById('place-thanjavur').open");assert page.url.endswith('#place-thanjavur')
  print('PASS focused refinement',width,flush=True);page.close()
 b.close()
