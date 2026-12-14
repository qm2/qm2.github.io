"""Build the Nimrud catalogue, the Ancient West Asia entrance and its homepage link."""
from html import escape as e
import json
from pathlib import Path

from museum_assets import asset_url
from painting_layout import frame, picture

ROOT = Path(__file__).resolve().parents[1]
MUSEUM = ROOT / 'museum-notes'
TOPIC = MUSEUM / 'nimrud-guardians'


def shell(title, body, description, topic=False):
    html = frame(title, body, description=description, sibling=True)
    html = html.replace('<a href="../chinese-painting/">中国书画</a>', '<a href="../ancient-west-asia/">古代西亚</a>')
    if topic:
        html = html.replace('</head>', '<link rel="stylesheet" href="nimrud.css"><script src="nimrud.js" defer></script></head>')
    return html


def fold(title, body, key, css=''):
    return (f'<details class="{css}" id="{key}"><summary>{e(title)}'
            f'<span aria-hidden="true"></span></summary>{body}</details>')


def build():
    data = json.loads((TOPIC / 'data/works.json').read_text())
    works = {w['id']: w for w in data['works']}
    rooms = data['rooms']
    order = [key for room in rooms for key in room['works']]
    if sorted(order) != sorted(works) or len(works) != len(data['works']):
        raise ValueError('Each viewing record needs one unique ID and one display position.')
    counts = f'亲见 {len(works)} 组 · 馆藏 {sum(w["object_count"] for w in works.values())} 件'
    cities = list(dict.fromkeys(works[key]['viewing_city'] for key in order))

    def source(key):
        name, url = data['sources'][key]
        return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(name)} ↗</a>'

    def notes(items):
        keys = dict.fromkeys(k for item in items for k in item['sources'])
        return (''.join(f'<p>{e(item["text"])}</p>' for item in items)
                + ('<p class="source">' + '<br>'.join(map(source, keys)) + '</p>' if keys else ''))

    def photo(w, number, kind, eager=False, link_text=None):
        record = data['photos'][str(number)]
        full = e(record.get('original_url') or asset_url('images/', record['photo']))
        museum = w.get('venue', w['museum'])
        caption = e(f'{w["title"]} · {museum} · {w["accession"]} · {kind}')
        image = picture(record, 'images/', caption, eager)
        if link_text:
            image = e(link_text) + '<span hidden>' + image + '</span>'
        return (f'<a class="photo-open" href="{full}" data-full-src="{full}" data-caption="{caption}" '
                f'aria-label="放大{caption}">{image}</a>')

    def record(w, eager=False):
        key = w['id']
        museum = w.get('venue', w['museum'])
        facts = [('收藏', w['museum']), ('展出', w.get('venue')), ('编号', w['accession']),
                 ('原位', w['original_room'] or '具体房间未详'), ('年代', w['date']),
                 ('材质', w['material']), ('尺寸', w['dimensions'])]
        rows = ''.join(f'<div><dt>{label}</dt><dd>{e(value)}</dd></div>' for label, value in facts if value)
        details = (f'<p class="ng-english" lang="en">{e(w["original_title"])}</p><dl>{rows}</dl>'
                   + notes(w['notes']))
        if w.get('research_notes'):
            details += '<h4>原位与著录</h4>' + notes(w['research_notes'])
        labels = photo(w, w['label'], '现场展签')
        for n in w.get('extra_labels', []):
            labels += '<p>宫殿复原与壁板位置</p>' + photo(w, n, '宫殿复原与壁板位置')
        more = ''.join(photo(w, item['photo'], item['caption']) + f'<p>{e(item["caption"])}</p>'
                       for item in w.get('details', []))
        return f"""<article id="{key}" class="nimrud-work" data-size="{e(w['dimensions'])}" aria-labelledby="{key}-title">
<div class="ng-photo">{photo(w, w['photo'], 'Merton 摄', eager)}</div>
<div class="ng-caption"><p class="ng-place"><span>{e(w['marker'])}</span>{e(museum)}</p>
<h3 id="{key}-title"><a href="#{key}">{e(w['title'])}</a></h3>
<p class="ng-look">{e(w['look'])}</p>
{fold('详细资料', details + more, key+'-notes', 'ng-notes')}
{fold('现场展签', labels, key+'-label', 'ng-label')}</div></article>"""

    def group(room, index):
        diagram = room.get('diagram')
        guide = ''
        if diagram:
            guide = photo(works[diagram['work']], diagram['photo'], diagram['caption'],
                          link_text='看' + diagram['caption'] + ' ↗')
        cards = '\n'.join(record(works[key], index == 0) for key in room['works'])
        return f"""<section class="ng-group" id="{room['id']}" aria-labelledby="{room['id']}-title">
<header><h2 id="{room['id']}-title"><span>{e(room['short'])}</span>{e(room['title'])}</h2>
<p>{e(room['text'])} {guide}</p></header>
<div class="ng-grid">{cards}</div></section>"""

    def compare():
        # Selectors enhance the three short notes. The catalogue itself never depends on JS.
        panels = []
        for side, selected in zip(('左', '右'), data['compare_pair']):
            options = ''.join(f'<option value="{key}"{" selected" if key == selected else ""}>'
                              f'{e(works[key]["viewing_city"])} · {e(works[key]["marker"].split(" · ")[0])}</option>' for key in order)
            panels.append(f'<div><select aria-label="选择{side}侧浮雕">{options}</select>'
                          '<figure><a class="photo-open"></a><figcaption aria-live="polite"></figcaption></figure></div>')
        prompts = ''.join(f'<p><b>{e(title)}</b>{e(text)}</p>' for title, text in data['comparisons'])
        return (f'<div class="ng-compare" hidden>{"".join(panels)}</div>'
                '<noscript><ol>' + ''.join(f'<li><a href="#{key}">{e(works[key]["viewing_city"])} · '
                f'{e(works[key]["title"])}</a>　{e(works[key]["dimensions"])}</li>' for key in order)
                + '</ol></noscript>'
                f'<p class="ng-scale">{e(data["comparison_intro"])}</p>{prompts}')

    jump = ''.join(f'<a href="#{r["id"]}">{e(r["short"])}</a>' for r in rooms)
    by_place = ''.join(f'<a href="#{key}">{e(works[key]["viewing_city"])}</a>' for key in order)
    city_index = fold('观看地', f'<nav aria-label="观看地">{by_place}</nav>', 'cities', 'ng-cities')
    sources = (f'<p>{e(data["record_note"])}{e(data["collection_note"])}</p>'
               + f'<p>{e(data["location_note"]["text"])}</p><ul>'
               + ''.join(f'<li>{source(key)}</li>' for key in data['sources']) + '</ul>')
    history = (notes(data['background']['palace']) + '<h3>圣树与锥形器物</h3>' + notes([data['iconography']])
               + '<h3>发掘与抢救</h3>' + notes(data['background']['excavation']))
    body = f"""<div class="wrap ng-page">
<nav class="breadcrumbs" aria-label="当前位置"><a href="../">博物馆札记</a><span>/</span><a href="../ancient-west-asia/">古代西亚</a><span>/</span><span>尼姆鲁德</span></nav>
<header class="ng-intro"><div><p class="eyebrow" lang="en">NIMRUD / NORTHWEST PALACE</p>
<h1>{e(data['title'])}</h1></div><div><p>{e(data['intro'])}</p>
<p class="ng-meta">{e(data['subtitle'])}　{counts}</p></div></header>
<div id="collection"><nav class="ng-nav" aria-label="专题目录">{jump}<a href="#compare">两组并看</a><a href="#background">宫殿与铭文</a><a href="#sources">来源</a></nav>{city_index}</div>
<div id="rooms">{''.join(group(room, i) for i, room in enumerate(rooms))}</div>
<aside class="ng-reading" aria-label="对照与延伸阅读">
{fold('选两组并看', compare(), 'compare')}
{fold('宫殿与铭文', history, 'background')}
{fold('资料与来源', sources, 'sources')}
</aside></div>"""
    (TOPIC / 'index.html').write_text(shell(data['title'], body, data['intro'], True))

    cover = works[data['cover']]
    pic = data['photos'][str(cover['photo'])]
    def entry(home=False):
        href = 'ancient-west-asia/' if home else '../nimrud-guardians/'
        image = asset_url(('' if home else '../') + 'nimrud-guardians/images/', pic['photo'])
        title = '古代西亚' if home else data['title']
        note = (e(data['title']) + ' · ' if home else '') + counts
        return (f'<a class="issue-link" href="{href}"><img src="{e(image)}" alt="{e(cover["title"])}，{e(cover["museum"])}" '
                f'width="{pic["width"]}" height="{pic["height"]}" loading="lazy"><div>'
                f'<p class="eyebrow">ANCIENT WEST ASIA / MESOPOTAMIA</p><h2>{e(title)}</h2>'
                f'<p>{e(data["intro"])}</p><p class="issue-meta">{note}<br>{e(" / ".join(cities))}</p>'
                '<span class="text-link">走进这一辑 →</span></div></a>')

    parent = MUSEUM / 'ancient-west-asia'
    parent.mkdir(exist_ok=True)
    contents = ('<div class="wrap notebook-index"><p class="eyebrow">ANCIENT WEST ASIA</p>'
                '<h1>古代西亚</h1><p class="index-intro">两河文明</p>' + entry() + '</div>')
    (parent / 'index.html').write_text(shell('古代西亚／两河文明', contents, data['intro']))

    # A topic-only rebuild must preserve the position of all existing homepage entries.
    home = MUSEUM / 'index.html'
    html = home.read_text()
    start, end = '<!-- nimrud-entry -->', '<!-- /nimrud-entry -->'
    if start in html:
        assert html.count(start) == html.count(end) == 1
        a, b = html.index(start), html.index(end) + len(end)
    else:
        a = b = html.index('</section>\n<section class="future-collections"')
    home.write_text(html[:a] + start + entry(True) + end + html[b:])
    print(f'Built Nimrud: {counts}, {len(data["photos"])} photographs.')


if __name__ == '__main__':
    build()
