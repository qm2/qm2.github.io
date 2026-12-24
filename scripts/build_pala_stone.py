"""Pala stone notebook. Shared works resolve from Himalayan authority; own photographs with explicitly credited public-domain historical comparisons."""
from pathlib import Path
from html import escape as e
from urllib.parse import urljoin
import json,re,hashlib
from build_homer import LIGHTBOX
from bronze_study import study_assets, study_views, study_text
from pala_context import context
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'museum-notes/pala-stone'
URL='/museum-notes/pala-stone/'
TITLE='帕拉造像'
GROUPS={'core':'帕拉时期核心','related':'相关作品','earlier':'前史比较'}

def load(name):return json.loads((BASE/'data'/f'{name}.json').read_text())
def resolve():
    authority={w['work_id']:w for w in json.loads((ROOT/'museum-notes/himalayan-art/data/works.json').read_text())}
    result=[]
    for row in load('catalogue'):
        w=dict(row)
        if w.get('canonical_ref'):
            c=authority[w['canonical_ref']['work_id']]
            w.update(title=w.get('short_title') or c['title_zh'],title_en=c['title_en'],date=c['date_label'],medium=c['materials_display'],collection=c['collection_label'],viewing_museum_id=c['display_museum_id'],accession=c.get('accession'),dimensions=c.get('dimensions_display'),former_accession=c.get('former_accession'),canonical_url='/museum-notes/himalayan-art/'+c['work_id']+'/')
        result.append(w)
    display=load('display')
    order=display['order']+display['comparison_only']
    by={w['id']:w for w in result}
    assert len(order)==len(set(order))==len(by) and set(order)==set(by), 'Display list must include every work once'
    return [by[k] for k in order]

def build():
    archive=resolve()
    by={w['id']:w for w in archive}
    display=load('display')
    stone=[by[key] for key in display['order']]
    ha=BASE.parent/'himalayan-art/data'
    shared=json.loads((ha/'works.json').read_text())
    photos=json.loads((ha/'derivatives.json').read_text())
    places={p['place_id']:p['label_zh'] for p in json.loads((ha/'places.json').read_text())}
    bronzes=load('bronzes')
    ha_sources={s['source_id']:s for s in json.loads((ha/'sources.json').read_text())}
    additions=[]
    for item in shared:
        if item.get('catalogue_home')!='pala-stone' or item['work_id'] in by:continue
        k=item['work_id']
        additions.append(dict(id=k,photo=item['primary_photo'],title=item['title_zh'],title_en=item['title_en'],
            date=item['date_label'],date_start=item['date_start'],date_end=item['date_end'],
            region=item.get('region_display') or places[item['region_ids'][0]],medium=item['materials_display'],
            viewing_museum_id=item['display_museum_id'],collection=item['collection_label'],accession=item.get('accession'),
            religion='佛教',group='core' if item['pala_category']!='ivory' else 'related',section=item['pala_category'],
            intro=''.join(item.get('catalogue_paragraphs',[]) or item.get('reader_notes',[])),
            dimensions=item.get('dimensions_display'),
            url=URL+'#'+k if item['pala_category']=='bronzes' else '/museum-notes/himalayan-art/'+k+'/'))
    assert set(bronzes)=={w['id'] for w in additions if w['section']=='bronzes'}
    for item in shared:
        k=item['work_id']
        if k in bronzes:
            assert set(bronzes[k]['sources'])==set(item['source_ids'])
            assert set(item['art_photos'])-{item['primary_photo']}=={n for n in bronzes[k]['photos'] if n.startswith('h')}
    additions.sort(key=lambda a:(['bronzes','stone','ivory'].index(a['section']),a['date_start']))
    works=stone+additions
    assert len({w['id'] for w in works})==len(works)
    extra_by_id={w['id']:w for w in additions}
    by.update(extra_by_id)
    gallery_ids=set(display['order'])
    groups=[('buddhist','佛教','BUDDHIST SCULPTURE'),('hindu','印度教','HINDU SCULPTURE')]
    sections=[(slug,faith,en,[w for w in stone if w['religion']==faith]) for slug,faith,en in groups]
    assert [w for *_,items in sections for w in items]==stone, 'Group the display order by religion'
    media=load('media');sources=load('sources');museums=load('museums');mb={m['museum_id']:m for m in museums};readings=load('readings');stories=load('stories');chapters=load('chapters');details=load('details');research_images={r['id']:r for r in load('research-images')}
    museums=[m for m in museums if any(w['viewing_museum_id']==m['museum_id'] for w in works)]
    revision=hashlib.sha256(b''.join(p.read_bytes() for p in sorted((BASE/'data').glob('*.json')) if p.name!='atlas-index.json')+(BASE/'pala.js').read_bytes()+(BASE/'pala.css').read_bytes()).hexdigest()[:10]
    def ha_url(path):
        return path if path.startswith('https://') else '/museum-notes/himalayan-art/'+path
    # Bronze views reuse the original photo manifests, including the Houston revisit.
    views={w['photo'] for w in additions}
    for note in bronzes.values():
        views.update(note['photos'])
        if note.get('label'):views.add(note['label'])
    xz=json.loads((BASE.parent/'xuzhou/data/photos.json').read_text())
    for n in views:
        if n.isdigit():
            frame=xz[n]
            assert frame['object_id']=='x04'
            variants=[dict(url='/museum-notes/xuzhou/images/'+v['file'],width=v['width']) for v in frame['variants']]
            media[n]=dict(width=frame['width'],height=frame['height'],original_url=variants[-1]['url'],variants=variants)
            continue
        item=photos[n]
        media[n]={'width':item['width'],'height':item['height'],'original_url':ha_url(item['original']),
            'variants':[dict(url=ha_url(v['path']),width=v['width'],height=v['height']) for v in item['variants']]}
    for n,p in load('revisit').items():
        media[n]=dict(p,variants=[p],original_url=p['url'])
    # The return visit supplies a full view and an independent detail of the donor.
    # The first visit stays in the source manifest alongside the original label.
    media['3308']=media['4597']
    def href(w):
        key=w if isinstance(w,str) else w['id']
        if key in extra_by_id:return extra_by_id[key]['url']
        return URL+(w if isinstance(w,str) else w['id'])+'/'
    def image(n,alt,eager=False,small=False):
        p=media[str(n)];vs=p['variants'];sizes='(max-width:650px) 44vw, 270px' if small else '(max-width:650px) 92vw, 580px'
        return f'<img src="{vs[0 if small else min(1,len(vs)-1)]["url"]}" srcset="'+', '.join(f'{v["url"]} {v["width"]}w' for v in vs)+f'" sizes="{sizes}" width="{p["width"]}" height="{p["height"]}" alt="{e(alt)}" loading="'+('eager" fetchpriority="high' if eager else 'lazy')+'" decoding="async">'
    def fig(w,n=None,cap=None,eager=False):
        n=n or w['photo'];cap=cap or w['title']+' · '+w['date'];txt=cap+'｜Merton摄于'+mb[w['viewing_museum_id']]['label_zh']
        return f'<figure class="ps-figure"><a data-photo href="{media[str(n)]["original_url"]}" data-caption="{e(txt)}">{image(n,txt,eager)}</a><figcaption>{e(txt)}</figcaption></figure>'
    def earlier_bronze():
        # One shared study. The comparison stays outside the numbered Pala catalogue.
        early=BASE.parent/'early-buddhist-art/data'
        w=next(w for w in json.loads((early/'works.json').read_text()) if w['id']=='w-met-38965')
        pictures={p['asset_id']:p for p in json.loads((early/'photos.json').read_text())}
        photo=pictures[w['photo']]
        url=e(photo['web_url'])
        label=e(pictures[w['labels'][0]]['web_url'])
        title=e(w['title'])
        museum=e(mb[w['viewing_museum']]['label_zh'])
        cap=e(w['title']+' · '+w['date']+'｜Merton摄于')+museum
        fields=[('英文题名',w['official_title']),('展签题名',w['title_original']),('年代',w['date']),
                ('地域',w['place_relation']),('材料',w['material']),('尺寸',w['dimensions']),
                ('收藏',mb[w['collection_museum']]['label_zh']),('馆藏号',w['accession'])]
        b=f'''<aside id="before-pala" class="ps-work" aria-labelledby="before-pala-title">
        <a class="ps-work-photo" data-photo href="{url}" data-caption="{cap}"><img src="{url}" width="{photo['width']}" height="{photo['height']}" alt="{cap}" loading="lazy" decoding="async"></a>
        <div class="ps-work-body"><p class="ps-work-topline"><span>前史对照 · {museum}</span><a href="#before-pala" aria-label="{title}的固定链接">{e(w['accession'])}</a></p>
        <h2 id="before-pala-title">{title}</h2><p class="ps-work-date">{e(w['date'])} · {e(w['place_label'])}</p>
        <p class="ps-work-hint">左手拈起衣角，几层布边在指间散开。</p>
        <details class="ps-work-details" id="before-pala-details"><summary>详细资料<span class="ps-disclosure" aria-hidden="true"></span></summary><div class="ps-work-research">
        <div class="ps-prose"><p class="ps-lead">这尊立佛沿袭笈多造像传统，年代早于帕拉王朝。它举右手施无畏印。再看<a href="#w1581">库基哈尔的不动佛</a>，右手越过膝头，指尖向下触地。</p>
        <p class="ps-caption"><a data-photo href="{label}" data-caption="{title} · {museum}现场展签 · Merton摄">查看现场展签</a></p>'''
        b+=study_views(w,dict(photo,full=url))
        b+=study_text(w,json.loads((early/'sources.json').read_text()),pala=True)
        b+='<h3 id="before-pala-record">作品资料</h3><dl class="ps-facts">'+''.join(
            f'<div><dt>{e(key)}</dt><dd>{e(value)}</dd></div>' for key,value in fields if value)+'</dl>'
        b+=f'<p class="ps-caption"><a href="../early-buddhist-art/#{w["id"]}">早期金铜佛图录 →</a></p></div>'
        return b+'<button class="ps-close-reading" type="button" hidden>收起详细资料 ↑</button></div></details></div></aside>'
    def bronze_reading(w):
        k=w['id']
        note=bronzes[k]
        b='<div class="ps-prose"><p class="ps-lead">'+e(note['lead'])+'</p>'
        for i,(title,*paras) in enumerate(note['sections']):
            b+='<h3>'+e(title)+'</h3>'+''.join('<p>'+e(t)+'</p>' for t in paras)
            if i==0 and note['photos']:
                b+='<div class="ps-bronze-views">'+''.join(fig(w,n,t) for n,t in note['photos'].items())+'</div>'
        fields=[('英文题名',w['title_en']),('年代',w['date']),('地域',w['region']),('材料',w['medium']),
                ('尺寸',w['dimensions']),('收藏',note.get('credit',w['collection'])),('馆藏号',w.get('accession')),
                ('亲见地点',mb[w['viewing_museum_id']]['label_zh'])]
        b+=f'<h3 id="{k}-record">作品资料</h3><dl class="ps-facts">'+''.join(
            f'<div><dt>{e(key)}</dt><dd>{e(value)}</dd></div>' for key,value in fields if value)+'</dl>'
        if note.get('accession_note'):b+='<p class="ps-caption">'+e(note['accession_note'])+'</p>'
        links=[f'<a href="{e(ha_sources[ref]["url"])}">{e(label)} ↗</a>' for ref,label in note['sources'].items()]
        if note.get('label'):
            full=media[note['label']]['original_url']
            links.append(f'<a data-photo href="{e(full)}" data-caption="{e(w["title"])} · 休斯顿美术馆现场展签 · Merton摄">查看现场展签</a>')
        if links:b+='<p class="ps-caption">'+' · '.join(links)+'</p>'
        return b+'</div>'
    def detail_fig(d):
        v=d['variants'];cap=d['caption']+' 原片局部 · Merton摄';full=media[str(d['photo'])]['original_url']
        return f'<figure class="ps-detail"><a data-photo href="{v[-1]["url"]}" data-caption="{e(cap)}"><img src="{v[0]["url"]}" srcset="'+', '.join(f'{i["url"]} {i["width"]}w' for i in v)+f'" sizes="(max-width:650px) 88vw, 350px" width="{d["width"]}" height="{d["height"]}" loading="lazy" alt="{e(cap)}"></a><figcaption>{e(cap)} <a data-photo href="{full}" data-caption="{e(by[d["work"]]["title"])} · 完整原片">查看完整原片</a></figcaption></figure>'
    def historical_fig(k):
        r=research_images[k];v=r['variants'];cap=r['caption']+' '+r['credit']
        return f'<figure class="ps-figure ps-historical"><a data-photo href="{r["original_url"]}" data-caption="{e(cap)}"><img src="{v[0]["url"]}" srcset="'+', '.join(f'{a["url"]} {a["width"]}w' for a in v)+f'" sizes="(max-width:650px) 90vw, 340px" width="{r["width"]}" height="{r["height"]}" loading="lazy" alt="{e(r["caption"])}"></a><figcaption>{e(cap)} <a href="{r["source"]}">原刊扫描</a></figcaption></figure>'
    def route_list(route):
        return '<ol class="ps-route">'+''.join('<li><strong>'+e(date)+'</strong><span>'+e(text)+'</span></li>' for date,text in route['events'])+'</ol><p>'+inline('来源记录'+''.join(f'[[{k}]]' for k in dict.fromkeys([route['source']]+route.get('source_ids',[]))))+'</p>'
    def md(raw):
        result=''
        for paragraph in raw.split('\n\n'):
            if not paragraph.strip() or paragraph.startswith('# '):continue
            if paragraph.startswith('## '):result+='<h2>'+e(paragraph[3:])+'</h2>'
            else:result+='<p>'+inline(paragraph.strip())+'</p>'
        return result
    def card(w):
        return f'<a class="ps-card" href="{href(w)}">{image(w["photo"],w["title"]+" · "+w["date"],small=True)}<h3>{e(w["title"])}</h3><p>{e(w["date"])}</p><small>亲见：{e(mb[w["viewing_museum_id"]]["label_zh"])}</small></a>'
    def grid(ids):return '<div class="ps-grid">'+''.join(card(by[i]) for i in dict.fromkeys(ids))+'</div>'
    def source_link(k):
        s=sources[k];return media[str(s['photo'])]['original_url'] if s.get('photo') else s['url']
    def inline(text):
        def sub(m):
            k=m[1];s=sources[k];label='展签' if s.get('photo') else '资料'
            return f'<a class="ps-cite" href="{URL}sources/#{k}" aria-label="{e(s["title"])}">[{label}]</a>'
        return re.sub(r'\[\[([A-Z0-9-]+)\]\]',sub,e(text))
    def refs(keys):
        return '<details class="ps-notes"><summary>资料与来源</summary><ul>'+''.join(f'<li><a href="{e(source_link(k))}">{e(sources[k]["title"])}</a> · <a href="{URL}sources/#{k}">查阅说明</a></li>' for k in dict.fromkeys(keys))+'</ul></details>'
    def research_module(key):
        m=load('research-modules')[key];out=f'<aside class="ps-research-module" id="{m["id"]}" aria-labelledby="{m["id"]}-title"><p class="eyebrow">尺度与礼拜 · 研究札记</p><h3 id="{m["id"]}-title">{e(m["title"])}</h3>'
        out+=''.join('<p>'+inline(p)+'</p>' for p in m['paragraphs'])
        out+=f'<details class="ps-notes ps-scale-notes" id="{m["id"]}-sizes"><summary>展开七件作品的高度与研究出处</summary><p class="ps-caption">五件馆外研究对照不计入亲见图录。{e(m["scale_note"])}</p><div class="ps-scale-axis" aria-hidden="true"><span>0</span><span>150</span><span>300厘米</span></div><ol class="ps-scale-list">'
        for o in m['objects']:
            out+=f'<li data-scale-key="{o["key"]}" data-height="{o["height_cm"]}"><div class="ps-scale-heading"><a href="{e(o["url"])}">{e(o["title"])}</a><strong>{e(o["height_label"])}</strong></div><div class="ps-scale-track" aria-hidden="true"><span style="width:{o["height_cm"]/3:.4f}%"></span></div><p class="ps-scale-meta">{e(o["kind"])} · {e(o["record"])}<br>{e(o["date"])} · {e(o["region"])} · {e(o["medium"])} '+inline(''.join(f'[[{k}]]' for k in o['sources']))+'</p></li>'
        out+='</ol>'+''.join('<p class="ps-caption">'+inline(p)+'</p>' for p in m['notes'])+'</details>'
        out+=f'<h4>{e(m["provenance_title"])}</h4><p>'+inline(m['provenance'])+f'</p><h4>{e(m["cross_title"])}</h4><p>{e(m["cross_text"])}</p><p class="ps-caption"><a href="{m["cross_link"]["href"]}">{e(m["cross_link"]["label"])} →</a></p></aside>'
        return out
    def heading(t,deck=''):
        return f'<header class="ps-heading"><p class="eyebrow">PALA SCULPTURE · A MUSEUM NOTEBOOK</p><h1>{e(t)}</h1>'+ (f'<p class="ps-deck">{e(deck)}</p>' if deck else '')+'</header>'
    def shell(t,b,slug='',cover=3300):
        nav=[('',TITLE),('#collection','所见造像'),('#map','博物馆地图'),('#reading','延伸阅读')] if not slug else [('',TITLE),('#collection','所见造像'),('atlas/','博物馆地图'),('guide/','历史与观看')]
        canonical='https://qm2.github.io'+URL+(slug+'/' if slug else '')
        return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(t)} | 博物馆札记 · Merton</title><meta name="description" content="从观音、触地印佛到毗湿奴与迦楼罗，按佛教和印度教浏览{len(works)}件亲见造像。"><link rel="canonical" href="{canonical}"><meta property="og:title" content="{e(t)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{media[str(cover)]['variants'][-1]['url']}"><link rel="stylesheet" href="/museum-notes/museum.css"><link rel="stylesheet" href="/museum-notes/caravaggio/caravaggio.css"><link rel="stylesheet" href="{URL}pala.css?v={revision}">{study_assets() if not slug else ""}<script src="/museum-notes/caravaggio/caravaggio.js" defer></script><script src="{URL}pala.js?v={revision}" defer></script></head><body class="ps-page{" ps-gallery-page" if not slug else ""}" id="top"><a class="skip-link" href="#main">跳至正文</a><header class="site-header"><a class="signature" href="/museum-notes/">Merton</a><nav aria-label="专题导航">'''+''.join(f'<a href="{URL}{u}"'+(' aria-current="page"' if u.rstrip('/')==slug else '')+f'>{n}</a>' for u,n in nav)+f'''</nav></header><main class="wrap" id="main"><nav class="breadcrumbs"><a href="/museum-notes/">博物馆札记</a><span>/</span><a href="/museum-notes/south-asian-art/">南亚艺术</a><span>/</span><a href="{URL}">{TITLE}</a></nav>{b}</main><footer class="site-footer wrap"><a href="{URL}">返回专题</a><a href="{URL}sources/">资料与来源</a><a href="/museum-notes/himalayan-art/">喜马拉雅艺术</a><a href="#top">回到顶部</a></footer>{LIGHTBOX}</body></html>'''
    def write(slug,t,b,cover=3300):
        p=BASE/slug;p.mkdir(exist_ok=True,parents=True);(p/'index.html').write_text(shell(t,b,slug,cover))
    def mapbox(compact=False):
        return '''<div class="ps-map-box" data-map-box hidden><div class="ps-map-tools" aria-label="地图范围"><button type="button" data-map="mainland" aria-pressed="true">美国本土</button><button type="button" data-map="east" aria-pressed="false">东部放大</button><button type="button" data-map="hawaii" aria-pressed="false">夏威夷</button></div><svg id="ps-map" viewBox="0 0 1000 470" role="group" aria-label="亲见博物馆分布，使用Tab键选择馆址"></svg><p class="ps-caption">地图标记实际观看的博物馆，包括借展；不是作品产地。底图：<a href="https://www.naturalearthdata.com/">Natural Earth</a>，公有领域。圆点数字为作品数；标“馆”的聚合点可点击放大。夏威夷可切换查看。</p><div id="ps-map-selection" aria-live="polite"></div></div>'''
    def work_reading(w):
        r=readings[w['id']]
        b='<article class="ps-prose">'+(f'<p class="ps-deck">{e(r["subtitle"])}</p>' if r.get('subtitle') else '')+'<p class="ps-lead">'+inline(r['lead'])+'</p>'
        if all(s.get('id') for s in r['sections']):b+='<nav class="ps-localnav ps-reading-nav" aria-label="本文目录">'+''.join(f'<a href="#{s["id"]}">{e(s["title"])}</a>' for s in r['sections'])+'</nav>'
        for si,section in enumerate(r['sections']):
            b+='<section'+(f' id="{section["id"]}"' if section.get('id') else '')+'><h2>'+e(section['title'])+'</h2>'+''.join('<p>'+inline(p)+'</p>' for p in section['paragraphs'])
            if section.get('links'):b+='<p class="ps-caption">'+' · '.join(f'<a href="{e(a["href"])}">{e(a["label"])} →</a>' for a in section['links'])+'</p>'
            matched=[d for d in details if d['work']==w['id'] and d['after_section']==si]
            if matched and w['id']=='p3308':
                b+='<div class="ps-detail-row">'+fig(w,'4599','座前局部 · 合掌的供养人与垂布上的铭文')+'</div>'
            elif matched:b+='<div class="ps-detail-row">'+''.join(detail_fig(d) for d in matched)+'</div>'
            if section.get('historical_compare'):b+='<div class="ps-comparison ps-research-comparison"><div>'+historical_fig(section['historical_compare'])+'</div><div>'+fig(w,cap='今日面貌：发髻、两臂断口与莲茎可与旧照片相互核对')+'</div></div><p class="ps-caption">两张照片按版面缩放，拍摄角度不同；可分别点击放大。现代现场照未作修复或补画。</p>'
            if section.get('research_module'):b+=research_module(section['research_module'])
            if section.get('route'):
                route=next(r for r in load('provenance-routes') if r['work']==w['id'])
                b+='<details class="ps-notes" id="provenance"><summary>展开收藏史时间线：1922年至今</summary>'+route_list(route)+'</details>'
            b+='</section>'
        b+='</article>'
        linked=[s for s in stories if w['id'] in s['works']]
        if linked:b+='<aside class="ps-prose ps-story-links"><p>认识这个故事：'+' · '.join(f'<a href="{URL}stories/#{s["id"]}">{e(s["title"])}</a>' for s in linked)+'</p></aside>'
        fields=[('年代',w['date']),('地域',w['region']),('材料',w['medium']),('收藏',w['collection']),('馆藏号',w.get('accession') or '未公布／待核'),('亲见地点',mb[w['viewing_museum_id']]['label_zh'])]
        if w.get('dimensions'):fields.append(('尺寸',w['dimensions']))
        if w.get('former_accession'):fields.append(('原馆藏号',w['former_accession']))
        if w.get('viewing_context') or w['id']=='w1476':fields.append(('观看场合',w.get('viewing_context','Living with the Gods')))
        b+='<details id="record" class="ps-notes"><summary>作品资料与现场展签</summary><dl class="ps-facts">'+''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k,v in fields)+'</dl>'
        if r.get('notes'):b+=''.join('<p class="ps-caption">'+e(n)+'</p>' for n in r['notes'])
        if w.get('notes'):b+=''.join('<p class="ps-caption">'+e(n)+'</p>' for n in w['notes'])
        b+=fig(w,w['label'],'现场展签')+'</details>'
        keys=w['source_ids']+[k for section in r['sections'] if section.get('research_module') for k in load('research-modules')[section['research_module']]['sources']]+re.findall(r'\[\[([A-Z0-9-]+)\]\]',json.dumps(r,ensure_ascii=False));b+=refs(keys)
        if w.get('canonical_url'):b+='<p class="ps-prose ps-caption">往期照片与笔记见<a href="'+w['canonical_url']+'">作品档案</a>。</p>'
        b+='<nav class="ps-localnav"><a href="'+URL+'guide/#homeland">历史地图</a><a href="'+URL+'guide/#timeline">年代与作品</a><a href="'+URL+'journeys/">收藏史</a></nav>'
        return b
    def in_place_reading(w):
        # Prefix fragment IDs without changing the stable IDs on standalone pages.
        text=work_reading(w)
        ids=re.findall(r'\bid="([^"]+)"',text)
        for key in sorted(ids,key=len,reverse=True):
            target=w['id']+'-'+key
            for attr in ['id','aria-labelledby']:
                text=text.replace(f'{attr}="{key}"',f'{attr}="{target}"')
            text=text.replace(f'href="#{key}"',f'href="#{target}"')
        text=re.sub(r'<h2>(.*?)</h2>',r'<h3>\1</h3>',text)
        text=re.sub(r'href="(\.\.?/[^\"]*)"',lambda m:'href="'+urljoin(href(w),m[1])+'"',text)
        return text
    museum_buttons='<div class="ps-museum-buttons">'+''.join(f'<a data-viewing-museum="{m["museum_id"]}" href="{URL}atlas/?museum={m["museum_id"]}#catalogue">{e(m["city"])} · {sum(w["viewing_museum_id"]==m["museum_id"] for w in works)}件</a>' for m in museums)+'</div>'
    # Photo-led gallery; research remains in readings.json for both reading formats.
    hero=by[display['cover']]
    links=''.join(f'<a href="#{slug}">{faith}石雕<span>{len(items)}</span></a>' for slug,faith,_,items in sections)
    b='<section class="ps-hero"><div>'+heading(TITLE,'佛陀与众神 · 东印度的黑石与青铜')+'<div class="ps-prose"><p>一只指向地面的手，一头托起大地的野猪，一个跪在佛座下的人。从黑石到青铜，细看东印度的佛陀、众神与供养者。</p></div>'+f'<p class="ps-caption">{len(works)}件亲见作品 · {len(museums)}家博物馆</p><nav class="ps-localnav ps-index" aria-label="图录导航">{links}<a href="#bronzes">青铜造像<span>{sum(w["section"]=="bronzes" for w in additions)}</span></a><a href="#other-materials">门框与象牙</a><a href="#map">博物馆地图</a><a href="#reading">延伸阅读</a></nav></div>'+fig(hero,eager=True)+'</section>'
    b+=f'<section id="collection" class="ps-section ps-gallery-section" aria-label="所见造像"><span id="chapters" class="ps-legacy-anchor" data-work-target="{works[0]["id"]}"></span>'
    def related_link(key):
        target='#'+key if key in gallery_ids else href(key)
        label=by[key]['title'] if key in gallery_ids else by[key]['title']+'（前史对照）'
        return f'<a href="{target}">{e(label)}</a>'
    number=0
    for slug,faith,en,items in sections:
        jump='<a href="atlas/#catalogue">按馆藏与年代查找 →</a>' if slug=='buddhist' else '<a href="#buddhist">回到佛教造像 ↑</a>'
        b+=f'<section id="{slug}" class="ps-faith" aria-labelledby="{slug}-heading"><div class="ps-faith-title"><div><p class="eyebrow">{en}</p><h2 id="{slug}-heading">{faith}石雕<small>{len(items)} 件</small></h2></div>{jump}</div><div class="ps-work-grid">'
        for w in items:
            number+=1
            badge='' if w['group']=='core' else f'<span class="ps-context">{GROUPS[w["group"]]}</span>'
            pair='<a class="ps-pair" href="#w1510">并看约1100年的世间自在观音 →</a>' if w['id']=='p3276' else ''
            r=readings[w['id']];cap=w['title']+' · '+w['date']+'｜Merton摄于'+mb[w['viewing_museum_id']]['label_zh']
            aliases=''.join(f'<span id="{ch["id"]}" class="ps-legacy-anchor" data-work-target="{w["id"]}"></span>' for ch in chapters if ch['cover']==w['id'])
            b+=f'<article class="ps-work" id="{w["id"]}" aria-labelledby="{w["id"]}-title">{aliases}<a class="ps-work-photo" data-photo href="{media[str(w["photo"])]["original_url"]}" data-caption="{e(cap)}">'+image(w['photo'],cap)+f'</a><div class="ps-work-body"><p class="ps-work-topline"><span>亲见 · {e(mb[w["viewing_museum_id"]]["label_zh"])}</span><a href="#{w["id"]}" aria-label="{e(w["title"])}的固定链接">{number:02}</a></p><h2 id="{w["id"]}-title">{e(w["title"])}</h2><p class="ps-work-date">{badge}{e(w["date"])} · {e(w["region"])}</p><p class="ps-work-hint">{e(r["remember"])}</p>{pair}<details class="ps-work-details" id="{w["id"]}-details"><summary>详细资料<span class="ps-disclosure" aria-hidden="true"></span></summary><div class="ps-work-research">'+in_place_reading(w)
            b+='<p class="ps-related-links">放在一起看　'+' · '.join(map(related_link,r['related']))+'</p>'+f'<p class="ps-caption"><a href="{href(w)}">打开单件阅读页 →</a></p><button class="ps-close-reading" type="button" hidden>收起详细资料 ↑</button></div></details></div></article>'
        b+='</div></section>'
    for anchor,title,en,bronze in [('bronzes','青铜造像','BRONZES',True),('other-materials','门框与象牙供养构件','FRAGMENTS',False)]:
        subset=[w for w in additions if (w['section']=='bronzes')==bronze]
        comparison=' · <a href="#before-pala">前史对照 1 件 ↓</a>' if bronze else ''
        b+=f'<section class="ps-faith" id="{anchor}"><div class="ps-faith-title"><div><p class="eyebrow">{en}</p><h2>{title}<small>{len(subset)} 件{comparison}</small></h2></div><a href="#collection">回到图录 ↑</a></div><div class="ps-work-grid">'
        for w in subset:
            number+=1
            k=w['id']
            title=e(w['title']);museum=e(mb[w['viewing_museum_id']]['label_zh'])
            cap=e(w['title']+' · '+w['date']+'｜Merton摄于')+museum
            hint=bronzes[k]['hint'] if bronze else w['medium']
            b+=f'<article class="ps-work" id="{k}" aria-labelledby="{k}-title"><a class="ps-work-photo" data-photo href="{media[w["photo"]]["original_url"]}" data-caption="{cap}">'+image(w['photo'],cap)+'</a>'
            b+=f'<div class="ps-work-body"><p class="ps-work-topline"><span>亲见 · {museum}</span><a href="#{k}" aria-label="{title}的固定链接">{number:02}</a></p><h2 id="{k}-title">{title}</h2><p class="ps-work-date">{e(w["date"])} · {e(w["region"])}</p><p class="ps-work-hint">{e(hint)}</p>'
            b+=f'<details class="ps-work-details" id="{k}-details"><summary>详细资料<span class="ps-disclosure" aria-hidden="true"></span></summary><div class="ps-work-research">'
            if bronze:
                b+=bronze_reading(w)
            else:
                b+=f'<div class="ps-prose" id="{k}-record"><p>{e(w["title_en"])}</p><p>{e(w["collection"])}　{e(w.get("accession") or "")}</p>'
                if w['intro']:b+=f'<p>{e(w["intro"])}</p>'
                b+=f'<p><a href="{href(w)}">单件照片与资料 →</a></p></div>'
            b+='<button class="ps-close-reading" type="button" hidden>收起详细资料 ↑</button></div></details></div></article>'
        if bronze:b+=earlier_bronze()
        b+='</div></section>'
    b+='</section>'
    b+=f'<section class="ps-section" id="map"><div class="ps-section-heading"><div><p class="eyebrow">WHERE I SAW THEM</p><h2>在{len(museums)}家博物馆相遇</h2></div><a href="atlas/">地图与筛选 →</a></div>'+mapbox(True)+museum_buttons+'</section>'
    b+='<section id="reading" class="ps-section ps-reading-entrance"><p class="eyebrow">FURTHER READING</p><h2>从作品继续读</h2><div class="ps-reading-links"><a href="stories/"><strong>神的故事</strong><span>佛传、观音与印度诸神</span></a><a href="guide/"><strong>历史与观看</strong><span>历史地图与年代时间线</span></a><a href="compare/"><strong>放在一起看</strong><span>手势、眷属与供养人</span></a><a href="journeys/"><strong>黑石的远行</strong><span>收藏与流传的故事</span></a></div></section>'
    write('',TITLE,b)
    # One thematic page per canonical work, no duplicate object identity.
    for i,w in enumerate(archive):
        r=readings[w['id']];b=heading(w['title'],w['title_en'])+f'<p class="ps-meta">{e(w["date"])} · {e(w["region"])}</p><div class="ps-full">'+fig(w,eager=True)+'</div>'
        b+=work_reading(w)
        b+='<section class="ps-section"><h2>放在一起看</h2>'+grid(r['related'])+'</section><nav class="ps-sequence" aria-label="前后作品">'
        if w['id'] not in gallery_ids:
            b+=f'<a href="{URL}compare/#garuda">回到迦楼罗并看</a>'
            b+='</nav>';write(w['id'],w['title'],b,w['photo'])
            continue
        if i:b+=f'<a href="{href(works[i-1])}">← {e(works[i-1]["title"])}</a>'
        b+=f'<a href="{URL}atlas/?museum={w["viewing_museum_id"]}#catalogue">回到观看馆</a>'
        if i<len(stone)-1:b+=f'<a href="{href(works[i+1])}">{e(works[i+1]["title"])} →</a>'
        b+='</nav>';write(w['id'],w['title'],b,w['photo'])
    # Stories for re-reading, with recognizable examples rather than a generic encyclopedia.
    b=heading('神的故事','先读一句，再回到石像')+'<nav class="ps-localnav" aria-label="故事目录">'+''.join(f'<a href="#{s["id"]}">{e(s["name"].split(" · ")[0])}</a>' for s in stories)+'</nav>'
    for s in stories:
        b+=f'<section class="ps-section" id="{s["id"]}"><div class="ps-feature">'+fig(by[s['works'][0]])+'<div class="ps-prose"><h2>'+e(s['title'])+'</h2><p class="ps-caption">'+e(s['name'])+'</p><p class="ps-memory">'+e(s['memory'])+'</p><p>'+e(s['text'])+'</p><p>'+e(s['look'])+'</p>'+refs(s['sources'])+'</div></div>'+grid(s['works'][1:])+f'<p><a href="{href(s["works"][0])}">细看这件作品 →</a></p></section>'
    write('stories','神的故事',b,3280)
    raw=(BASE/'content/guide.md').read_text()
    b=heading('历史与观看','比哈尔、孟加拉与帕拉时期的众神')+'<nav class="ps-localnav"><a href="#homeland">历史地理</a><a href="#timeline">年代与作品</a><a href="#history-text">进入历史</a><a href="../journeys/">黑石的远行</a></nav>'+context(BASE,archive+additions,grid,inline)+'<article id="history-text" class="ps-prose">'+md(raw)+'</article>'
    b+='<section class="ps-section"><h2>回到作品</h2>'+grid(['p3266','p3308','p3296','p3306'])+'</section><p class="ps-prose"><a href="/museum-notes/himalayan-art/regions/#east-india">东印度与喜马拉雅艺术 →</a></p>'+refs(re.findall(r'\[\[([A-Z0-9-]+)\]\]',raw))
    write('guide','历史与观看',b,3300)
    raw=(BASE/'content/journeys.md').read_text();b=heading('黑石的远行','从恒河寺院到美国博物馆')+'<article class="ps-prose">'+md(raw)+'</article><section class="ps-section"><h2>有记录的收藏经历</h2><p class="ps-caption">按文献节点排列，不表示完整流传链或实际运输路线。</p>'
    for route in load('provenance-routes'):
        w=by[route['work']];b+=f'<div class="ps-feature" id="route-{w["id"]}">'+fig(w)+'<div class="ps-prose"><h3><a href="'+href(w)+'">'+e(w['title'])+'</a></h3>'+route_list(route)+'</div></div>'
    b+='</section>'+refs(re.findall(r'\[\[([A-Z0-9-]+)\]\]',raw));write('journeys','黑石的远行',b,3284)
    pairs=[(p['id'],p['title'],p['works'],p['text'],p['source']) for p in load('comparisons')]
    b=heading('放在一起看','同一动作、不同身体；同一信仰、不同的参与者')+'<p class="ps-caption">照片按阅读需要缩放，不表示实物等大。点击可放大现场全图。</p><nav class="ps-localnav">'+''.join(f'<a href="#{pid}">{e(t)}</a>' for pid,t,_,_,_ in pairs)+'</nav>'
    for pid,t,ids,text,key in pairs:
        b+=f'<section id="{pid}" class="ps-section"><h2>{e(t)}</h2><div class="ps-comparison">'+''.join('<div>'+fig(by[i])+f'<p><a href="{href(i)}">{e(by[i]["title"])} · 进入细读</a></p></div>' for i in ids)+'</div><p class="ps-prose">'+inline(text+f'[[{key}]]')+'</p>'+('<div class="ps-detail-row">'+''.join(detail_fig(d) for d in details if d['id'] in next(p['details'] for p in load('comparisons') if p['id']==pid))+'</div>')+(('<div class="ps-prose">'+research_module(pair['research_module'])+'</div>') if (pair:=next(p for p in load('comparisons') if p['id']==pid)).get('research_module') else '')+'</section>'
    write('compare','放在一起看',b,3310)
    # Atlas: accessible static catalogue first, map and linked filters enhance it.
    b=heading('所见地图与图录',f'{len(works)}件作品 · {len(museums)}家观看博物馆 · 黑石与青铜')+'<p class="ps-prose">地图标出我亲眼见到这些造像的地方。借展作品的收藏方另见单件资料。</p>'
    b+='<form id="ps-filters" class="ps-filters" hidden><label>名称、神祇、馆藏号<input id="ps-search" type="search" placeholder="例如：毗湿奴、25.263"></label><label>观看馆<select id="ps-museum"><option value="">全部博物馆</option>'+''.join(f'<option value="{m["museum_id"]}">{e(m["label_zh"])}</option>' for m in museums)+'</select></label><label>信仰<select id="ps-religion"><option value="">全部</option><option>佛教</option><option>印度教</option></select></label><label>范围<select id="ps-group"><option value="">全部作品</option>'+''.join(f'<option value="{k}">{v}</option>' for k,v in GROUPS.items())+'</select></label><label>排列<select id="ps-sort"><option value="catalogue">图录顺序</option><option value="date">年代由早至晚</option><option value="museum">观看博物馆</option></select></label><button type="reset">清除条件</button></form><p id="ps-result-count" aria-live="polite">全部'+str(len(works))+'件</p><section id="map" class="ps-section"><h2>博物馆分布</h2>'+mapbox()+museum_buttons+'</section><section id="catalogue" class="ps-section"><h2>完整图录</h2><p id="ps-empty" hidden>没有符合条件的作品，可以减少条件或清除筛选。</p><div class="ps-grid ps-catalogue">'
    for w in works:b+=f'<article id="{w["id"]}" data-record-id="{w["id"]}">'+card(w)+f'<p class="ps-caption">{e(GROUPS[w["group"]])} · {e(w["religion"])}<br>{e(w["accession"] or "馆藏号待核")}</p></article>'
    b+='</div></section>';write('atlas','所见地图与图录',b)
    public=[{k:w.get(k) for k in ['id','title','title_en','date','date_start','date_end','medium','collection','viewing_museum_id','accession','group','religion']}|{'url':href(w),'image':media[str(w['photo'])]['variants'][0]['url'],'search':' '.join(str(w.get(k) or '') for k in ['title','title_en','date','region','medium','collection','accession','former_accession'])+' '+mb[w['viewing_museum_id']]['label_zh']} for w in works]
    (BASE/'data/atlas-index.json').write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
    b=heading('资料与来源','作品与展签摄影：Merton')+'<div class="ps-prose"><p>作品基本资料来自现场展签与馆方记录；神话采用各条注明的版本。作品主图与局部均为本人的现场摄影，原图可在作品页放大。世间自在观音另附1922年公版历史出版照片，单独注明出版来源与使用依据，不计入现场摄影数量。下列记录说明实际查阅的材料。</p></div>'
    for k,s in sources.items():b+=f'<details id="{k}" class="ps-notes"><summary>{e(s["title"])}</summary><p><a href="{e(source_link(k))}">打开原始资料</a></p><p>{e(s["read_status"])}</p><p>{e(s["used_for"])}</p><p class="ps-caption">核对日期：{e(s["checked_on"])}</p></details>'
    write('sources','资料与来源',b)
    # Stable parent entrances, regenerated after parent builders.
    p=ROOT/'museum-notes/south-asian-art/index.html';s=p.read_text()
    entry='<a class="issue-link" href="../pala-stone/">'+image(3300,'空行观音',small=True).replace('<img ', '<img style="object-fit:contain" ')+'<div><p class="eyebrow">STONE & BRONZE · BUDDHIST & HINDU ART</p><h2>帕拉造像</h2><p>从佛的一生到众神的故事，沿'+str(len(works))+'件亲见作品，认识东印度的寺院、神庙与供养者。</p><p class="issue-meta">'+str(len(works))+'件作品 · '+str(len(museums))+'家博物馆 · 地图与完整图录</p><span class="text-link">进入专题 →</span></div></a>'
    assert '</section></main>' in s
    block='<!-- pala-stone -->'+entry+'<!-- /pala-stone -->'
    if '<!-- pala-stone -->' in s:
        s=re.sub(r'<!-- pala-stone -->.*?<!-- /pala-stone -->',lambda _:block,s,flags=re.S)
    else:
        s=s.replace('</section></main>',block+'</section></main>')
    p.write_text(s)
    p=ROOT/'museum-notes/index.html';s=p.read_text();s=re.sub(r'<!-- pala-stone-home -->.*?<!-- /pala-stone-home -->','',s,flags=re.S);s=s.replace('<!-- /khajuraho-home -->','<!-- /khajuraho-home --><!-- pala-stone-home --><p class="featured-note"><a href="pala-stone/">新辑：帕拉造像｜佛陀、众神与东印度的故事</a></p><!-- /pala-stone-home -->');p.write_text(s)
    print(f'Pala: {len(works)} gallery works, {len(archive)-len(stone)} comparisons, {len(museums)} viewing museums; {sum(bool(w.get("canonical_ref")) for w in stone)+len(additions)} shared authority records.')
if __name__=='__main__':build()
