"""Curated selections and the single, grouped on-site catalogue."""
from html import escape as e

SHELVES = [('northwest','斯瓦特、吉尔吉特与克什米尔'),
           ('nepal','尼泊尔与加德满都山谷'), ('west','古格与西喜马拉雅'),
           ('tibet','西藏中部、东部及其他藏传造像'), ('court','宫廷与汉藏交流'),
           ('painting','唐卡与织绣'), ('ritual','佛龛、法器与供养')]
LABELS = dict(mixed='三类合看', sculpture='造像', painting='唐卡与织绣', ritual='佛龛、法器与供养')
SHORT = dict(w1546='克什米尔佛立像',w1587='观音立像',w1705='五方佛之一',w1677='古格观音',
             w1536='喜金刚与无我佛母',w1550='金刚持与无我佛母',w1554='象牙苦修佛龛',w1556='象牙魔军扰佛龛',
             w1484='仪式法冠',w1683='持世佛母',w1700='释迦牟尼立像',w1574a='帕木竹巴肖像',
             w1664='毗卢遮那旅行佛龛',w4656='无我佛母二十三尊曼荼罗')
def category(w):
    return w['shelf'] if w['shelf'] in ('painting','ritual') else 'sculpture'

def opening(by, works, selections, introduction, places, img):
    poem=introduction['epigraph']
    body='<nav class="breadcrumbs"><a href="../">博物馆札记</a><span>/</span><span>喜马拉雅艺术</span></nav>'
    body+='<section class="ha-front"><div><p class="eyebrow">HIMALAYAN ART</p><h1>喜马拉雅艺术</h1>'
    body+='<p class="ha-verse">'+'<br>'.join(map(e,poem['lines']))+'</p><small><a href="'+e(poem['source_url'])+'" title="'+e(poem['credit'])+'">'+e(poem['credit'].replace('《六世达赖情歌六十六首》其一节选',''))+'</a></small></div>'
    body+='<a class="ha-lead-photo" href="w1677/">'+img('h1677','古格观音 · 从高处降下的观音',high=True)+'<span>古格观音 ↗</span></a>'
    body+='<nav aria-label="本辑导航"><a href="#catalogue">亲见图录 ↓</a><a href="#places">地图与检索</a><a href="#chapters">细读</a><a href="#preface">缘起</a></nav></section>'
    body+='<section class="ha-picks" id="highlights"><div class="ha-pick-head"><h2>个人精选</h2><nav aria-label="按类别看精选">'
    for mode,label in LABELS.items():
        body+=f'<a href="#pick-{mode}" data-select="{mode}">{label}<small>{len(selections[mode])}</small></a>'
    body+='</nav></div>'
    for mode,label in LABELS.items():
        seq=selections[mode]
        assert len(set(seq))==len(seq)
        assert all(k in by and (mode=='mixed' or category(by[k])==mode) for k in seq)
        body+=f'<section class="ha-pick-set" id="pick-{mode}" aria-label="{label}精选"><div class="ha-pick-grid">'
        for k in seq:
            w=by[k]; title=SHORT.get(k,w['title_zh'])
            if mode=='mixed' and k=='w4656':title='无我佛母曼荼罗'
            location=w.get('pick_region') or w.get('region_display') or places[w['region_ids'][0]]['label_zh']
            body+=f'<article data-choice="{k}"><a href="{k}/">'+img(w['primary_photo'],w['image_alt_zh'],small=True)+f'<h3>{e(title)}</h3></a>'
            date=w['date_label'].split('（')[0]
            if w['shelf']=='court' and '时期，' in date:
                date=date.split('时期，',1)[1]
            body+=f'<p>{e(location)} · {e(date)}</p>'
            if mode!='mixed':
                body+=f'<p>{e(w.get("pick_credit") or w["museum_label"])}</p>'
                if w.get("pick_note"):body+=f'<p class="ha-detail-hint">{e(w["pick_note"])}</p>'
            body+='</article>'
        count=sum(mode=='mixed' or category(w)==mode for w in works)
        target=dict(mixed='catalogue',sculpture='statues',painting='painting',ritual='ritual')[mode]
        body+=f'</div><p class="ha-pick-next"><a href="#{target}">查看{"全部" if mode=="mixed" else label}图录 · {count} →</a></p></section>'
    return body+'</section>'

def sub(w):
    k=w['work_id']
    if w['shelf']=='ritual':
        if k in 'w1554 w1556 w1577 w1583 w1664 w1689 w4535 sama-17 sama-24 sama-25'.split():return 0
        if k in 'w1504 w1534 w1574b w1585 w1660 w1685 w1687 sama-14 sama-20 sama-23'.split():return 1
        return 2
    if w['shelf']=='tibet':
        if k in 'w1558 w1490 w1492a w1492b w1496 w1498 w1500 w1587 w1589 w1597 w1613 w1633 w1681 w1705 w1711 w1721 sama-16 sama-21 w4548 w4600'.split():return 0
        if k in 'w1574a w1607 w1609 w1611 sama-09 sama-19 sama-22 w4526 w4529 w4546 w4643'.split():return 2
        return 1
    return 0

def catalogue(works, selections, img, collection):
    count=len(works)
    body=f'<section id="catalogue"><h2>亲见图录 <small>{count}</small></h2><details id="ha-catalogue" open><summary>按类别与地域浏览</summary>'
    body+='<div class="ha-tools" hidden><input id="ha-quick" type="search" aria-label="在图录中查找" placeholder="题名、馆名、馆藏号"><button data-reset>清除筛选</button><a href="#places">地图与更多筛选 →</a></div>'
    body+='<p id="ha-hitcount" role="status" hidden></p>'
    body+='<div class="ha-browse"><section id="statues"><h3>造像 <small>'+str(sum(category(w)=='sculpture' for w in works))+'</small></h3>'
    labels={'tibet':['佛与菩萨','本尊与护法','上师与成就者'],'ritual':['佛龛、佛坛与嘎乌','佛塔、经板与建筑构件','仪式与供养']}
    for key,label in SHELVES:
        group=[w for w in works if w['shelf']==key]
        if key=='painting':body+='</section><section class="ha-other">'
        body+=f'<details id="{key}" class="ha-shelf"><summary>{label} <small>{len(group)}</small></summary>'
        favorites=selections[category(group[0])]
        for index,section in enumerate(labels.get(key,[''])):
            members=[w for w in group if sub(w)==index]
            body+='<div class="ha-subset">'+(f'<h4>{section}</h4>' if section else '')+'<div class="ha-catalogue-grid">'
            def order(w):
                k=w['work_id']
                return (favorites.index(k) if k in favorites else 99, bool(w.get('has_shared_frame')),w.get('date_start') or 2100)
            for w in sorted(members,key=order):
                k=w['work_id']
                body+=f'<article class="ha-record" id="{k}" data-work="{k}"><a href="{k}/">'+img(w['primary_photo'],w['image_alt_zh'],small=True)
                body+=f'<h3>{e(w["title_zh"])}</h3></a><p class="ha-note">{e(w["date_label"])}<br>{e(collection(w))}</p><button class="ha-map-work" data-focus="{k}" hidden>在地图中看</button></article>'
            body+='</div></div>'
        body+='</details>'
    body+='</section></div><p id="ha-empty" hidden>没有符合条件的记录。<button data-reset>清除筛选</button></p></details>'
    return body+'<p class="ha-pala"><a href="../pala-stone/">东印度 · 帕拉造像</a>　<a href="../pala-stone/#bronzes">帕拉青铜 →</a></p></section>'

def legacy(base):
    page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>喜马拉雅艺术 · 造像精选</title><link rel="canonical" href="https://qm2.github.io/museum-notes/himalayan-art/#pick-sculpture">
<script>location.replace("../"+(/^#w[0-9]+[ab]?$/.test(location.hash)?location.hash:"#pick-sculpture"))</script>
<noscript><meta http-equiv="refresh" content="0;url=../#pick-sculpture"></noscript>
<a href="../#pick-sculpture">查看喜马拉雅艺术 · 造像精选 →</a></html>'''
    (base/'bronzes/index.html').write_text(page)
