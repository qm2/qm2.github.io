"""Photo-led personal selection; canonical works and photos stay in the parent catalogue."""
from html import escape as e
import hashlib
from museum_assets import asset_url

def build_favorites(base, selection, works, museums, manifest, img, fig, shell):
    selected=selection['main'];hero=works[selection['cover_work_id']]
    assert len({x['work_id'] for x in selected})==len(selected)
    body='<nav class="breadcrumbs"><a href="../../">博物馆札记</a><span>/</span><a href="../">喜马拉雅艺术</a><span>/</span>'+e(selection['title'])+'</nav>'
    poem=selection['epigraph']
    body+='<section class="hb-hero"><div class="hb-hero-copy"><p class="eyebrow">HIMALAYAN BRONZES</p><h1>'+e(selection['title'])+'</h1><p class="hb-subtitle">'+e(selection['title_en'])+'</p><p class="hb-kicker">'+e(selection['subtitle'])+'</p>'
    body+='<figure class="hb-epigraph"><blockquote>'+ '<br>'.join(e(line) for line in poem['lines'])+'</blockquote><figcaption><a href="'+e(poem['source_url'])+'" target="_blank" rel="noopener noreferrer" aria-label="'+e(poem['source_label'])+'">'+e(poem['attribution'])+' ↗</a></figcaption></figure><p class="hb-intro">'+e(selection['intro'])+'</p>'
    body+=f'<nav class="hb-nav" aria-label="本辑导览"><a href="#collection">{len(selected)}件精选</a><a href="../#catalogue">完整喜马拉雅艺术收藏 →</a></nav></div>'
    body+='<div class="hb-cover">'+fig(hero['primary_photo'],'从高处降下的观音 · 1000—1050年｜弗里尔美术馆 · F2001.2a–d','../',True)+'</div></section>'
    def card(item,index):
        w=works[item['work_id']];href='../'+w['work_id']+'/';title=item.get('display_title_zh',w['title_zh']);pid=w['primary_photo'];m=manifest[pid]
        photo=img(pid,w['image_alt_zh'],'../',small=True).replace('(max-width: 650px) 42vw, 330px','(max-width: 650px) calc(100vw - 40px), (max-width: 1050px) 43vw, 370px')
        cap=title+'｜'+w['collection_label']+((' · '+w['accession']) if w.get('accession') else '')
        out=f'<article class="hb-work" id="{w["work_id"]}"><figure><a data-photo href="{asset_url("../",m["original"])}" data-caption="{e(cap)}" aria-label="放大：{e(title)}">'+photo+'</a><figcaption>Merton现场摄影 · 点击放大</figcaption></figure>'
        museum=w['collection_label']
        if w.get('display_museum_id')!=w.get('collection_museum_id'):museum='虚舟收藏 · 在'+museums[w['display_museum_id']]['label_zh']+'亲见'
        elif w.get('accession'):museum+=' · '+w['accession']
        out+=f'<div class="hb-caption-head"><p class="hb-museum">{e(museum)}</p><span class="hb-number">{index:02}</span></div><h3><a href="{href}">{e(title)}</a></h3>'
        out+='<dl class="hb-meta"><dt>年代</dt><dd>'+e(w['date_label'].replace('（现行馆录）',''))+'</dd><dt>地区</dt><dd>'+e(item['region_label'])+'</dd><dt>材料</dt><dd>'+e(w['materials_display'])+'</dd><dt>高度</dt><dd>'+format(w['height_cm'],'g')+'厘米</dd></dl>'
        out+='<p class="hb-look">'+e(item['look'])+'</p><a class="hb-detail-link" href="'+href+'">详细资料 <span aria-hidden="true">→</span></a>'
        return out+'</article>'
    body+='<section class="hb-collection" id="collection"><header class="hb-section-head"><div><p class="eyebrow">SACRED FORMS, SEEN IN PERSON</p><h2>精选造像</h2></div></header><div class="hb-grid">'+''.join(card(x,i+1) for i,x in enumerate(selected))+'</div></section>'
    body+='<section class="hb-complete" id="complete-collection"><a href="../#catalogue">查看完整喜马拉雅艺术收藏 →</a><p class="hb-credit">现场摄影与札记：Merton。作品资料与来源见各单件档案；照片中的陈列大小不表示实物比例。</p></section>'
    html=shell(selection['title'],body,1,hero['primary_photo']).replace('class="ha-page"','class="ha-page hb-page"')
    revision=hashlib.sha256((base/'favorites.css').read_bytes()).hexdigest()[:12]
    html=html.replace('</head>',f'<link rel="stylesheet" href="../favorites.css?v={revision}"><link rel="canonical" href="https://qm2.github.io/museum-notes/himalayan-art/bronzes/"><meta property="og:title" content="{e(selection["title"])} | Merton"></head>')
    html=html.replace('从山口与河谷，到金属、木与色彩：以亲见作品阅读喜马拉雅艺术中的供养、传承与制作。',f'{selection["title"]}：{len(selected)}件亲见的喜马拉雅金铜造像个人精选，以完整现场照片欣赏形体、冠饰与眉眼。')
    html=html.replace('<a href="../#places">地域导览</a><a href="../#catalogue">亲见目录</a>','<a href="#collection">个人精选</a><a href="../#catalogue">完整收藏</a>')
    dest=base/'bronzes';dest.mkdir(exist_ok=True);(dest/'index.html').write_text(html)
    # Both former addresses go directly to the canonical page, retaining deep links.
    for name in ['favorites','bodhisattvas']:
        old=base/name;old.mkdir(exist_ok=True)
        (old/'index.html').write_text('''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>雪域庄严 | Merton</title><meta name="robots" content="noindex,follow"><link rel="canonical" href="https://qm2.github.io/museum-notes/himalayan-art/bronzes/"><script>const target=new URL('../bronzes/',location.href);target.search=location.search;target.hash=['#beyond','#sources'].includes(location.hash)?'#collection':location.hash;location.replace(target.href);</script><noscript><meta http-equiv="refresh" content="0;url=../bronzes/"></noscript></head><body><p>《雪域庄严》已迁至新地址。<a href="../bronzes/">进入喜马拉雅金铜造像个人精选 →</a></p></body></html>''')
