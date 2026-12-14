"""Run after build_museum.py, with the local preview origin as an optional argument."""
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'museum-notes/indian-textiles'
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765') + '/museum-notes/'
URL = BASE + 'indian-textiles/'
data = json.loads((ROOT / 'data/catalogue.json').read_text())
public = {w['id']: w for w in data['items'] if w['publish']}
complete = [s for s in data['allOrder'] if s in public]
featured = [s for s in data['featured'] if s in public]
covers = {p['file'] for slug in featured for p in public[slug]['photos'] if p['seq'] == public[slug]['cover']}


def check(page, width):
    def visible():
        return page.locator('.tile:visible').evaluate_all('items => items.map(i => i.id)')

    def fits():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, page.url)

    page.goto(BASE)
    assert page.locator('a[href="indian-textiles/"]').count() == 1
    page.goto(BASE + 'south-asian-art/')
    entry = page.locator('.issue-link[href="../indian-textiles/"]')
    entry.scroll_into_view_if_needed()
    entry.locator('img').evaluate('img => img.decode()')
    entry.click()
    page.wait_for_url(URL)
    assert visible() == featured
    assert not page.locator('.study:visible').count()
    assert page.locator('#works .tile').count() == len(public)
    assert page.evaluate('Array.from(document.querySelectorAll("[id]"),n=>n.id).every((v,i,a)=>a.indexOf(v)===i)')
    assert page.evaluate('Array.from(document.querySelectorAll(".related a")).every(a=>document.getElementById(a.hash.slice(1)))')
    assert page.evaluate('Array.from(document.images).every(i=>i.alt && i.width>=0 && i.hasAttribute("height"))')
    loaded = page.evaluate('performance.getEntriesByType("resource").filter(r=>r.initiatorType==="img").map(r=>r.name)')
    assert all(any('/' + key + '-' in url for key in covers) for url in loaded), loaded
    fits()

    switch = page.locator('.selection button')
    switch.press('Enter')
    assert visible() == complete
    switch.press('Space')
    assert visible() == featured
    scroll = page.locator('#cheriyal-scroll button')
    scroll.press('Enter')
    assert scroll.get_attribute('aria-expanded') == 'true'
    assert page.url == URL + '#cheriyal-scroll'
    img = page.locator('#study-cheriyal-scroll .panorama a').last
    img.click()
    large = page.locator('dialog[open] img')
    large.evaluate('img => img.decode()')
    assert large.get_attribute('src') == img.get_attribute('href')
    assert large.evaluate('i => getComputedStyle(i).transform === "none" && Math.abs(i.width * i.naturalHeight / i.naturalWidth - i.height) < 2')
    page.locator('#zoom-toggle').press('Enter')
    viewport = page.locator('.zoom-viewport')
    viewport.evaluate('el => el.scrollLeft=120')
    assert viewport.evaluate('el=>el.scrollLeft>0')
    page.keyboard.press('Escape')
    assert not page.locator('dialog').is_visible()
    page.locator('#study-cheriyal-scroll .return').click()
    page.wait_for_url(URL)
    assert scroll.evaluate('el=>document.activeElement===el && el.getBoundingClientRect().top < innerHeight')

    page.locator('#maa-dancers button').click()
    link = page.locator('#study-maa-dancers a[href="#maa-leaves"]')
    link.scroll_into_view_if_needed()
    y = page.evaluate('scrollY')
    link.click()
    assert visible() == complete and page.locator('#study-maa-leaves').is_visible()
    page.go_back()
    page.wait_for_function('y=>Math.abs(scrollY-y)<5', arg=y, timeout=3000)
    assert visible() == featured and page.locator('#study-maa-dancers').is_visible()
    page.go_forward()
    assert page.locator('#study-maa-leaves').is_visible()
    for slug in ('kantha-leaves', 'patola'):
        page.goto(URL + '#' + slug)
        assert visible() == (featured if slug in featured else complete)
        assert page.locator('#study-' + slug).is_visible()
    page.locator('#study-patola summary').click()
    for sign in page.locator('#study-patola .labels a').all():
        sign.click()
        large.evaluate('img => img.decode()')
        assert large.evaluate('img=>img.naturalWidth>img.naturalHeight')
        page.locator('#zoom-close').click()
    page.reload()
    assert page.locator('#study-patola').is_visible()
    assert page.locator('#patola').bounding_box()['y'] < 60
    fits()
    page.goto(URL + '?view=all#patola')
    assert visible() == complete and page.locator('#study-patola').is_visible()
    for slug in complete:
        item = public[slug]
        button = page.locator('#' + slug + ' button')
        if button.get_attribute('aria-expanded') != 'true':
            button.click()
        panel = page.locator('#study-' + slug)
        assert panel.is_visible() and page.locator('.study:visible').count() == 1
        date = panel.locator('dt:text-is("年代") + dd')
        assert date.is_visible() and date.inner_text() == item['date'], slug
        if panel.locator('summary').count() and not panel.locator('details[open]').count():
            panel.locator('summary').click()
        files = panel.locator('.photo-open').evaluate_all('links=>links.map(a=>a.href.split("/").pop())')
        photos = {p['seq']: p for p in item['photos']}
        sequence = [n for _, group in item.get('sections', []) for n in group] or list(photos)
        assert sorted(sequence) == sorted(photos)
        shown = [photos[n] for n in sequence] + item['labels']
        assert files == [f'{p["file"]}-{p["width"]}.webp' for p in shown], slug
        for photo in shown:
            if 'displayY' not in photo:
                continue
            top, bottom = photo['displayY']
            image = panel.locator(f'.panorama img[src*="/{photo["file"]}-"]')
            image.evaluate('i => { i.loading="eager"; return i.decode() }')
            frame = image.locator('..').bounding_box()
            rect = image.bounding_box()
            assert abs(frame['width'] - panel.bounding_box()['width']) < 2
            assert abs(frame['y'] - rect['y'] - rect['height'] * top / 100) < 2
            assert abs(frame['height'] - rect['height'] * (bottom - top) / 100) < 2
        if width == 1440:
            panel.locator('img').evaluate_all('imgs=>Promise.all(imgs.map(i=>{i.loading="eager";return i.decode()}))')
        fits()
    print(f'PASS {width}px: both entrances, {len(featured)} selections / {len(complete)} panels, labels, zoom, history and anchors')


if __name__ == '__main__':
    with sync_playwright() as engine:
        browser = engine.chromium.launch()
        errors = []
        for width in (1440, 768, 390):
            page = browser.new_page(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
            page.on('pageerror', lambda err: errors.append(str(err)))
            page.on('response', lambda r: errors.append(str(r.status) + ' ' + r.url)
                    if r.status >= 400 and 'indian-textiles/' in r.url else None)
            check(page, width)
            page.close()
        browser.close()
        assert not errors, errors
