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
