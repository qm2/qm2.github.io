"""Build Japanese Zen pages from canonical works, photography and editorial data."""
from pathlib import Path
from html import escape as e
import json,re
from build_homer import LIGHTBOX
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'museum-notes/japanese-zen'
def build():
 load=lambda name:json.loads((BASE/'data'/name).read_text())
 works=load('works.json'); by={w['id']:w for w in works}; photos=load('photos.json'); sources={s['id']:s for s in load('sources.json')}; opening=load('opening.json'); ed=load('editorial.json')
 captions={1737:'十牛颂图卷 · 第六段“骑牛归家” · 现场局部',1738:'十牛颂图卷 · 第八段“人牛俱忘” · 现场局部',1739:'十牛颂图卷 · 卷末布袋 · 现场局部',1741:'政黄牛与郁山主 · 双幅全貌；右为政黄牛，左为郁山主',1753:'寒山拾得图 · 双幅全貌；右为寒山，左为拾得',1759:'补陀洛山观音 · 全幅与题赞',1760:'补陀洛山观音 · 人物与山石近照',1761:'补陀洛山观音 · 题赞近照',1767:'双猿捞月 · 立轴全貌',1768:'双猿捞月 · 双猿与枝干近照'}
 def url(pre,path):
  return path if path.startswith('https://') else pre+path
 def img(n,pre='',small=False,eager=False,alt=''):
  p=photos[str(n)];vs=p['variants'];v=vs[0 if small or len(vs)==1 else 1];ss=', '.join(f'{url(pre,a["file"])} {a["width"]}w' for a in vs)
  return f'<img src="{url(pre,v["file"])}" srcset="{ss}" sizes="{("(max-width:640px) 90vw, 380px" if small else "(max-width:720px) 92vw, 680px")}" width="{p["width"]}" height="{p["height"]}" alt="{e(alt)}" loading="{("eager" if eager else "lazy")}" decoding="async"'+(' fetchpriority="high"' if eager else '')+'>'
 def figure(w,n,pre='',label=False,eager=False):
  p=photos[str(n)];caption=(w['title']+' · 现场展签' if label else p.get('caption',captions.get(n,w['title']+' · 全貌')))+' · Merton摄'
  href=p['variants'][-1]['file'] if p['rotation'] or 'original' not in p else p['original']
  width=min(720,700*p['width']/p['height'])
  return f'<figure class="jz-figure" style="--figure-width:{width:.0f}px"><a data-photo href="{url(pre,href)}" data-caption="{e(caption)}" aria-label="放大：{e(caption)}">{img(n,pre,eager=eager,alt=caption)}</a><figcaption>{e(caption)}</figcaption></figure>'
 def cover(w):
  key=w['photos'][0]
  photo=photos[str(key)]
  caption=photo.get('caption',captions.get(key,w['title']+' · 全貌'))
  full=photo['variants'][-1]['file'] if photo['rotation'] or 'original' not in photo else photo['original']
  return f'<a data-photo class="photo-link" href="{full}" data-caption="{e(caption)} · Merton摄" aria-label="放大{e(caption)}">{img(key,alt=caption)}</a>'
 def shell(title,body,depth=0,entrance=False):
  pre='../' if depth else '';note='../../' if depth else '../';zen='../japanese-zen/' if entrance else pre
  return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | Merton</title><meta name="description" content="Merton的日本禅宗书画亲见札记：{len(works)}件作品、现场摄影、题跋与收藏资料。"><link rel="stylesheet" href="{note}museum.css"><link rel="stylesheet" href="{note}caravaggio/caravaggio.css"><link rel="stylesheet" href="{zen}zen.css"><script src="{note}caravaggio/caravaggio.js" defer></script><script src="{zen}zen.js" defer></script></head><body class="jz-page" id="top"><a class="skip-link" href="#main">跳至正文</a><header class="site-header"><a class="signature" href="{note}">Merton</a><nav aria-label="主导航"><a href="{note}japanese-art/">日本艺术</a><a href="{zen or './'}">禅宗书画</a><a href="{zen or './'}#catalogue">观展目录</a></nav></header><main class="wrap" id="main">{body}</main><footer class="site-footer wrap"><a href="{note}">← 博物馆札记</a><span>现场摄影与札记 / Merton</span><a href="#top">回到顶部 ↑</a></footer>{LIGHTBOX}</body></html>'''
 def card(w,pre='',compact=False):
  return f'<article class="jz-card" id="{w["id"]}"><a href="{pre}{w["id"]}/">{img(w["photos"][0],pre,small=True,alt=w["title"]+" · "+w["author"]+" · 现场照片")}<h3>{e(w["title"])}</h3></a><p class="jz-meta">{e(w["author"])}<br>{e(w["date"])} · {e(w["museum"] or "")}</p>'+('' if compact else '<p>'+e(w['short_introduction'])+'</p>')+'</article>'
 def refs(w):
  lis=''.join(f'<li id="ref-{sid}"><a href="{e(sources[sid]["url"],quote=True)}">{e(sources[sid]["title"])} ↗</a>'+(' <small>馆方公开索引；原页访问受限。</small>' if sid in ['S11','S14'] else '')+'</li>' for sid in w['source_ids'])
  return f'<section class="jz-prose jz-sources" id="sources"><h2>资料与来源</h2><ol>{lis}<li><a href="#labels">Merton现场展签照片</a>；馆名另据个人观看记录核对。</li></ol></section>'
 cards={}
 for w in works:
  first=w['photos'][0]
  info=' · '.join(filter(None,[w['date'],w['material'],w['museum'],w['accession']]))
  body=f'<header class="jz-heading"><p class="eyebrow"><a href="../#{w["id"]}">松声与月影</a> / {w["id"].upper()}</p><h1>{e(w["title"])}</h1><p>{e(w["author"])}</p><p class="jz-meta">{e(info)}</p><p class="jz-deck">{e(w["short_introduction"])}</p></header>'+figure(w,first,'../',eager=True)
  start=len(body)
  if w.get('dimensions'):body+='<p class="jz-prose jz-meta">'+e(w['dimensions'])+'</p>'
  body+='<article class="jz-prose"><h2>画前细读</h2>'
  inline_photos=w.get('paragraph_photos',{})
  for i,p in enumerate(w['paragraphs']):
   heading=w.get('paragraph_headings',{}).get(str(i))
   if heading:body+='<h2>'+e(heading)+'</h2>'
   keys=w['paragraph_sources'][i]
   citation=''.join(f' <a class="jz-cite" href="#ref-{sid}" aria-label="{e(sources[sid]["title"])}">[{w["source_ids"].index(sid)+1}]</a>' for sid in keys)
   body+='<p>'+e(p)+citation+'</p>'
   if str(i) in inline_photos:body+=figure(w,inline_photos[str(i)],'../')
  body+='</article>'
  if w['inscription_original']:
   inscription_refs=f'<a href="#ref-{w["inscription_source_ids"][0]}">出处 ↓</a>'
   if w.get('companion_reading'):
    inscription_refs=' · '.join(f'<a href="#ref-{sid}">{label} ↓</a>' for sid,label in zip(w['inscription_source_ids'],['馆方释文','原典出处']))
   body+=f'<section class="jz-prose jz-inscription"><h2>纸上的文字</h2><blockquote lang="zh-Hant">{e(w["inscription_original"]).replace(chr(10),"<br>")}</blockquote><p class="jz-meta">{e(w["inscription_note"])} {inscription_refs}</p></section>'
  if w.get('companion_reading'):
   r=w['companion_reading']
   body+=f'<section class="jz-prose jz-inscription" id="companion-reading"><h2>{e(r["title"])}</h2><p>{e(r["intro"])}</p><blockquote>{e(r["quotation"]).replace(chr(10),"<br>")}</blockquote><p class="jz-meta">{e(r["reference"])} <a href="#ref-{r["source_id"]}">原典出处 ↓</a></p><p>{e(r["interpretation"])}</p></section>'
  remaining=[n for n in w['photos'][1:] if n not in inline_photos.values()]
  if remaining:body+='<section class="jz-gallery" aria-label="其他现场照片">'+''.join(figure(w,n,'../') for n in remaining)+'</section>'
  body+='<section class="jz-prose"><h2>收藏与流转</h2><p>'+e(w['collection_history'])+' <a class="jz-cite" href="#sources">[来源]</a></p>'
  if w['notes']:body+='<details><summary>资料注</summary><p>'+e(w['notes'])+'</p></details>'
  body+='</section><section class="jz-prose"><details id="labels"><summary>现场展签</summary>'+''.join(figure(w,n,'../',label=True) for n in w['labels'])+'</details></section>'
  body+=refs(w)
  # Share each reading and its source links between the catalogue and its permalink.
  wid=w['id']
  reading=body[start:].replace('../images/', 'images/')
  reading=reading.replace('id="', f'id="{wid}-').replace('href="#', f'href="#{wid}-')
  reading=reading.replace('<h2>', '<h4>').replace('</h2>', '</h4>')
  links=' · '.join(f'<a href="#{x}">{e(by[x]["title"])}</a>' for x in w['related'])
  if links:reading+='<p class="jz-cross">并看　'+links+'</p>'
  if wid in ['j16','j17','j18']:reading+='<p><a href="../water-moon-guanyin/">水月观音木雕 →</a></p>'
  author=w['author'].split(' ')[0] if not w['author'][0].isascii() else w['author']
  author=author.replace('；',' · ')
  note=ed['captions'].get(wid,w['short_introduction'])
  label=' · '.join(filter(None,[w['museum'],w['accession']]))
  date=f' · {w["visit_date"]} 亲见' if w['visit_date'] else ''
  extra='<p class="jz-meta">骑牛归家 · 手卷局部</p>' if w['photos'][0]==1737 else ''
  cards[wid]=f'''<article class="object-card jz-card compare-group" id="{wid}">
{cover(w)}<div class="object-body">{extra}<p class="jz-by">{e(author)} · {e(w["date"])}</p>
<h3>{e(w["title"])}</h3><p class="jz-meta">{e(label)}</p><p class="jz-note">{e(note)}</p>
<details class="jz-record" id="{wid}-record"><summary>详细资料<span aria-hidden="true">＋</span></summary>
<p class="jz-meta">{e(w["author"])}<br>{e(w["material"]+date)}</p>{reading}
<a class="jz-permalink" href="{wid}/">独立阅读 ↗</a></details></div></article>'''
  if w['related']:body+='<section class="jz-related"><h2>放在一起看</h2><div class="jz-grid">'+''.join(card(by[x],'../',True) for x in w['related'])+'</div></section>'
  if w['id'] in ['j16','j17','j18']:body+='<p class="jz-prose"><a href="../../water-moon-guanyin/">从绘画回看观音木雕 →</a></p>'
  path=BASE/w['id'];path.mkdir(exist_ok=True);(path/'index.html').write_text(shell(w['title'],body,1))
 poem=opening['poem'];poemurl=sources['S41']['url']
 hero=by[ed['hero']]
 count=len(works)
 groups=ed['groups']
 nav=''.join(f'<a href="#{g["id"]}">{e(g["title"])}</a>' for g in groups)
 verse='<br>'.join(e(x) for x in poem['display_lines'])
 preface=''.join('<p>'+e(x)+'</p>' for x in opening['personal_preface'])
 body=f'''<nav class="breadcrumbs" aria-label="当前位置"><a href="../">博物馆札记</a><span>/</span><a href="../japanese-art/">日本艺术</a><span>/</span><span>禅宗书画</span></nav>
<section class="hero jz-hero"><div class="hero-copy">
<p class="eyebrow">JAPANESE ZEN PAINTING &amp; CALLIGRAPHY</p>
<h1>日本禅宗书画</h1><p class="subtitle">{e(opening['section_title'])}</p>
<blockquote>{verse}<cite><a href="{e(poemurl)}">{e(poem['attribution'])}</a></cite></blockquote>
<nav class="jz-nav" aria-label="本辑导览"><a href="#collection">作品图录 · {count} 件／组</a><a href="#catalogue">按馆查找</a><a href="#timeline">年表</a><a href="#preface">自序</a></nav></div>
<figure class="hero-image compare-group">{cover(hero).replace('loading="lazy"','loading="eager" fetchpriority="high"')}<figcaption><a href="#{hero['id']}">{e(hero['author'].split()[0])} · {e(hero['title'])}</a><br><span>{e(hero['museum'])} · {e(hero['accession'])}</span></figcaption></figure></section>
<nav class="jz-nav jz-chapters" id="collection" aria-label="图录分组">{nav}</nav>
<section id="catalogue"><details><summary>总目录 · {count} 件／组<span aria-hidden="true">＋</span></summary>
<div class="jz-filter" hidden><label class="jz-search">查找作品、作者、馆名或藏品号<input type="search" id="zen-search" placeholder="如 月舟、观音、波特兰"></label><p id="zen-count" aria-live="polite">{count} 件／组</p></div>
<ul class="jz-directory">'''
 for group in groups:
  for wid in group['works']:
   w=by[wid]
   keys=' '.join(str(w.get(k) or '') for k in ('title','title_en','title_original','author','museum','date','accession','inscription_original'))
   body+=f'<li data-search="{e(keys)}"><a href="#{wid}">{e(w["title"])}</a><span>{e(w["author"])} · {e(w["date"])}<br>{e(w["museum"])} · {e(w["accession"])}</span></li>'
 body+='</ul></details></section>'
 for i,g in enumerate(groups,1):
  layout=' jz-trio' if len(g['works'])==3 else ''
  body+=f'<section class="jz-section" id="{g["id"]}"><header><p class="eyebrow">{i:02} / {len(groups):02}</p><h2>{e(g["title"])}</h2><p>{e(g["intro"])}</p></header><div class="object-grid jz-works{layout}">'
  body+=''.join(cards[x] for x in g['works'])+'</div></section>'
 body+='<aside class="jz-end"><details id="timeline"><summary>年表与收藏<span aria-hidden="true">＋</span></summary><ol class="jz-timeline">'+''.join(f'<li><span>{e(t)}</span><a href="#{k}">{e(v)}</a></li>' for t,v,k in ed['timeline'])+'</ol><p>'+e(ed['collection_intro'])+'</p><p>本辑也收录与禅门题材相关的僧俗书画。慈云、寂严属真言宗，豪潮属天台宗，蕪村与池大雅则以文人画著称。</p></details>'
 body+=f'<details id="preface"><summary>松声与月影 · 自序<span aria-hidden="true">＋</span></summary>{preface}</details></aside>'
 body+='<p class="jz-nav"><a href="../chinese-painting/">中国书画</a><a href="../water-moon-guanyin/">水月观音</a><a href="../japanese-buddhist-sculpture/">东瀛佛影</a><a href="#collection">返回图录 ↑</a></p>'
 (BASE/'index.html').write_text(shell('日本禅宗书画 · 松声与月影',body))
 entrance=ROOT/'museum-notes/japanese-art';entrance.mkdir(exist_ok=True)
 body='<header class="jz-heading"><p class="eyebrow">JAPANESE ART</p><h1>日本艺术</h1><p class="jz-deck">从松声与月影开始，留下纸墨之间的相遇。</p></header><a class="issue-link" href="../japanese-zen/">'+img(1767,'../japanese-zen/',alt='伊藤若冲《双猿捞月》全貌',eager=True)+'<div><h2>日本禅宗书画</h2><p>松声与月影</p><p>从梦窗疏石的墨迹，到若冲的双猿与近代观音画。'+str(len(works))+'件／组作品，沿着字、画与留白慢慢看。</p><span class="text-link">进入这一辑 →</span></div></a>'
 parent=entrance/'index.html'
 # The Japanese sculpture builder owns the other links on this page.
 if parent.exists():
  entry=body[body.index('<a class="issue-link"'):]
  html,count=re.subn(r'<a class="issue-link" href="../japanese-zen/">.*?</a>',lambda m:entry,parent.read_text(),count=1,flags=re.S)
  if not count:raise ValueError('Japanese art entrance missing')
  html=re.sub(r'日本禅宗书画亲见札记：\d+件作品',f'日本禅宗书画亲见札记：{len(works)}件作品',html)
  parent.write_text(html)
 else:parent.write_text(shell('日本艺术',body,entrance=True))
 home=ROOT/'museum-notes/index.html';html=home.read_text()
 entry='<!-- japanese-home --><a class="issue-link" href="japanese-art/"><img src="japanese-zen/images/1767-900.webp" alt="伊藤若冲《双猿捞月》，现场全貌" width="'+str(photos['1767']['width'])+'" height="'+str(photos['1767']['height'])+'" loading="lazy" style="object-fit:contain"><div><p class="eyebrow">JAPANESE ART</p><h2>日本艺术</h2><p>松声与月影：从中世墨迹到近代观音画，看字、画与留白如何相遇。</p><p class="issue-meta">首辑：日本禅宗书画 · '+str(len(works))+'件／组</p><span class="text-link">进入这一辑 →</span></div></a><!-- /japanese-home -->'
 # Only a full rebuild needs to seed this link. Other builders nest entries here.
 if 'href="japanese-art/"' not in html:
  html=html.replace('<a class="issue-link" href="european-painting/">',entry+'<a class="issue-link" href="european-painting/">',1);home.write_text(html)
 print(f'Built Japanese art entrance, Zen topic and {len(works)} detail pages.')
if __name__=='__main__':build()
