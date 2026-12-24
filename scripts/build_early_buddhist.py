"""Build the early Buddhist notebook from canonical data; no network or source archive required."""
from pathlib import Path
from html import escape as e
import hashlib,json,re
from PIL import Image,ImageOps
from build_homer import LIGHTBOX
from museum_assets import asset_url, sama_media
ROOT=Path(__file__).resolve().parents[1];B=ROOT/'museum-notes/early-buddhist-art'
def build():
 read=lambda f:json.loads((B/'data'/f).read_text())
 works=read('works.json');by={w['id']:w for w in works};units=read('readings.json');chapters=read('chapters.json');sources=read('sources.json');photos=read('photos.json');photo_by={p['asset_id']:p for p in photos};geo=read('map.json');museums={m['id']:m for m in geo['museums']};places={p['id']:p for p in geo['places']}
 used={n for w in works for n in w['photos']+w['labels']};manifest={}
 for n in sorted(used):
  p=photo_by[n]
  if p.get('web_url'):
   url=p['web_url']
   manifest[n]={'width':p['width'],'height':p['height'],'variants':[{'path':url,'width':p['width'],'height':p['height']}],'full':url,'original':url,'sha256':p['sha256']}
   continue
  if p.get('remote_asset'):
   manifest[n]=sama_media()[p['remote_asset']];continue
  src=B/'images/originals'/p['original_filename'];im=ImageOps.exif_transpose(Image.open(src)).convert('RGB')
  # Label 1418 was photographed sideways. Rotate only the display derivative, never its archived JPEG.
  if n=='1418':im=im.rotate(90,expand=True)
  variants=[]
  for size in [400,900,1600]:
   iw=min(im.width,size);ih=round(im.height*iw/im.width);dest=B/'images'/f'{n}-{size}.webp'
   if not dest.exists():im.resize((iw,ih),Image.Resampling.LANCZOS).save(dest,'WEBP',quality=86,method=6)
   variants.append({'path':str(dest.relative_to(B)),'width':iw,'height':ih})
  # Full-resolution viewer uses a correctly oriented image, with no crop or upscaling.
  full=B/'images'/f'{n}-full.webp'
  if not full.exists():im.save(full,'WEBP',quality=94,method=6)
  manifest[n]={'width':im.width,'height':im.height,'variants':variants,'full':str(full.relative_to(B)),'original':'images/originals/'+p['original_filename'],'sha256':p['sha256']}
 for crop in read('crops.json'):
  src=B/manifest[crop['source_photo']]['original'];im=ImageOps.exif_transpose(Image.open(src)).convert('RGB')
  box=tuple(round(v*(im.width if i%2==0 else im.height)) for i,v in enumerate(crop['box']));im=im.crop(box);vs=[]
  for size in [400,900,1600]:
   iw=min(size,im.width);ih=round(im.height*iw/im.width);dest=B/'images'/f'{crop["id"]}-{size}.webp'
   if not dest.exists():im.resize((iw,ih),Image.Resampling.LANCZOS).save(dest,'WEBP',quality=87,method=6)
   vs.append({'path':str(dest.relative_to(B)),'width':iw,'height':ih})
  full=B/'images'/f'{crop["id"]}-full.webp'
  if not full.exists():im.save(full,'WEBP',quality=94,method=6)
  manifest[crop['id']]={'width':im.width,'height':im.height,'variants':vs,'full':str(full.relative_to(B)),'original':manifest[crop['source_photo']]['original'],'source_photo':crop['source_photo'],'crop_box':box}
 (B/'data/derivatives.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 def collection(w):
  if w['private_collection']:
   name='虚舟收藏' if 'Xuzhou' in w['private_collection'] else w['private_collection']
   return name+(' · 在'+museums[w['viewing_museum']]['name_zh']+'展出' if w['viewing_museum'] else ' · 展出机构未详')
  return museums[w['collection_museum']]['name_zh'] if w['collection_museum'] else '收藏机构未详'
 def caption(w,short=False):return w['title']+' · '+(w.get('date_short',w['date']) if short else w['date'])+' · '+w['material']+'｜'+collection(w)+((' · '+w['accession']) if w['accession'] else '')
 def img(n,alt,pre='',high=False,paired=False):
  m=manifest[n];v=m['variants'];ss=', '.join(asset_url(pre,x['path'])+' '+str(x['width'])+'w' for x in {x['width']:x for x in v}.values())
  sizes='(max-width: 680px) calc(100vw - 40px), (max-width: 1200px) 44vw, 520px' if paired else '(max-width: 680px) calc(100vw - 40px), (max-width: 1100px) 80vw, 780px'
  return f'<img src="{asset_url(pre,v[min(1,len(v)-1)]["path"])}" srcset="{ss}" sizes="{sizes}" width="{m["width"]}" height="{m["height"]}" alt="{e(alt)}" decoding="async" '+('fetchpriority="high"' if high else 'loading="lazy"')+'>'
 def figure(n,cap,pre='',high=False,cls='',alt=None):
  m=manifest[n];return f'<figure class="eb-figure {cls}" style="--ratio:{m["width"]/m["height"]:.5f};--native:{m["width"]}px"><a data-photo href="{asset_url(pre,m["full"])}" data-original="{asset_url(pre,m["original"])}" data-caption="{e(cap)}">{img(n,alt or cap,pre,high,cls in ("eb-plate","eb-cover"))}</a><figcaption>{e(cap)}</figcaption></figure>'
 def framed_image(w,alt,label=False):
  m=manifest[w['photo']]
  x,y,width,height=w['label_frame' if label else 'frame']
  key='focus-'+w['id']+('-label' if label else '')
  url=m['full']
  svg=(f'<svg class="eb-frame" style="--zoom-width:{width*2}px" data-focus="{key}" role="img" aria-label="{e(alt)}" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
       f'<svg x="0" y="0" width="{width}" height="{height}" viewBox="{x} {y} {width} {height}" overflow="hidden">'
       f'<image href="{url}" width="{m["width"]}" height="{m["height"]}"/></svg></svg>')
  link=f'<a data-photo href="{url}#{key}" data-original="{url}" data-caption="{e(alt)}">'
  if label:return link+'现场展签 ↗</a><span hidden>'+svg+'</span>'
  return f'<figure class="eb-figure eb-plate" style="--ratio:{width/height:.6f};--native:{width}px">'+link+svg+'</a><figcaption>'+e(alt)+'</figcaption></figure>'
 def shell(title,body,depth=0):
  pre='../'*depth;note='../'*(depth+1)
  version='' if depth else '?v='+hashlib.sha256((B/'early-buddhist.css').read_bytes()+(B/'early-buddhist.js').read_bytes()).hexdigest()[:10]
  nav=('<a href="../">早期佛教艺术</a><a href="../#places">地域导览</a><a href="../#catalogue">亲见目录</a>' if depth else '<a href="#collection">作品精选</a><a href="#catalogue">总目录</a><a href="#readings">细读</a><a href="#places">地图</a>')
  return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} | Merton</title><meta name="description" content="从佛塔栏楯到笈多造像，沿着亲见照片比较身体、衣纹、礼拜与佛传故事。"><link rel="stylesheet" href="{note}museum.css"><link rel="stylesheet" href="{note}caravaggio/caravaggio.css"><link rel="stylesheet" href="{pre}early-buddhist.css{version}"><script src="{note}caravaggio/caravaggio.js" defer></script><script src="{pre}early-buddhist.js{version}" defer></script></head><body class="eb-page" id="top"><a class="skip-link" href="#main">跳至正文</a><header class="site-header"><a class="signature" href="{note}">Merton</a><nav aria-label="主导航">{nav}</nav></header><main id="main" class="wrap">{body}</main><footer class="site-footer wrap"><a href="{note}south-asian-art/">← 南亚艺术</a><span>现场摄影与札记 / Merton</span><a href="#top">回到顶部 ↑</a></footer>{LIGHTBOX}</body></html>'''
 def refs(keys,pre='',labels=None):
  out='<section class="eb-sources"><h2>资料与来源</h2><ol>'
  for i,k in enumerate(keys):s=sources[k];out+=f'<li id="source-{k}"><a href="{e(s["url"])}">{e(s["title"])} ↗</a></li>'
  out+='</ol>'
  if labels:out+='<details><summary>现场展签</summary><div class="eb-labels">'+''.join(figure(n,'现场展签 · '+', '.join(dict.fromkeys(by[w]['title'] for w in labels[n])),pre) for n in labels)+'</div></details>'
  return out+'</section>'
 def facts(w,pre='',link=True):
  fields=[('原题名',w['title_original']),('年代',w['date']),('材料',w['material']),('尺寸',w['dimensions']),('编号',w['accession']),('收藏／展出',collection(w)),('地域关系',w['place_relation'])]
  if w.get('study'):
   fields[0:1]=[('展签题名',w['title_original']),('馆藏题名',w['official_title'])]
  html='<dl class="eb-facts">'+''.join('<dt>'+k+'</dt><dd>'+e(v)+'</dd>' for k,v in fields if v)+'</dl>'
  if w.get('study'):return html
  if w['sources']:html+='<p class="eb-note">'+ ' · '.join(f'<a href="{e(sources[k]["url"])}">馆藏／研究 [{i+1}] ↗</a>' for i,k in enumerate(w['sources']))+'</p>'
  if w['notes']:html+='<div class="eb-note">'+''.join('<p>'+e(n)+'</p>' for n in w['notes'])+'</div>'
  html+=''.join('<p class="eb-note"><a href="'+e(a['href'])+'">'+e(a['label'])+' →</a></p>' for a in w.get('site_links',[]))
  return html
 # Static geographic maps: same offline Natural Earth land as the existing Homer notebook.
 land=json.loads((ROOT/'museum-notes/homer/data/ne_110m_land.geojson').read_text())
 rivers=read('rivers.geojson')
 def svg(mode):
  bounds=(62,90,9,40) if mode=='ancient' else (-175,15,10,57);xmin,xmax,ymin,ymax=bounds;ww,hh=(690,550) if mode=='ancient' else (900,420)
  xy=lambda lon,lat:((lon-xmin)/(xmax-xmin)*ww,(ymax-lat)/(ymax-ymin)*hh)
  paths=[]
  for f in land['features']:
   g=f['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
   for rings in polys:
    pts=rings[0]
    if max(a[0] for a in pts)<xmin or min(a[0] for a in pts)>xmax or max(a[1] for a in pts)<ymin or min(a[1] for a in pts)>ymax:continue
    paths.append('<path d="'+' '.join(('M' if i==0 else 'L')+f'{xy(*p)[0]:.1f},{xy(*p)[1]:.1f}' for i,p in enumerate(pts))+' Z"/>')
  markers=[];river_html=''
  if mode=='ancient':
   river_paths=[]
   for f in rivers['features']:
    for line in f['geometry']['coordinates']:
     river_paths.append('<path d="'+' '.join(('M' if i==0 else 'L')+f'{xy(*p)[0]:.1f},{xy(*p)[1]:.1f}' for i,p in enumerate(line))+'"/>')
   river_labels=[]
   for name,lon,lat in [('印度河',69.8,29.8),('恒河',84.8,27.4),('克里希纳河',76.9,18.2)]:
    x,y=xy(lon,lat);river_labels.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle">{name}</text>')
   river_html='<g class="eb-rivers" clip-path="url(#clip-ancient)" role="img" aria-label="印度河、恒河与克里希纳河的现代河道示意">'+''.join(river_paths)+'</g><g class="eb-river-labels" aria-hidden="true">'+''.join(river_labels)+'</g>'
   offsets={'bharhut':(35,40),'mathura':(-55,-25),'sarnath':(40,0),'hadda':(-50,-35),'andhra':(35,0),'gandhara':(60,-15),'north-india':(50,-10),'amaravati':(65,25),'gummadidurru':(65,-68),'nagarjunakonda':(-75,15),'takht-i-bahi':(65,10)}
   for p in geo['places']:
    coord=p['coordinate'] or p.get('label_position')
    if not coord:continue
    x,y=xy(*coord);dx,dy=offsets.get(p['id'],(0,0));lx,ly=x+dx,y+dy;region=p['coordinate'] is None;cl='eb-region' if region else 'eb-point'
    markers.append(f'<a class="{cl}" href="#place-{p["id"]}" data-map-key="{p["id"]}" aria-label="{e(p["name_zh"])}：查看相关作品"'+(f' data-child-of="{p["parent"]}"' if p.get('parent') else '')+'>'+('' if region else f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{lx:.1f}" y2="{ly:.1f}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="5"/>')+f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle">{e(p["name_zh"])}</text></a>')
   country='<g class="eb-country"><text x="60" y="45">阿富汗</text><text x="145" y="215">巴基斯坦</text><text x="390" y="350">印度</text><text x="70" y="420">阿拉伯海</text><text x="560" y="430">孟加拉湾</text></g>'
  else:
   # City-level callouts prevent the East Coast and Texas museum points from overlapping.
   pos={'guimet':(825,55),'carlos':(440,270),'dma':(300,220),'met':(650,115),'cma':(455,55),'oberlin':(362,97),'nmaa':(620,190),'walters':(650,245),'mfah':(350,330),'sam':(190,30),'pam':(175,105),'nelson':(335,135),'kimbell':(210,295),'homa':(72,370),'noma':(510,365),'sama':(210,380)}
   for m in geo['museums']:
    if not any(w['museum_map']==m['id'] for w in works):continue
    x,y=xy(*m['coordinate']);lx,ly=pos.get(m['id'],(x,y))
    markers.append(f'<a href="#museum-{m["id"]}" data-map-key="{m["id"]}" aria-label="{e(m["name_zh"])}"><line x1="{x:.1f}" y1="{y:.1f}" x2="{lx}" y2="{ly}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4"/><text x="{lx}" y="{ly}" text-anchor="middle">{e(m["city"])}</text></a>')
   country=''
  return f'<svg viewBox="0 0 {ww} {hh}" role="group" aria-label="'+('古代地域参考地图' if mode=='ancient' else '现代馆藏与借展的城市参考地图')+f'"><defs><clipPath id="clip-{mode}"><rect width="{ww}" height="{hh}"/></clipPath></defs><g class="eb-land" clip-path="url(#clip-{mode})">'+''.join(paths)+'</g>'+river_html+country+'<g class="eb-map-pins">'+''.join(markers)+'</g></svg>'
 def place_matches(w,p):return w['place']==p or places[w['place']].get('parent')==p
 maphtml='<section id="places" class="eb-section"><p class="eyebrow">PLACES &amp; IMAGES</p><h2>地域与馆藏地图</h2><div class="eb-map-controls" hidden><div role="group" aria-label="地图图层"><button data-layer="ancient" aria-pressed="true">古代地域</button><button data-layer="modern" aria-pressed="false">今日馆藏／借展</button></div><label>年代 <select id="eb-period">'+''.join(f'<option value="{p["id"]}">{p["label"]}</option>' for p in geo['periods'])+'</select></label><label><input type="checkbox" id="eb-featured"> 只看有细读的作品</label></div><div class="eb-map-layout"><div><div data-map-layer="ancient" class="eb-map">'+svg('ancient')+'</div><div data-map-layer="modern" class="eb-map" hidden>'+svg('modern')+'</div><p class="eb-note">实点为遗址或城市参考位置，斜体区域名不代表精确出土地。现代国名与河道用于方位参照。<a href="#map-sources">Natural Earth · 地图资料 ↓</a></p><nav class="eb-place-buttons" aria-label="古代地域">'+''.join(f'<a href="#place-{p["id"]}" data-select-place="{p["id"]}">{p["name_zh"]}</a>' for p in geo['places'])+'</nav><nav class="eb-museum-buttons" aria-label="今日馆藏" hidden>'+''.join(f'<a href="#museum-{m["id"]}" data-select-museum="{m["id"]}">{m["name_zh"]}</a>' for m in geo['museums'])+'<a href="#museum-unlocated" data-select-museum="unlocated">私人收藏／地点未详</a></nav></div><div id="eb-map-result" class="eb-map-result" hidden aria-live="polite"></div></div><div class="eb-map-fallback"><details><summary>按地域查找作品</summary>'
 for p in geo['places']:
  ws=[w for w in works if place_matches(w,p['id'])]
  maphtml+=f'<section id="place-{p["id"]}"><h3>{p["name_zh"]} <small>{p["name_en"]}</small></h3><p>{p["description"]}</p><ul>'+''.join(f'<li><a href="#{w["id"]}">{w["title"]}</a> · {w["date"]} · {collection(w)}</li>' for w in ws)+'</ul></section>'
 maphtml+='</details><details><summary>按今日馆藏／借展查找作品</summary>'
 for m in geo['museums']+[{'id':'unlocated','name_zh':'私人收藏／地点未详'}]:
  ws=[w for w in works if (w['museum_map'] or 'unlocated')==m['id']]
  maphtml+=f'<section id="museum-{m["id"]}"><h3>{m["name_zh"]}</h3><ul>'+''.join(f'<li><a href="#{w["id"]}">{w["title"]}</a> · {collection(w)}</li>' for w in ws)+'</ul></section>'
 maphtml+='</details></div><p class="eb-note">年代按范围相交筛选；私人借展以实际展出馆定位，与永久馆藏分别标注。未确定的原址仍可从目录阅读。</p></section>'
 introduction=read('introduction.json');cover=introduction['cover']
 themes=read('display.json')
 readings={r['id']:r for r in units}
 def members(theme):
  return [wid for group in theme['groups'] for wid in group['works']]
 order=[wid for theme in themes for wid in members(theme)]
 if len(order)!=len(set(order)) or set(order)!=set(by):
  raise ValueError('List every work exactly once in display.json')
 for theme in themes:
  visible=[wid for wid in members(theme) if wid in theme['highlights']]
  if not visible or set(visible)!=set(theme['highlights']):
   raise ValueError(f"Check featured works for {theme['id']}")
  for wid in visible:
   w=by[wid]
   if w.get('frame') or manifest[w.get('catalogue_photo',w['photo'])].get('source_photo'):
    raise ValueError(f"Choose a full photograph for {wid} in {theme['id']}")
 def theme_links():
  return ''.join(f'<a href="#{t["id"]}">{e(t["title"])}<small>{len(members(t))}</small></a>' for t in themes)
 preface=introduction['preface'].split('\n\n')
 body='<nav class="breadcrumbs" aria-label="当前位置"><a href="../">博物馆札记</a><span>/</span><a href="../south-asian-art/">南亚艺术</a></nav>'
 body+=f'''<div class="eb-hero">
 <div><header><p class="eyebrow">EARLY BUDDHIST ART</p><h1>早期佛教艺术</h1>
 <p class="eb-range">公元前 2 世纪至公元 7 世纪初 · {len(works)} 件亲见作品</p></header>
 <div class="eb-preface"><p class="eb-personal-preface">{e(preface[0])}</p>
 <details><summary>读完小序</summary>{''.join('<p class="eb-personal-preface">'+e(p)+'</p>' for p in preface[1:])}</details></div>
 <nav class="eb-themes" aria-label="五个专题">{theme_links()}</nav>
 <nav class="eb-tools" aria-label="查阅"><a href="#catalogue">亲见总目录</a><a href="#readings">{len(units)} 篇细读</a><a href="#places">地域与馆藏地图</a></nav></div>
 {figure(cover['photo'],cover['caption'],high=True,cls='eb-cover',alt=cover['alt'])}</div>'''
 def study_views(w):
  m=manifest[w['photo']]
  out='<div class="eb-study-views compare-group" role="group" aria-label="现场照片局部">'
  for i,(title,x,y,width,height) in enumerate(w['study']['details']):
   assert 0<=x<x+width<=m['width'] and 0<=y<y+height<=m['height']
   key=f'focus-{w["id"]}-{i}'
   label=e(w['title']+' · '+title+'（现场照片局部）')
   out+=f'<a data-photo href="{m["full"]}#{key}" data-caption="{label}" data-original="{m["full"]}">'
   out+=f'<svg class="eb-frame" data-focus="{key}" style="--zoom-width:{width*2}px" role="img" aria-label="{label}" width="{width}" height="{height}" viewBox="{x} {y} {width} {height}" overflow="hidden"><image href="{m["full"]}" width="{m["width"]}" height="{m["height"]}"/></svg>{e(title)}</a>'
  return out+'</div>'
 def study_text(w):
  study=w['study']
  out='<div class="eb-study-text">'
  for i,(title,*paragraphs) in enumerate(study['sections']):
   out+='<h4>'+e(title)+'</h4>'+''.join('<p>'+e(p)+'</p>' for p in paragraphs)
   if i==0:
    out+='<p class="eb-study-links">大都会高清图（公共领域）<br>'+ ' · '.join(f'<a href="https://collectionapi.metmuseum.org/api/collection/v1/iiif/{study["met_id"]}/{n}/main-image">{e(name)} ↗</a>' for name,n in study['views'])+'</p>'
   if i==1:
    out+=f'<p class="eb-study-links"><a href="{e(sources[study["radiography"]]["url"])}">分层影像与解说 ↗</a>　<a href="{e(study["xray_pdf"])}">X 光片与修补位置（图15a）↗</a></p>'
  out+='<nav class="eb-study-links" aria-label="并看作品">'+''.join(f'<a href="{e(a["href"])}">{e(a["label"])} →</a>' for a in w.get('site_links',[]))+'</nav>'
  out+='<h4>馆藏记录与研究</h4><ol class="eb-study-links">'
  for k in w['sources']:
   source=sources[k]
   out+=f'<li><a href="{e(source["url"])}">{e(source["title"])} ↗</a></li>'
  return out+'</ol></div>'
 def work_card(w,look):
  wid=w['id']
  n=w.get('catalogue_photo',w['photo'])
  cap=caption(w)+((' · '+w['photo_caption']) if w.get('photo_caption') else '')
  title=w['title']
  # The two torsos already name their production centres.
  place=places[w['place']]['name_zh']
  if w['place']=='hadda' and '可能' in w['place_relation']:place='可能与哈达有关'
  if w['place']=='takht-i-bahi':place='犍陀罗'
  place=w.get('place_label',place)
  date=w.get('date_short',w['date'])
  if wid=='wn07':date+='（笈多以后）'
  line=' · '.join(x for x in [place if place not in title else '',date,w['material']] if x)
  item=f'<article id="{wid}" class="eb-work" data-work="{wid}"'+(' data-highlight' if look else '')+'>'
  item+=framed_image(w,cap) if w.get('frame') else figure(n,cap,cls='eb-plate',alt=collection(w)+'《'+title+'》')
  item+=f'<div class="eb-caption"><h3>{e(title)}</h3><p class="eb-note">{e(line)}</p><p class="eb-note">{e(collection(w))}</p>'
  if look:item+=f'<p class="eb-look">{e(look)}</p>'
  if w.get('companion'):
   other=by[w['companion']]
   item+=f'<a class="eb-essay" href="#{other["id"]}">同框 · {e(other["title"])} →</a>'
  heading='作品资料与展签' if w['labels'] or 'label_frame' in w else '作品资料与来源'
  if w.get('study'):
   item+=study_views(w)
   heading=w['study']['summary']
  item+=f'<details><summary>{e(heading)}</summary>'+facts(w)
  links=[]
  def view_link(photo,label):
   return f'<a data-photo href="{manifest[photo]["full"]}" data-original="{manifest[photo]["original"]}" data-caption="{e(title)} · {label}">{label} ↗</a>'
  if 'label_frame' in w:links.append(framed_image(w,title+' · 现场展签',label=True))
  panorama=w['photo'] if w.get('frame') or w.get('catalogue_photo') else w.get('panorama')
  if panorama:links.append(view_link(panorama,'同框全景'))
  others=[a for a in w['photos'] if a not in (w['photo'],panorama)]
  for label,images in [('另摄',others),('现场展签',w['labels'])]:
   for i,a in enumerate(images,1):links.append(view_link(a,label+(str(i) if len(images)>1 else '')))
  links.append(f'<a href="#place-{w["place"]}">地域地图</a>')
  item+='<p class="eb-evidence compare-group">'+''.join(links)+'</p>'
  if w.get('study'):item+=study_text(w)
  for uid in w['units']:item+=f'<a class="eb-essay" href="{uid}/">细读《{e(readings[uid]["title"])}》 →</a>'
  return item+'</details></div></article>'
 body+='<div id="collection"><section id="catalogue"><header id="eb-catalogue"><div><p class="eyebrow">CATALOGUE</p><h2>亲见总目录</h2></div><a class="eb-interactive" href="#collection">返回精选 ↑</a></header>'
 body+='<div class="eb-catalogue-controls" hidden><label>搜索 <input id="eb-search" type="search" placeholder="题名、材料、馆藏号"></label><label>地域 <select id="eb-region-filter"><option value="all">全部</option>'+''.join(f'<option value="{p["id"]}">{p["name_zh"]}</option>' for p in geo['places'])+'</select></label><label>馆藏／展出 <select id="eb-museum-filter"><option value="all">全部</option>'+''.join(f'<option value="{m["id"]}">{m["name_zh"]}</option>' for m in geo['museums'])+'<option value="unlocated">私人收藏／地点未详</option></select></label><label>年代 <select id="eb-date-filter">'+''.join(f'<option value="{p["id"]}">{p["label"]}</option>' for p in geo['periods'])+'<option value="unknown">年代未详</option></select></label><button id="eb-reset">重置</button><p id="eb-count" role="status"></p></div><p id="eb-empty" hidden>没有符合条件的作品。</p></section>'
 for t in themes:
  tid=t['id']
  count=len(members(t))
  body+=f'''<section class="eb-theme" id="{tid}" aria-labelledby="{tid}-title"><span id="{tid}-all" class="eb-anchor"></span>
   <header><div><p class="eyebrow">{e(t['en'].upper())}</p><h2 id="{tid}-title">{e(t['title'])}</h2></div><a href="#top">回到页首 ↑</a></header>
   <p class="eb-lead">{e(t['lead'])}</p>
'''
  if tid=='bronzes':
   body+='<span class="eb-anchor" id="gandhara-bronzes"></span>'
  else:
   body+=f'<nav class="eb-views" aria-label="{e(t["title"])}分类"><a class="eb-interactive" href="#{tid}">精选</a>'
   for g in t['groups']:
    if g.get('id'):body+=f'<a href="#{tid}-{g["id"]}">{e(g["title"])}<small>{len(g["works"])}</small></a>'
   body+=f'<a class="eb-interactive" href="#{tid}-all">全部<small>{count}</small></a>'
   if tid=='mathura':
    body+=f'<a class="eb-related" href="#place-mathura">跨期看马图拉<small>{sum(w["place"]=="mathura" for w in works)}</small> ↘</a>'
   if tid in ('gandhara','gupta'):
    body+='<a class="eb-related" href="#bronzes">早期金铜佛 ↓</a>'
   body+='</nav>'
  for g in t['groups']:
   body+='<div class="eb-group">'
   if g.get('id'):body+=f'<h3 id="{tid}-{g["id"]}" class="eb-subtitle">{g["title"]}</h3>'
   body+='<div class="eb-grid compare-group">'+''.join(work_card(by[wid],t['highlights'].get(wid)) for wid in g['works'])+'</div></div>'
  if tid!='bronzes':body+=f'<nav class="eb-more eb-interactive" aria-label="{e(t["title"])}浏览"><a href="#{tid}-all">查看全部 {count} 件</a><a href="#{tid}">收起，回到精选 ↑</a></nav>'
  body+='</section>'
 body+='</div>'
 # Keep the original essay sequence and bookmarks in a compact index.
 body+=f'<details id="readings" class="eb-index"><summary>细读与札记 <small>{len(units)} 篇</small></summary><div>'
 for c in chapters:
  body+=f'<section id="chapter-{c["id"]}"><h3>{e(c["title"])}</h3>'
  for uid in c['units']:
   body+=f'<a id="reading-{uid}" href="{uid}/"><small>{uid[1:]}</small>{e(readings[uid]["title"])}</a>'
  body+='</section>'
 body+='</div></details>'+maphtml
 body+='<section class="eb-section" id="map-sources"><h2>地域与资料</h2><details><summary>地图的坐标与阅读方式</summary><p>遗址点表示地理参考，作品与它的关系仍以每条作品资料为准。哈达是寺院群；龙树山点位表示古代遗址区域，不能当作现代岛上博物馆内某件雕塑的出土坐标。Shahbaz Garhi 的具体点位暂不绘制，相关寺院关系保留在列表。</p><ul><li>底图：<a href="https://www.naturalearthdata.com/about/terms-of-use/">Natural Earth，公共领域陆地数据</a>，离线使用；不绘制古代政权边界。</li><li>河道：<a href="https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-rivers-lake-centerlines/">Natural Earth 1:10m Rivers + lake centerlines，5.0.0</a>，公共领域；选取印度河、恒河与克里希纳河，以0.02度容差简化。这里显示现代地理参照，不复原古代河道。</li><li>巴尔胡特：<a href="https://jatakastories.div.ed.ac.uk/artistic-sites/bharhut">爱丁堡大学 Jātaka Stories 遗址记录</a>。</li><li>马图拉、鹿野苑：Getty TGN <a href="https://www.getty.edu/vow/TGNFullDisplay?find=Mathura&place=&nation=&subjectid=7001569">7001569</a>、<a href="https://www.getty.edu/vow/TGNFullDisplay?find=Sarnath&place=&nation=&subjectid=7001588">7001588</a>的地域参考点。</li><li>阿马拉瓦蒂、Gummadidurru：<a href="https://ignca.gov.in/Asi_data/50352.pdf">Debala Mitra，《Buddhist Monuments》，第200、212页</a>刊载的分级坐标。</li><li>龙树山：<a href="https://www.museumsofindia.gov.in/repository/museum/nkm_hyd">印度考古调查局馆舍与遗址说明</a>；哈达：<a href="https://chre.ashmus.ox.ac.uk/hoard/18819">牛津 Ashmolean CHRE 地点参考</a>（取村镇位置，不用于推断雕像出土点）；塔克特依巴依：<a href="https://whc.unesco.org/en/list/140/maps/">UNESCO 遗产地图</a>。</li><li>今日馆藏图使用城市级近似位置；不表示作者的旅行先后，也不把私人收藏称为展出馆永久藏品。</li></ul></details><p>作品资料据现场展签及各篇链接的馆藏记录整理。照片均为 Merton 现场拍摄。</p></section>'
 # Chinese alternatives belong in the reference area, without lengthening every label.
 naming='<details id="place-names"><summary>地名与中文异译</summary><p>马图拉亦作秣菟罗，鹿野苑亦称萨尔纳特。两组写法可对照程金城《丝绸之路艺术史纲（下）》第23页及复旦大学的佛教艺术史讲座介绍；本辑沿用马图拉与鹿野苑。<a href="https://dflt.qdu.edu.cn/__local/5/13/81/653A67520AC2ED8DDBD5465361F_5065BE5C_16AF65.pdf">《东方论坛》论文 ↗</a> · <a href="https://clcrr.fudan.edu.cn/Data/View/214">复旦大学讲座介绍 ↗</a></p><p>阿马拉瓦蒂见于大英博物馆中文导览；巴尔胡特见于复旦大学的佛塔研究讲座纪要。龙树山与犍陀罗的写法见《紫禁城》所刊《犍陀罗艺术引介》，该文将 Amaravati 写作阿玛拉瓦蒂。<a href="https://britishmuseum.org.cn/G_33a.html">大英博物馆：阿马拉瓦蒂 ↗</a> · <a href="https://clcrr.fudan.edu.cn/Data/View/260">复旦大学：早期印度佛塔象征含义研究 ↗</a> · <a href="https://www.dpm.org.cn/Uploads/File/2023/05/08/u6458b201c3473.pdf">《犍陀罗艺术引介》，第30页 ↗</a></p><p>哈达、塔帕—卡兰采用吉美博物馆中文页面的译名；塔克特依巴依采用联合国教科文组织中文遗产条目的名称。Shahbaz Garhi、Gummadidurru、Mekhasanda、Dhanesar Khera 保留原文，以便与馆藏及考古记录对应。<a href="https://www.guimet.fr/zh-hans/nos-collections/afghanistan-pakistan/le-genie-aux-fleurs">吉美博物馆：持花精灵 ↗</a> · <a href="https://whc.unesco.org/zh/list/140">UNESCO：塔克特依巴依佛教遗址 ↗</a></p></details>'
 end=body.rfind('</section>');body=body[:end]+naming+body[end:]
 # Keep the serialised UI payload free from image bytes and editorial intake flags.
 payload={'works':[dict({k:w[k] for k in ('id','place','date','date_range','material','title','title_original','accession','place_relation','museum_map','units')},
                         **({'official_title':w['official_title'],'study':True} if w.get('study') else {}),
                         collection_display=collection(w),thumbnail=manifest[w.get('catalogue_photo',w['photo'])]['variants'][0]['path']) for w in map(by.get,order)],'map':geo}
 body+='<script type="application/json" id="eb-data">'+json.dumps(payload,ensure_ascii=False).replace('<','\\u003c')+'</script>'
 (B/'index.html').write_text(shell('早期佛教艺术',body))
 # Eighteen reading pages, all facts supplied by the same object records as the catalogue/map.
 for idx,r in enumerate(units):
  keys=r['sources'];numbers={k:i+1 for i,k in enumerate(keys)};pre='../';c=next(c for c in chapters if c['id']==r['chapter'])
  article=f'<nav class="breadcrumbs"><a href="../">早期佛教艺术</a><span>/</span><a href="../#chapter-{c["id"]}">{e(c["title"])}</a></nav><header class="eb-heading"><p class="eyebrow">{r["id"][1:]} / {e(c["title"])}</p><h1>{e(r["title"])}</h1><p>{e(r["teaser"])}</p></header>'
  mainphotos=r['primary_photos'][:r['show_first']]
  article+='<div class="eb-plates compare-group">'+''.join(figure(n,caption(next(by[wid] for wid in r['works'] if by[wid]['photo']==n)),pre,high=i==0) for i,n in enumerate(mainphotos))+'</div>'
  if len(r['works'])>1:
   scale='全图与局部均各自缩放，每组局部对应同一身体部位，并非实物等比例；实际残高见下方资料表。' if r['id']=='u17' else '图片各自缩放，非实物等比例；尺寸见作品资料。'
   article+='<p class="eb-note eb-scale">'+scale+'</p>'
  article+='<div class="eb-prose eb-body">'
  for i,p in enumerate(r['paragraphs']):
   # A short citation points to the unit's evidence list rather than repeating full titles.
   cites=''
   paragraph_keys=r.get('paragraph_sources',{}).get(str(i),keys if i==1 else [])
   if paragraph_keys:cites=' <span class="eb-cites">'+''.join(f'<a href="#source-{k}" aria-label="资料{numbers[k]}">[{numbers[k]}]</a>' for k in paragraph_keys)+'</span>'
   if i==1 and not keys:cites=' <a class="eb-cites" href="#object-records">[现场展签]</a>'
   article+='<p>'+e(p)+cites+'</p>'
   for group in r.get('detail_groups',[]):
    if group['after_paragraph']!=i:continue
    article+='</div><section class="eb-details" id="detail-'+group['id']+'"><h2>'+e(group['title'])+'</h2>'
    if group.get('note'):
     cite=f' <a href="#source-{group["source"]}" class="eb-cites">[{numbers[group["source"]]}]</a>' if group.get('source') else ''
     article+='<p class="eb-note">'+e(group['note'])+cite+'</p>'
    article+='<div class="eb-plates compare-group">'+''.join(figure(d['photo'],d['caption'],pre) for d in group['photos'])+'</div></section><div class="eb-prose eb-body">'
  article+='</div>'
  if r.get('details'):article+='<section class="eb-section"><h2>近看石面</h2><div class="eb-plates compare-group">'+''.join(figure(d['photo'],d['caption'],pre) for d in r['details'])+'</div></section>'
  others=[n for n in r['primary_photos'] if n not in mainphotos]
  if others:
   article+='<section class="eb-section"><h2>相互参看</h2><div class="eb-plates compare-group">'
   for n in others:
    w=next(by[wid] for wid in r['works'] if by[wid]['photo']==n);cap=caption(w)
    article+=figure(n,cap,pre)
   article+='</div></section>'
  if r['id']=='u17':article+='<div class="eb-table"><table><caption>三件躯干的材料与残高</caption><thead><tr><th>馆藏号</th><th>归属</th><th>材料</th><th>残高</th></tr></thead><tbody><tr><td>45-15</td><td>马图拉</td><td>杂色红砂岩</td><td>114.94厘米</td></tr><tr><td>39-19</td><td>鹿野苑</td><td>浅黄色砂岩</td><td>86.36厘米</td></tr><tr><td>1943.278</td><td>鹿野苑</td><td>砂岩</td><td>76.2厘米</td></tr></tbody></table></div>'
  article+='<section id="object-records" class="eb-section"><h2>本篇作品</h2>'
  for wid in r['works']:
   w=by[wid];article+=f'<details id="{wid}"><summary>{e(w["title"])} · {e(w["accession"] or collection(w))}</summary>'+facts(w,pre)+f'<p><a href="../#{wid}">在完整目录中查看 →</a> · <a href="../#place-{w["place"]}">地域关系 →</a></p>'
   alt=[n for n in w['photos'] if n!=w['photo'] and n!=w.get('panorama')]
   if alt:article+='<div class="eb-plates">'+''.join(figure(n,w['title']+' · 同件另一张现场照片',pre) for n in alt)+'</div>'
   article+='</details>'
  article+='</section>'
  for n in dict.fromkeys(by[wid]['panorama'] for wid in r['works'] if by[wid].get('panorama')):
   article+='<details><summary>同框全景</summary>'+figure(n,'克利夫兰 · 佛坐像与两位供养人',pre)+'</details>'
  labels={}
  for wid in r['works']:
   for n in by[wid]['labels']:labels.setdefault(n,[]).append(wid)
  article+=''.join('<p class="eb-note"><a href="'+e(a['href'])+'">'+e(a['label'])+' →</a></p>' for a in r.get('related_links',[]))
  article+=refs(keys,pre,labels)
  article+='<nav class="eb-next" aria-label="前后细读">'+(f'<a href="../{units[idx-1]["id"]}/">← {e(units[idx-1]["title"])}</a>' if idx else '<a href="../">← 专题首页</a>')+(f'<a href="../{units[idx+1]["id"]}/">{e(units[idx+1]["title"])} →</a>' if idx+1<len(units) else '<a href="../#catalogue">完整目录 →</a>')+'</nav>'
  dest=B/r['id'];dest.mkdir(exist_ok=True);(dest/'index.html').write_text(shell(r['title'],article,1))
 # Marker-controlled entrances survive full builds and repeated focused builds.
 entry='<a class="issue-link" href="../early-buddhist-art/"><img src="../early-buddhist-art/images/'+cover['photo']+'-900.webp" width="'+str(manifest[cover['photo']]['width'])+'" height="'+str(manifest[cover['photo']]['height'])+'" alt="'+e(cover['alt'])+'" loading="lazy" style="object-fit:contain"><div><p class="eyebrow">EARLY BUDDHIST ART</p><h2>早期佛教艺术</h2><p>犍陀罗、马图拉、鹿野苑与笈多造像、早期佛塔与礼拜、早期金铜佛。</p><p class="issue-meta">'+str(len(works))+' 件作品 · '+str(len(units))+' 篇细读 · 地域与馆藏地图</p><span class="text-link">走进这一辑 →</span></div></a>'
 parent=ROOT/'museum-notes/south-asian-art/index.html'
 s=parent.read_text()
 marker='<!-- early-buddhist-entry -->'+entry+'<!-- /early-buddhist-entry -->'
 if '<!-- early-buddhist-entry -->' in s:
  s=re.sub(r'<!-- early-buddhist-entry -->.*?<!-- /early-buddhist-entry -->',lambda _:marker,s,count=1,flags=re.S)
 else:
  anchor='<a class="issue-link" href="../khajuraho/">'
  assert anchor in s
  s=s.replace(anchor,marker+anchor,1)
 s=s.replace('从一片神庙，走近不同的形象与信仰。','从佛塔到神庙，走近不同的形象与信仰。');parent.write_text(s)
 home=ROOT/'museum-notes/index.html';s=re.sub(r'<!-- early-buddhist-home -->.*?<!-- /early-buddhist-home -->','',home.read_text(),flags=re.S);anchor='<!-- khajuraho-home -->';assert anchor in s;home.write_text(s.replace(anchor,'<!-- early-buddhist-home -->'+entry.replace('href="../early-buddhist-art/"','href="early-buddhist-art/"').replace('src="../early-buddhist-art/','src="early-buddhist-art/')+'<!-- /early-buddhist-home -->'+anchor,1))
 print(f'Built early Buddhist art: {len(works)} object records, {len(units)} reading pages, {len(used)} used photographs; original archive remains separate.')
if __name__=='__main__':build()
