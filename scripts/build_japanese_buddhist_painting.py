"""Generate the Japanese Buddhist painting catalogue and its two entrances."""
from html import escape as esc
from pathlib import Path
import json
import re
from build_water_moon import land_paths
from build_homer import LIGHTBOX

ROOT = Path(__file__).resolve().parents[1] / 'museum-notes'
SLUG = 'japanese-buddhist-painting'
BASE = ROOT / SLUG
IMAGES = f'https://images.mertonmuseum.com/museum-notes/{SLUG}/images/'
TITLE = '日本佛画与写经'


def picture(p, small=False, eager=False):
    n, w, h, caption = p
    url = IMAGES + str(n)
    src = url + ('-720' if small else '') + '.webp'
    priority = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{src}" alt="{esc(caption)}" width="{w}" height="{h}" {priority} decoding="async">'


def photo(p, small=False, eager=False):
    url = f'{IMAGES}{p[0]}.webp'
    return f'<a class="photo-link" href="{url}" data-photo data-caption="{esc(p[3])}">{picture(p, small, eager)}</a>'


def gallery(rows):
    return '<div class="sc-detail-gallery">' + ''.join(
        f'<figure>{photo(p)}<figcaption>{esc(p[3])}</figcaption></figure>' for p in rows) + '</div>'


def card(work, pics, museum, index, featured, wide):
    key = work['key']
    tag = '精选 · ' if featured else ''
    mark = ' wide' if wide else ''
    refs = ''.join(f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(title)} ↗</a>'
                   for title, url in work['refs'])
    labels = [p for p in pics if '展签' in p[3]]
    extra = [p for p in pics[1:] if p not in labels]
    assert labels and len(labels) + len(extra) + 1 == len(pics)
    # A list inside a note groups existing detail photographs at that point in the text.
    remaining = {p[0]: p for p in extra}
    parts = []
    for title, *paragraphs in work['notes']:
        parts.append(f'<h4>{esc(title)}</h4>')
        for block in paragraphs:
            if isinstance(block, list):
                parts.append(gallery([remaining.pop(number) for number in block]))
            else:
                parts.append(f'<p>{esc(block)}</p>')
    notes = ''.join(parts)
    return f'''<article id="{key}" class="object-card compare-group{mark}">
{photo(pics[0], True)}
<div class="object-body">
<div class="object-topline"><a class="permalink" href="#{key}" aria-label="定位到{work['name']}">{index:02}</a><span>{tag}{work['date']}</span></div>
<h3>{esc(work['name'])}</h3><p class="museum-name">{museum}</p>
<p class="observation">{esc(work['lead'])}</p>
<details class="record"><summary><span>详细资料</span><span class="fold">收起资料</span></summary>
<div class="notes"><dl><div><dt>原题</dt><dd lang="ja">{esc(work['orig'])}</dd></div>
<div><dt>材质</dt><dd>{work['medium']}</dd></div><div><dt>编号</dt><dd>{work['no']}</dd></div></dl>
{gallery(remaining.values()) if remaining else ''}{notes}
<details class="labels"><summary>现场展签 · {len(labels)}</summary>{gallery(labels)}</details>
<div class="refs">{refs}</div><a class="return" href="#{key}">回到作品 ↑</a></div>
</details></div></article>'''


def atlas(museums, ordered):
    geo = json.loads((ROOT / 'homer/data/ne_110m_land.geojson').read_text())
    land, point = land_paths(geo, (-128, 24, -65, 51), 780, 420)
    markers, rows = [], []
    for code, (name, city, lon, lat, dx, dy) in museums.items():
        x, y = point(lon, lat)
        align = 'start' if dx > 0 else 'end'
        works = [w for w in ordered if w['museum'] == code]
        markers.append(f'''<a href="#visit-{code}" aria-label="{name}"><line x1="{x:.1f}" y1="{y:.1f}" x2="{x+dx:.1f}" y2="{y+dy-5:.1f}"/>
<circle class="wm-hit" cx="{x:.1f}" cy="{y:.1f}" r="15"/><circle class="wm-dot" cx="{x:.1f}" cy="{y:.1f}" r="5"/>
<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{align}">{city}</text></a>''')
        links = ''.join(f'<a href="#{w["key"]}">{w["name"]}</a>' for w in works)
        rows.append(f'<div id="visit-{code}"><h3>{city} · {name}</h3>{links}</div>')
    return f'''<section class="wrap wm-section" id="museum-map"><p class="eyebrow">MUSEUMS I VISITED</p><h2>观看地图</h2>
<div class="visits"><div class="wm-map-panel"><div class="wm-map-scroll" role="region" tabindex="0" aria-label="北美观看地图">
<svg viewBox="0 0 780 420" role="group" aria-label="观看城市"><g class="wm-land">{land}</g><g class="wm-markers">{''.join(markers)}</g></svg></div></div>
<div class="visit-list">{''.join(rows)}</div></div></section>'''


def entrances(cover, count, photos):
    parent = ROOT/'japanese-art/index.html'
    page = parent.read_text()
    page = re.sub(r'<!-- japanese-painting -->.*?<!-- /japanese-painting -->', '', page, flags=re.S)
    page = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="日本艺术亲见札记，禅宗书画、佛教木雕、佛画与写经。">', page, count=1)
    entry = f'''<!-- japanese-painting --><a class="issue-link" href="../{SLUG}/">{picture(cover, True)}<div><h2>{TITLE}</h2><p>从奈良写经到镰仓来迎图</p><p>{count} 组作品 · {photos} 张现场照片</p><span class="text-link">进入这一辑 →</span></div></a><!-- /japanese-painting -->'''
    parent.write_text(page.replace('</main>', entry+'</main>'))
    home = ROOT/'index.html'
    page = re.sub(r'<!-- japanese-painting-home -->.*?<!-- /japanese-painting-home -->', '', home.read_text(), flags=re.S)
    anchor = '<!-- /japanese-wood-home -->'
    assert anchor in page
    page = page.replace('从禅宗书画到日本佛教木雕，在纸墨、木胎与金彩之间观看。','从奈良写经、镰仓佛画与木雕，到禅僧笔下的字与画。')
    page = page.replace('禅宗书画 · 东瀛佛影</p>', '禅宗书画 · 东瀛佛影 · 佛画与写经</p>')
    entry = f'<!-- japanese-painting-home --><p class="featured-note"><a href="{SLUG}/">{TITLE}</a></p><!-- /japanese-painting-home -->'
    home.write_text(page.replace(anchor, anchor+entry))


def build():
    data = json.loads((BASE/'data/works.json').read_text())
    pics = json.loads((BASE/'data/photos.json').read_text())
    works = {w['key']:w for w in data['works']}
    features, groups, museums = (data[k] for k in ('features','groups','museums'))
    keys = [key for *_, ids in groups for key in ids]
    assert len(keys) == len(works) == len(data['works']) and set(keys) == set(works) == set(pics)
    total = sum(len(v) for v in pics.values())
    assert total == len({p[0] for rows in pics.values() for p in rows})
    objects = sum(w.get('count',1) for w in works.values())
    cover = pics[features[0]][0]
    links = ''.join(f'<a href="#{gid}">{title}</a>' for gid,title,_,_ in groups)
    picks = ''.join(f'<a href="#{k}">{picture(pics[k][0], True)}<span>{works[k]["name"]}</span></a>' for k in features)
    sections = []
    for gid, title, en, ids in groups:
        cards = ''.join(card(works[k],pics[k],museums[works[k]['museum']][0],keys.index(k)+1,
                             k in features, len(ids)%2 and k==ids[-1]) for k in ids)
        sections.append(f'<section class="wrap collection" id="{gid}"><p class="eyebrow">{en.upper()}</p><h2>{title}</h2><div class="object-grid">{cards}</div></section>')
    html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE} · 博物馆札记 | Merton</title>
<meta name="description" content="从东大寺二月堂烧经、二十五菩萨来迎图到熊野曼荼罗，重看五家博物馆的日本佛画、写经与缘起绘卷。">
<link rel="canonical" href="https://qm2.github.io/museum-notes/{SLUG}/">
<link rel="stylesheet" href="../museum.css"><link rel="stylesheet" href="../caravaggio/caravaggio.css">
<link rel="stylesheet" href="../water-moon-guanyin/water-moon.css"><link rel="stylesheet" href="painting.css">
<script src="../caravaggio/caravaggio.js" defer></script><script src="painting.js" defer></script></head>
<body class="wm-page jp-page" id="top"><a class="skip-link" href="#main">跳至正文</a>
<header class="site-header"><a class="signature" href="../">Merton</a><nav aria-label="主导航"><a href="../japanese-art/">日本艺术</a><a href="../japanese-zen/">禅宗书画</a><a href="../japanese-buddhist-sculpture/">东瀛佛影</a></nav></header>
<main id="main"><nav class="breadcrumbs wrap" aria-label="当前位置"><a href="../">博物馆札记</a><span>/</span><a href="../japanese-art/">日本艺术</a><span>/</span><span>{TITLE}</span></nav>
<section class="hero wrap"><div class="hero-copy"><p class="eyebrow">JAPANESE BUDDHIST PAINTINGS &amp; SUTRAS</p>
<h1>{TITLE}</h1><p class="subtitle">云上有乐声，水火之间有一条白道。</p>
<p class="intro">重看金贝尔的两幅画，我的目光从鼓和琴弦移到观音手中。她捧着一座小小的莲台，台上还空着。</p>
<nav class="wm-nav" aria-label="本辑导览"><a href="#selection">五件精选</a>{links}<a href="#museum-map">观看地图</a></nav>
<p class="edition">{len(keys)} 组 · {objects} 件作品与文献　 /　 {total} 张现场照片　 /　 {len(museums)} 家博物馆</p></div>
<figure class="hero-image">{photo(cover, eager=True)}<figcaption><a href="#raigo">二十五菩萨来迎图</a> · 约1300年<br><span>金贝尔美术馆 · {works['raigo']['no']}</span></figcaption></figure></section>
<section class="wm-section wrap" id="selection"><p class="eyebrow">SELECTED WORKS</p><h2>五件精选</h2>
<nav class="picks" aria-label="精选作品">{picks}</nav></section>
{''.join(sections)}
{atlas(museums,[works[k] for k in keys])}
<nav class="wrap wm-nav more" aria-label="相关专题"><a href="../japanese-buddhist-sculpture/">东瀛佛影 · 日本佛教木雕 →</a><a href="../japanese-zen/">日本禅宗书画 →</a><a href="../ten-kings/">高丽十王图 →</a></nav>
</main><footer class="site-footer wrap"><a href="../japanese-art/">← 日本艺术</a><span>现场摄影与札记 / Merton</span><a href="#top">回到顶部 ↑</a></footer>
{LIGHTBOX}</body></html>'''
    (BASE/'index.html').write_text(html)
    entrances(cover,len(keys),total)
    print(f'{TITLE} · {len(keys)} groups, {objects} works, {total} photographs')


if __name__ == '__main__':
    build()
