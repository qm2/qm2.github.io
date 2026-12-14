"""Build one exhibition from the Indian textiles catalogue and reviewed photo sequences."""
from html import escape as e
import json
from pathlib import Path
import re

from museum_assets import responsive_attributes

NOTES = Path(__file__).resolve().parents[1] / 'museum-notes'
PAGE = NOTES / 'indian-textiles'
BASE = 'https://images.mertonmuseum.com/museum-notes/indian-textiles/'
CARD = '(max-width:650px) 93vw, (max-width:1050px) 47vw, (max-width:1340px) 30vw, 395px'
MAIN = '(max-width:760px) 93vw, (max-width:1240px) 51vw, 620px'
WIDE = '(max-width:1340px) 94vw, 1240px'


def url(photo, width):
    return f'{BASE}{photo["file"]}-{width}.webp'


def image(photo, sizes, eager=False):
    variants = [dict(width=w, path=url(photo, w)) for w in photo['widths']]
    attrs = responsive_attributes({'variants': variants}, sizes)
    return (f'<img src="{variants[0]["path"]}"{attrs} width="{photo["width"]}" height="{photo["height"]}" '
            f'alt="{e(photo["alt"])}" loading="{"eager" if eager else "lazy"}" decoding="async">')


def figure(photo, sizes=MAIN, caption=None):
    w, h = photo['width'], photo['height']
    src = url(photo, w)
    text = photo['alt'].partition(' · ')[2] if caption is None else caption
    legend = f'<figcaption>{e(text)}</figcaption>' if text else ''
    return (f'<figure><a class="photo-open" href="{src}" data-full-src="{src}" data-caption="{e(photo["alt"])}">'
            f'<span class="image-box" style="--ratio:{w/h:.8f};--native-width:{w}px">{image(photo, sizes)}</span>'
            f'</a>{legend}</figure>')


def panorama(photo):
    # Only the inline frame is cropped. The viewer copies the original image-box.
    top, bottom = photo.get('displayY', (0, 100))
    assert 0 <= top < bottom <= 100
    ratio = photo['width'] / photo['height'] * 100 / (bottom - top)
    return (f'<div class="panorama" style="--frame-ratio:{ratio:.8f};--shift:-{top}%">'
            f'{figure(photo, WIDE, "")}</div>')


def gallery(photos):
    cols = 2 if len(photos) == 2 else 3 if len(photos) % 3 == 0 else 4
    sizes = f'(max-width:650px) {"93vw" if cols <= 3 else "45vw"}, {1100 // cols}px'
    return f'<div class="plates cols-{cols}">' + ''.join(figure(p, sizes) for p in photos) + '</div>'


def prose(texts):
    return ''.join(f'<p>{e(t)}</p>' for t in texts)


def sources(item):
    links = ''.join(f'<li><a href="{e(link)}" target="_blank" rel="noopener">{e(name)} ↗</a></li>'
                    for name, link in item.get('links', []))
    labels = {p['seq']: p for p in item['labels']}
    evidence = []
    for (heading, _), visit in zip(item.get('sections', []), item.get('rotations', [])):
        record = ' · '.join(filter(None, (visit.get('ordinalAsPrinted'), visit.get('lengthAsPrinted'))))
        caption = f'{heading} · {record} · {visit["credit"]}'
        evidence.append(figure(labels.pop(visit['label']), caption=caption))
    evidence.extend(figure(p) for p in labels.values())
    if not evidence and not links:
        return ''
    heading = '现场展签与资料' if links else '现场展签'
    return (f'<details class="sources"><summary>{heading}</summary>'
            f'<div class="labels">{"".join(evidence)}</div>' + (f'<ul>{links}</ul>' if links else '') + '</details>')


def facts(item):
    fields = [('原题', 'englishTitle'), ('年代', 'date'), ('材质', 'medium'), ('尺寸', 'size'),
              ('销地', 'market'), ('编号', 'accession'), ('来源', 'credit')]
    rows = ''.join(f'<div><dt>{title}</dt><dd>{e(item[key])}</dd></div>' for title, key in fields if item.get(key))
    return f'<dl>{rows}</dl>' + prose([item['datingNote']] if item.get('datingNote') else [])


def feature(item):
    """Research sections may share one plate or have their own sequence of details."""
    photos = {p['seq']: p for p in item['photos']}
    rotations = item.get('rotations')
    sections = item['sections']
    assert sorted(n for _, group in sections for n in group) == sorted(photos)
    if rotations:
        assert len(rotations) == len(sections)
    else:
        assert len(item['paragraphs']) == len(sections)
    out = [f'<p class="lead">{e(item["caption"])}</p>']
    if rotations:
        out.append(prose(item['paragraphs']))
    for index, (title, numbers) in enumerate(sections):
        group = [photos[n] for n in numbers]
        out.append(f'<h4>{e(title)}</h4>')
        if group and group[0]['role'].endswith('overview'):
            out.append(panorama(group.pop(0)))
        elif len(group) == 1:
            out.append(figure(group.pop(), '(max-width:950px) 93vw, 900px', ''))
        out.append(prose(rotations[index]['text'] if rotations else [item['paragraphs'][index]]))
        if group:
            out.append(gallery(group))
    for key, title in [('comparison', '对读'), ('provenance', '藏历')]:
        if item.get(key):
            out.append(f'<h4>{title}</h4><p>{e(item[key])}</p>')
    out.append(facts(item))
    return '<div class="essay">' + '\n'.join(out) + '</div>'


def study(item, works):
    if item.get('sections'):
        content = feature(item)
    else:
        main, *more = item['photos']
        content = (f'<div class="pair">{figure(main)}<div><p class="lead">{e(item["caption"])}</p>'
                   f'{prose(item["paragraphs"])}{facts(item)}</div></div>')
        if len(more) == 1:
            content += f'<div class="companion">{figure(more[0])}</div>'
        elif more:
            content += gallery(more)
    related = ''.join(f'<a href="#{key}">{e(works[key]["title"])} →</a>'
                      for key in item.get('related', []) if key in works)
    if related:
        content += f'<nav class="related" aria-label="参看">参看 {related}</nav>'
    return content + sources(item)


def work(item, works, position, selected):
    slug, title = item['id'], e(item['title'])
    cover = next(p for p in item['photos'] if p['seq'] == item['cover'])
    status = ' data-featured' if slug in selected else ' hidden'
    return f'''<h3 id="{slug}" class="tile" data-position="{position}"{status}>
<button type="button" aria-controls="study-{slug}" aria-expanded="false">
<span class="cover">{image(cover, CARD, slug == selected[0])}</span>
<span class="name">{title}</span><span class="meta">{e(item['date'])} · {e(item['place'])}</span></button></h3>
<section id="study-{slug}" class="study" aria-labelledby="name-{slug}" hidden>
<header><h3 id="name-{slug}">{title}</h3><button type="button" class="fold">收起 ↑</button></header>
{study(item, works)}
<button type="button" class="fold return">收起并回到作品 ↑</button></section>'''


def entrances(data, works):
    first = works[data['featured'][0]]
    cover = next(p for p in first['photos'] if p['seq'] == first['cover'])
    title = e(data['title'] + ' · ' + data['subtitle'])
    entry = (f'<a class="issue-link" href="../indian-textiles/">{image(cover, "(max-width:650px) 92vw, 360px")}'
             f'<div><p class="eyebrow">INDIAN TEXTILES</p><h2>{title}</h2>'
             '<p>从宫廷帷幕上的一袭衣裙，到克什米尔披肩一角的花枝。</p>'
             f'<p class="issue-meta">{e(data["venue"])} · 现场摄影与观看札记</p>'
             '<span class="text-link">进入这一辑 →</span></div></a>')
    direct = f'<p class="featured-note"><a href="indian-textiles/">{title}</a></p>'
    for path, marker, body in [(NOTES / 'south-asian-art/index.html', '<!-- /chola-bronzes -->', entry),
                               (NOTES / 'index.html', '<!-- /chola-bronzes-home -->', direct)]:
        html = re.sub('<!-- indian-textiles -->.*?<!-- /indian-textiles -->', '', path.read_text(), flags=re.S)
        assert html.count(marker) == 1
        if path.parent.name == 'south-asian-art':
            html = html.replace('从佛塔到神庙，走近不同的形象与信仰。', '从佛塔与神庙，到宫廷帷幕与日常衣饰。')
            html = html.replace('从克久拉霍的众神、天女与情侣开始，整理美国博物馆中的南亚艺术。',
                                '从佛教造像、克久拉霍、帕拉与朱罗雕塑到印度织物，重看我在博物馆里遇见的南亚艺术。')
        path.write_text(html.replace(marker, marker + '<!-- indian-textiles -->' + body + '<!-- /indian-textiles -->'))


def build(frame):
    data = json.loads((PAGE / 'data/catalogue.json').read_text())
    works = {i['id']: i for i in data['items'] if i['publish']}
    order = [s for s in data['allOrder'] if s in works]
    selected = [s for s in data['featured'] if s in works]
    assert len(works) == sum(i['publish'] for i in data['items'])
    assert len(order) == len(works) and set(order) == set(works)
    assert selected and len(set(selected)) == len(selected)
    positions = {key: n for n, key in enumerate(order)}
    cards = '\n'.join(work(works[key], works, positions[key], selected)
                      for key in selected + [s for s in order if s not in selected])
    content = f'''<div class="wrap textiles">
<header class="opening"><div><p class="eyebrow" lang="en">INDIAN TEXTILES</p>
<h1>{e(data['title'])}<span>{e(data['subtitle'])}</span></h1></div>
<p class="intro">{e(data['intro'])}</p></header>
<div class="selection"><h2 aria-live="polite">精选 <small>{len(selected)} 件</small></h2>
<button type="button" aria-controls="works">查看全部（{len(order)}） →</button></div>
<div class="object-grid" id="works">{cards}</div></div>'''
    page = frame(data['title'] + ' · ' + data['subtitle'], content, description=data['intro'], sibling=True)
    page = page.replace('<a href="../chinese-painting/">中国书画</a>', '<a href="../south-asian-art/">南亚艺术</a>')
    page = page.replace('打开原始照片', '单独打开大图').replace('摄影 / Merton', '现场摄影与观看札记 / Merton')
    page = page.replace('class="zoom-viewport"', 'class="zoom-viewport" tabindex="0" role="region" aria-label="放大后可平移查看"')
    page = page.replace('</head>', '<link rel="canonical" href="https://qm2.github.io/museum-notes/indian-textiles/">'
                        '<link rel="stylesheet" href="textiles.css?v=2"><script defer src="textiles.js"></script></head>')
    (PAGE / 'index.html').write_text(page)
    entrances(data, works)
    print(f'Indian textiles: {len(selected)} selected / {len(works)} entries.')
