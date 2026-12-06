"""Build the four-museum Han money-tree notebook from shared structured records."""
from pathlib import Path
from html import escape as e
import json,re,math
from build_paintings import frame
ROOT=Path(__file__).resolve().parents[1]
PAGE=ROOT/'museum-notes/money-trees'

def build():
 works=json.loads((PAGE/'data/works.json').read_text());photos=json.loads((PAGE/'data/photos.json').read_text())
 research=json.loads((PAGE/'data/research.json').read_text())
 def research_link(key):
  r=research[key]
  return f'<a href="{e(r["url"],quote=True)}" target="_blank" rel="noopener">{e(r["label"])} ↗</a>'
 def image(pid,eager=False):
  p=photos[pid];v=p['variants'];src=next(x for x in v if x['width']==800)
  return f'<span class="image-box" style="--ratio:{p["width"]/p["height"]};--native-width:{p["width"]}px"><img src="{src["url"]}" srcset="{", ".join(x["url"]+" "+str(x["width"])+"w" for x in v)}" sizes="(max-width:650px) 90vw, 520px" width="{p["width"]}" height="{p["height"]}" alt="{e(p["caption"])}" loading="{"eager" if eager else "lazy"}" {"fetchpriority=high" if eager else ""} decoding="async"></span>'
 def figure(pid,caption=None,eager=False):
  p=photos[pid];caption=caption or p['caption'];full=p['original_url'];caption+='｜Merton摄 · 点击放大'
  return f'<figure class="mt-photo" id="photo-{pid}"><a class="photo-open" href="{full}" data-full-src="{full}" data-caption="{e(caption)}" aria-label="放大：{e(caption)}">{image(pid,eager)}</a><figcaption>{e(caption)}</figcaption></figure>'
 def source(w):return f'<p class="mt-source"><a href="{e(w["source"],quote=True)}" target="_blank" rel="noopener">{e(w["museum"])}｜馆方资料 ↗</a> · <a href="#label-{w["id"]}">现场展签 ↓</a></p>'
 cards=''.join(f'<a class="mt-index-card" href="#{w["id"]}">{image(w["main"])}<span>{w["museum"]}</span><small>{w["date"]}</small></a>' for w in works)
 body=f'''<section class="mt-heading wrap"><p class="eyebrow">HAN DYNASTY / MONEY TREES</p><h1>海外所见<br>汉代摇钱树</h1><p class="mt-deck">钱纹、神鸟与通向来世的树</p><p class="mt-intro">我是四川人。这一页的四株汉代摇钱树，是我在圣安东尼奥、波特兰、普林斯顿和东京拍下的。把照片放在一起时，我才留意到，两株树下都有羊：普林斯顿的陶羊独自托着树，东京那只羊背上还坐着一位仙人。</p><p class="mt-meta">{len(works)}件作品 · {len(works)}家博物馆 · {len(photos)}张现场照片</p><nav class="mt-nav" aria-label="专题导览"><a href="#works">逐件细看</a><a href="#compare">放在一起看</a><a href="#map">所见地图</a><a href="#sources">资料与展签</a></nav></section><section class="wrap mt-index" aria-label="四馆作品入口">{cards}</section>
<section class="mt-context wrap" id="context"><p class="eyebrow">BEFORE LOOKING</p><h2>钱，为什么长在树上？</h2><p>展柜之外，四川新津宝子山的一座东汉崖墓，留下了另一株摇钱树的摆放位置：四具石棺分作两排，每排两具，树立在两排之间。想象一下那间墓室：两排石棺之间，立着一棵枝头垂钱的树。</p><p class="mt-source">{research_link('oxford')}（第169页）</p><p>圆形方孔的钱纹，让人想到死后仍有供给；枝上的仙人与灵兽，又把这份愿望延伸到长生。这类随葬品以今川渝一带为中心，东汉中晚期最为流行。</p><p class="mt-source">{research_link('ecnu')} · <a href="{works[2]['source']}">普林斯顿｜钱纹与来世 ↗</a></p><p>看时可以先分出三层：顶端是谁，枝片里藏了什么，陶座由谁承托。再绕到一侧，观察薄薄的铜片怎样插接、展开。</p></section><div id="works" class="wrap">'''
 def notes(w):
  return f'''<details id="label-{w['id']}" class="mt-notes"><summary>作品资料与现场展签</summary><dl><dt>名称</dt><dd>摇钱树 / Money Tree</dd><dt>地域</dt><dd>{w['region']}</dd><dt>收藏及观看</dt><dd>{w['museum']}，{w['city']}</dd><dt>馆藏编号</dt><dd>{w['accession']}</dd></dl><p>{w['notes']}</p>{figure(w['label'],photos[w['label']]['caption'])}</details>'''
 for i,w in enumerate(works,1):
  heading=f'''<header><p class="eyebrow">{i:02d} / {w['museum_en']}</p><h2>{w['title']}</h2><p class="mt-meta">{w['museum']} · {w['accession']}</p></header>'''
  if w['id']=='portland':
   content=f'''<div class="mt-portland-pair" role="group" aria-labelledby="portland-pair-caption"><div class="mt-pair-images">{figure(w['main'],'侧向整株')}{figure(w['extras'][0],'斜侧整株')}</div><p class="mt-pair-caption" id="portland-pair-caption">{w['pair_caption']}</p></div><div class="mt-work-grid mt-portland-detail">{figure(w['extras'][1],'原片近照 · 树冠饰片、树干小像与枝片接口')}<div class="mt-prose"><p class="mt-date">{w['date']}<br>{w['material']}</p>{''.join('<p>'+e(p)+'</p>' for p in w['paragraphs'])}{source(w)}<p>{e(w['repair'])}</p><p class="mt-source">{research_link('psu')}</p>{notes(w)}</div></div>'''
  else:
   content=f'''<div class="mt-work-grid">{figure(w['main'],w['caption'],i==1)}<div class="mt-prose"><p class="mt-date">{w['date']}<br>{w['material']}</p>{''.join('<p>'+e(p)+'</p>' for p in w['paragraphs'])}{source(w)}<p class="mt-memory">{w['memory']}</p>{notes(w)}</div></div>'''
  body+=f'''<article id="{w['id']}" class="mt-work">{heading}{content}<a class="mt-back" href="#map">在地图上找这家博物馆 ↓</a></article>'''
 body+='</div>'
 # Direct inline SVG maps use Natural Earth coordinates, not illustrative hand-drawn coastlines.
 land=json.loads((PAGE/'data/map-land.json').read_text())
 def region_map(key,bounds,title,ids):
  lo,la,hi,ha=bounds;scale=min(700/((hi-lo)*math.cos(math.radians((la+ha)/2))),350/(ha-la));cx=math.cos(math.radians((la+ha)/2))
  def xy(lon,lat):return ((lon-lo)*cx*scale+20,(ha-lat)*scale+20)
  width=(hi-lo)*cx*scale+40;height=(ha-la)*scale+40
  paths=[]
  for f in land['features']:
   g=f['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
   for poly in polys:
    for ring in poly:
     if not any(lo-10<=x<=hi+10 and la-10<=y<=ha+10 for x,y in ring):continue
     paths.append('<path d="'+' '.join(('M' if j==0 else 'L')+f'{xy(x,y)[0]:.1f},{xy(x,y)[1]:.1f}' for j,(x,y) in enumerate(ring))+' Z"/>')
  marks=''
  for w in works:
   if w['id'] not in ids:continue
   x,y=xy(*w['coordinates']); label={'san-antonio':'圣安东尼奥','portland':'波特兰','princeton':'普林斯顿','tokyo':'东京'}[w['id']]
   marks+=f'<a href="#{w["id"]}" aria-label="{w["museum"]}，查看摇钱树"><circle class="mt-hit" cx="{x}" cy="{y}" r="23"/><circle cx="{x}" cy="{y}" r="5"/><text x="{x+11}" y="{y-12}">{label}</text></a>'
  return f'<figure class="mt-map-region"><figcaption>{title}</figcaption><svg viewBox="0 0 {width:.1f} {height:.1f}" role="group" aria-label="{title}博物馆分布图"><g class="mt-land">{"".join(paths)}</g><g class="mt-markers">{marks}</g></svg></figure>'
 options=''.join(f'<option value="{w["id"]}">{w["museum"]}</option>' for w in works)
 body+=f'''<section id="compare" class="wrap mt-section"><p class="eyebrow">LOOKING TOGETHER</p><h2>换两棵树，换一个问题</h2><p class="mt-intro">先比枝片的疏密，再看树顶与陶座。不同作品并不按实际尺寸等比例显示；这里比较的是形状与图像。</p><div class="mt-compare-controls" hidden><label>左侧<select id="compare-left">{options}</select></label><label>右侧<select id="compare-right">{options}</select></label></div><div class="mt-compare-grid" id="compare-pictures"></div><noscript><p><a href="#princeton">看普林斯顿的羊座</a>，再与<a href="#tokyo">东京的骑羊仙人</a>并读。</p></noscript><div class="mt-questions"><p><strong>树顶。</strong>圣安东尼奥飞凤横展双翼，波特兰的神鸟立在一片宽阔树冠之上，东京则把衔珠动作写进展签。</p><p><strong>枝间。</strong>先找反复出现的钱纹，再看人物与动物怎样穿插其间。相近的构件，也能排出不同的疏密。</p><p><strong>树下。</strong>兽座、羊座和骑者，使承重的部分也成为叙事。试着暂时遮住铜枝，只看陶座，会发现另一组小雕塑。</p></div></section>
<section id="map" class="wrap mt-section"><p class="eyebrow">PLACES OF ENCOUNTER</p><h2>在四座博物馆相遇</h2><p>地图标的是观看博物馆所在城市，不是摇钱树的制作地或出土地。两幅区域图采用不同尺度；点击馆名或圆点返回对应作品。</p><div class="mt-map-grid">{region_map('us',[-130,23,-64,52],'美国 · 三馆',['san-antonio','portland','princeton'])}{region_map('jp',[125,29,147,46],'日本 · 东京',['tokyo'])}</div><ul class="mt-museum-list">{''.join(f'<li><a href="#{w["id"]}">{w["museum"]}</a><span>{w["city"]} · 1件 · {len(w["photo_ids"])}张照片</span></li>' for w in works)}</ul><p class="mt-source">底图：<a href="https://www.naturalearthdata.com/about/terms-of-use/">Natural Earth，公有领域</a>；城市级定位。</p></section>
<section id="sources" class="wrap mt-section"><p class="eyebrow">SOURCES &amp; FIELD PHOTOGRAPHS</p><h2>资料与展签</h2><p>作品及展签照片均为Merton现场摄影。年代、材质与图像解释据各馆展签、馆方记录及以下研究整理。</p><details class="mt-notes"><summary>四馆资料与相关研究</summary><ol>{''.join(f'<li><a href="{e(w["source"],quote=True)}">{w["museum"]}：Money Tree ↗</a>（{w["accession"]}）。<a href="#label-{w["id"]}">查看现场展签</a></li>' for w in works)}</ol><ul>{''.join('<li>'+research_link(key)+'。'+e(r['citation'])+'</li>' for key,r in research.items())}</ul><p>波特兰馆方导读介绍树冠神鸟、树干“似佛”人物及钱纹；其余三馆链接为对象记录或历史展览清单。点击正文照片与展签可查看原图。</p></details></section>'''
 html=frame('海外所见汉代摇钱树',body,description='四家博物馆、四件汉代摇钱树。从钱纹、神鸟与仙人，细看铜枝和陶座中的来世愿望。',sibling=True)
 html=html.replace('<a href="../chinese-painting/">中国书画</a>','<a href="#works">逐件细看</a><a href="#map">所见地图</a>')
 html=html.replace('</head>','<link rel="stylesheet" href="money-trees.css"><script src="money-trees.js" defer></script><meta property="og:image" content="'+photos[works[0]['main']]['variants'][-1]['url']+'"></head>')
 html=html.replace('</body>','<script type="application/json" id="mt-data">'+json.dumps({'works':works,'photos':photos},ensure_ascii=False).replace('</','<\\/')+'</script></body>')
 (PAGE/'index.html').write_text(html)
 home=ROOT/'museum-notes/index.html';s=home.read_text();s=re.sub(r'<!-- money-trees-entry -->.*?<!-- /money-trees-entry -->','',s,flags=re.S)
 entry=f'''<!-- money-trees-entry --><a class="issue-link" href="money-trees/"><img src="{photos[works[0]['main']]['variants'][1]['url']}" width="1280" height="1707" loading="lazy" style="object-fit:contain" alt="汉代摇钱树，飞凤与兽座，圣安东尼奥美术馆，Merton摄"><div><p class="eyebrow">HAN DYNASTY / MONEY TREES</p><h2>海外所见汉代摇钱树</h2><p>铜枝上有钱，也有鸟兽和仙人。把四馆所见放在一起，细看通向来世的树。</p><p class="issue-meta">4件作品 · 10张现场照片<br>逐件细看 / 并排比较 / 所见地图</p><span class="text-link">进入这个小单元 →</span></div></a><!-- /money-trees-entry -->'''
 anchor='</section>\n<section class="future-collections"';assert anchor in s
 home.write_text(s.replace(anchor,entry+anchor,1))
 print('Money trees: 4 works, 10 photographs; page and home entrance built.')
if __name__=='__main__':build()
