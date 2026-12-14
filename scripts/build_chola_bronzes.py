"""Author's Chola bronze notebook: one identity per work/ensemble, shared atlas data."""
from pathlib import Path
from html import escape as e
import json,re,hashlib
from build_homer import LIGHTBOX
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'museum-notes/chola-bronzes'
URL='/museum-notes/chola-bronzes/'
TITLE='朱罗青铜造像'
GROUPS={'core':'朱罗时期','pre_chola':'前朱罗对照','extension':'晚期与延续','modern':'近代对照'}
def load(n):return json.loads((BASE/'data'/f'{n}.json').read_text())
def build():
 works=load('catalogue');by={w['id']:w for w in works};media=load('media');sources=load('sources');museums=load('museums');mb={m['museum_id']:m for m in museums};readings=load('readings');stories=load('stories');chapters=load('chapters');details=load('details')
 # Only the author's window photograph is cleared for this ensemble.
 pair=by['c20']
 approved={str(n) for w in works for n in w['photos']}
 if pair['photos']!=[3352] or pair['photo']!=3352 or pair.get('label') or pair['source_ids']!=['CMA-PAIR']:
  raise ValueError('Use only the window portrait and the museum record for the Cleveland pair')
 if set(media)!=approved or {n for n,m in media.items() if m.get('source_folder','').startswith('C20_')}!={'3352'}:
  raise ValueError('Photo index contains material outside the approved catalogue')
 gallery=load('gallery')
 themes=gallery['themes']
 features=gallery['features']
 selections={f['slug']:f['works'] for f in features}
 comparisons=load('comparisons')
 for comp in comparisons:
  if 'feature' in comp:comp['works']=selections[comp['feature']]
 for w in works:
  if not w.get('measurements'):continue
  parts=[]
  for m in w['measurements']:
   prefix={'overall':'通高','figure':'像高','diameter':'直径','base':'高'}[m['kind']]
   if m['source'] not in w['source_ids']:raise ValueError(f"Missing measurement source for {w['id']}")
   if len(m['cm'])>1:prefix=' ' if m['part'] else ''
   parts.append(m['part']+prefix+' × '.join(map(str,m['cm']))+'厘米')
  w['dimensions']='，'.join(parts)
 def height(w):
  heights=[m for m in w.get('measurements',[]) if m['kind'] in ('overall','figure')]
  if not heights:return ''
  label='像高' if heights[0]['kind']=='figure' else '通高'
  if len(heights)==1:return label+str(heights[0]['cm'][0])+'厘米'
  return '、'.join(m['part']+label+str(m['cm'][0])+'厘米' for m in heights)
 entries={item['id']:item for theme in themes for item in theme['items']}
 theme_by_work={item['id']:theme['id'] for theme in themes for item in theme['items']}
 if sum(len(t['items']) for t in themes)!=len(works) or entries.keys()!=by.keys():
  raise ValueError("Each Chola work needs exactly one place in the catalogue")
 def feature_photo(f):
  return f.get('cover_photo',by[f['cover']]['photo'])
 for f in features:
  ids=f['works']+f['compare']
  if len(ids)!=len(set(ids)) or not set(ids)<=by.keys():
   raise ValueError(f"Duplicate or unknown work in {f['slug']}")
  if f['cover'] not in f['works'] or feature_photo(f) not in by[f['cover']]['photos']:
   raise ValueError(f"Invalid selection cover in {f['slug']}")
 displayed=[by[k] for k in entries]
 core=[w for w in works if w['group']=='core']
 revision=hashlib.sha256(b''.join(p.read_bytes() for p in sorted((BASE/'data').glob('*.json')) if p.name!='atlas-index.json')+(BASE/'chola.js').read_bytes()+(BASE/'chola.css').read_bytes()).hexdigest()[:10]
 total=sum(w['object_count'] for w in works); photo_total=sum(p.get('is_original',True) for p in media.values())
 count=f'{len(works)}组作品 · {total}件造像 · {photo_total}张现场照片'
 def href(w):return URL+(w if isinstance(w,str) else w['id'])+'/'
 def image(n,alt,eager=False,small=False):
  p=media[str(n)];vs=p['variants'];v=vs[0 if small else min(1,len(vs)-1)]
  sizes='(max-width:650px) 44vw, 270px' if small else '(max-width:650px) 92vw, 580px'
  # The Nelson display crop retains 62% of the original width.
  if str(n)=='3325':sizes='(max-width:650px) 71vw, 436px' if small else '(max-width:650px) 149vw, 936px'
  return (f'<img style="max-width:min(100%, {p["width"]}px)"' if p["width"]<400 else '<img')+f' src="{v["url"]}" srcset="'+', '.join(f'{v["url"]} {v["width"]}w' for v in vs)+f'" sizes="{sizes}" width="{p["width"]}" height="{p["height"]}" alt="{e(alt)}" loading="'+('eager" fetchpriority="high' if eager else 'lazy')+'" decoding="async">'
 def fig(w,n=None,cap=None,eager=False,photo_only=False):
  n=n or w['photo'];p=media[str(n)];cap=cap or w['title']+' · '+w['date']+(' · 双尊正面合影' if w['id']=='c20' and n==3352 else '');txt=cap+(' · '+p['display_note'] if p.get('display_note') else '')+'｜Merton摄于'+mb[w['viewing_museum_id']]['label_zh'];full=media[p['derived_from']]['original_url'] if p.get('derived_from') else p['variants'][-1]['url'] if p.get('rotation') else p['original_url']
  cls=' class="photo-link"' if photo_only else ''
  hint='<span class="photo-hint" aria-hidden="true">查看大图 ↗</span>' if photo_only else ''
  link=f'<a{cls} data-photo href="{full}" data-caption="{e(txt)}">{image(n,txt,eager)}{hint}</a>'
  if photo_only:return link
  return f'<figure class="cb-figure{" cb-small-original" if p["width"]<400 else ""}">{link}<figcaption>{e(txt)}'+(f' · <a href="{p["original_url"]}">原始文件</a>' if p.get('rotation') else '')+'</figcaption></figure>'
 def detail_fig(d):
  v=d['variants'];cap=d['caption']+' · 原片局部，Merton摄';full=media[str(d['photo'])]['original_url']
  return f'<figure class="cb-detail"><a data-photo href="{v[-1]["url"]}" data-caption="{e(cap)}"><img src="{v[0]["url"]}" srcset="'+', '.join(f'{i["url"]} {i["width"]}w' for i in v)+f'" sizes="(max-width:650px) 88vw, 350px" width="{d["width"]}" height="{d["height"]}" loading="lazy" alt="{e(cap)}"></a><figcaption>{e(cap)} <a data-photo href="{full}" data-caption="完整原片">查看完整原片</a></figcaption></figure>'
 def card(w):return f'<a class="cb-card" href="{href(w)}"><span class="cb-image-frame">{image(w["photo"],w["title"]+" · "+w["date"],small=True)}</span><h3>{e(w["title"])}</h3><p>{e(w["date"])}</p><small>{e(mb[w["viewing_museum_id"]]["city"])} · {e(w["accession"] or "私人借展")}</small></a>'
 def grid(ids):return '<div class="cb-grid">'+''.join(card(by[i]) for i in dict.fromkeys(ids))+'</div>'
 def source_link(k):
  s=sources[k]
  if not s.get('photo'):
   if 'images.mertonmuseum.com' in s['url']:raise ValueError('Unregistered photograph in sources')
   return s['url']
  key=str(s['photo'])
  if key not in approved or media[key]['role'] not in ('label','label_crop'):
   raise ValueError('Not a published label: '+k)
  return media[key]['original_url']
 def inline(text):
  def sub(m):
   k=m[1];s=sources[k];label='展签' if s.get('photo') else '资料'
   return f'<a class="cb-cite" href="{URL}sources/#{k}" aria-label="{e(s["title"])}">[{label}]</a>'
  return re.sub(r'\[\[([A-Z0-9-]+)\]\]',sub,e(text))
 def refs(keys):return '<details class="cb-notes"><summary>资料与来源</summary><ul>'+''.join(f'<li><a href="{e(source_link(k))}">{e(sources[k]["title"])}</a> · <a href="{URL}sources/#{k}">查阅说明</a></li>' for k in dict.fromkeys(keys))+'</ul></details>'
 def heading(t,deck=''):return '<header class="cb-heading"><p class="eyebrow">CHOLA BRONZES · A MUSEUM NOTEBOOK</p><h1>'+e(t)+'</h1>'+(f'<p class="cb-deck">{e(deck)}</p>' if deck else '')+'</header>'
 def write(slug,t,b,cover=3316,description=None):
  description=description or f'从亲见的朱罗铜像走进南印度的神庙、史诗与赞歌。含历代对照共{count}。'
  first=('',TITLE) if slug else ('#collection','分类图录')
  nav=[first,('atlas/','图录与地图'),('stories/','神与圣徒'),('guide/','历史与观看'),('compare/','放在一起看')];canonical='https://qm2.github.io'+URL+(slug+'/' if slug else '')
  html=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(t)} | 博物馆札记 · Merton</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{canonical}"><meta property="og:title" content="{e(t)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{media[str(cover)]['variants'][-1]['url']}"><link rel="stylesheet" href="/museum-notes/museum.css"><link rel="stylesheet" href="/museum-notes/caravaggio/caravaggio.css"><link rel="stylesheet" href="{URL}chola.css?v={revision}"><script src="/museum-notes/caravaggio/caravaggio.js" defer></script><script src="{URL}chola.js?v={revision}" defer></script></head><body class="cb-page" id="top"><a class="skip-link" href="#main">跳至正文</a><header class="site-header"><a class="signature" href="/museum-notes/">Merton</a><nav aria-label="专题导航">'''+''.join(f'<a href="{URL}{u}"'+(' aria-current="page"' if u.rstrip('/')==slug else '')+f'>{n}</a>' for u,n in nav)+f'''</nav></header><main class="wrap" id="main"><nav class="breadcrumbs"><a href="/museum-notes/">博物馆札记</a><span>/</span><a href="/museum-notes/south-asian-art/">南亚艺术</a><span>/</span><a href="{URL}">{TITLE}</a></nav>{b}</main><footer class="site-footer wrap"><a href="{URL}">返回专题</a><a href="{URL}sources/">资料与来源</a><a href="/museum-notes/pala-stone/">帕拉黑石造像</a><a href="#top">回到顶部</a></footer>{LIGHTBOX}</body></html>'''
  p=BASE/slug;p.mkdir(exist_ok=True,parents=True);(p/'index.html').write_text(html)
 def mapbox(selected=()):
  ids=' data-works="'+' '.join(selected)+'"' if selected else ''
  caption='数字为本辑精选作品组数。' if selected else '地图标记实际观看的博物馆，包括借展。数字为观看组数。'
  reset='<button type="button" data-fit hidden>返回全图</button>' if selected else ''
  return f'''<div class="cb-map-box" data-map-box{ids} hidden><div class="cb-map-tools" aria-label="地图范围"><button type="button" data-map="mainland" aria-pressed="true">美国本土</button><button type="button" data-map="east" aria-pressed="false">东部放大</button></div>{reset}<svg id="cb-map" viewBox="0 0 1000 470" role="group" aria-label="亲见博物馆分布，使用Tab键选择馆址"></svg><p class="cb-caption">{caption}标“馆”的聚合点可点击放大。底图：<a href="https://www.naturalearthdata.com/">Natural Earth</a>，公有领域。</p><div id="cb-map-selection" aria-live="polite"></div></div>'''
 def tamil_map():
  geo=json.loads((BASE/'data/tamil-geography.geojson').read_text());xmin,ymin,xmax,ymax=geo['bbox'];width,height=900,650
  def xy(c):return ((c[0]-xmin)/(xmax-xmin)*width,(ymax-c[1])/(ymax-ymin)*height)
  svg='<svg viewBox="0 0 900 650" role="group" aria-label="考弗里河与泰米尔城镇；编号对应下方可展开条目"><rect width="900" height="650" fill="#edece4"/>'
  for f in geo['features']:
   g=f['geometry'];lines=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
   for line in lines:
    points=' '.join(f'{x:.1f},{y:.1f}' for x,y in map(xy,line));svg+='<polyline points="'+points+'" class="'+('cb-river' if f['properties']['kind']=='river' else 'cb-coast')+'"/>'
  svg+='<text x="80" y="160" class="cb-region-label">泰米尔纳德</text><text x="730" y="350" class="cb-region-label">孟加拉湾</text><text x="120" y="410" class="cb-river-label">考弗里河 Kaveri</text><text x="345" y="460" class="cb-region-label">三角洲地区</text>'
  for i,p in enumerate(load('places'),1):
   x,y=xy((p['lon'],p['lat']));dx,dy={3:(30,28),9:(-22,-25)}.get(i,(0,0))
   if dx or dy:svg+=f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+dx:.1f}" y2="{y+dy:.1f}" class="cb-callout"/>'
   svg+=f'<a href="#place-{p["id"]}" aria-label="{i} {e(p["title"])}"><title>{e(p["title"])} · {e(p["name_en"])}</title><circle cx="{x+dx:.1f}" cy="{y+dy:.1f}" r="17"/><text x="{x+dx:.1f}" y="{y+dy+6:.1f}" class="cb-map-number">{i}</text></a>'
  return '<section class="cb-section" id="tamil-map"><p class="eyebrow">THE KAVERI DELTA</p><h2>从河谷到海港</h2><p class="cb-prose">这张地图定位历史背景中的寺城、海港与工艺中心。编号可打开地点说明及相关作品；美国博物馆地图仍记录我实际观看的地方。</p><div class="cb-history-map">'+svg+'</svg></div><p class="cb-caption">现代河道与海岸：Natural Earth，公有领域；城镇：GeoNames，CC BY 4.0；三座世界遗产神庙：UNESCO。现代河道只作地理参照，不复原朱罗时代水系或疆域。<a href="'+URL+'sources/#GEONAMES">数据说明</a></p><div class="cb-place-index">'+''.join(f'<a href="#place-{p["id"]}">{i}. {e(p["title"])}</a>' for i,p in enumerate(load('places'),1))+'</div>'+''.join(f'<details class="cb-notes cb-place" id="place-{p["id"]}"><summary>{i}. {e(p["title"])}'+(' · '+e(p['name_en']) if p['name_en']!=p['title'] else '')+'</summary><p>'+inline(p['text'])+'</p><p class="cb-caption">'+e(p['coordinate_note'])+'</p><p class="cb-caption">回到亲见作品：</p>'+grid(p['works'])+'</details>' for i,p in enumerate(load('places'),1))+'</section>'
 museum_buttons='<div class="cb-museum-buttons">'+''.join(f'<a href="{URL}atlas/?museum={m["museum_id"]}#catalogue">{e(m["city"])} · {sum(w["viewing_museum_id"]==m["museum_id"] for w in works)}组</a>' for m in museums)+'</div>'
 def pictures(items,w):
  if not items:return ''
  figures=''.join(fig(by[i['work']] if 'work' in i else w,i['id'],i['caption']) for i in items)
  return '<div class="cb-views">'+figures+'</div>'

 def faces(items):
  # The viewport is a detail of the original. Open the unmodified photograph.
  out='<div class="cb-faces">'
  for item in items:
   x,y,size=item['box']
   m=media[item['id']]
   cap=item['caption']+' · 原片局部'
   left=-100*x/size
   top=-100*y*m['height']/(size*m['width'])
   out+=f'<figure><a href="{m["original_url"]}" data-photo data-caption="{e(item["caption"])} · 休斯顿美术馆，Merton摄" style="--scale:{100/size:.2f}%;--left:{left:.2f}%;--top:{top:.2f}%">{image(item["id"],cap)}</a><figcaption><a href="{href(item["work"])}">{e(cap)}</a></figcaption></figure>'
  return out+'</div>'

 def reading(w):
  key=w['id']
  r=readings[key]
  used={w['photo'],w['label'],*w.get('provenance_photos',[])}
  b='<article class="cb-prose"><p class="cb-lead">'+inline(r['lead'])+'</p>'
  for si,sec in enumerate(r['sections']):
   b+=f'<section><h2>{e(sec["title"])}</h2>'+''.join('<p>'+inline(p)+'</p>' for p in sec['paragraphs'])+'</section>'
   views=sec.get('pictures',[])
   b+=pictures(views,w)
   used.update(i['id'] for i in views)
   ds=[d for d in details if d['work']==w['id'] and d['after_section']==si]
   if ds:b+='<div class="cb-detail-row">'+''.join(detail_fig(d) for d in ds)+'</div>'
   if key=='c33' and si==0:used.add(3380);b+=fig(w,3380,'毗湿奴背面 · 后背、腰带与台座')
  b+='</article>'
  linked=[s for s in stories if w['id'] in s['works']]
  if linked:b+='<aside class="cb-prose cb-story-links"><p>认识这个故事：'+' · '.join(f'<a href="{URL}stories/#{s["id"]}">{e(s["title"])}</a>' for s in linked)+'</p></aside>'
  viewed=mb[w['viewing_museum_id']]['label_zh']
  fields=[('年代',w['date']),('地域',w['region']),('材料',w['medium']),('收藏／借出',w['collection']),('馆藏号',w.get('accession') or '展签未列'),('亲见地点',viewed)]
  if w.get('revisits'):fields.append(('重访','、'.join(v['date'] for v in w['revisits'])))
  if w.get('visit_date'):fields.append(('亲见日期',w['visit_date']))
  if w.get('credit'):fields.append(('入藏／借展',w['credit']))
  if w.get('dimensions'):fields.append(('尺寸',w['dimensions']))
  if w.get('viewing_context'):fields.append(('观看场合',w['viewing_context']))
  if w['object_count']>1:fields.append(('组合',f'{w["object_count"]}尊'))
  facts='<dl class="cb-facts">'+''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k,v in fields)+'</dl>'
  b+='<details id="record" class="cb-notes"><summary>'+('作品资料与现场展签' if w['label'] else '作品资料')+'</summary>'+facts
  b+=''.join('<p class="cb-caption">'+e(n)+'</p>' for n in w.get('notes',[])+r.get('notes',[]))
  if w['label']:b+=fig(w,w['label'],'现场展签')
  for label in w.get('additional_labels',[]):
   b+=fig(w,label['id'],label['caption'])
   used.add(label['id'])
  for n in w.get('provenance_photos',[]):b+=fig(w,n,'馆方归还与借展说明')
  b+='</details>'
  extras=[n for n in w['photos'] if n not in used]
  if extras:b+='<details class="cb-notes"><summary>其余现场照片 · '+str(len(extras))+'张</summary>'+''.join(fig(w,n,{3324:'另一张完整舞姿',3326:'展厅中的大型舞王'}.get(n,w.get('photo_captions',{}).get(str(n),'现场补充视角'))) for n in extras)+'</details>'
  if w.get('backgrounds'):b+='<nav class="cb-localnav" aria-label="相关背景">'+''.join('<a href="'+URL+x['href']+'">'+e(x['title'])+' →</a>' for x in w['backgrounds'])+'</nav>'
  b+=refs(w['source_ids']+re.findall(r'\[\[([A-Z0-9-]+)\]\]',json.dumps(r,ensure_ascii=False)))
  b+=('<p class="cb-prose"><a href="'+URL+'guide/#buddhist-port">海港里的佛陀：南印度佛教背景</a></p>' if w['religion']=='佛教' else '')
  return b

 def gallery_card(key,number,eager=False,feature=None):
  entry=entries[key]
  w=by[key]
  title=entry.get('title',w['title'])
  place=mb[w['viewing_museum_id']]
  accession=w.get('accession') or '私人收藏借展'
  if key=='c02':accession='费城 '+accession
  museum=place['label_zh'] if place['city'] in place['label_zh'] else place['city']+' · '+place['label_zh']
  label=w['date']+(' · '+GROUPS[w['group']] if w['group']!='core' else '')
  if feature and height(w):label+=' · '+height(w)
  note=w.get('ownership_note') if feature else None
  photo=feature_photo(feature) if feature and key==feature['cover'] else w['photo']
  return f'''<article class="object-card cb-work" id="{key}" aria-labelledby="{key}-title">
    <div class="cb-portrait">{fig(w,photo,photo_only=True,eager=eager)}</div>
    <div class="object-body cb-intro">
      <div class="object-topline cb-topline"><span>{e(museum)}</span><a class="permalink" href="#{key}" aria-label="定位到{e(title)}，{e(museum)}">{number:02d}</a></div>
      <h3 id="{key}-title"><a href="{href(w)}">{e(title)}</a></h3>
      <p class="cb-english" lang="en">{e(w["title_en"])}</p>
      <p class="cb-date">{e(label)} · {e(accession)}</p>
      <p class="cb-observation">{e(note or entry["note"])}</p>
    </div>
    <a class="cb-read" href="{href(w)}" aria-label="详细资料 · {e(title)} · {e(museum)}">详细资料 <span aria-hidden="true">→</span></a>
  </article>'''

 def gallery_grid(ids,start=1,feature=None):
  return '<div class="object-grid cb-gallery">'+'\n'.join(gallery_card(key,i,i==1,feature) for i,key in enumerate(ids,start))+'</div>'

 def feature_link(f):
  title=f['title']
  cover=by[f['cover']]
  name=cover['title']+' · '+mb[cover['viewing_museum_id']]['label_zh']
  return f'<a href="{href(f["slug"])}">{image(feature_photo(f),name,eager=True,small=True)}<span>{title}<small>{f["subtitle"]} →</small></span></a>'

 def feature_text(f):
  return f'<a href="{href(f["slug"])}">{f["title"]} →</a>'

 b=f'''<section class="cb-welcome">
 <div>{heading(TITLE,'神的舞步，人的赞歌')}
 <p>在各地博物馆里，我常常停在同一个舞步前。沿着湿婆的舞姿看过去，还有微微侧身的乌玛、举手唱诵的圣徒，以及同一片土地上的佛陀与耆那圣者。</p>
 <nav class="cb-localnav" aria-label="总图录导览"><a href="#collection">分类图录 ↓</a><a href="#map">博物馆地图</a><a href="guide/#timeline">沿年代重看</a></nav></div>
 <nav class="cb-portals" aria-label="造像精选">{''.join(feature_link(f) for f in features)}</nav>
 </section>
 <section id="collection" aria-label="分类图录">
 <nav class="cb-themes" id="chapters" aria-label="图像主题">'''+''.join(f'<a href="#{t["id"]}">{t["title"]}</a>' for t in themes)+'</nav>'
 offset=1
 for theme in themes:
  k=theme['id']
  ids=[item['id'] for item in theme['items']]
  b+=f'''<section class="cb-group" id="{k}"><div class="cb-section-heading">
   <div><p class="eyebrow">{theme["name"]}</p><h2>{theme["title"]}</h2></div>
   <a href="atlas/?theme={k}#catalogue">查看本组全部 →</a></div>'''
  b+=gallery_grid(ids,offset)+'</section>'
  offset+=len(ids)
 b+='</section>'
 b+=f'<section class="cb-section" id="map"><div class="cb-section-heading"><div><p class="eyebrow">WHERE I SAW THEM</p><h2>在{len(museums)}家博物馆相遇</h2></div><a href="atlas/">图录检索与筛选 →</a></div>'+mapbox()+museum_buttons+'</section>'
 b+='<section class="cb-section" id="reading"><p class="eyebrow">FURTHER READING</p><h2>延伸阅读</h2><nav class="cb-reading-paths" aria-label="专题深读">'+''.join('<a href="'+a['slug']+'/">'+e(a['title'])+' →</a>' for a in load('essays'))+'</nav></section>'
 # Preserve old chapter links and the former in-page record anchors.
 b+='<div hidden>'+''.join(f'<a id="{ch["id"]}" data-redirect href="#{ch["cover"]}">{ch["title"]}</a>' for ch in chapters)
 b+=''.join(f'<a id="{key}-record" data-redirect href="{href(key)}#record">展签</a>' for key in entries)+'</div>'
 write('',TITLE,b,by['c29']['photo'])

 for f in features:
  intro=''.join(f'<p>{e(line)}</p>' for line in f['intro'])
  reading_links=''.join(f'<a href="{URL}{path}">{text} →</a>' for path,text in f['reading'])
  b=f'''<header class="cb-selection-heading">
   <div><p class="cb-translit" lang="sa-Latn">{f["name"]}</p><h1>{f["title"]}</h1><p class="cb-deck">{f["subtitle"]}</p></div>
   <div class="cb-selection-copy">{intro}<nav class="cb-localnav" aria-label="延伸阅读">{reading_links}</nav></div></header>'''
  b+='<section id="collection" aria-label="'+f['subtitle']+'">'+gallery_grid(f['works'],feature=f)+'</section>'
  if f['compare']:
   b+='<section class="cb-group cb-continuation"><h2>'+f['comparison']+'</h2>'+gallery_grid(f['compare'],len(f['works'])+1,feature=f)+'</section>'
  # The featured map covers the main selection, excluding the separate comparisons.
  stops={}
  for key in f['works']:stops.setdefault(by[key]['viewing_museum_id'],[]).append(key)
  links=''.join(f'<a data-stop="{mid}" href="#{keys[0]}">{e(mb[mid]["city"])} · {len(keys)}</a>' for mid,keys in stops.items())
  b+=f'<section class="cb-section cb-selected-map" id="map"><h2>亲见地图</h2>{mapbox(f["works"])}<nav class="cb-museum-buttons" aria-label="精选造像的观看地点">{links}</nav></section>'
  b+='<nav class="cb-sequence" aria-label="继续欣赏"><a href="'+URL+'#collection">← 朱罗青铜造像总图录</a>'+''.join(feature_text(other) for other in features if f!=other)+'</nav>'
  write(f['slug'],f['title']+' · '+f['name'],b,feature_photo(f),f['subtitle']+'。'+f['intro'][0])

 for i,w in enumerate(displayed):
  r=readings[w['id']]
  trail=''.join(feature_text(f) for f in features if w['id'] in f['works']+f['compare'])
  b='<nav class="cb-belongs">'+trail+'</nav>' if trail else ''
  if w['group']=='modern':b+='<p class="cb-transition">延展看 · 朱罗之后的宇宙之舞</p>'
  b+=heading(w['title'],w['title_en'])+f'<p class="cb-meta">{e(w["date"])} · {e(w["region"])}</p><div class="cb-full">'+fig(w,eager=True)+'</div>'+reading(w)
  b+='<nav class="cb-localnav"><a href="'+URL+'guide/#timeline">年代与作品</a><a href="'+URL+'guide/#processions">神像与巡游</a><a href="'+URL+'atlas/?museum='+w['viewing_museum_id']+'#catalogue">回到观看馆</a></nav><section class="cb-section"><h2>放在一起看</h2>'+grid(r['related'])+'</section><nav class="cb-sequence" aria-label="前后作品">'
  if i:b+=f'<a href="{href(displayed[i-1])}">← {e(displayed[i-1]["title"])}</a>'
  b+=f'<a href="{URL}#{w["id"]}">回到所见造像</a>'
  if i<len(displayed)-1:b+=f'<a href="{href(displayed[i+1])}">{e(displayed[i+1]["title"])} →</a>'
  write(w['id'],w['title'],b+'</nav>',w['photo'])
 def dance_table(slug):
  rows=[]
  for key in selections[slug]:
   w=by[key]
   detail=w.get('dance_details',{})
   museum=mb[w['viewing_museum_id']]
   measurement=next((m for m in w.get('measurements',[]) if m['kind']=='overall'),None)
   number='—'
   if measurement:
    record=e(source_link(measurement['source']))
    number=f'<a href="{record}" aria-label="{e(museum["city"])}，馆方通高{measurement["cm"][0]}厘米">{measurement["cm"][0]}厘米</a>'
   label=museum['city']+' · '+w['date']
   rows.append(f'''<tr data-dance="{key}"><th scope="row"><a href="{href(w)}">{image(w["photo"],label+" · "+w["title"],small=True)}<span>{e(museum["city"])}</span></a></th>
    <td data-label="年代">{e(w["date"])}</td><td data-label="通高">{number}</td>
    <td data-label="发式">{e(detail.get('hair','—'))}</td><td data-label="火焰环">{e(detail.get('ring','—'))}</td></tr>''')
  return '<table class="cb-dance-table"><caption>点照片看原作细节，点通高查馆方尺寸。发式与火焰环按现场照片所见。</caption><thead><tr><th scope="col">亲见地点</th><th scope="col">年代</th><th scope="col">通高</th><th scope="col">发式</th><th scope="col">火焰环</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table>'

 for a in load('essays'):
  b=heading(a['title'],a['deck'])+'<nav class="cb-localnav"><a href="'+URL+'guide/">历史与观看</a><a href="'+URL+'guide/#tamil-map">泰米尔历史地图</a>'+''.join('<a href="#'+q['id']+'">'+e(q['title'])+'</a>' for q in a['sections'])+'</nav><div class="cb-full">'+fig(by[a['work']],eager=True)+'</div><article class="cb-prose"><p class="cb-lead">'+inline(a['lead'])+'</p>'
  for q in a['sections']:
   b+='<section id="'+q['id']+'"><h2>'+e(q['title'])+'</h2>'+''.join('<p>'+inline(t)+'</p>' for t in q['paragraphs'])
   if q.get('quote'): b+='<blockquote class="cb-poem"><p lang="'+q.get('lang','zh-CN')+'">'+e(q['quote'])+'</p><p>'+e(q['translation'])+'</p><footer>'+inline(q['attribution'])+'</footer></blockquote>'
   if q.get('detail'):b+='<div class="cb-detail-row">'+''.join(detail_fig(d) for d in details if d['id']==q['detail'])+'</div>'
   if q.get('photo'):b+=fig(by[q.get('work',a['work'])],q['photo'],q['caption'])
   b+=faces(q['faces']) if q.get('faces') else ''
   b+=pictures(q.get('pictures'),by[a['work']])
   if q.get('comparison'):b+=dance_table(q['comparison'])
   if q.get('works'):b+='<div class="cb-essay-works">'+grid(q['works'])+'</div>'
   b+='</section>'
  b+='</article>'+refs(re.findall(r'\[\[([A-Z0-9-]+)\]\]',json.dumps(a,ensure_ascii=False)))
  if a['slug']=='dance':b+='<nav class="cb-sequence"><a href="../nataraja/">← 宇宙之舞</a><a href="../parvati/">雪山神女 →</a></nav>'
  write(a['slug'],a['title'],b,by[a['work']]['photo'])
 b=heading('神与圣徒','看懂一个动作，记住一个故事')+'<nav class="cb-localnav" aria-label="故事目录">'+''.join(f'<a href="#{s["id"]}">{e(s["name"].split(" · ")[0])}</a>' for s in stories)+'</nav><p class="cb-prose">以下故事采用各条注明的馆方版本。神话说明人物为何被这样描绘，照片则让我们看到这件作品实际留下的形象。</p>'
 for s in stories:
  b+=f'<section class="cb-section" id="{s["id"]}"><div class="cb-feature">'+fig(by[s['works'][0]])+'<div class="cb-prose"><h2>'+e(s['title'])+'</h2><p class="cb-caption">'+e(s['name'])+'</p><p class="cb-memory">'+e(s['memory'])+'</p><p>'+inline(s['text']+''.join('[['+k+']]' for k in s['sources']))+'</p><p>'+e(s['look'])+'</p><p><a href="'+href(s['works'][0])+'">进入这件作品 →</a></p></div></div>'+grid(s['works'][1:])+'</section>'
 write('stories','神与圣徒',b,3358)
 b=heading('历史与观看','从南印度的神庙，到眼前的一次相遇')+'<nav class="cb-localnav"><a href="#timeline">沿年代重看</a><a href="#tamil-map">泰米尔历史地图</a>'+''.join(f'<a href="#{h["id"]}">{e(h["title"])}</a>' for h in load('history'))+'</nav>'
 b+=tamil_map()
 for h in load('history'):
  b+=f'<section class="cb-section" id="{h["id"]}"><div class="cb-feature">'+fig(by[h['work']])+'<div class="cb-prose"><h2>'+e(h['title'])+'</h2>'+''.join('<p>'+inline(p)+'</p>' for p in h['paragraphs'])+'<p><a href="'+href(h['work'])+'">回到这件作品 →</a></p></div></div></section>'
 periods=[('7世纪 · 前史','early'),('10世纪','c10'),('11世纪','c11'),('12世纪','c12'),('13世纪','c13'),('晚期与延续','later'),('宽年代范围','broad'),('19世纪末至20世纪初 · 对照','modern')]
 def period(w):
  if w['group']=='modern':return 'modern'
  if w['group']=='pre_chola':return 'early'
  if w['group']=='extension':return 'later'
  if w['date_precision']=='broad_period':return 'broad'
  mid=(w['date_start']+w['date_end'])/2
  return 'c10' if mid<1000 else 'c11' if mid<1100 else 'c12' if mid<1200 else 'c13'
 periods=[(name,k) for name,k in periods if any(period(w)==k for w in works) or load('events').get(k)]
 b+='<section class="cb-section" id="timeline"><h2>沿年代重看</h2><p class="cb-prose">按馆方年代范围的中点安排位置，原有约年与范围仍显示在卡片上；前史、宽断代及晚期延续另列。向下阅读时，切换控件会留在上方。</p><nav class="cb-time-navigation" hidden aria-label="切换时间线年代"><button type="button" id="cb-time-prev" aria-controls="cb-time-track">← 前一段</button><label for="cb-time-period" class="cb-time-label">跳至时期</label><select id="cb-time-period" aria-controls="cb-time-track" aria-label="跳至时期"><option value="">选择时期</option>'+''.join(f'<option value="{j}">{name}</option>' for j,(name,_) in enumerate(periods))+'</select><button type="button" id="cb-time-next" aria-controls="cb-time-track">后一段 →</button></nav><div class="cb-timeline" id="cb-time-track" tabindex="0" aria-label="横向年代图录">'
 for name,key in periods:b+='<section class="cb-century"><h3>'+name+'</h3>'+''.join('<p class="cb-event">'+inline(t)+'</p>' for t in load('events').get(key,[]))+''.join(grid([w['id']]) for w in sorted(works,key=lambda w:w.get('date_sort',w['date_start'])) if period(w)==key)+'</section>'
 b+='</div></section><section class="cb-section cb-prose"><h2>下次看展，可以先问四件事</h2><p>它在做什么动作？手里原本拿着什么？谁站在它旁边？台座怎样让它固定或移动？拍完整身体、侧面与背面，再拍最喜欢的局部和完整展签，下一次就能从这些线索继续读。</p><a href="../atlas/">带着问题回到图录 →</a></section>'
 b+='<section class="cb-section"><h2>继续读</h2><div class="cb-paths">'+''.join('<div><h3><a href="'+URL+a['slug']+'/">'+e(a['title'])+'</a></h3><p>'+e(a['deck'])+'</p></div>' for a in load('essays'))+'</div></section>'
 write('guide','历史与观看',b,3379)
 b=heading('放在一起看','让相似与差别都留在眼前')+'<p class="cb-caption">照片按阅读需要缩放，不表示实物等大。各图保留完整构图，点击可查看原片。</p><nav class="cb-localnav">'+''.join(f'<a href="#{p["id"]}">{e(p["title"])}</a>' for p in comparisons)+'</nav>'
 for p in comparisons:
  b+=f'<section class="cb-section" id="{p["id"]}"><h2>{e(p["title"])}</h2><p class="cb-prose">{inline(p["text"])}</p><div class="cb-comparison">'+''.join('<div>'+fig(by[k])+'<p><a href="'+href(k)+'">'+e(by[k]['title'])+' · 进入细读</a></p><p class="cb-caption">'+e(by[k].get('dimensions','尺寸待补'))+'</p><p class="cb-caption">'+e(p.get('observations',{}).get(k,''))+'</p></div>' for k in p['works'])+'</div></section>'
 write('compare','放在一起看',b,3364)
 b=heading('所见地图与完整图录',count)+f'<p class="cb-prose">朱罗时期共{len(core)}组、{sum(w["object_count"] for w in core)}件，包括佛教与耆那教造像。另有{len(works)-len(core)}组前史与后续对照。地图按在{len(museums)}家博物馆的实际观看地点标记，收藏和借展记录见各件资料。</p>'
 b+='<form id="cb-filters" class="cb-filters" hidden><label>名称、神祇、馆藏号<input id="cb-search" type="search" placeholder="例如：湿婆、Sambandar、1961.94"></label><label>观看馆<select id="cb-museum"><option value="">全部博物馆</option>'+''.join(f'<option value="{m["museum_id"]}">{e(m["label_zh"])}</option>' for m in museums)+'</select></label><label>图像主题<select id="cb-theme"><option value="">全部主题</option>'+''.join(f'<option value="{t["id"]}">{t["title"]}</option>' for t in themes)+'</select></label><label>信仰<select id="cb-religion"><option value="">全部</option><option>印度教</option><option>耆那教</option><option>佛教</option></select></label><label>范围<select id="cb-group"><option value="">全部作品</option>'+''.join(f'<option value="{k}">{v}</option>' for k,v in GROUPS.items())+'</select></label><label>排列<select id="cb-sort"><option value="catalogue">图录顺序</option><option value="date">年代由早至晚</option><option value="museum">观看博物馆</option></select></label><button type="reset">清除条件</button></form><p id="cb-result-count" aria-live="polite">全部'+str(len(works))+'组</p><section id="map" class="cb-section"><h2>博物馆分布</h2>'+mapbox()+museum_buttons+'</section><section id="catalogue" class="cb-section"><h2>完整图录</h2><p id="cb-empty" hidden>没有符合条件的作品，可以减少条件或清除筛选。</p><div class="cb-grid cb-catalogue">'
 for w in displayed:b+=f'<article id="{w["id"]}" data-record-id="{w["id"]}">'+card(w)+f'<p class="cb-caption">{e(GROUPS[w["group"]])} · {e(w["religion"])} · {sum(media[str(n)].get("is_original",True) for n in w["photos"])}张原片'+(' · 2件组合' if w['object_count']==2 else '')+'</p></article>'
 write('atlas','所见地图与完整图录',b+'</div></section>')
 public=[{k:w.get(k) for k in ['id','title','title_en','date','date_start','date_end','medium','collection','viewing_museum_id','accession','group','religion','object_count']}|{'theme':theme_by_work[w['id']],'date_sort':w.get('date_sort',w['date_start']),'url':href(w),'image':media[str(w['photo'])]['variants'][0]['url'],'width':media[str(w['photo'])]['width'],'height':media[str(w['photo'])]['height'],'search':' '.join(str(w.get(k) or '') for k in ['title','title_en','date','region','medium','collection','accession'])+' '+mb[w['viewing_museum_id']]['label_zh']} for w in displayed]
 (BASE/'data/atlas-index.json').write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
 b=heading('资料与来源','作品与展签摄影：Merton')+'<p class="cb-prose">基本资料据现场展签及馆方记录整理，观看地点由作者确认。人物故事采用注明的版本，作品页收录现场照片，部分作品附有展签。下列记录说明具体使用了哪些资料。</p>'
 for k,s in sources.items():b+=f'<details id="{k}" class="cb-notes"><summary>{e(s["title"])}</summary><p><a href="{e(source_link(k))}">打开原始资料</a></p><p>{e(s["read_status"])}</p><p>{e(s["used_for"])}</p><p class="cb-caption">核对日期：{e(s["checked_on"])}</p></details>'
 write('sources','资料与来源',b)
 # Reinsert only this topic's parent entrances, after existing parent builders.
 p=ROOT/'museum-notes/south-asian-art/index.html';s=p.read_text();s=re.sub(r'<!-- chola-bronzes -->.*?<!-- /chola-bronzes -->','',s,flags=re.S)
 portals=''.join(f'<a class="text-link" href="../chola-bronzes/{f["slug"]}/">{f["title"]} →</a>' for f in features)
 entry='<article class="issue-link chola-issue">'+image(by['c29']['photo'],'舞王湿婆，朱罗青铜造像',small=True)+'<div><p class="eyebrow">CHOLA BRONZES · SOUTH INDIA</p><h2><a href="../chola-bronzes/">朱罗青铜造像</a></h2><p>从舞王的火焰到圣徒的赞歌，沿亲见铜像走进南印度的神庙与史诗。</p><p class="issue-meta">'+str(len(works))+'组作品（含对照） · '+str(len(museums))+'家博物馆 · 地图与年代导览</p><nav aria-label="朱罗青铜造像"><a class="text-link" href="../chola-bronzes/">进入专题 →</a>'+portals+'</nav></div></article>'
 assert '</section></main>' in s;s=s.replace('</section></main>','<!-- chola-bronzes -->'+entry+'<!-- /chola-bronzes --></section></main>');p.write_text(s)
 p=ROOT/'museum-notes/index.html';s=p.read_text();s=re.sub(r'<!-- chola-bronzes-home -->.*?<!-- /chola-bronzes-home -->','',s,flags=re.S);assert '<!-- /pala-stone-home -->' in s
 s=s.replace('<!-- /pala-stone-home -->','<!-- /pala-stone-home --><!-- chola-bronzes-home --><p class="featured-note"><a href="chola-bronzes/">朱罗青铜造像</a>　'+ '　'.join(f'<a href="chola-bronzes/{f["slug"]}/">{f["title"]}</a>' for f in features)+'</p><!-- /chola-bronzes-home -->');p.write_text(s)
 print(f'Chola bronzes: {len(works)} groups / {total} objects / {photo_total} photos / {len(museums)} viewing museums; {len(works)+6+len(load("essays"))+len(features)} pages.')
if __name__=='__main__':build()
