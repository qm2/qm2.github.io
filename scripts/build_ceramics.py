"""Render the Yuan porcelain catalogue and its two entrances from the same records."""
from html import escape as e
from pathlib import Path
import json

from museum_assets import asset_url
from painting_layout import frame, picture

MUSEUM = Path(__file__).resolve().parents[1] / 'museum-notes'
BASE = MUSEUM / 'yuan-blue-and-white'


def photo(w, p, prefix='images/', eager=False):
    caption = ' · '.join(x for x in (w['title'], w['museum'], p.get('caption') if p is not w else p.get('view'), 'Merton 摄') if x)
    full = e(p.get('original_url') or asset_url(prefix, p['photo']))
    pic = picture({'rotation': 0, **p}, prefix, caption, eager)
    return (f'<a class="photo-open" href="{full}" data-full-src="{full}" data-caption="{e(caption)}" '
            f'aria-label="放大{e(caption)}">{pic}</a>')


def shell(title, body, description, page='catalogue'):
    prefix = '../../' if page == 'pairs' else '../'
    html = frame(title, "<!-- catalogue -->", description=description, sibling=True)
    if page == 'pairs':
        html = html.replace('href="../', 'href="../../').replace('src="../', 'src="../../')
    dest = f'{prefix}yuan-blue-and-white/' if page != 'catalogue' else '#compare'
    text = '元青花' if page != 'catalogue' else '两件并看'
    nav = f'<a href="{prefix}chinese-ceramics/">中国陶瓷</a>' if page != 'parent' else ''
    nav += f'<a href="{dest}">{text}</a>'
    html = html.replace(f'<a href="{prefix}chinese-painting/">中国书画</a>', nav)
    style = f'<link rel="stylesheet" href="{prefix}yuan-blue-and-white/ceramics.css">'
    script = '<script src="ceramics.js" defer></script>' if page == 'catalogue' else ''
    html = html.replace('href="#content"', 'href="#main"').replace('id="content"', 'id="main"')
    return html.replace('</head>', style + script + '</head>').replace('<!-- catalogue -->', body)


def accordion(title, key, body):
    return (f'<details id="{key}"><summary>{title}<span aria-hidden="true"></span></summary>'
            f'{body}</details>')


def card(w, eager):
    key = w['id']
    extra = w.get('extra_photos', [])
    views = [w] + [p for p in extra if p.get('kind') != 'label']
    labels = [p for p in extra if p.get('kind') == 'label']
    gallery = ''
    for i, p in enumerate(views):
        detail = f'<figcaption>{e(p["caption"])}</figcaption>' if i else ''
        gallery += (f'<figure data-view="{e(p.get("view",""))}">'
                    f'{photo(w,p,eager=eager and not i)}{detail}</figure>')
    if len(views) > 1:
        gallery += f'<div class="yc-switch" role="group" aria-label="{e(w["title"])}的不同视角" hidden></div>'
    attrs = [('年代', w['date']), ('材质', w['material']), ('尺寸', w.get('dimensions')), ('编号', w['accession'])]
    facts = ''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k,v in attrs if v)
    paragraphs = ''.join(f'<p>{e(p["text"])}</p>' for p in w['paragraphs'])
    indices = dict.fromkeys([i for p in w['paragraphs'] for i in p['sources']] + w['note_sources'])
    links = [w['sources'][i] for i in indices]
    sources = ''.join(f'<li><a href="{e(url)}" target="_blank" rel="noopener">{e(name)} ↗</a></li>' for name,url in links)
    if sources:
        sources = f'<ul>{sources}</ul>'
    info = (f'<p class="yc-original">{e(w["original_title"])}</p><dl>{facts}</dl>{paragraphs}'
            f'<p class="yc-note">{e(w["note"])}</p>{sources}')
    label = ''
    if labels:
        label = accordion('现场展签', key+'-label', ''.join(photo(w,p) for p in labels))
    size = f'<span>{e(w["size"])}</span>' if w.get('size') else ''
    return f"""<article id="{key}" class="yc-work" aria-labelledby="{key}-title" data-measure="{e(w.get('size') or w['date'])}">
<div class="yc-gallery">{gallery}</div>
<div class="yc-info"><p class="yc-meta">{e(w['museum'])}{size}</p>
<h3 id="{key}-title"><a href="#{key}">{e(w['title'])}</a></h3>
<p class="yc-look">{e(w['observation'])}</p>
{accordion('详细资料',key+'-notes',info)}
{label}</div></article>"""


def section(group, by, first=False, pairs=False):
    keys = group['works']
    if pairs:
        items = ''.join(f'<figure>{photo(by[k],by[k],"../images/")}<figcaption>'
                        f'<a href="../#{k}">{e(by[k]["title"])}</a>'
                        f'<p>{e(by[k]["museum"])} · {e(by[k].get("size") or by[k]["date"])}</p>'
                        f'{"釉色对照" if by[k]["unit"] == "comparison" else ""}</figcaption></figure>' for k in keys)
    else:
        items = '\n'.join(card(by[k], first) for k in keys)
    columns = 3 if len(keys) == 3 else 2
    desc = e(group['intro'])
    if group['id'] == 'comparison':
        desc += ' <a href="https://www.dpm.org.cn/collection/ceramic/227179.html" target="_blank" rel="noopener">故宫 · 青花工艺 ↗</a>'
    return f"""<section class="yc-section" id="{group['id']}" aria-labelledby="{group['id']}-title">
<header><h2 id="{group['id']}-title">{e(group['title'])}<small>{len(keys)} 件</small></h2><p>{desc}</p></header>
<div class="yc-grid yc-cols-{columns}">{items}</div></section>"""


def compare(groups, by):
    panels = []
    for side, default in zip(('左','右'), groups[0]['works'][:2]):
        options = ''
        for g in groups:
            options += f'<optgroup label="{e(g["title"])}">'
            for k in g['works']:
                selected = ' selected' if k == default else ''
                options += f'<option value="{k}"{selected}>{e(by[k]["short"])}</option>'
            options += '</optgroup>'
        panels.append(f'<div><select aria-label="选择{side}侧器物">{options}</select>'
                      '<figure><a class="photo-open"></a><figcaption aria-live="polite"></figcaption></figure></div>')
    return accordion('两件并看', 'compare',
                     f'<div class="yc-pair" hidden>{"".join(panels)}</div>'
                     '<p class="yc-scale">照片各自取景，大小请参照实物尺寸。<a href="compare/">按纹饰与器形看对照组 →</a></p>')


def build():
    data = json.loads((BASE/'data/works.json').read_text())
    by = {w['id']: w for w in data['works']}
    groups = data['sections']
    keys = [k for g in groups for k in g['works']]
    if len(by) != len(data['works']) or sorted(keys) != sorted(by):
        raise ValueError('Each work must have one ID and one position in the catalogue.')
    blue = sum(by[k]['unit']=='blue' for k in keys)
    for w in by.values():
        for p in [w, *w.get('extra_photos',[])]:
            assert p['photo'].startswith('https://images.mertonmuseum.com/') or (BASE/'images'/p['photo']).is_file()
    total = sum(1+len(w.get('extra_photos',[])) for w in by.values())
    counts = f'{blue} 件元青花 · {len(by)-blue} 件釉色对照'
    summary = f'元青花的罐、梅瓶、长颈瓶与大盘。{counts}，现场摄影与馆藏记录。'
    nav = ''.join(f'<a href="#{g["id"]}">{e(g["title"])}</a>' for g in groups)
    blue_sections = ''.join(section(g,by,first=i==0) for i,g in enumerate(groups) if g['id']!='comparison')
    other = section(next(g for g in groups if g['id']=='comparison'),by)
    body = f"""<div class="wrap yc-page">
<nav class="breadcrumbs" aria-label="当前位置"><a href="../">博物馆札记</a><span>/</span><a href="../chinese-ceramics/">中国陶瓷</a><span>/</span><span>元青花</span></nav>
<header class="yc-intro"><div><p class="eyebrow" lang="en">YUAN BLUE AND WHITE</p><h1>元青花</h1></div>
<div><p>{e(data['intro'])}</p><p class="yc-count">{counts}</p></div></header>
<div class="yc-tools"><nav aria-label="按器形浏览">{nav}</nav>{compare(groups,by)}</div>
<div id="blue">{blue_sections}</div>{other}</div>"""
    (BASE/'index.html').write_text(shell('元青花',body,summary))

    # Older bookmarks and browsers without JavaScript retain all six curated comparisons.
    pairs = ''.join(section(g,by,pairs=True) for g in data['pairs'])
    body = ('<div class="wrap yc-page yc-sets"><header><p class="eyebrow">YUAN CERAMICS / SIDE BY SIDE</p>'
            '<h1>并排看器物</h1><p><a href="../">元青花图录</a>　<a href="../#compare">任选两件并看 →</a></p>'
            '<p class="yc-scale">照片各自取景，大小请参照实物尺寸。</p></header>' + pairs + '</div>')
    (BASE/'compare').mkdir(exist_ok=True)
    (BASE/'compare/index.html').write_text(shell('并排看器物 · 元青花',body,summary,'pairs'))

    cover = by[data['cover']]
    def entry(home=False):
        link = 'chinese-ceramics/' if home else '../yuan-blue-and-white/'
        src = asset_url(('' if home else '../')+'yuan-blue-and-white/images/',cover['photo'])
        title = '中国陶瓷' if home else '元青花'
        label = 'CHINESE CERAMICS' if home else 'YUAN BLUE AND WHITE'
        return (f'<a class="issue-link" href="{link}"><img src="{e(src)}" alt="{e(cover["title"])} · {e(cover["museum"])}" '
                f'width="{cover["width"]}" height="{cover["height"]}" loading="lazy"><div>'
                f'<p class="eyebrow">{label}</p><h2>{title}</h2><p>{e(data["intro"])}</p>'
                f'<p class="issue-meta">{counts}<br>罐 / 梅瓶 / 长颈瓶 / 大盘</p>'
                '<span class="text-link">走进这一辑 →</span></div></a>')

    parent = MUSEUM/'chinese-ceramics'
    parent.mkdir(exist_ok=True)
    contents = ('<div class="wrap notebook-index"><p class="eyebrow">MUSEUM NOTES / CHINESE CERAMICS</p>'
                '<h1>中国陶瓷</h1>' + entry() + '</div>')
    (parent/'index.html').write_text(shell('中国陶瓷',contents,summary,'parent'))
    home = MUSEUM/'index.html'
    if home.exists():
        html = home.read_text()
        start,end = '<!-- ceramics-entry -->','<!-- /ceramics-entry -->'
        if start in html:
            assert html.count(start) == html.count(end) == 1
            a,b = html.index(start),html.index(end)+len(end)
        else:
            a = b = html.index('<a class="issue-link" href="chinese-painting/">')
        home.write_text(html[:a]+start+entry(True)+end+html[b:])
    print(f'Built Yuan ceramics: {counts}, {total} photos.')


if __name__ == '__main__':
    build()
