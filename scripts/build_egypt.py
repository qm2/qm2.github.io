"""Build Ancient Egyptian Art and Houses of Eternity from curated public data."""
from pathlib import Path
from html import escape as e
from collections import Counter
import json,re,math
from build_homer import LIGHTBOX
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/ancient-egypt';TOPIC=BASE/'coffins';URL='/museum-notes/ancient-egypt/coffins/'
def build():
 load=lambda n:json.loads((TOPIC/'data'/f'{n}.json').read_text())
 works=load('works');W={w['id']:w for w in works};photos=load('photos');ed=load('editorial');museums=load('museums');M={m['id']:m for m in museums};counts=Counter(w['museum_id'] for w in works)
 def ref(keys):
  return '<span class="eg-refs">'+ ' · '.join(f'<a href="{e(ed["sources"][k]["url"])}" target="_blank" rel="noopener">{e(ed["sources"][k]["label"])} ↗</a>' for k in keys if k in ed['sources'])+'</span>' if keys else ''
 def image(pid,hero=False,small=False):
  m=photos[pid];vs=m['variants'];v=next((v for v in vs if v['width'] >= (400 if small else 960)),vs[-1])
  return f'<img src="{v["url"]}" srcset="{", ".join(v["url"]+" "+str(v["width"])+"w" for v in vs)}" sizes="(max-width:650px) 90vw, {"420px" if small else "850px"}" width="{m["width"]}" height="{m["height"]}" alt="{e(m["caption"]+" · Merton现场摄影")}" loading="{"eager" if hero else "lazy"}" {"fetchpriority=high" if hero else ""} decoding="async">'
 def photo(pid,caption=None,hero=False):
  m=photos[pid];cap=caption or m['caption'];maxw=min(960,round(690*m['width']/m['height']),m['width'])
  html=f'<figure class="eg-photo" style="--image-width:{maxw}px"><a href="{m["original_url"]}" data-photo="{pid}" data-caption="{e(cap+" · Merton现场摄影")}" aria-label="放大：{e(cap)}">{image(pid,hero)}</a><figcaption>{e(cap)}<span>Merton现场摄影 · 点击查看完整照片</span></figcaption></figure>'
  return '<details class="eg-note eg-sensitive"><summary>另一侧的外棺（背景含人类遗存）</summary>'+html+'</details>' if m.get('background_remains') else html
 def card(w):
  visual='<span class="eg-text-thumb">葬具与身体<br><small>照片在资料中主动展开</small></span>' if w['sensitive'] else image(w['main'],small=True)
  return f'<a class="eg-mini" href="{URL}atlas/#{w["id"]}"><span class="eg-mini-image">{visual}</span><strong>{e(w["title"])}</strong><small>{e(w["date"])}<br>{e(M[w["museum_id"]]["name"])}</small></a>'
 def cards(ids):return '<div class="eg-cards">'+''.join(card(W[i]) for i in ids)+'</div>'
 def page(title,body,canonical,og='3880'):
  return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · 博物馆札记 | Merton</title><meta name="description" content="通过亲见的古埃及葬具，理解身体、名字与通往来世的图像。"><link rel="canonical" href="https://qm2.github.io{canonical}"><meta property="og:title" content="{e(title)}"><meta property="og:image" content="{photos[og]['variants'][-1]['url']}"><link rel="stylesheet" href="/museum-notes/museum.css"><link rel="stylesheet" href="/museum-notes/caravaggio/caravaggio.css"><link rel="stylesheet" href="{URL}egypt.css"><script src="/museum-notes/caravaggio/caravaggio.js" defer></script><script src="{URL}egypt.js" defer></script></head><body class="eg-page" id="top"><a class="skip-link" href="#main">跳至正文</a><header class="site-header"><a class="signature" href="/museum-notes/">Merton</a><nav aria-label="古埃及艺术导览"><a href="/museum-notes/ancient-egypt/">古埃及艺术</a><a href="{URL}">永恒的居所</a><a href="{URL}guide/">历史与图像</a><a href="{URL}atlas/">所见图录与地图</a></nav></header><main class="wrap" id="main">{body}</main><footer class="site-footer wrap"><a href="/museum-notes/">← 博物馆札记</a><span>现场摄影与札记 / Merton</span><a href="#top">回到顶部 ↑</a></footer>{LIGHTBOX}</body></html>'''
 def write(route,title,body,og='3880'):
  path=BASE/route;path.mkdir(parents=True,exist_ok=True);(path/'index.html').write_text(page(title,body,'/museum-notes/ancient-egypt/'+(route+'/' if route else ''),og))
 def heading(title,sub='',eye='HOUSES OF ETERNITY'):
  return f'<header class="eg-heading"><p class="eyebrow">{eye}</p><h1>{title}</h1>{"<p class=eg-deck>"+sub+"</p>" if sub else ""}</header>'
 def block(b):
  k=b['kind']
  if k=='p':return '<p>'+e(b['text'])+ref(b.get('refs',[]))+'</p>'
  if k=='h':return '<h2>'+e(b['text'])+'</h2>'
  if k=='photo':return photo(b['photo'],b.get('caption'))
  if k=='sensitive-photo':return '<details class="eg-note eg-sensitive"><summary>查看现场照片（含人类遗存）</summary>'+photo(b['photo'])+'</details>'
  if k=='triple':return '<div class="eg-triple compare-group">'+''.join(photo(i,c) for i,c in zip(b['photos'],b['captions']))+'</div><p class="eg-small">三张照片各按自然比例显示，未作等比例尺寸换算。</p>'
  if k=='pair':return '<div class="eg-pair compare-group">'+''.join(photo(i,c) for i,c in zip(b['photos'],b['captions']))+'</div>'
  if k=='works':return cards(b['ids'])
  if k=='note':return '<details class="eg-note"><summary>'+e(b['title'])+'</summary><p>'+e(b['text'])+ref(b.get('refs',[]))+'</p></details>'
  if k=='layers':return '<ol class="eg-layers">'+''.join('<li><h3>'+e(t)+'</h3><p>'+e(x)+'</p></li>' for t,x in b['items'])+'</ol>'
  raise ValueError(k)
 def source_notes():
  return '<details class="eg-note" id="sources"><summary>资料与照片</summary><p>作品与展签均为Merton现场摄影。对象资料以展签、馆方档案和随照片整理的研究为基础；不同年代记录在各件资料中保留。图像解释注明馆方依据，未从照片自行释读古代文字。</p><p>照片保留现场光线与反光，网页使用裁去部分环境的展示图，点击可查看完整画面。人物姓名没有可靠通行中文译名时，保留原文。</p><p>历史背景主要参考大都会《古埃及艺术》教育读本相关段落、中王国专题与UCL年代框架；分期边界随研究体系略有差异，作品自身年代仍依逐件记录。</p>'+ref(['belief','middle','chronology'])+'<p>Meret-it-es保护研究：Garland、Bernstein与Rogers，2015，102—113页。这里列作继续阅读，不作为已经通读的技术依据。</p></details>'
 # Expandable parent entrance, with one actual chapter and no empty placeholders.
 intro=''.join('<p>'+e(p)+'</p>' for p in ed['intro'])
 parent=heading('古埃及艺术','从亲见的文物，走近身体、信仰与时间','ANCIENT EGYPTIAN ART')+f'<div class="eg-parent-feature"><div>{photo("3880",hero=True)}</div><div><p class="eyebrow">第一篇 / HOUSES OF ETERNITY</p><h2>永恒的居所</h2><p class="eg-deck">古埃及棺椁与通往来世的艺术</p><div class="eg-prose">{intro}</div><a class="eg-read" href="coffins/">从这里开始阅读 →</a><p class="eg-small">{len(works)}条作品与组合记录 · {len(museums)}家亲见博物馆</p><p><a href="coffins/guide/">历史与宗教图像</a> · <a href="coffins/atlas/">地图、年代与图录</a></p></div></div>'
 write('','古埃及艺术',parent)
 # Narrative homepage.
 body=f'<section class="eg-opening"><div><p class="eyebrow">ANCIENT EGYPTIAN ART / 01</p><h1>永恒的居所<span>Houses of Eternity</span></h1><p class="eg-deck">古埃及棺椁与通往来世的艺术</p><div class="eg-prose">{intro}</div><p class="eg-small">{len(works)}条作品与组合记录 · {len(museums)}家博物馆</p><a class="eg-read" href="#chapters">沿七个段落慢慢看 ↓</a></div>{photo("3880","Meret-it-es内棺 · 约公元前380—250年 · 纳尔逊—阿特金斯美术馆",True)}</section>'
 body+='<nav class="eg-section-nav" id="chapters" aria-label="七章阅读目录">'+''.join(f'<a href="#{c["id"]}"><span>{c["number"]}</span>{c["title"]}</a>' for c in ed['chapters'])+'</nav>'
 body+=f'<aside class="eg-guide-entry"><div><h2>先认一认时间与图像</h2><p>箱形与人形，金色面容与写实肖像，并不是互相替换的单行道。</p></div><a href="guide/">历史与观看 →</a><a href="atlas/">所见地图与图录 →</a></aside>'
 body+=f'<aside class="eg-early-entry"><p class="eyebrow">更早的起点 / OLD KINGDOM</p><h2>侧卧四千年</h2><p>在埃默里，一具古王国木乃伊仍保留着侧卧的姿态。先从亚麻布与棺底看起，再走近后面的彩绘棺。</p><a class="eg-read" href="old-kingdom-mummy/">身体怎样被保存，又怎样被重新支撑 →</a></aside>'
 for c in ed['chapters']:
  after='<p>'+c['after']+'</p>' if c['after'] else ''
  readlink=f"<a class='eg-read' href='{c['reading']}/'>进入重点精读 →</a>" if c['reading'] else ''
  body+=f'<section class="eg-chapter" id="{c["id"]}"><header><p class="eyebrow">{c["number"]} / {c["subtitle"]}</p><h2>{c["title"]}</h2></header><div class="eg-chapter-lead">{photo(c["photo"])}<div class="eg-prose"><p>{c["intro"]}</p>{after}{ref(c["works"][:2])}{readlink}</div></div>'

  if c['id']=='cosmos':body+=f'<details class="eg-note"><summary>一口棺，也可能有两位使用者</summary><div class="eg-inset">{photo("3855")}<p>Tanakhtnettahat曾在卡纳克阿蒙神庙歌唱。后来，配套棺底上的名字被改为Ta-Aset。棺盖上的精细图像保留下来，棺底的文字却指向另一段使用史。{ref(["E09","reuse"])}</p></div></details>'
  if c['id']=='materials':body+=f'<div class="eg-pair compare-group">{photo("3837","Sedem：托勒密时期的木棺，保持人形与祷文。")}{photo("3902","克利夫兰复合材料外壳：金色脸庞、古老神祇与凉鞋。")}</div>'
  body+= '<details class="eg-note"><summary>这一章的作品资料与展签</summary>'+cards(c['works'])+'</details></section>'
 body+=source_notes();write('coffins','永恒的居所｜Houses of Eternity',body)
 # Substantial readings with canonical object links and reciprocal navigation.
 for r in ed['readings']:
  body=f'<nav class="eg-breadcrumb"><a href="{URL}">永恒的居所</a> / 重点精读</nav>'+heading(r['title'],r['subtitle'])+('' if r.get('sensitive') else photo(r['photo'],hero=True))+'<article class="eg-article">'+''.join(block(b) for b in r['blocks'])+'</article>'
  body+='<section class="eg-section"><h2>作品资料与现场展签</h2>'+cards(r['works'])+'</section>'+f'<nav class="eg-next"><a href="{URL}">← 返回七章阅读</a><a href="{URL}guide/">认识这些宗教图像 →</a></nav>'
  write('coffins/'+r['slug'],r['title']+'｜永恒的居所',body,'3880' if r.get('sensitive') else r['photo'])
 # History and illustrated reference entries.
 body=heading('历史与观看','让一具棺，回到更长的时间里','TIME / BELIEF / LOOKING')+'<p class="eg-prose">先看形制、材料与身体，再看图像和名字。下面的时期按阅读顺序排列，并非按年数等比例绘制；各传统之间会重叠，王朝更替也不会让工艺在一夜间改变。</p>'
 body+='<nav class="eg-pills" aria-label="历史时期">'+''.join(f'<a href="#{p["id"]}">{p["title"]}</a>' for p in ed['periods'])+'</nav><div class="eg-periods">'
 for p in ed['periods']:
  periodref=ref(['old'] if p['id']=='old' else ['middle'] if p['id']=='middle' else ['chronology'])
  body+=f'<details class="eg-period" id="{p["id"]}"><summary><span class="eg-period-date">{p["date"]}</span><strong>{p["title"]}</strong><span class="eg-toggle" aria-hidden="true">＋</span></summary><div><p>{p["text"]}</p>{cards(p["works"]) if p["works"] else ""}{periodref}</div></details>'
 body+='</div><section class="eg-section" id="symbols"><h2>认识图像与来世的语言</h2><p class="eg-prose">先记住它在作品上的位置，再记住名字。图像线索需要结合文字与具体器物理解，同样的翅膀并不总属于同一位女神。</p><label class="eg-search-label">查找名字、符号或含义<input type="search" id="eg-guide-search" placeholder="例如：努特、太阳、ba、复合材料"></label><p id="eg-guide-count" aria-live="polite"></p>'
 for g in ed['glossary']:
  body+=f'<details class="eg-glossary" id="{g["id"]}" data-search="{e(" ".join(str(v) for v in g.values()))}"><summary><span><strong>{g["title"]}</strong><small>{g["memory"]}</small></span><span class="eg-toggle" aria-hidden="true">＋</span></summary><div class="eg-inset"><div>{card(W[g["work"]])}</div><div><p>{g["text"]}</p><p><strong>在照片里找：</strong>{g["look"]}</p>{ref([g["source"]])}</div></div></details>'
 body+='</section><section class="eg-section eg-prose"><h2>下次走进展厅，可以先问四个问题</h2><ol><li>它包围的是身体、另一具棺，还是身体的某个部位？</li><li>眼睛、脚与棺内图像，让我们怎样推想它的朝向？</li><li>哪些部分在塑造一个人，哪些部分让这个人成为神圣存在？</li><li>今天同柜的东西，是原套、借展组合，还是研究后的重新陈列？</li></ol><p>拍下整件、可见的侧面和完整展签，尤其保留馆藏号。以后再次相遇，就能把观察接在同一条记录上。</p></section>'+source_notes();write('coffins/guide','历史与观看｜永恒的居所',body)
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
   markers+=f'<a href="?museum={m["id"]}#catalogue" data-museum="{m["id"]}" aria-label="{m["city"]}，{m["name"]}，{counts[m["id"]]}条记录"><circle class="eg-map-hit" cx="{x}" cy="{y}" r="15"/><circle cx="{x}" cy="{y}" r="9"/><text x="{x}" y="{y+3.5}" text-anchor="middle">{j}</text><title>{m["name"]}</title></a>'
  return f'<figure class="eg-map"><figcaption>{title}</figcaption><svg viewBox="0 0 {width:.1f} {height:.1f}" role="group" aria-label="{title}观看博物馆地图"><g class="eg-land">{"".join(paths)}</g><g class="eg-markers">{markers}</g></svg></figure>'
 body=heading('所见图录','博物馆地图 · 沿年代重看 · 作品与展签','ATLAS / TIMELINE / CATALOGUE')+f'<p class="eg-prose">{len(works)}条作品与组合记录，连接{len(museums)}家亲见博物馆。成套葬具与同柜组合各按一条记录浏览；点开作品可看照片、展签与具体收藏信息。</p>'
 body+='<section id="map" class="eg-map-section"><h2>相遇在这些展厅</h2><p class="eg-small">圆点表示实际观看的博物馆，非古代出土地。两幅地图尺度不同；选择馆名，查看对应作品。</p><div class="eg-map-pair">'+map_svg([-105,24,-68,45],[m['id'] for m in museums if m['longitude']<0 and m['longitude']<-60],'美国 · 九家博物馆')+map_svg([-7,37,20,54],['louvre','vatican'],'欧洲 · 巴黎与梵蒂冈')+'</div><div class="eg-museum-list">'
 for j,m in enumerate(museums,1):body+=f'<a data-museum="{m["id"]}" href="?museum={m["id"]}#catalogue"><span>{j:02d} · {m["city"]}</span>{m["name"]}<small>{counts[m["id"]]}条记录</small></a>'
 body+='</div><p class="eg-small">底图：<a href="https://www.naturalearthdata.com/about/terms-of-use/">Natural Earth，公有领域</a>；博物馆坐标仅用于定位。</p></section>'
 body+='<section class="eg-section" id="years"><div class="eg-section-head"><div><h2>沿年代重看</h2><p class="eg-small">按年代范围的起点排序；卡片等宽，不代表年代长短。</p></div><div class="eg-stepper"><button id="eg-prev" aria-label="向前看两条">← 前一点</button><button id="eg-next" aria-label="向后看两条">后一点 →</button></div></div><div class="eg-ribbon" tabindex="0" role="region" aria-label="年代作品，可左右滑动或用上方按钮">'
 for w in sorted(works,key=lambda w:w['start']):
  body+=f'<div class="eg-time-card" data-work="{w["id"]}" data-museum="{w["museum_id"]}" data-period="{w["period"]}">{card(w)}</div>'
 body+='</div></section><section class="eg-section" id="catalogue"><h2>每一件，慢慢看</h2><form class="eg-filters" role="search"><label>名称、编号或地点<input id="eg-search" type="search" placeholder="例如：Meret、萨卡拉、灰泥"></label><label>观看博物馆<select id="eg-museum"><option value="all">全部博物馆</option>'+''.join(f'<option value="{m["id"]}">{m["city"]} · {m["name"]}</option>' for m in museums)+'</select></label><label>时期<select id="eg-period"><option value="all">全部时期</option>'
 periodnames={'old':'古王国','middle':'中王国','intermediate':'第三中间期／第25王朝','late':'晚期','late-ptolemaic':'晚期至托勒密','ptolemaic':'托勒密时期','transition':'托勒密至罗马','roman':'罗马时期','comparison':'地中海对照'}
 body+=''.join(f'<option value="{k}">{v}</option>' for k,v in periodnames.items())+'</select></label><label>形制与材料<select id="eg-type"><option value="all">全部类型</option>'+''.join(f'<option>{e(t)}</option>' for t in sorted(set(w['type'] for w in works)))+'</select></label><button type="reset">清除筛选</button></form><p id="eg-count" aria-live="polite">全部记录</p><p id="eg-empty" hidden>没有符合条件的作品。试试减少一个筛选条件。</p><div class="eg-catalogue">'
 for w in works:
  search=' '.join([w['id'],w['title'],w['english'],w['date'],w['origin'],w['accession'],w['material'],M[w['museum_id']]['name'],M[w['museum_id']]['city']]);m=M[w['museum_id']]
  thumb='<span class="eg-text-thumb">葬具与身体<small>图片在详情中主动展开</small></span>' if w['sensitive'] else image(w['main'],small=True)
  body+=f'<details class="eg-object" id="{w["id"]}" data-search="{e(search)}" data-museum="{w["museum_id"]}" data-period="{w["period"]}" data-type="{w["type"]}"><summary><span class="eg-cover">{thumb}</span><span class="eg-card-copy"><small>{w["type"]}</small><strong>{w["title"]}</strong><span>{w["date"]}</span><span>{m["name"]}</span><small>{w["accession"]}</small><span class="eg-expand">展开资料与照片 ＋</span></span></summary><div class="eg-object-body"><p class="eg-small">{w["english"]}</p><p>{w["text"]}</p><dl>'
  for dt,dd in [('年代',w['date']),('材料',w['material']),('收藏',w['owner']),('亲见地点',m['name']+'，'+m['city']),('编号',w['accession']),('古代地点',w['origin'])]:body+=f'<dt>{dt}</dt><dd>{dd}</dd>'
  body+='</dl>'
  if w['note']:body+='<p class="eg-small">'+w['note']+'</p>'
  body+=ref([w['id']]+(['nesykhonsu'] if w['id']=='E23' else []))
  if not w['source']:body+='<p class="eg-small">基本资料据下方现场展签。</p>'
  readinglinks=[r for r in ed['readings'] if w['id'] in r['works']]
  if readinglinks:body+='<p>'+''.join(f'<a class="eg-read" href="../{r["slug"]}/">精读：{r["title"]} →</a>' for r in readinglinks)+'</p>'
  group='<div class="compare-group eg-object-photos">'+''.join(photo(pid) for pid in [w['main']]+w['extras'])+'</div>'
  body+=('<details class="eg-note eg-sensitive"><summary>查看现场照片（含人类遗存）</summary>'+group+'</details>') if w['sensitive'] else group
  if w['labels']:body+='<details class="eg-note"><summary>现场展签 · '+str(len(w['labels']))+'张</summary><div class="eg-labels compare-group">'+''.join(photo(pid) for pid in w['labels'])+'</div></details>'
  body+=f'<p class="eg-small"><a href="../guide/">历史与图像</a> · <a href="#map">回到观看地图</a></p></div></details>'
 body+='</div></section>'+source_notes();write('coffins/atlas','所见图录与地图｜永恒的居所',body)
 home=ROOT/'museum-notes/index.html';s=home.read_text();s=re.sub(r'<!-- ancient-egypt-entry -->.*?<!-- /ancient-egypt-entry -->','',s,flags=re.S)
 entry=f'''<!-- ancient-egypt-entry --><a class="issue-link" href="ancient-egypt/"><img src="{photos['3880']['variants'][0]['url']}" width="{photos['3880']['width']}" height="{photos['3880']['height']}" loading="lazy" style="object-fit:contain" alt="Meret-it-es金色面容的内棺，纳尔逊美术馆，Merton摄"><div><p class="eyebrow">ANCIENT EGYPTIAN ART</p><h2>古埃及艺术<br>永恒的居所</h2><p>从木箱上的双眼，走到与我们对视的面容。以亲见葬具理解身体、名字与通往来世的图像。</p><p class="issue-meta">七章阅读 · 六篇重点精读<br>历史与宗教图像 / 所见地图与图录</p><span class="text-link">进入古埃及艺术 →</span></div></a><!-- /ancient-egypt-entry -->'''
 anchor='</section>\n<section class="future-collections"';assert anchor in s;home.write_text(s.replace(anchor,entry+anchor,1))
 print(f'Egypt: {len(works)} records, {len(museums)} museums, 6 readings; 10 pages and homepage entry built.')
if __name__=='__main__':build()
