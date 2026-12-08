"""Render the Van Gogh notebook from works, media, visits and editorial data."""
from pathlib import Path
from html import escape as e
from collections import Counter,defaultdict
from urllib.parse import urlencode
import json,re
from build_homer import LIGHTBOX
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/van-gogh';TITLE='追寻梵高：十年的光与色彩'
def build():
 load=lambda n:json.loads((BASE/'data'/f'{n}.json').read_text())
 works=load('works');by={w['id']:w for w in works};media=load('media');institutions=load('institutions');visits=load('visits');ed=load('editorial');periods=ed['periods'];topics=ed['topics'];vby={v['work_id']:v for v in visits}
 assert len(by)==len(works)==84
 assert len([m for m in media.values() if m['kind']=='personal'])==164
 counts=Counter(w['period'] for w in works)
 def date(w):
  a=w['date'].split('-');return a[0]+'年'+('／'.join(str(int(n)) for n in a[1].split('/'))+'月' if len(a)>1 else '')
 def url(w):return 'catalogue/#'+w['id']
 def photo(key,caption=None,hero=False,small=False):
  m=media[key];vs=m['variants'];src=next((v for v in vs if v['width']>= (400 if small else 960)),vs[-1]);cap=caption or m['caption'];cred=m['credit'];alt=cap+'；'+cred
  source=f' · <a href="{e(m["source_url"])}" target="_blank" rel="noopener">馆方图像</a> · <a href="{e(m["license"])}">CC0</a>' if m['kind']=='supplement' else ''
  return f'''<figure class="vg-photo" style="--photo-ratio:{m['width']/m['height']:.6f}"><a href="{e(m['original_url'])}" data-photo="{e(key)}" data-caption="{e(cap+' · '+cred)}" aria-label="放大：{e(alt)}"><img src="{e(src['url'])}" srcset="{e(', '.join(v['url']+' '+str(v['width'])+'w' for v in vs))}" sizes="{'(max-width:700px) 92vw, 850px' if hero else '(max-width:700px) 92vw, (max-width:1100px) 44vw, 570px'}" width="{m['width']}" height="{m['height']}" alt="{e(alt)}" {'fetchpriority="high" loading="eager"' if hero else 'loading="lazy"'} decoding="async"></a><figcaption>{e(cap)}<span class="vg-credit">{e(cred)}{source}</span></figcaption></figure>'''
 def thumb(w,path='',small=True):
  key=w.get('supplement_photo') or f'p{w["source_photo_number"]:03d}';m=media[key];v=m['variants'][0]
  cred=' · 馆方完整图（CC0）' if m['kind']=='supplement' else ' · Merton摄'
  return f'''<a class="vg-thumb" href="{path}{url(w)}"><span class="vg-thumb-image"><img src="{e(v["url"])}" width="{m["width"]}" height="{m["height"]}" loading="lazy" alt="{e(w["title_zh"]+cred)}"></span><span class="vg-thumb-title">{e(w["title_zh"])}</span><small>{date(w)} · {e(w["collection_zh"])}</small>{"<small>馆方完整图 · CC0</small>" if m['kind']=='supplement' else ""}</a>'''
 def page(title,body,depth=0,description='以现场照片连接不同城市的梵高作品，按创作时期、题材与观看地点重看。'):
  pre='../'*depth;note='../'*(depth+1)
  nav=[(pre or './','开篇'),(pre+'#years','创作时序'),(pre+'catalogue/','完整图录'),(pre+'places/','观看地点')]
  return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · 博物馆札记 | Merton</title><meta name="description" content="{e(description)}"><meta property="og:image" content="{media['p101']['variants'][-1]['url']}"><link rel="stylesheet" href="{note}museum.css"><link rel="stylesheet" href="{note}caravaggio/caravaggio.css"><link rel="stylesheet" href="{pre}van-gogh.css"><script src="{note}caravaggio/caravaggio.js" defer></script><script src="{pre}van-gogh.js" defer></script></head><body class="vg-page" id="top"><a class="skip-link" href="#main">跳至正文</a><header class="site-header"><a class="signature" href="{note}">Merton</a><nav aria-label="梵高专题">{''.join(f'<a href="{u}">{t}</a>' for u,t in nav)}</nav></header><main class="wrap" id="main">{body}</main><footer class="site-footer wrap"><a href="{note}european-painting/">← 欧洲绘画</a><span>现场摄影与札记 / Merton · 补充图逐张署名</span><a href="#top">回到顶部 ↑</a></footer>{LIGHTBOX}</body></html>'''
 def refs():return '''<details class="vg-sources" id="sources"><summary>资料与阅读</summary><div class="vg-prose"><p>作品资料以现场展签为起点，逐件馆方档案见图录。这里的照片记录一次观看，馆藏地点则可能随捐赠或转让而改变。</p><ul><li><a href="https://www.metmuseum.org/essays/vincent-van-gogh-1853-1890">大都会：梵高的创作生涯</a></li><li><a href="https://www.metmuseum.org/exhibitions/listings/2015/van-gogh">大都会：Irises and Roses，2015年展览</a></li><li><a href="https://www.vangoghmuseum.nl/en/collection/s0176V1962">梵高博物馆：《盛开的杏花》</a></li><li><a href="https://www.clevelandart.org/art/1947.209">克利夫兰：《大悬铃木》及技术研究说明</a></li><li><a href="https://collections.lacma.org/object/263701">LACMA：《塔拉斯孔的驿车》的现藏记录</a></li></ul><p>继续查阅：<a href="https://vangoghletters.org/">梵高书信学术版</a>、<a href="https://catalogues.vangoghmuseum.com/">梵高博物馆学术馆藏图录</a>、<a href="https://vangoghworldwide.org/">Van Gogh Worldwide</a>。这些是后续研究入口，不代表已逐篇研读。</p><p>除三张明确标注的克利夫兰美术馆CC0完整图，作品及展签照片均为Merton现场摄影。拍摄日期没有记录时留空，文件日期不作为参观日期。</p></div></details>'''
 # Home: image-led introduction, then periods and connected works.
 body=f'''<section class="vg-opening"><p class="eyebrow">VINCENT VAN GOGH / 1880—1890</p><h1>追寻梵高<span>十年的光与色彩</span></h1><p class="vg-intro">在不同城市，一次次与梵高相遇。<br>把这些照片放回他十年的创作时序，也把分散在不同展厅里的画，重新放到一起看。</p><p class="vg-meta">{len(works)}条作品记录 · 164张现场照片</p>{photo('p101','《盛开的杏花》 · 1890年2月 · 梵高博物馆',True)}<p class="vg-caption-note">枝条伸入天空，花朵在分岔处展开。这幅画是送给新生儿的礼物。<a href="catalogue/#vg-101">从这幅杏花开始 →</a></p></section>
 <section class="vg-section" id="years"><div class="vg-section-heading"><div><p class="eyebrow">TEN YEARS OF PAINTING</p><h2>沿着创作时序重看</h2></div><a href="catalogue/">全部作品 →</a></div><p class="vg-prose">从纽南的泥土色，走到南方的阳光，再看圣雷米与奥维尔的树木、花束和田野。先选一个时期，也可以沿下方的照片慢慢往前。</p><nav class="vg-years" aria-label="创作时期">'''
 body+=''.join(f'<a href="#period-{p["id"]}"><small>{p["dates"]}</small><strong>{p["name"]}</strong><span>{str(counts[p["id"]])+"件" if counts[p["id"]] else "创作起点"}</span></a>' for p in periods)+'</nav>'
 p=periods[0];body+=f'<aside id="period-1" class="vg-early"><h3>{p["title"]}</h3><p>{p["text"]} <a href="{p["source"]}">生涯背景 ↗</a></p></aside>'
 for p in periods[1:]:
  w=by[p['hero']];body+=f'''<article class="vg-era" id="period-{p['id']}"><div class="vg-era-heading"><p class="eyebrow">{p['dates']} / {p['name']}</p><h2>{p['title']}</h2><p>{p['text']}</p><a class="text-link" href="catalogue/?period={p['id']}">这一时期的{counts[p['id']]}件作品 →</a></div><div class="vg-era-photo">{photo(f'p{w["source_photo_number"]:03d}',f'《{w["title_zh"]}》 · {date(w)} · {w["collection_zh"]}')}<a class="vg-work-link" href="{url(w)}">作品资料与展签 →</a></div><div class="vg-era-related">{''.join(thumb(by[i]) for i in p['works'] if i!=p['hero'])}</div></article>'''
 body+='</section>'
 body+='''<section class="vg-section compare-group" id="flowers"><p class="eyebrow">FOUR BOUQUETS / MAY 1890</p><h2>四束花，散在三座城市</h2><div class="vg-prose"><p>离开圣雷米之前，梵高画了两幅鸢尾、两幅玫瑰，横幅与竖幅彼此呼应。如今把阿姆斯特丹、纽约与华盛顿的照片放在一起，可以重新看见这组创作的关系。<a href="https://www.metmuseum.org/exhibitions/listings/2015/van-gogh">大都会展览研究 ↗</a></p><p>先看花束怎样占据画幅，再留意背景。同样的花，不必有相同的气氛。今日的颜色也留下了时间的痕迹：部分红色颜料已经褪去，原本偏紫的鸢尾与粉红的玫瑰因此改变了面貌。<a href="https://www.metmuseum.org/art/collection/search/436528">鸢尾</a> · <a href="https://www.metmuseum.org/art/collection/search/436534">玫瑰</a></p></div><div class="vg-flower-grid">'''
 for i in ['vg-073','vg-122','vg-128','vg-150']:
  w=by[i];pic=photo("p%03d"%w["source_photo_number"],"《%s》 · %s"%(w["title_zh"],w["collection_zh"]));body+=f'<div>{pic}<a class="text-link" href="{url(w)}">资料与现场展签 →</a></div>'
 body+='</div><p class="vg-small">照片保留原画幅与现场取景；并排展示不表示原作等大。</p></section>'
 body+='<section class="vg-section" id="readings"><p class="eyebrow">LOOK AGAIN</p><h2>沿着一个题材继续看</h2><p class="vg-prose">有时，下一幅值得重看的画，就藏在另一个城市。展开一组，从相近的题材走向不同的画面。</p><div class="vg-reading-list">'
 for t in topics:
  body+=f'<details id="reading-{t["id"]}"><summary><span>{t["title"]}</span><small>{len(t["works"])}件 · 展开并看</small></summary><p>{t["intro"]}</p><div class="vg-small-grid">'+''.join(thumb(by[i]) for i in t['works'])+'</div></details>'
 body+='</div></section><aside class="vg-place-invite"><p class="eyebrow">PLACES OF ENCOUNTER</p><h2>画属于哪里，我又在哪里看见它？</h2><p>收藏与借展把一幅画带到不同城市。休斯顿的几次相遇，就把洛杉矶的收藏带到了眼前。</p><a href="places/">进入观看地点索引 →</a></aside>'+refs()
 (BASE/'index.html').write_text(page(TITLE,body))
 # Catalogue, fully rendered for no-JS access. Only evidence folds are initially closed.
 opts=lambda rows:''.join(f'<option value="{e(str(k))}">{e(v)}</option>' for k,v in rows)
 viewkeys=list(dict.fromkeys(v['institution_key'] for v in visits if v['institution_key']))
 controls=f'''<form class="vg-controls" id="vg-filter" role="search"><label class="vg-query">找一幅画<input id="vg-search" type="search" placeholder="题名、年份、馆藏号或 F／JH 编号" autocomplete="off"></label><label>创作时期<select id="vg-period"><option value="">全部时期</option>{opts((p['id'],p['name']) for p in periods[1:])}</select></label><label>收藏机构<select id="vg-collection"><option value="">全部收藏</option>{opts((k,v['name_zh']) for k,v in institutions.items() if any(w['collection_key']==k for w in works))}</select></label><details class="vg-more-filters"><summary>更多筛选</summary><label>观看地点<select id="vg-viewing"><option value="">全部记录</option>{opts((k,institutions[k]['name_zh']) for k in viewkeys)}</select></label><label>阅读题材<select id="vg-topic"><option value="">全部题材</option>{opts((t['id'],t['title']) for t in topics)}</select></label></details><button type="reset">清除条件</button><p class="vg-filter-count" id="vg-count" role="status" aria-live="polite">{len(works)} / {len(works)} 件作品</p></form>'''
 body='<section class="vg-page-title"><p class="eyebrow">THE PAINTINGS / A PERSONAL CATALOGUE</p><h1>把看过的画放在一起</h1><p>按创作时序重看，也可以从题名、收藏或观看地点寻找。点击照片放大，展开每幅画下的资料与现场展签。</p></section>'+controls+'<p id="vg-empty" hidden>没有符合条件的作品。试着减少关键词，或清除筛选。</p>'
 for p in periods[1:]:
  body+=f'<section class="vg-catalogue-era" data-era="{p["id"]}"><h2>{p["name"]}<small>{p["dates"]}</small></h2><div class="vg-catalogue-grid">'
  for w in [w for w in works if w['period']==p['id']]:
   wid=w['id'];v=vby[wid];ts=[t['id'] for t in topics if wid in t['works']];search=' '.join(str(w.get(k) or '') for k in ['title_zh','title_en','official_title_en','date','F','JH','accession','collection_zh']);key=f'p{w["source_photo_number"]:03d}';images=photo(w.get('supplement_photo') or key)
   if w.get('supplement_photo'):images+=photo(key)
   name=institution_name=institutions[v['institution_key']]['name_zh'] if v['institution_key'] else '未记录'
   viewstatus='观看记录' if v['status'].startswith('user_confirmed') else '观看地点（据展签与照片序列）'
   facts=[('英文题名',w.get('official_title_en') or w['title_en']),('年代',date(w)),('收藏',w['collection_zh']),('馆藏号',w.get('accession')),('媒介',{'Oil on canvas':'布面油画','oil on canvas':'布面油画','oil on fabric':'织物上油画','Oil on fabric':'织物上油画','Oil on cotton':'棉布油画'}.get(w.get('medium'),w.get('medium'))),('尺寸',w.get('dimensions')),('作品目录号',' / '.join(str(w[k]) for k in ['F','JH'] if w.get(k))), (viewstatus,name)]
   facts_html=''.join(f'<div><dt>{e(k)}</dt><dd>{e(str(value))}</dd></div>' for k,value in facts if value)
   source=f'<a href="{e(w["official_object_url"])}" target="_blank" rel="noopener">馆方作品档案 ↗</a>' if w.get('official_object_url') else (f'<a href="{e(w["collection_url"])}" target="_blank" rel="noopener">收藏机构资料入口 ↗</a>' if w.get('collection_url') else '')
   note=ed['notes'].get(wid,'');notehtml=f'<p class="vg-work-note">{e(note)}'+(f' <a href="{e(w["official_object_url"])}">馆方说明 ↗</a>' if w.get('official_object_url') else '')+'</p>' if note else ''
   visitnote=''
   if v.get('exhibition'):visitnote=f'<p>在休斯顿观看：约{e(v["date_approx"])}。<a href="{e(v["source_url"])}">{e(v["exhibition"])}</a>，展期{v["exhibition_start"]}—{v["exhibition_end"]}。</p>'
   extra=('<p>当时展签：Henry and Rose Pearlman Foundation，长期借存普林斯顿大学美术馆。现藏记录：LACMA，M.2025.139。</p>' if wid=='vg-001' else '')
   labelhtml=''.join(photo(f'p{n:03d}') for n in w['source_label_numbers'])
   if not labelhtml:labelhtml='<p class="vg-small">本次照片未附独立展签；作品信息见所列资料。</p>'
   body+=f'''<article class="vg-work compare-group" id="{wid}" data-search="{e(search)}" data-period="{w['period']}" data-collection="{w['collection_key']}" data-viewing="{v['institution_key'] or ''}" data-topics="{' '.join(ts)}"><div class="vg-work-images {'vg-two-images' if w.get('supplement_photo') else ''}">{images}</div><div class="vg-work-copy"><p class="vg-meta">{date(w)} · {e(w['collection_zh'])}</p><h3><a href="#{wid}">{e(w['title_zh'])}</a></h3><p class="vg-english">{e(w['title_en'])}</p>{notehtml}<details class="vg-evidence"><summary>作品资料与现场展签</summary><dl class="vg-facts">{facts_html}</dl>{visitnote}{extra}<p>{source} · <a href="../places/#{v['institution_key'] or 'unknown'}">观看地点</a></p><div class="vg-labels">{labelhtml}</div></details></div></article>'''
  body+='</div></section>'
 body+=refs();(BASE/'catalogue').mkdir(exist_ok=True);(BASE/'catalogue/index.html').write_text(page('完整图录 · 追寻梵高',body,1))
 # Viewing index: separately modelled visits, no invented dates or owner=visit shortcut.
 cityzh={'Amsterdam':'阿姆斯特丹','Houston':'休斯顿','Dallas':'达拉斯','Rotterdam':'鹿特丹','The Hague':'海牙','Mexico City':'墨西哥城','Paris':'巴黎','Rome':'罗马','New York':'纽约','Kansas City':'堪萨斯城','Cleveland':'克利夫兰','Honolulu':'檀香山','Washington, DC':'华盛顿','Portland':'波特兰','Pittsburgh':'匹兹堡','Buffalo':'布法罗','Baltimore':'巴尔的摩'}
 groups=defaultdict(list)
 for v in visits:groups[v['institution_key'] or 'unknown'].append(v)
 body='<section class="vg-page-title"><p class="eyebrow">PLACES OF ENCOUNTER</p><h1>在哪些展厅相遇</h1><p>这里按观看地点串起照片，收藏机构仍保留在作品资料中。实心标记表示已有明确观看记录；空心标记表示目前依据现场展签与照片序列整理。精确参观日期没有记录时留空。</p></section><nav class="vg-place-nav" aria-label="观看地点">'
 for k,vs in groups.items():
  if k=='unknown':continue
  inst=institutions[k];confirmed=sum(v['status'].startswith('user_confirmed') for v in vs);body+=f'<a href="#{k}"><span aria-hidden="true">{"●" if confirmed else "○"}</span> {cityzh.get(inst["city"],inst["city"])} · {inst["name_zh"]} <small>{len(vs)}件</small></a>'
 body+='</nav>'
 for k,vs in groups.items():
  if k=='unknown':continue
  inst=institutions[k];confirmed=sum(v['status'].startswith('user_confirmed') for v in vs);status=f'{confirmed}件观看记录已确认'+(f'；另{len(vs)-confirmed}件据展签与照片序列整理' if len(vs)>confirmed else '') if confirmed else '据现场展签与照片序列整理'
  body+=f'<section class="vg-place" id="{k}"><p class="eyebrow">{e(inst["city"])}</p><h2>{inst["name_zh"]}</h2><p class="vg-small">{status}</p>'
  if k=='MFAH':body+='<p class="vg-prose">哈默收藏的三幅画与《塔拉斯孔的驿车》，记录的是2023年在休斯顿看借展的经历。《岩石》则属于休斯顿美术馆收藏。</p>'
  body+='<div class="vg-small-grid">'+''.join(thumb(by[v['work_id']],'../') for v in vs[:4])+'</div>'
  body+=f'<details><summary>查看这里的全部{len(vs)}件作品</summary><ul class="vg-place-list">'+''.join(f'<li><a href="../catalogue/#{v["work_id"]}">{by[v["work_id"]]["title_zh"]}</a> · {date(by[v["work_id"]])} · {by[v["work_id"]]["collection_zh"]}</li>' for v in vs)+'</ul></details>'
  body+=f'<a class="text-link" href="../catalogue/?viewing={k}">在图录中只看这里 →</a></section>'
 body+=refs();(BASE/'places').mkdir(exist_ok=True);(BASE/'places/index.html').write_text(page('观看地点 · 追寻梵高',body,1))
 print(f'Van Gogh: {len(works)} works, 164 personal originals, 3 CC0 supplements; periods {dict(counts)}; {len(groups)} viewing groups (confirmed/inferred separate).')
if __name__=='__main__':build()
