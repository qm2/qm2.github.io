"""Thai Buddhist art. Share the Water Moon cards, map and Khmer bronze records."""
from html import escape as e
from pathlib import Path
import json
import re
from sculpture_cards import render_card, lightbox
from build_water_moon import land_paths, count_text
from build_khmer_art import load as khmer, photos

M = Path(__file__).resolve().parents[1] / 'museum-notes'
BASE = M / 'thai-buddhist-art'
HOST = 'https://images.mertonmuseum.com/museum-notes/thai-buddhist-art/images/'
ESSAY = 'https://www.metmuseum.org/essays/the-mon-dvaravati-tradition-of-early-north-central-thailand'


def records():
    works = json.loads((BASE / 'data/works.json').read_text())
    group = []
    for w in works:
        key = w['id']
        full = HOST + key + '.webp'
        thumb = HOST + key + '-720.webp'
        landscape = w.get('landscape_label', False)
        label = dict(photo=HOST+key+'-label.webp', caption=w['museum']+' · 现场展签',
                     width=1600 if landscape else 1200, height=1200 if landscape else 1600)
        group.append(dict(id='object-'+key, title=w['name'], original_title=w.get('english','Standing Buddha'),
                          museum=w['city'], place=w['museum'], date=w['date'], material=w['material'],
                          accession=w['number'], material_group=w.get('medium','stone'), group='dvaravati',
                          observation=w['note'], story=w['record'], url=w.get('url'),
                          caveat='现存像高 '+w['height'] if w.get('height') else '',
                          photo=thumb, original_url=full, width=1200, height=1600,
                          variants=[dict(path=thumb,width=720),dict(path=full,width=1200)],
                          related_photos=[label], pair='object-'+w['pair'], count=1))
    media = khmer('media.json')
    def image(number):
        item = media[str(number)]
        versions = [dict(path=v['url'],width=v['width']) for v in item['variants']]
        return dict(photo=versions[1]['path'], variants=versions, original_url=versions[-1]['path'],
                    caption=item['caption'], width=item['display_width'],height=item['display_height'])
    shared = {w['id']: w for w in khmer('objects.json')}
    bronzes = []
    for key, note in {
        'M02':'冠中坐着一尊小小的阿弥陀佛。四只手里的持物虽然都已失去，这尊小佛仍点明了观音的身份。大都会现将发现地点记为武里南府的 Plai Bat II，出资铸造它的政权仍不明确。',
        'K01':'同样是四臂，发髻前却换成了一座小塔，点明弥勒的身份。转到背后看，几绺长发越过肩头，一直垂到背上。金贝尔将它列作 Thai (pre-Khmer)。',
        'C04':'两尊都属馆方所说的 Pra Khon Chai 风格。左边残臂菩萨的断口还露出失蜡铸造留下的泥芯。右边是较早的观音。风格相近，两尊的确切出土地点仍须分别考察。'
    }.items():
        w = shared[key]
        images = [image(n) for n in photos(w)+photos(w,'label')]
        bronzes.append(dict(id='object-'+key, title=w['title_zh'],original_title=w['title_en'],
                            museum=w['city_seen'],place=w['museum_seen'], date=w['date_display'],
                            material=w['material'],accession=w['accession'].replace('; ','、'),
                            material_group='bronze',group='bronzes',observation={
                                'M02':'长长的发绺盘上头顶，腰间只有一条极短的腰衣。细看双眼，还能看见镶嵌的痕迹。',
                                'K01':'四臂从肩头向两侧伸出，腰和双腿却收得很细。把目光移到发髻下缘，可以看到一级级叠起的塔身。',
                                'C04':'左边的菩萨双臂已断，右边的观音还保留着屈臂的姿势。两像并肩，较早的一尊在右。'
                            }[key],
                            story=note,caveat='',url='../khmer-art/'+key+'/',source_title='高棉艺术 · 原图录与出处',
                            related_photos=images[1:],count=w['physical_object_count'],**images[0]))
    return group, bronzes


def map_section(works, total, museums):
    coords = {m['properties']['city_zh']:m['geometry']['coordinates']
              for m in khmer('museums.geojson')['features']}
    coords['巴尔的摩'] = (-76.61,39.29)
    shifts = {'纽约':(22,-12),'巴尔的摩':(12,33),'克利夫兰':(-12,-21)}
    land = json.loads((M / 'homer/data/ne_110m_land.geojson').read_text())
    panels = []
    links = []
    for region, name, bounds, width, height in [
        ('north-america','北美大陆',(-130,25,-65,55),780,400),
        ('hawaii','夏威夷',(-161,18,-154,24),300,230)]:
        paths, project = land_paths(land,bounds,width,height)
        markers = []
        for city in museums:
            if (region == 'hawaii') != (city == '檀香山'):
                continue
            items = [o for o in works if o['museum']==city]
            x,y = project(*coords[city])
            dx,dy = shifts.get(city,(17,-14))
            tx,ty = x+dx,y+dy
            align = 'end' if dx<0 else 'start'
            markers.append(f'''<a href="#{items[0]['id']}" aria-label="{city}，{items[0]['place']}"><title>{items[0]['place']}</title>
<line x1="{x:.1f}" y1="{y:.1f}" x2="{tx:.1f}" y2="{ty-5:.1f}"/><circle class="wm-hit" cx="{x:.1f}" cy="{y:.1f}" r="15"/>
<circle class="wm-dot" cx="{x:.1f}" cy="{y:.1f}" r="6"/><text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{align}">{city}</text></a>''')
            for o in items:
                label = city if len(items)==1 else city+' · '+o['accession'].split('、')[0]
                if o['count']>1: label = city+' · 菩萨两尊'
                links.append(f'<a href="#{o["id"]}">{e(label)}</a>')
        panels.append(f'''<figure class="wm-map-panel wm-{region}"><figcaption>{name}</figcaption>
<div class="wm-map-scroll" tabindex="0" role="region" aria-label="{name}观看地图"><svg viewBox="0 0 {width} {height}" role="group" aria-label="{name}观看城市">
<g class="wm-land">{paths}</g><g class="wm-markers">{''.join(markers)}</g></svg></div></figure>''')
    return f'''<section class="wrap wm-section" id="museum-map"><p class="eyebrow">MUSEUMS I VISITED</p>
<h2>{count_text(total)}尊造像，{count_text(len(museums))}家博物馆</h2>
<div class="wm-maps">{''.join(panels)}</div><nav class="wm-museum-nav" aria-label="按观看城市找作品">{''.join(links)}</nav>
<p class="source">底图取自 <a href="https://www.naturalearthdata.com/">Natural Earth</a></p></section>'''


def build():
    core, bronze = records()
    works = core+bronze
    by = {w['id']:w for w in works}
    assert len(by)==len(works)
    museums = {w['museum']:(w['place'],w['museum'],'') for w in works}
    total = sum(w['count'] for w in works)
    count = sum(w['count'] for w in bronze)
    cover = core[0]

    def card(o):
        html = render_card(o, works.index(o), museums=museums)
        if 'pair' in o:
            other = by[o['pair']]
            link = f'<p class="source"><a href="#{other["id"]}">并看{other["museum"]}的{other["title"]} →</a></p>'
            html = html.replace('<div class="notes">','<div class="notes">'+link,1)
        return html.replace('作品札记与资料','作品札记与展签').replace('基本信息据现场展签整理；照片 © Merton。','现场摄影 © Merton')

    page = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>泰国佛教艺术 · 陀罗钵地与东北部早期青铜 | 博物馆札记 · Merton</title>
<meta name="description" content="从陀罗钵地的佛立像到呵叻高原的青铜菩萨。{len(museums)}家博物馆亲见的{total}尊造像，附现场展签与观看地图。">
<link rel="canonical" href="https://qm2.github.io/museum-notes/thai-buddhist-art/">
<meta property="og:image" content="{cover['original_url']}">
<link rel="stylesheet" href="../museum.css"><link rel="stylesheet" href="../sculpture-topics.css">
<link rel="stylesheet" href="../water-moon-guanyin/water-moon.css"><link rel="stylesheet" href="thai.css">
<script defer src="../museum.js"></script></head>
<body id="top" class="wm-page thai"><a class="skip-link" href="#main">跳至正文</a>
<header class="site-header"><a class="signature" href="../">Merton</a><nav aria-label="主导航">
<a href="#collection">陀罗钵地</a><a href="#bronzes">东北部青铜</a><a href="#museum-map">观看地图</a></nav></header>
<main id="main"><nav class="breadcrumbs wrap" aria-label="当前位置"><a href="../">博物馆札记</a><span>/</span><span>泰国佛教艺术</span></nav>
<section class="hero wrap"><div class="hero-copy"><p class="eyebrow">BUDDHIST ART OF THAILAND</p>
<h1 class="topic-long-title">泰国佛教艺术</h1><p class="subtitle">眉弓相接，双目低垂。</p>
<p class="intro">重看立佛，我的目光沿着一袭薄衣往下走。</p>
<p class="intro">胸前几乎不见衣纹。到了肘边、膝下，衣角又从石头里垂了下来。</p>
<nav class="wm-nav" aria-label="本辑导览"><a href="#collection">陀罗钵地</a><a href="#bronzes">东北部早期青铜</a><a href="#museum-map">观看地图</a></nav></div>
<figure class="hero-image"><a class="photo-link" href="{cover['original_url']}" data-caption="{cover['title']} · {cover['place']}">
<img src="{cover['photo']}" srcset="{cover['photo']} 720w, {cover['original_url']} 1200w" sizes="(max-width:650px) 90vw, 430px" width="1200" height="1600" alt="{cover['place']}，{cover['title']}，两眉相接，双肘下各垂一角袈裟。" fetchpriority="high"></a>
<figcaption>{cover['title']} · {cover['date']}<br><span>{cover['place']} · {cover['accession']}</span></figcaption></figure></section>
{map_section(works,total,museums)}
<section class="collection wrap" id="collection"><div class="collection-heading"><div><p class="eyebrow">DVĀRAVATĪ</p>
<h2 id="dvaravati">陀罗钵地</h2></div><p>7至9世纪 · {len(core)}尊</p></div>
<p class="wm-lead">西雅图与堪萨斯城的立佛都已失去双手，巴尔的摩的一尊却还用左手提着衣角。</p>
<div class="object-grid">{''.join(map(card,core))}</div></section>
<section class="collection wrap" id="bronzes"><div class="collection-heading"><div><p class="eyebrow">KHORAT PLATEAU · PRAKHON CHAI</p>
<h2>泰国东北部早期青铜</h2></div><p>7至8世纪 · {count}尊</p></div>
<p class="wm-lead">就在这些石佛雕成的年代，呵叻高原上也有人铸造修长的菩萨。两尊同样伸出四臂，发髻里却藏着不同的标记，一尊是小化佛，一尊是小塔。</p>
<div class="object-grid">{''.join(map(card,bronze))}</div>
<details class="wm-dealer" id="context"><summary><span>两地的佛像，怎样并看？</span><span class="wm-disclosure" aria-hidden="true">＋</span></summary>
<div class="wm-dealer-body"><p>这里的「泰国」取今天的地理范围。陀罗钵地常用来指称以泰国中部为重心的早期文化和造像传统。到了8世纪，东北部的呵叻高原也留下了大乘与密教信仰的踪迹，多臂青铜菩萨便是其中一例。</p>
<p>两地还共享一种很特别的手势。西雅图的立佛双手已失，馆方推测它原来双手都结说法印。大都会指出，Prakhon Chai 一带的佛像也见这一手势。再看这里的四臂观音与弥勒，辨认身份的线索又回到发冠上。</p>
<p>这些菩萨也见于高棉艺术专题。年代相叠，风格各有来路。大都会的观音已有较具体的发现地点，克利夫兰的两尊则依馆方标作同一风格。</p>
<p class="source"><a href="{ESSAY}">大都会 · 孟人和陀罗钵地传统 ↗</a>　<a href="https://www.metmuseum.org/art/collection/search/38165">双手说法印对照 ↗</a></p></div></details></section>
<section class="wrap topic-next"><h2>接着看</h2><a href="../khmer-art/early-bronzes/">从发冠到出土地 · 东北部早期青铜 →</a><a href="../early-buddhist-art/">早期佛教艺术 →</a></section>
</main><footer class="site-footer wrap"><a href="../">← 博物馆札记</a><span>现场摄影 / Merton</span><a href="#top">回到顶部 ↑</a></footer>{lightbox}</body></html>'''
    (BASE / 'index.html').write_text(page+'\n')
    home = M / 'index.html'
    content = re.sub(r'<!-- thai-art -->.*?<!-- /thai-art -->','',home.read_text(),flags=re.S)
    marker = '<!-- /khmer-art -->'
    assert content.count(marker)==1
    entry = f'''<!-- thai-art --><a class="issue-link" href="thai-buddhist-art/"><img src="{cover['photo']}" width="720" height="960" alt="{cover['place']}，{cover['title']}" loading="lazy" style="object-fit:contain"><div><p class="eyebrow">BUDDHIST ART OF THAILAND</p><h2>泰国佛教艺术</h2><p>从陀罗钵地立佛的薄衣，到呵叻高原青铜菩萨发髻里的小塔。</p><p class="issue-meta">{total}尊造像 · {len(museums)}家博物馆<br>陀罗钵地 / 东北部早期青铜</p><span class="text-link">进入专题 →</span></div></a><!-- /thai-art -->'''
    home.write_text(content.replace(marker,marker+entry))
    print(len(works),'records,',total,'sculptures,',len(museums),'museums')


if __name__ == '__main__':
    build()
