"""Build Ancient Egyptian Art and Houses of Eternity from curated public data."""
from pathlib import Path
from html import escape as e
from collections import Counter
import json,re,math
from build_egypt_collection import collection
from build_egypt_names import prepare,aliases,bilingual
from build_homer import LIGHTBOX
from build_egypt_guides import build_guides, guide_nav
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/ancient-egypt';TOPIC=BASE/'coffins';URL='/museum-notes/ancient-egypt/coffins/'
def build():
 load=lambda n:json.loads((TOPIC/'data'/f'{n}.json').read_text())
 works=load('works');W={w['id']:w for w in works};photos=load('photos');ed=load('editorial');museums=load('museums');all_museums=museums+load('other_museums');M={m['id']:m for m in all_museums};counts=Counter(w['museum_id'] for w in works)
 institutions={m['name']:m['english'] for m in all_museums}
 institutions.update({'波士顿美术馆':'Museum of Fine Arts, Boston','莱斯大学':'Rice University',
  '圣路易斯华盛顿大学米尔德里德·莱恩·肯珀美术馆':'Mildred Lane Kemper Art Museum, Washington University in St. Louis',
  '柏林埃及博物馆与纸草文献收藏':'Egyptian Museum and Papyrus Collection, Berlin',
  '埃默里大学迈克尔·C.卡洛斯博物馆':'Michael C. Carlos Museum, Emory University',
  '卢浮宫':'Louvre Museum'})
 def ref(keys):
  return '<span class="eg-refs">'+ ' · '.join(f'<a href="{e(ed["sources"][k]["url"])}" target="_blank" rel="noopener">{e(ed["sources"][k]["label"])} ↗</a>' for k in keys if k in ed['sources'])+'</span>' if keys else ''
 def image(pid,hero=False,small=False):
  m=photos[pid];vs=m['variants'];v=next((v for v in vs if v['width'] >= (400 if small else 960)),vs[-1])
  return f'<img src="{v["url"]}" srcset="{", ".join(v["url"]+" "+str(v["width"])+"w" for v in vs)}" sizes="(max-width:650px) 90vw, {"420px" if small else "850px"}" width="{m["width"]}" height="{m["height"]}" alt="{e(m["caption"]+" · Merton现场摄影")}" loading="{"eager" if hero else "lazy"}" {"fetchpriority=high" if hero else ""} decoding="async">'
 def photo(pid,caption=None,hero=False):
  m=photos[pid];cap=caption or m['caption'];maxw=min(960,round(690*m['width']/m['height']),m['width'])
  return f'<figure class="eg-photo" style="--image-width:{maxw}px"><a href="{m["original_url"]}" data-photo="{pid}" data-caption="{e(cap+" · Merton现场摄影")}" aria-label="放大：{e(cap)}">{image(pid,hero)}</a><figcaption>{e(cap)}<span>Merton 现场摄影</span></figcaption></figure>'
 def card(w):
  visual=image(w['main'],small=True)
  return f'<a class="eg-mini" href="{URL}atlas/#{w["id"]}"><span class="eg-mini-image">{visual}</span><strong>{e(w["title"])}</strong><small lang="en">{e(w["english"])}</small><small>{e(w["date"])}<br>{e(M[w["museum_id"]]["name"])}</small></a>'
 def cards(ids):return '<div class="eg-cards">'+''.join(card(W[i]) for i in ids)+'</div>'
 gallery=ed['gallery']
 knowledge=load('knowledge')
 titles={x['id']:x['title'] for x in knowledge['types']+knowledge['sites']}
 def study(w,root):
  route="" if root else "/museum-notes/ancient-egypt/"
  if not w.get('study'):return ''
  html='<div class="eg-study-text">'
  for part in w['study']:
   if part.get('guide_before'):
    reader={'E12':neskhons_guide, 'E29':pedi_guide}[w['id']]
    html+='</div>'+reader()+'<div class="eg-study-text">'
   anchor=' id="'+e(part['anchor'])+'"' if part.get('anchor') else ''
   fig=part.get('figure')
   pid=part.get('photo')
   if pid:
    assert pid in [w['main']]+w['extras']+w['labels'] and pid!=gallery['covers'].get(w['id'],w['main'])
    html+='<section class="eg-study-pair">'+photo(pid,part.get('caption'))+'<div>'
   elif fig:
    source=ed['sources'][fig['ref']]
    url=e(source['url'])
    html+=f'''<section class="eg-study-pair"><figure>
     <a href="{url}" target="_blank" rel="noopener noreferrer"><img loading="lazy" decoding="async" referrerpolicy="no-referrer" src="{url}" alt="{e(fig['alt'])}" width="{fig['width']}" height="{fig['height']}"></a>
     <figcaption>{e(fig['caption'])} 图源 · {e(fig['credit'])}　<a href="{url}" target="_blank" rel="noopener noreferrer">查看原图 ↗</a></figcaption>
     </figure><div>'''
   else:
    html+='<section>'
   html+='<h3'+anchor+'>'+e(part['title'])+'</h3>'
   html+=''.join('<p>'+e(p)+'</p>' for p in part['paragraphs'])
   if part.get('steps'):
    html+='<ol>'+''.join('<li>'+e(p)+'</li>' for p in part['steps'])+'</ol>'
   html+=ref(part['refs'])
   if part.get('work_link'):
    target,label=part['work_link']
    html+=f'<a class="eg-place-link" href="{route}#{e(target)}">{e(label)} →</a>'
   if part.get('map_link'):
    site,label=part['map_link']
    html+=f'<a class="eg-place-link" href="{route}#site-{e(site)}">地图 · {e(label)} →</a>'
   if fig or pid:html+='</div>'
   html+='</section>'
  html+='</div>'
  if w.get('comparisons'):
   html+='<section class="eg-study-compare"><h3>对照欣赏</h3><ul>'
   for item in w['comparisons']:
    html+='<li>'+ref(item['refs'])+'<p>'+e(item['text'])+'</p></li>'
   html+='</ul></section>'
  return html
 def neskhons_guide():
  return f'''<details id="E12-guide" class="eg-fold">
<summary>逐层辨认神祇与铭文 · 十幅图解<span class="eg-toggle" aria-hidden="true">＋</span></summary>
<div class="ng-reader"><p class="eg-small">图 1–3 看棺盖，图 4–5 看外壁，图 6 看腿部铭文，图 7–10 从棺内头端读到足端。可对照下方照片与释文。</p></div>
<div class="ng-sources">{ref(['holden','nes-side','nes-lid'])}</div>
</details>'''
 def pedi_guide():
  ids=['46'+str(n) for n in range(65,76)]+['n5990','n5991','n5992']
  images=e(json.dumps({p:photos[p]['original_url'] for p in ids}))
  return f'''<details id="E29-guide" class="eg-fold">
<summary>木棺正背与两尊木像 · 六幅图解<span class="eg-toggle" aria-hidden="true">＋</span></summary>
<div class="ng-reader" data-images="{images}"><p>正面沿两双翅膀找荷鲁斯四子，背面看狮形床下四只罐子的头形。下方有照片、展签和解说。</p></div>
</details>'''
 def object_card(w,home=False,hero=False,related=(),root=False):
  wid=w['id'];m=M[w['museum_id']]
  cover=gallery['covers'].get(wid,w['main'])
  pictures=list(dict.fromkeys([cover,w['main']]+w['extras']))
  search=' '.join([wid,w['title'],w['english'],w['date'],w['origin'],w['accession'],w['material'],w['owner'],m['name'],m['english'],m['city'],w['text'],w['type'],'MFAH' if m['id']=='mfah' else m['id']])
  search+=' '+' '.join([w['note'],*w.get('paragraphs',[])])
  for part in w.get('study',[]):
   search+=' '+' '.join([part['title'],*part['paragraphs'],*part.get('steps',[])])
  search+=' '+aliases(search)+' '+institutions.get(w['owner'],'')+' '+institutions[m['name']]
  kind='地中海对照 · 西顿' if wid=='E02' else w['type']
  # A photograph opens the viewer. The rest of the summary opens the record.
  thumb=f'<a href="{photos[cover]["original_url"]}" data-photo="{cover}" data-caption="{e(photos[cover]["caption"])} · Merton现场摄影" aria-label="放大{e(w["title"])}">{image(cover,hero,small=True)}</a>'
  label=gallery['short_titles'].get(wid,w['title'])
  title=e(label) if label==w['title'] else f'<span class="eg-closed">{e(label)}</span><span class="eg-open">{e(w["title"])}</span>'
  count=len(pictures)
  views=f' · {count} 张照片' if count>1 else ''
  width=' eg-wide' if home and wid in gallery['wide'] else ''
  html=f'''<details class="eg-object compare-group{width}" id="{wid}" data-search="{e(search)}" data-museum="{m['id']}" data-period="{w['period']}" data-type="{w['type']}">
<summary><span class="eg-cover">{thumb}</span><span class="eg-card-copy">{('<small>地中海对照 · 西顿</small>' if wid=='E02' else '')}<strong>{title}</strong>
<span class="eg-english" lang="en">{e(w["english"])}</span>
<span>{e(w["date"])}</span><span>{m["name"]}</span>
<span class="eg-expand"><span class="eg-closed">作品资料{'与展签' if w['labels'] else ''}{views} ＋</span><span class="eg-open">收起资料 −</span></span></span></summary>'''
  # When open, put the cover in the viewer group with the other views.
  primary=photo(cover)
  html+='<div class="eg-object-body">'
  if wid=='E29':
   html+='<nav class="ng-sections" aria-label="Pedi-Osiris 木棺导读"><a href="#E29-guide">六幅图解 ↓</a><a href="#E29-history">时代与工艺</a><a href="#E29-provenance">收藏史</a><a href="#E29-family">父子与木像</a></nav>'
  if wid=='E12':
   html+='<nav class="ng-sections" aria-label="Neskhons 木棺导读"><a href="#E12-history">时代与棺主</a><a href="#E12-provenance">发现与收藏</a><a class="ng-jump" href="#E12-guide">十幅图解 ↓</a></nav>'
  html+=f'<div class="eg-overview">{primary}<div><p>{e(w["text"])}</p><dl>'
  owner=w['owner']
  if owner in institutions:owner+=f'（{institutions[owner]}）'
  fields=[('形制',kind),('材料',w['material']),('尺寸',w.get('dimensions')),('收藏或出借',owner)]
  if w['owner']!=m['name'] and institutions.get(w['owner'])!=institutions[m['name']]:
   fields.append(('观看地点',m['name']+'（'+institutions[m['name']]+'），'+m['city']))
  fields.extend([('编号',w['accession']),('地点',w['origin'])])
  html+=''.join(f'<dt>{dt}</dt><dd>{e(dd)}</dd>' for dt,dd in fields if dd)+'</dl>'
  if w['note']:html+='<p>'+e(w['note'])+'</p>'
  html+=''.join('<p>'+e(para)+'</p>' for para in w.get('paragraphs',[]))
  html+=ref([wid]+w.get('refs',[])+(['nesykhonsu'] if wid=='E23' else []))
  if not w['source']:html+='<p class="eg-small">资料据现场展签。</p>'
  html+='</div></div>'
  html+=study(w,root)
  inline={part['photo'] for part in w.get('study',[]) if 'photo' in part}
  more=[pid for pid in pictures[1:] if pid not in inline]
  if more:
   html+='<div class="eg-object-photos">'+''.join(photo(pid) for pid in more)+'</div>'
  labels=[pid for pid in w['labels'] if pid not in inline]
  if labels:
   html+='<details class="eg-note"><summary>现场展签 · '+str(len(labels))+' 张</summary><div class="eg-labels compare-group">'+''.join(photo(pid) for pid in labels)+'</div></details>'
  links=[(r['slug']+'/',r['title']) for r in ed['readings'] if wid in r['works']]
  links.extend(('types/#'+i,titles[i]) for i in w['type_ids'])
  links.extend(('sites/#'+x['id'],titles[x['id']]) for x in w['site_links'])
  if home:links.append(('atlas/#'+wid,'在棺椁图录中看'))
  html+='<nav class="eg-related" aria-label="相关条目">'+''.join(f'<a href="{URL}{path}">{e(title)} ↗</a>' for path,title in links)+'</nav>'
  if related:
   html+='<nav class="eg-related" aria-label="对照欣赏">对照看　'+' · '.join(f'<a href="#{key}">{e(text)}</a>' for key,text in related)+'</nav>'
  return html+'</div></details>'
 def page(title,body,canonical,og='3880'):
  learning=guide_nav(URL) if canonical.split('/')[-2] in {'types','guide','sites','beliefs','research'} else ''

  root=canonical=='/museum-notes/ancient-egypt/'
  meta='从古王国的书吏与墓室浮雕，到新王国的王像、彩绘棺椁与罗马时期的神庙。' if root else '通过亲见的古埃及葬具，理解身体、名字与通往来世的图像。'
  assets='<link rel="stylesheet" href="collection.css?v=abydos1"><script defer src="collection.js?v=pedi1"></script>' if root else ''
  links='<a href="#highlights">精选</a><a href="#timeline">时间线</a><a href="#map">地图</a><a href="#names">名称对照</a><a href="#all">总图录</a><a href="coffins/">棺椁专题</a>' if root else f'<a href="/museum-notes/ancient-egypt/">古埃及艺术</a><a href="/museum-notes/ancient-egypt/#names">名称对照</a><a href="{URL}">棺椁精选</a><a href="{URL}atlas/">完整图录</a><a href="{URL}#chapters">专题细读</a>'
  if not root and 'class="eg-study-text"' in body:
   assets='<link rel="stylesheet" href="/museum-notes/ancient-egypt/collection.css?v=abydos1">'
  if 'id="E12-guide"' in body:
   assets+=f'<link rel="stylesheet" href="{URL}neskhons.css?v=history1"><script defer src="{URL}neskhons.js"></script>'
  if 'id="E29-guide"' in body:
   assets+=f'<link rel="stylesheet" href="{URL}pedi-osiris.css"><script defer src="{URL}pedi-osiris.js"></script>'
  return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · 博物馆札记 | Merton</title><meta name="description" content="{meta}"><link rel="canonical" href="https://qm2.github.io{canonical}"><meta property="og:title" content="{e(title)}"><meta property="og:image" content="{photos[og]['variants'][-1]['url']}"><link rel="stylesheet" href="/museum-notes/museum.css"><link rel="stylesheet" href="/museum-notes/caravaggio/caravaggio.css"><link rel="stylesheet" href="{URL}egypt.css"><script src="/museum-notes/caravaggio/caravaggio.js" defer></script><script src="{URL}egypt.js" defer></script>{assets}</head><body class="eg-page" id="top"><a class="skip-link" href="#main">跳至正文</a><header class="site-header"><a class="signature" href="/museum-notes/">Merton</a><nav aria-label="古埃及艺术导览">{links}</nav></header><main class="wrap" id="main">{learning}{body}</main><footer class="site-footer wrap"><a href="/museum-notes/">← 博物馆札记</a><span>现场摄影与札记 / Merton</span><a href="#top">回到顶部 ↑</a></footer>{LIGHTBOX}</body></html>'''
 def write(route,title,body,og='3880'):
  path=BASE/route;path.mkdir(parents=True,exist_ok=True);(path/'index.html').write_text(page(title,body,'/museum-notes/ancient-egypt/'+(route+'/' if route else ''),og))
 def heading(title,sub='',eye='HOUSES OF ETERNITY'):
  return f'<header class="eg-heading"><p class="eyebrow">{eye}</p><h1>{title}</h1>{"<p class=eg-deck>"+sub+"</p>" if sub else ""}</header>'
 def block(b):
  k=b['kind']
  if k=='p':return '<p>'+e(b['text'])+ref(b.get('refs',[]))+'</p>'
  if k=='h':return '<h2>'+e(b['text'])+'</h2>'
  if k=='photo':return photo(b['photo'],b.get('caption'))
  if k=='triple':return '<div class="eg-triple compare-group">'+''.join(photo(i,c) for i,c in zip(b['photos'],b['captions']))+'</div><p class="eg-small">三张照片各按自然比例显示，未作等比例尺寸换算。</p>'
  if k=='pair':return '<div class="eg-pair compare-group">'+''.join(photo(i,c) for i,c in zip(b['photos'],b['captions']))+'</div>'
  if k=='works':return cards(b['ids'])
  if k=='note':return '<details class="eg-note"><summary>'+e(b['title'])+'</summary><p>'+e(b['text'])+ref(b.get('refs',[]))+'</p></details>'
  if k=='structure':return '<figure class="eg-structure"><figcaption>三层如何相套 · 关系示意，非尺寸复原</figcaption><div class="eg-shell"><strong>箱形外棺 · 96.4.1</strong><div class="eg-shell"><strong>外层人形棺 · 96.4.2</strong><div class="eg-shell"><strong>内层人形棺 · 96.4.3</strong><span>身体安放于其中</span></div></div></div></figure>'
  if k=='layers':return '<ol class="eg-layers">'+''.join('<li><h3>'+e(t)+'</h3><p>'+e(x)+'</p></li>' for t,x in b['items'])+'</ol>'
  raise ValueError(k)
 def source_notes():
  return '<details class="eg-note" id="sources"><summary>资料与照片</summary><p>Merton 摄于各馆。年代参照展签与馆藏档案，分歧见各件说明。</p><p>历史背景主要参考大都会《古埃及艺术》教育读本相关段落、中王国专题与UCL年代框架；分期边界随研究体系略有差异，作品自身年代仍依逐件记录。</p>'+ref(['belief','middle','chronology'])+'<p>Meret-it-es 保护研究：Garland、Bernstein与Rogers，2015，102—113页。</p></details>'
 all_works=works+load('collection')
 prepare(all_works,ed,knowledge)
 parent=collection(all_works,gallery['picks'],all_museums,lambda *a,**kw:object_card(*a,**kw,root=True),ref)
 write('','古埃及艺术',parent,'n5795')
 # The same records power both the selection and the complete catalogue.
 body=heading('永恒的居所',e(gallery['intro']),'古埃及棺椁艺术 &nbsp; / &nbsp; HOUSES OF ETERNITY')
 picks=gallery['picks']
 groups=[dict(id='picks',title='棺椁精选',works=picks)]+gallery['groups']
 body+='<nav class="eg-switch" aria-label="按形制看作品" id="collection">'
 for group in groups:
  ids=group['works']
  body+=f'<a id="{group["id"]}" href="#{group["id"]}" data-works="{" ".join(ids)}" hidden>{group["title"]} <small>{len(ids)}</small></a>'
 body+=f'<a class="eg-all" href="atlas/">完整图录 · {len(works)} →</a></nav>'
 body+='<div class="eg-catalogue eg-selection" aria-label="亲见作品">'
 for i,wid in enumerate(dict.fromkeys(wid for g in groups for wid in g['works'])):
  body+=object_card(W[wid],True,i<3)
 body+=f'</div><div class="eg-after"><a href="#collection">回到分类 ↑</a><a href="atlas/?museum=mfah#catalogue">休斯顿美术馆 · {counts["mfah"]} 条</a><a href="atlas/">完整图录 · {len(works)} 条 →</a></div>'
 body+='<section class="eg-study" id="chapters"><h2>专题细读</h2>'
 body+='<a class="eg-early" href="old-kingdom-mummy/">侧卧四千年 · 古王国的亚麻布与棺底 ↗</a>'
 for c in ed['chapters']:
  after='<p>'+c['after']+'</p>' if c['after'] else ''
  reading=next((r for r in ed['readings'] if r['slug']==c['reading']),None)
  readlink=f'<a class="eg-read" href="{reading["slug"]}/">细读 · {reading["title"]} →</a>' if reading else ''
  body+=f'<details class="eg-essay" id="{c["id"]}"><summary>{c["title"]}<span class="eg-toggle" aria-hidden="true">＋</span></summary><div class="eg-chapter-lead">{photo(c["photo"])}<div class="eg-prose"><p>{c["intro"]}</p>{after}{ref(c["works"][:2])}{readlink}</div></div>'
  if c['id']=='cosmos':body+=f'<details class="eg-note"><summary>一口棺，也可能有两位使用者</summary><div class="eg-inset">{photo("3855")}<p>Tanakhtnettahat 曾在卡纳克（Karnak）的阿蒙（Amun）神庙歌唱。后来，配套棺底上的名字被改为 Ta-Aset。棺盖上的精细图像保留下来，棺底的文字却指向另一段使用史。{ref(["E09","reuse"])}</p></div></details>'
  if c['id']=='materials':body+=f'<div class="eg-pair compare-group">{photo("3837","Sedem：托勒密时期的木棺，保持人形与祷文。")}{photo("3902","克利夫兰复合材料外壳：金色脸庞、古老神祇与凉鞋。")}</div>'
  body+= '<details class="eg-note"><summary>这一章的作品资料与展签</summary>'+cards(c['works'])+'</details></details>'
 body+='</section>'+guide_nav(URL)+source_notes();write('coffins','永恒的居所｜Houses of Eternity',body)
 # Substantial readings with canonical object links and reciprocal navigation.
 for r in ed['readings']:
  body=f'<nav class="eg-breadcrumb"><a href="{URL}">永恒的居所</a> / 重点精读</nav>'+heading(r['title'],r['subtitle'])+photo(r['photo'],hero=True)+'<article class="eg-article">'+''.join(block(b) for b in r['blocks'])+'</article>'
  body+='<section class="eg-section"><h2>作品资料与现场展签</h2>'+cards(r['works'])+'</section>'+f'<nav class="eg-next"><a href="{URL}#chapters">← 回到专题细读</a><a href="{URL}guide/">认识这些宗教图像 →</a></nav>'
  write('coffins/'+r['slug'],r['title']+'｜永恒的居所',body,'3880' if r.get('sensitive') else r['photo'])
 # Shared data drives historical, typological, religious and geographical routes.
 build_guides(TOPIC,URL,works,ed,knowledge,photo,card,cards,ref,write,heading)
 # Museum map from Natural Earth; city labels are numbered to avoid overlapping text.
 land=json.loads((ROOT/'museum-notes/homer/data/ne_110m_land.geojson').read_text())
 def map_svg(bounds,ids,title):
  lo,la,hi,ha=bounds;c=math.cos(math.radians((la+ha)/2));sx=640/((hi-lo)*c);sy=310/(ha-la);scale=min(sx,sy)
  xy=lambda lon,lat:((lon-lo)*c*scale+20,(ha-lat)*scale+20)
  width=(hi-lo)*c*scale+40;height=(ha-la)*scale+40;paths=[]
  for f in land['features']:
   g=f['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
   for poly in polys:
    for ring in poly:
     if not any(lo-5<=x<=hi+5 and la-5<=y<=ha+5 for x,y in ring):continue
     paths.append('<path d="'+' '.join(('M' if j==0 else 'L')+f'{xy(x,y)[0]:.1f},{xy(x,y)[1]:.1f}' for j,(x,y) in enumerate(ring))+' Z"/>')
  markers=''
  for j,m in enumerate(museums,1):
   if m['id'] not in ids:continue
   x,y=xy(m['longitude'],m['latitude'])
   if m['city']=='休斯顿':
    dx,dy=(15,12) if m['id']=='hmns' else (-4,-22)
    markers+=f'<line x1="{x}" y1="{y}" x2="{x+dx}" y2="{y+dy}" stroke="currentColor"/>'
    x+=dx;y+=dy
   markers+=f'<a href="?museum={m["id"]}#catalogue" data-museum="{m["id"]}" aria-label="{m["city"]}，{m["name"]}，{counts[m["id"]]}条记录"><circle class="eg-map-hit" cx="{x}" cy="{y}" r="15"/><circle cx="{x}" cy="{y}" r="9"/><text x="{x}" y="{y+3.5}" text-anchor="middle">{j}</text><title>{m["name"]}</title></a>'
  return f'<figure class="eg-map"><figcaption>{title}</figcaption><svg viewBox="0 0 {width:.1f} {height:.1f}" role="group" aria-label="{title}观看博物馆地图"><g class="eg-land">{"".join(paths)}</g><g class="eg-markers">{markers}</g></svg></figure>'
 body=heading('棺椁图录',f'{len(museums)} 家博物馆 · {len(works)} 条记录，含一组西顿石棺对照','HOUSES OF ETERNITY &nbsp; / &nbsp; CATALOGUE')
 body+='<details id="map" class="eg-fold"><summary>观看地图<span class="eg-toggle" aria-hidden="true">＋</span></summary><p class="eg-small">圆点标出观看地点。选择馆名可查看作品，两幅地图尺度不同。</p><div class="eg-map-pair">'+map_svg([-105,24,-68,45],[m['id'] for m in museums if m['longitude']<0 and m['longitude']<-60],'美国')+map_svg([-7,37,20,54],['louvre','vatican'],'欧洲 · 巴黎与梵蒂冈')+'</div><div class="eg-museum-list">'
 for j,m in enumerate(museums,1):body+=f'<a data-museum="{m["id"]}" href="?museum={m["id"]}#catalogue"><span>{j:02d} · {m["city"]}</span>{m["name"]}<small lang="en">{e(institutions[m["name"]])}</small><small>{counts[m["id"]]}条记录</small></a>'
 body+='</div><p class="eg-small">底图：<a href="https://www.naturalearthdata.com/about/terms-of-use/">Natural Earth，公有领域</a>；休斯顿两馆以引线分开标示。</p></details>'
 body+='<details class="eg-fold" id="years"><summary>按年代浏览<span class="eg-toggle" aria-hidden="true">＋</span></summary><div class="eg-section-head"><div><p class="eg-small">从古王国到罗马时期。</p></div><div class="eg-stepper"><button id="eg-prev" aria-label="向前看两条">← 前一点</button><button id="eg-next" aria-label="向后看两条">后一点 →</button></div></div><div class="eg-ribbon" tabindex="0" role="region" aria-label="年代作品，可左右滑动或用上方按钮">'
 for w in sorted(works,key=lambda w:w['start']):
  body+=f'<div class="eg-time-card" data-work="{w["id"]}" data-museum="{w["museum_id"]}" data-period="{w["period"]}">{card(w)}</div>'
 body+='</div></details><section id="catalogue" aria-label="筛选与图录"><form class="eg-filters" role="search"><label>名称、编号或地点<input id="eg-search" type="search" placeholder="例如：Meret、萨卡拉、灰泥"></label><label>观看博物馆<select id="eg-museum"><option value="all">全部博物馆</option>'+''.join(f'<option value="{m["id"]}">{m["city"]} · {m["name"]}</option>' for m in museums)+'</select></label><label>时期<select id="eg-period"><option value="all">全部时期</option>'
 periodnames={'old':'古王国','middle':'中王国','new':'新王国','intermediate':'第三中间期／第25王朝','late':'晚期','late-ptolemaic':'晚期至托勒密','ptolemaic':'托勒密时期','transition':'托勒密至罗马','roman':'罗马时期','comparison':'地中海对照'}
 body+=''.join(f'<option value="{k}">{v}</option>' for k,v in periodnames.items())+'</select></label><label>材料与类型<select id="eg-type"><option value="all">全部类型</option>'+''.join(f'<option>{e(t)}</option>' for t in sorted(set(w['type'] for w in works)))+'</select></label><button type="reset">清除筛选</button></form><p id="eg-count" aria-live="polite">全部记录</p><p id="eg-empty" hidden>没有符合条件的作品。试试减少一个筛选条件。</p><div class="eg-catalogue">'
 body+=''.join(object_card(w) for w in sorted(works,key=lambda w:(w['period']=='comparison',w['start'])))
 body+='</div></section>'+source_notes();write('coffins/atlas','所见图录与地图｜永恒的居所',body)
 home=ROOT/'museum-notes/index.html';s=home.read_text();pattern=r'<!-- ancient-egypt-entry -->.*?<!-- /ancient-egypt-entry -->'
 entry=f'''<!-- ancient-egypt-entry --><a class="issue-link" href="ancient-egypt/"><img src="{photos['3880']['variants'][0]['url']}" width="{photos['3880']['width']}" height="{photos['3880']['height']}" loading="lazy" style="object-fit:contain" alt="Meret-it-es金色面容的内棺，纳尔逊美术馆，Merton摄"><div><p class="eyebrow">ANCIENT EGYPTIAN ART</p><h2>古埃及艺术</h2><p>从墓室墙上的一场狩猎，到彩绘木棺里的一轮朝阳。</p><p class="issue-meta">{sum(w["period"]!="comparison" for w in all_works)} 件（组） · {len(all_museums)} 家博物馆<br>精选 / 门类 / 历史时间线</p><span class="text-link">进入古埃及艺术 →</span></div></a><!-- /ancient-egypt-entry -->'''
 anchor='</section>\n<section class="future-collections"'
 if re.search(pattern,s,re.S):s=re.sub(pattern,lambda _:entry,s,count=1,flags=re.S)
 else:
  assert anchor in s
  s=s.replace(anchor,entry+anchor,1)
 home.write_text(s)
 print(f'Egypt: {len(all_works)} records including comparisons, {len(all_museums)} museums, 7 readings; 15 pages and homepage entry built.')
if __name__=='__main__':build()
