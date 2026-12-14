from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json
D=Path(__file__).resolve().parents[1]/'museum-notes/chola-bronzes/data'
gallery=json.loads((D/'gallery.json').read_text())
media=json.loads((D/'media.json').read_text())
by={w['id']:w for w in json.loads((D/'catalogue.json').read_text())}
O=Path('/tmp/chola-refinement');O.mkdir(exist_ok=True)
url=(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765')+'/museum-notes/chola-bronzes/'
with sync_playwright() as p:
 b=p.chromium.launch()
 for width in [1440,768,390]:
  page=b.new_page(viewport={'width':width,'height':1000});page.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.style.scrollBehavior='auto')")
  page.goto(url,wait_until='networkidle');page.screenshot(path=str(O/f'after-cover-{width}.png'))
  assert page.locator('.cb-portals a').count()==2
  page.locator('.cb-welcome a[href="#collection"]').click()
  units=page.locator('.cb-gallery>.cb-work')
  assert units.count()==len(by) and page.locator('#collection .cb-group').count()==6
  columns={1440:3,768:2,390:1}[width]
  for g in page.locator('.cb-group .cb-gallery').all():
   assert g.locator('.cb-work').evaluate_all("""(cards,n)=>{
    const rows=new Map();
    for(const el of cards){
     const y=el.getBoundingClientRect().top;
     if(!rows.has(y))rows.set(y,[]);
     rows.get(y).push(el.querySelector('.cb-read').getBoundingClientRect().top);
    }
    const groups=Array.from(rows.values());
    const x=cards[0].getBoundingClientRect().left;
    return groups[0].length===n && groups.every(row=>row.length<=n && Math.max(...row)-Math.min(...row)<1)
      && cards.every((el,i)=>i%n!==0 || Math.abs(el.getBoundingClientRect().left-x)<1);
   }""",columns)
  assert units.evaluate_all("""cards=>cards.every(el=>{
   const img=el.querySelector('.cb-portrait img');
   return ['contain','scale-down'].includes(getComputedStyle(img).objectFit) &&
     el.querySelector('.cb-read').pathname.endsWith('/'+el.id+'/');
  })""")
  page.wait_for_function("Math.abs(document.getElementById('collection').getBoundingClientRect().top)<80")
  page.locator('#c37').evaluate('el=>el.scrollIntoView({behavior:"instant"})')
  image=page.locator('#c37 .cb-portrait img')
  image.evaluate('i=>{i.loading="eager";return i.decode()}')
  assert image.bounding_box()['width']<=164
  if columns>1:assert abs(page.locator('#c37 h3').bounding_box()['y']-page.locator('#c38 h3').bounding_box()['y'])<1
  page.screenshot(path=str(O/f'faiths-{width}.png'))
  page.locator('#c37 .cb-portrait a').click();page.locator('#large-photo').evaluate('(i)=>{i.loading="eager";return i.decode()}');assert 'noma_three_buddhas_case.jpg' in page.locator('#large-photo').get_attribute('src');page.keyboard.press('Escape')
  page.goto(url+'#c29-record');page.wait_for_url(url+'c29/#record');page.wait_for_selector('#record[open]')
  page.locator('#record a[data-photo]').first.click()
  page.locator('#large-photo').evaluate('i=>i.decode()');page.keyboard.press('Escape')
  page.goto(url+'#beyond');page.wait_for_url(url+'#c31')
  page.goto(url+'#map');page.wait_for_selector('#cb-map [data-museum=seattle]')
  page.locator('#cb-map [data-museum=seattle]').focus();page.keyboard.press('Enter')
  page.locator('#cb-map-selection a[href="#c25"]').click()
  page.wait_for_url(url+'#c25')
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  for f in gallery['features']:
   slug=f['slug']
   key='c06' if slug=='nataraja' else 'c05'
   count=len(f['works'])+len(f['compare'])
   page.goto(url)
   photo=f.get('cover_photo',by[f['cover']]['photo'])
   variants=media[str(photo)]['variants']
   assert variants[0]['url']==page.locator('.cb-portals a[href$="/'+slug+'/"] img').get_attribute('src')
   page.locator('.cb-portals a[href$="/'+slug+'/"]').click()
   page.wait_for_url(url+slug+'/')
   assert page.locator('#collection .cb-portrait img').first.get_attribute('src')==variants[min(1,len(variants)-1)]['url']
   assert units.count()==count
   for g in page.locator('.cb-gallery').all():
    assert g.evaluate("""(grid,n)=>{
     const cards=[...grid.children], left=grid.getBoundingClientRect().left;
     return getComputedStyle(grid).gridTemplateColumns.split(' ').length===n &&
      cards.every((el,i)=>i%n!==0||Math.abs(el.getBoundingClientRect().left-left)<1)
    }""",columns)
   page.wait_for_selector('[data-map-box]:not([hidden])')
   venues={by[k]['viewing_museum_id'] for k in f['works']}
   assert set(page.locator('[data-stop]').evaluate_all("links=>links.map(a=>a.dataset.stop)"))==venues
   assert page.locator('.cb-sequence a').last.get_attribute('href').endswith('/'+('parvati' if slug=='nataraja' else 'nataraja')+'/')
   clusters=page.locator('#cb-map [data-cluster]:not([data-museum])')
   if clusters.count():
    clusters.first.press('Enter')
    assert page.locator('#cb-map [data-museum]').count()>=2
    page.locator('[data-fit]').click()
   first=page.locator('#cb-map [data-museum]').first
   mid=first.get_attribute('data-museum')
   first.press('Enter')
   assert mid in venues and page.locator('#cb-map-selection a').count()==sum(by[k]['viewing_museum_id']==mid for k in f['works'])
   page.locator('[data-stop=mfah]').click()
   assert page.locator('#cb-map-selection a').get_attribute('href')=='#'+key
   page.locator('#cb-map-selection a').click()
   page.wait_for_url(url+slug+'/#'+key)
   page.locator('main img').evaluate_all('(imgs)=>Promise.all(imgs.map(i=>{i.loading="eager";return i.decode()}))')
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
   page.screenshot(path=str(O/f'{slug}-{width}.png'),full_page=True)
   page.locator('#'+key+' .cb-read').click()
   page.wait_for_url(url+key+'/')
   page.locator('.cb-belongs a').first.click()
   page.wait_for_url(url+slug+'/')
  for key in ['c05','c06','c39']:
   page.goto(url+key+'/')
   page.locator('details').evaluate_all('ds=>ds.forEach(d=>d.open=true)')
   page.locator('main img').evaluate_all('(imgs)=>Promise.all(imgs.map(i=>{i.loading="eager";return i.decode()}))')
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
   for a in page.locator('a[data-photo][href*="houston-2026"]').all():
    href=a.get_attribute('href')
    a.click()
    page.locator('#large-photo').evaluate('(i)=>{i.loading="eager";return i.decode()}')
    assert page.locator('#large-photo').get_attribute('src')==href
    page.keyboard.press('Escape')
  for t in gallery['themes']:
   page.goto(url)
   page.locator('#'+t['id']+' .cb-section-heading>a').click()
   page.wait_for_selector('[data-map-box]:not([hidden])')
   assert page.locator('#cb-theme').input_value()==t['id']
   assert page.locator('[data-record-id]:visible').evaluate_all('a=>a.map(x=>x.id)')==[i['id'] for i in t['items']]
  page.goto(url+'dance/#seven')
  assert page.locator('[data-dance]').evaluate_all('els=>els.map(el=>el.dataset.dance)')==gallery['features'][0]['works']
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  page.locator('[data-dance=c03] th a').click()
  page.wait_for_url(url+'c03/')
  page.goto(url+'dance/#earrings',wait_until='networkidle')
  assert page.locator('.cb-faces img').count()==3
  page.locator('.cb-faces a[data-photo]').first.click()
  page.locator('#large-photo').evaluate('(i)=>{i.loading="eager";return i.decode()}');page.keyboard.press('Escape')
  page.screenshot(path=str(O/f'earrings-{width}.png'))
  for slug,selector in [('c37/','.cb-full'),('guide/#buddhist-port','#buddhist-port'),('atlas/?religion=%E4%BD%9B%E6%95%99#catalogue','#catalogue'),('c38/','.cb-section:has(.cb-grid)'),('guide/#tamil-map','#tamil-map')]:
   page.goto(url+slug,wait_until='networkidle');el=page.locator(selector).first;el.scroll_into_view_if_needed();el.locator('img:visible').evaluate_all('(imgs)=>Promise.all(imgs.map(i=>{i.loading="eager";return i.decode()}))');page.screenshot(path=str(O/f'{slug.split("/")[0]}-{selector.replace("#", "").replace(".", "").replace(":", "_").replace("(", "").replace(")", "")}-{width}.png'))
   assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  for slug in ['saints/','dance/','afterlives/']:
   page.goto(url+slug,wait_until='domcontentloaded');assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1');page.locator('main img').first.evaluate('(i)=>{i.loading="eager";return i.decode()}')
  page.goto(url+'guide/#place-nagapattinam');page.wait_for_function("document.getElementById('place-nagapattinam').open");assert page.locator('#place-nagapattinam a[href$="c37/"]').count()==1
  page.goto(url+'guide/#tamil-map');assert page.locator('.cb-history-map').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1');mark=page.locator('.cb-history-map a[href="#place-thanjavur"]');mark.focus();page.keyboard.press('Enter');page.wait_for_function("document.getElementById('place-thanjavur').open");assert page.url.endswith('#place-thanjavur')
  print('PASS focused refinement',width,flush=True);page.close()
 b.close()
