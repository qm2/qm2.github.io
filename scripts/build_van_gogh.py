"""Render the Van Gogh selection, searchable catalogue and viewing index."""
from collections import defaultdict
from html import escape as e
from pathlib import Path
from urllib.parse import urlencode
import json

from build_homer import LIGHTBOX

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'museum-notes/van-gogh'
TITLE = '追寻梵高'
CITIES = {
    'Amsterdam': '阿姆斯特丹', 'Houston': '休斯顿', 'Dallas': '达拉斯',
    'Rotterdam': '鹿特丹', 'The Hague': '海牙', 'Mexico City': '墨西哥城',
    'Paris': '巴黎', 'Rome': '罗马', 'New York': '纽约', 'Kansas City': '堪萨斯城',
    'Cleveland': '克利夫兰', 'Honolulu': '檀香山', 'Washington, DC': '华盛顿',
    'Portland': '波特兰', 'Pittsburgh': '匹兹堡', 'Buffalo': '布法罗',
    'Baltimore': '巴尔的摩', 'St. Louis': '圣路易斯', 'Pasadena': '帕萨迪纳',
}


def load(name):
    return json.loads((BASE / 'data' / f'{name}.json').read_text())


def date(w):
    year, _, month = w['date'].partition('-')
    return year + ' 年' + (' ' + '／'.join(str(int(n)) for n in month.split('/')) + ' 月' if month else '')


def link(url, label):
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(label)} ↗</a>'


def options(rows):
    return ''.join(f'<option value="{e(str(k))}">{e(v)}</option>' for k, v in rows)


def page(name, body, cover, section=''):
    root = '../' if section else ''
    note = root + '../'
    nav = [(note+'european-painting/', '欧洲绘画')]
    if section:
        nav.append((root, '个人精选'))
    if section != 'catalogue':
        nav.append((root+'catalogue/', '完整图录'))
    if section != 'places':
        nav.append((root+'places/', '观看地点'))
    links = ''.join(f'<a href="{u}">{label}</a>' for u, label in nav)
    dest = BASE / section
    dest.mkdir(exist_ok=True)
    (dest / 'index.html').write_text(f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(name)} · 博物馆札记 | Merton</title>
<meta name="description" content="从纽南到奥维尔，重看我在不同城市拍下的梵高。按创作时期、题材或观看地点找画。">
<meta property="og:image" content="{e(cover['variants'][-1]['url'])}">
<link rel="stylesheet" href="{note}museum.css"><link rel="stylesheet" href="{note}caravaggio/caravaggio.css">
<link rel="stylesheet" href="{root}van-gogh.css">
<script src="{root}van-gogh.js" defer></script><script src="{note}caravaggio/caravaggio.js" defer></script></head>
<body class="vg-page" id="top"><a class="skip-link" href="#main">跳至正文</a>
<header class="site-header"><a class="signature" href="{note}">Merton</a><nav aria-label="梵高专题">{links}</nav></header>
<main class="wrap" id="main">{body}</main>
<footer class="site-footer wrap"><a href="{note}european-painting/">← 欧洲绘画</a><span>Merton · 博物馆札记</span><a href="#top">回到顶部 ↑</a></footer>
{LIGHTBOX}</body></html>''')


def refs():
    urls = [
        ('大都会 · 梵高的创作生涯', 'https://www.metmuseum.org/essays/vincent-van-gogh-1853-1890'),
        ('大都会 · 鸢尾与玫瑰', 'https://www.metmuseum.org/exhibitions/listings/2015/van-gogh'),
        ('梵高博物馆 · 盛开的杏花', 'https://www.vangoghmuseum.nl/en/collection/s0176V1962'),
        ('克利夫兰 · 大悬铃木', 'https://www.clevelandart.org/art/1947.209'),
        ('洛杉矶县艺术博物馆 · 塔拉斯孔的驿车', 'https://collections.lacma.org/object/263701'),
        ('梵高书信', 'https://vangoghletters.org/'),
        ('梵高博物馆 · 学术馆藏图录', 'https://catalogues.vangoghmuseum.com/'),
        ('Van Gogh Worldwide', 'https://vangoghworldwide.org/'),
    ]
    links = ''.join(link(u, t) for t, u in urls)
    return f'''<details class="vg-sources" id="sources"><summary>资料与阅读</summary>
<p>作品与展签为 Merton 现场摄影。克利夫兰的三幅现场局部另附馆方完整图，逐图标注出处与许可。收藏与观看地点分别记录。</p>
<div>{links}</div></details>'''


def build():
    works, media, visits, institutions, ed = map(load, ['works', 'media', 'visits', 'institutions', 'editorial'])
    by = {w['id']: w for w in works}
    selected = ed['selection']
    by_work, by_place, by_period = defaultdict(list), defaultdict(dict), defaultdict(list)
    memberships = defaultdict(list)
    for v in visits:
        by_work[v['work_id']].append(v)
        if v['institution_key']:
            by_place[v['institution_key']][v['work_id']] = by[v['work_id']]
    for w in works:
        by_period[w['period']].append(w['id'])
    periods = [p for p in ed['periods'] if by_period[p['id']]]
    topics = ed['topics']
    for t in topics:
        for wid in t['works']:
            memberships[wid].append(t['id'])
    if any(not set(p['works']) <= set(by_period[p['id']]) for p in periods):
        raise ValueError('A period lead must belong to the same period.')
    if (len(by) != len(works) or set(by) != set(by_work) or len(selected) != len(set(selected))
            or not set(selected + list(memberships)) <= set(by)
            or sum(len(by_period[p['id']]) for p in periods) != len(works)):
        raise ValueError('Check work, selection, period and visit IDs.')
    total = len(works)
    personal = sum(m['kind'] == 'personal' for m in media.values())
    cover = media[f'p{by[selected[0]]["source_photo_number"]:03d}']
    early = ed['periods'][0]

    def photo(key, eager=False):
        m = media[key]
        variants = m['variants']
        src = variants[0]['url']
        srcset = ', '.join(f'{v["url"]} {v["width"]}w' for v in variants)
        cap = e(m['caption']+' · '+m['credit'])
        credit = ''
        if m['kind'] == 'supplement':
            credit = f'<figcaption>馆方完整图 · {link(m["source_url"],"Cleveland Museum of Art")} · {link(m["license"],"CC0")}</figcaption>'
        return f'''<figure class="vg-photo"><a href="{e(m['original_url'])}" data-photo="{e(key)}" data-caption="{cap}" aria-label="放大{cap}">
<img src="{e(src)}" srcset="{e(srcset)}" sizes="(max-width:640px) 91vw, (max-width:940px) 45vw, 380px" width="{m['width']}" height="{m['height']}" alt="{cap}" loading="{'eager' if eager else 'lazy'}" decoding="async"></a>{credit}</figure>'''

    def visit(v, pre):
        k = v['institution_key']
        if not k:
            return ''
        suffix = '' if v['status'].startswith('user_confirmed') else '（据展签与照片序列）'
        when = v.get('date') or v.get('date_approx')
        text = f'<a href="{pre}places/#{k}">{e(institutions[k]["name_zh"])}</a>' + suffix
        if when:
            text += ' · ' + e(when)
        if v.get('exhibition'):
            show = link(v['source_url'], v['exhibition']) if v.get('source_url') else e(v['exhibition'])
            text += f'<br>{show} <small>{v["exhibition_start"]} — {v["exhibition_end"]}</small>'
        return f'<div><dt>观看</dt><dd>{text}</dd></div>'

    def card(wid, home=False, visible=True):
        w = by[wid]
        pre = '' if home else '../'
        places = list(dict.fromkeys(v['institution_key'] for v in by_work[wid] if v['institution_key']))
        key = f'p{w["source_photo_number"]:03d}'
        main = photo(key, home and wid == selected[0])
        shape = 'portrait' if media[key]['height'] > media[key]['width'] else 'landscape'
        supp = w.get('supplement_photo')
        medium = w.get('medium') or ''
        medium = {'oil on canvas':'布面油画','oil on fabric':'织物上油画','oil on cotton':'棉布油画'}.get(medium.lower(),medium)
        facts = [('英文题名', w.get('official_title_en') or w['title_en']), ('年代',date(w)), ('收藏',w['collection_zh']),
                 ('馆藏号',w.get('accession')), ('媒介',medium), ('尺寸',w.get('dimensions')),
                 ('目录号',' / '.join(str(w[k]) for k in ['F','JH'] if w.get(k)))]
        rows = ''.join(f'<div><dt>{k}</dt><dd>{e(str(v))}</dd></div>' for k,v in facts if v)
        rows += ''.join(visit(v,pre) for v in by_work[wid])
        source = ''
        if w.get('official_object_url'):
            source = link(w['official_object_url'], '馆方作品档案')
        elif w.get('collection_url'):
            source = link(w['collection_url'], '收藏机构')
        desc = ed['notes'].get(wid)
        note = f'<p>{e(desc)}</p>' if desc else ''
        if wid == 'vg-001':
            note += '<p>借展时的展签记为亨利与罗斯·珀尔曼基金会收藏，长期借存普林斯顿大学美术馆。</p>'
        labels = ''.join(photo(f'p{n:03d}') for n in w['source_label_numbers'])
        details = ''.join(photo(k) for k, item in media.items() if wid in item.get('record_ids',[]) and item['kind']=='personal' and item['role']=='detail' and k!=key)
        caption = ' · 局部' if supp else ''
        title = '详细资料' + ('与展签' if labels else '')
        attrs = ''
        if not home:
            keywords = [w.get(k) for k in ['title_zh','title_en','official_title_en','date','F','JH','accession','collection_zh','collection','collection_city','id']]
            for k in places:
                inst = institutions[k]
                keywords.extend([inst['name_zh'], inst['city'], CITIES.get(inst['city'])])
            search = ' '.join(str(v) for v in keywords if v)
            attrs = (f'data-search="{e(search)}" data-period="{w["period"]}" data-collection="{w["collection_key"]}" '
                     f'data-viewing="{" ".join(places)}" data-topics="{" ".join(memberships[wid])}"')
        stable = f'catalogue/#{wid}' if home else f'#{wid}'
        return f'''<article class="vg-work compare-group" id="{wid}" data-shape="{shape}" {attrs}{'' if visible else ' hidden'}>
{main}<details class="vg-evidence" id="{wid}-notes">
<summary aria-label="{e(w['title_zh'])} · {title}"><span class="vg-title">{e(w['title_zh'])}</span>
<span class="vg-meta">{date(w)} · {e(w['collection_zh'])}{caption}</span></summary>
<div class="vg-info">{note}<dl>{rows}</dl>
<div class="vg-links">{source}<a href="{stable}">作品链接</a></div>
{photo(supp) if supp else ''}{f'<p class="vg-label">作品局部</p>{details}' if details else ''}{f'<p class="vg-label">现场展签</p>{labels}' if labels else ''}</div></details></article>'''

    def masthead(title, kicker, intro, line=''):
        return f'''<header class="vg-head"><div><p class="eyebrow">{kicker}</p><h1>{title}</h1></div>
<div><p>{e(intro)}</p>{line}</div></header>'''

    # One set of cards for the selection, all periods and the eight thematic views.
    count = f'<p class="vg-count"><a href="catalogue/">{total} 件作品</a> · {personal} 张现场照片</p>'
    body = masthead(TITLE, 'VINCENT VAN GOGH / 1880—1890', ed['intro'], count)
    tabs = [f'<a data-set="selection" href="#selection" aria-current="true">个人精选 <small>{len(selected)}</small></a>']
    descriptions = [f'<div id="selection" data-works="{" ".join(selected)}" hidden></div>']
    for p in periods:
        pid = p['id']
        order = list(dict.fromkeys(p['works'] + by_period[pid]))
        label = p.get('tab') or p['name']
        tabs.append(f'<a data-set="period-{pid}" href="catalogue/?period={pid}#period-{pid}">{e(label)}</a>')
        descriptions.append(f'''<div class="vg-description" id="period-{pid}" data-works="{' '.join(order)}" hidden>
<h2>{e(p["name"])} <small>{p["dates"]} · {len(order)} 件</small></h2><p>{e(p["text"])}</p></div>''')
    for t in topics:
        order = t['works']
        extra = ''
        if t['id'] == 'flowers':
            extra = ('<details id="flowers"><summary>画里的颜色变了吗？</summary><p>鸢尾原先更接近紫色，玫瑰也曾泛着粉红。红色颜料渐渐褪去，留下今天的蓝和白。 '
                     + link('https://www.metmuseum.org/exhibitions/listings/2015/van-gogh','大都会展览研究')+' · '
                     + link('https://www.metmuseum.org/art/collection/search/436528','鸢尾')+' · '
                     + link('https://www.metmuseum.org/art/collection/search/436534','玫瑰')+'</p></details>')
        descriptions.append(f'''<div class="vg-description" id="reading-{t["id"]}" data-works="{' '.join(order)}" hidden>
<h2>{e(t["title"])} <small>{len(order)} 件</small></h2><p>{e(t["intro"])}</p>{extra}</div>''')
    body += f'''<div class="vg-tabs" id="years"><nav aria-label="创作时期">{''.join(tabs)}</nav>
<label id="readings" hidden><select aria-label="按题材看画"><option value="">按题材</option>{options(('reading-'+t['id'],t['title']) for t in topics)}</select></label></div>
<div class="vg-context" aria-live="polite">{''.join(descriptions)}</div>
<div class="vg-grid" id="vg-selection">'''
    body += ''.join(card(k, home=True, visible=k in selected) for k in selected + [k for k in by if k not in selected])
    body += f'</div><div class="vg-end"><a href="catalogue/">完整图录 · {total} 件作品 →</a><a href="#years">回到选画 ↑</a></div>'
    if not by_period[early['id']]:
        body += f'<details id="period-1" class="vg-sources"><summary>{early["dates"]} · {early["name"]}</summary><p>{e(early["text"])} {link(early["source"],"生涯背景")}</p></details>'
    page(TITLE, body + refs(), cover)

    # Full archive, available without JavaScript and addressable by existing links.
    body = masthead('完整图录', 'VINCENT VAN GOGH / CATALOGUE', '从题名、年代或馆藏号找画。点开画名，查看作品资料与展签。')
    owners = {w['collection_key'] for w in works}
    def museums(keys):
        return options((k,inst['name_zh']) for k,inst in institutions.items() if k in keys)
    body += f'''<form class="vg-controls" id="vg-filter" role="search" hidden>
<label>找画<input id="vg-search" type="search" placeholder="画名、年份、F 或 JH 编号" autocomplete="off"></label>
<label>时期<select id="vg-period"><option value="">全部时期</option>{options((p['id'],p['name']) for p in periods)}</select></label>
<label>收藏<select id="vg-collection"><option value="">全部收藏</option>{museums(owners)}</select></label>
<button type="button" class="vg-more-filters" aria-controls="vg-optional" aria-expanded="false">更多筛选</button>
<div id="vg-optional" hidden><label>观看地点<select id="vg-viewing"><option value="">全部地点</option>{museums(by_place)}</select></label>
<label>题材<select id="vg-topic"><option value="">全部题材</option>{options((t['id'],t['title']) for t in topics)}</select></label></div>
<button type="reset">清除</button><output id="vg-count">{total} / {total} 件</output></form>
<p id="vg-empty" hidden>没有找到这幅画。试试更短的题名，或清除筛选。</p>'''
    for p in periods:
        pid = p['id']
        body += f'''<section class="vg-catalogue-era" id="period-{pid}" data-era="{pid}">
<h2>{p['name']} <small>{p['dates']}</small></h2><div class="vg-grid">'''
        body += ''.join(card(wid) for wid in by_period[pid])
        body += '</div></section>'
    page('完整图录 · '+TITLE, body+refs(), cover, 'catalogue')

    # A venue can include loans. Count a work once per venue, regardless of repeat visits.
    body = masthead('观看地点', 'VINCENT VAN GOGH / PLACES',
                    '在休斯顿，我看到了来自洛杉矶的画。这里按相遇的地点排列，画名下另记收藏。',
                    f'<p class="vg-count">{len(by_place)} 处观看地点 · 含据展签与照片整理的记录</p>')
    body += '<div class="vg-places">'
    for k, seen in sorted(by_place.items(), key=lambda kv: -len(kv[1])):
        inst = institutions[k]
        confirmed = sum(any(v['institution_key'] == k and v['status'].startswith('user_confirmed')
                            for v in by_work[wid]) for wid in seen)
        status = []
        if confirmed:
            status.append(f'{confirmed} 件有明确观看记录')
        if confirmed < len(seen):
            status.append(f'{len(seen)-confirmed} 件据展签与照片序列整理')
        context = ' · '.join(status)
        if k == 'MFAH':
            context += '。哈默收藏的三幅画与《塔拉斯孔的驿车》均在 2023 年借展，《岩石》为本馆收藏。'
        body += f'''<details class="vg-place" id="{k}"><summary><span>{e(CITIES.get(inst["city"],inst["city"]))}</span>
<strong>{e(inst["name_zh"])}</strong><small>{len(seen)} 件</small></summary>
<div class="vg-place-intro"><p>{context}</p><a href="../catalogue/?{urlencode({'viewing':k})}">在图录里看 →</a></div>
<div class="vg-thumbs">'''
        for wid, w in seen.items():
            key = f'p{w["source_photo_number"]:03d}'
            m = media[key]
            body += f'''<a class="vg-thumb" href="../catalogue/#{wid}"><img src="{e(m['variants'][0]['url'])}" loading="lazy"
width="{m['width']}" height="{m['height']}" alt="{e(m['caption'])}"><strong>{e(w['title_zh'])}</strong>
<small>{date(w)} · {e(w["collection_zh"])}</small></a>'''
        body += '</div></details>'
    page('观看地点 · '+TITLE, body+'</div>'+refs(), cover, 'places')
    print(f'Van Gogh: {total} works, {personal} personal photos, {len(selected)} selected, {len(by_place)} places.')


if __name__ == '__main__':
    build()
