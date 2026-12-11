"""Render at desktop, tablet and phone widths; inspect photos and deep links."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'museum-notes/white-marble'
works = json.loads((BASE/'data/catalog.json').read_text())
photos = json.loads((BASE/'data/photos.json').read_text())
origin = (sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765').rstrip('/')
url = origin+'/museum-notes/white-marble/'
out = Path('/tmp/white-marble-review')
out.mkdir(exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'])
    errors = []
    for width in (1440, 820, 390):
        page = browser.new_page(viewport={'width': width, 'height': 950}, device_scale_factor=1)
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.style.scrollBehavior='auto')")
        assert page.goto(url).status == 200
        page.locator('.hero-image img').evaluate('(i)=>i.decode()')
        page.screenshot(path=str(out/f'opening-{width}.png'))
        assert page.locator('.object-card').count() == 18
        for w in works:
            card = page.locator('#'+w['slug'])
            card.scroll_into_view_if_needed()
            card.locator(':scope > .photo-link img').evaluate('(i)=>i.decode()')
            details = card.locator('.work-details')
            details.locator(':scope > summary').click()
            assert details.get_attribute('open') is not None
            for fold in details.locator('.marble-research-fold').all():
                if fold.get_attribute('open') is None:
                    fold.locator(':scope > summary').click()
            for img in details.locator('.marble-reading img').all():
                img.scroll_into_view_if_needed()
                img.evaluate('(i)=>i.decode()')
            labels = card.locator('.marble-supplement')
            labels.locator(':scope > summary').click()
            for img in labels.locator('img').all():
                img.scroll_into_view_if_needed()
                img.evaluate('(i)=>i.decode()')
            assert not page.evaluate('document.documentElement.scrollWidth > innerWidth+1')
            labels.locator(':scope > summary').click()
            details.locator(':scope > summary').click()
        page.goto(url+'#cleveland-fang')
        assert page.locator('#cleveland-fang .work-details').get_attribute('open') is not None
        page.locator('#cleveland-fang > .photo-link img').evaluate('(i)=>i.decode()')
        page.screenshot(path=str(out/f'collection-{width}.png'))
        page.locator('#cleveland-fang .marble-reading').nth(1).scroll_into_view_if_needed()
        for img in page.locator('#cleveland-fang .marble-reading').nth(1).locator('img').all():
            img.evaluate('(i)=>i.decode()')
        page.screenshot(path=str(out/f'pedestal-{width}.png'))
        # Related-work navigation preserves an already open neighbour.
        page.locator('#cleveland-fang a[href="#shanxi-foguang"]').click()
        page.wait_for_function("document.querySelector('#shanxi-foguang .work-details').open")
        assert page.locator('#shanxi-foguang .work-details').get_attribute('open') is not None
        assert page.locator('#cleveland-fang .work-details').get_attribute('open') is not None
        page.go_back()
        page.wait_for_url('**/#cleveland-fang')
        assert page.url.endswith('#cleveland-fang')
        # Direct source and label anchors open their ancestors, with upright labels.
        page.goto(url+'#source-freer-double-pensive-tsiang')
        assert page.locator('#freer-double-pensive .work-details').get_attribute('open') is not None
        page.goto(url+'#labels-cleveland-stele')
        assert page.locator('#labels-cleveland-stele').get_attribute('open') is not None
        assert page.locator('#cleveland-stele .work-details').get_attribute('open') is not None
        for pid in ('3971', '3969', '3970'):
            a = page.locator(f'#cleveland-stele a[data-photo="{pid}"]').first
            a.click()
            page.locator('#lightbox-image').evaluate('(i)=>i.decode()')
            assert page.locator('#lightbox').is_visible()
            assert page.locator('#lightbox-image').get_attribute('src') == photos[pid]['full']
            assert page.locator('#original-link').get_attribute('href') == photos[pid]['original']
            if pid == '3971':
                page.screenshot(path=str(out/f'label-lightbox-{width}.png'))
            page.keyboard.press('Escape')
            assert not page.locator('#lightbox').is_visible()
        page.goto(url+'#freer-double-pensive')
        page.locator('#freer-double-pensive .marble-photos').first.scroll_into_view_if_needed()
        for img in page.locator('#freer-double-pensive .marble-photos').first.locator('img').all():
            img.evaluate('(i)=>i.decode()')
        page.screenshot(path=str(out/f'two-sides-{width}.png'))
        summary = page.locator('#freer-double-pensive .work-details > summary')
        summary.focus()
        page.keyboard.press('Enter')
        assert page.locator('#freer-double-pensive .work-details').get_attribute('open') is None
        page.keyboard.press('Enter')
        assert page.locator('#freer-double-pensive .work-details').get_attribute('open') is not None
        assert summary.evaluate('(s)=>getComputedStyle(s).transform') == 'none'
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth+1')
        # Foguang: deep links open both levels; published inscription and references
        # must remain readable without affecting the neighbouring work.
        page.goto(url+'#shanxi-foguang-inscription')
        assert page.locator('#shanxi-foguang .work-details').get_attribute('open') is not None
        inscription = page.locator('#shanxi-foguang-inscription blockquote')
        assert '刘……友……刘二郎' in inscription.inner_text()
        assert inscription.inner_text().endswith('骑都尉刘庭玉母李，刘文贡母赵')
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth+1')
        page.locator('#shanxi-foguang-inscription').screenshot(path=str(out/f'foguang-inscription-{width}.png'))
        page.goto(url+'#shanxi-foguang-liang')
        pair = page.locator('#shanxi-foguang-liang .marble-photos')
        for img in pair.locator('img').all():
            img.scroll_into_view_if_needed()
            img.evaluate('(i)=>i.decode()')
        pair.screenshot(path=str(out/f'foguang-drawing-{width}.png'))
        boxes = [i.bounding_box() for i in pair.locator('figure').all()]
        if width > 1050:
            assert abs(boxes[0]['y'] - boxes[1]['y']) < 2
            assert boxes[1]['x'] > boxes[0]['x']
        else:
            assert boxes[1]['y'] >= boxes[0]['y'] + boxes[0]['height']
        for anchor in ('shanxi-foguang-donors', 'shanxi-foguang-comparison'):
            page.goto(url+'#'+anchor)
            for img in page.locator('#'+anchor+' img').all():
                img.scroll_into_view_if_needed()
                img.evaluate('(i)=>i.decode()')
            page.locator('#'+anchor).screenshot(path=str(out/f'{anchor}-{width}.png'))
        for pid in ('foguang-liang-1944', 'foguang-met-28114-front', 'foguang-met-28114-back'):
            page.locator(f'#shanxi-foguang a[data-photo="{pid}"]').first.click()
            page.locator('#lightbox-image').evaluate('(i)=>i.decode()')
            assert page.locator('#lightbox-image').get_attribute('src') == photos[pid]['full']
            assert page.locator('#original-link').get_attribute('href') == photos[pid]['original']
            page.keyboard.press('Escape')
        page.goto(url+'#shanxi-foguang-siren')
        siren = page.locator('#shanxi-foguang-siren')
        table = siren.locator('table')
        assert table.locator('th[scope="row"]').count() == 4
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth+1')
        for img in siren.locator('img').all():
            img.scroll_into_view_if_needed()
            img.evaluate('(i)=>i.decode()')
        siren.screenshot(path=str(out/f'foguang-siren-{width}.png'))
        page.locator('#shanxi-foguang-siren a[data-photo="foguang-siren-546b"]').click()
        page.locator('#lightbox-image').evaluate('(i)=>i.decode()')
        assert page.locator('#lightbox-image').get_attribute('src') == photos['foguang-siren-546b']['full']
        assert page.locator('#original-link').get_attribute('href') == photos['foguang-siren-546']['original']
        page.keyboard.press('Escape')
        page.goto(url+'#shanxi-foguang-siren-originals')
        originals = page.locator('#shanxi-foguang-siren-originals')
        assert originals.get_attribute('open') is not None
        for pid in ('foguang-siren-546', 'foguang-siren-545', 'foguang-siren-p146'):
            a = originals.locator(f'a[data-photo="{pid}"]')
            a.locator('img').scroll_into_view_if_needed()
            a.locator('img').evaluate('(i)=>i.decode()')
            a.click()
            page.locator('#lightbox-image').evaluate('(i)=>i.decode()')
            assert page.locator('#lightbox-image').get_attribute('src') == photos[pid]['full']
            assert page.locator('#original-link').get_attribute('href') == photos[pid]['original']
            page.keyboard.press('Escape')
        originals.screenshot(path=str(out/f'foguang-originals-{width}.png'))
        page.goto(url+'#shanxi-foguang-dating-records')
        assert page.locator('#shanxi-foguang-dating-records').get_attribute('open') is not None
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth+1')
        page.goto(url+'#source-shanxi-foguang-sf-b60s411')
        assert page.locator('#source-shanxi-foguang-sf-b60s411').is_visible()
        page.goto(url+'#shanxi-foguang-history')
        history = page.locator('#shanxi-foguang-history')
        assert history.get_attribute('open') is not None
        history.locator(':scope > summary').focus()
        page.keyboard.press('Enter')
        assert history.get_attribute('open') is None
        page.keyboard.press('Enter')
        assert history.get_attribute('open') is not None
        page.goto(url+'#source-shanxi-foguang-yang')
        assert page.locator('#shanxi-foguang .marble-sources').get_attribute('open') is not None
        assert page.locator('#source-shanxi-foguang-yang').is_visible()
        page.goto(url+'#labels-shanxi-foguang')
        page.locator('#labels-shanxi-foguang a[data-photo="3995"]').click()
        page.locator('#lightbox-image').evaluate('(i)=>i.decode()')
        assert page.locator('#original-link').get_attribute('href') == photos['3995']['original']
        page.keyboard.press('Escape')
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth+1')
        print(f'PASS {width}px: images, labels, keyboard, independent details, history, deep anchors and lightbox.', flush=True)
        page.close()
    context = browser.new_context(java_script_enabled=False)
    page = context.new_page()
    page.goto(url)
    page.locator('#cleveland-fang .work-details > summary').click()
    assert page.locator('#cleveland-fang .marble-facts').is_visible()
    assert page.locator('#cleveland-fang > .photo-link').get_attribute('href') == photos['3967']['original']
    context.close()
    assert not errors, errors
    browser.close()
    print('PASS no JavaScript errors; native disclosure and original image links also work without JavaScript.')
