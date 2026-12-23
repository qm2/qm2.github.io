"""Data-driven learning routes; shares photographs, objects and sources with the catalogue."""
import json
from build_egypt_names import aliases, bilingual
from html import escape as e

NAV=[('guide','历史与时期','先把作品放回时间'),('types','棺椁的形制','从材料与轮廓辨认'),('beliefs','信仰、图像与经文','看懂身体周围的保护'),('sites','尼罗河与发现','把作品接回古代地点'),('research','下次带着问题看','记录新的相遇与研究')]

def guide_nav(url):
 return '<nav class="eg-learning-nav" aria-label="学习导览">'+''.join(f'<a href="{url}{path}/">{title}</a>' for path,title,_ in NAV)+'</nav>'

def learning_entry(url):
 return '<section class="eg-learning-entry"><p class="eyebrow">在看过的作品之间，建立联系</p><h2>历史与观看</h2><div>'+''.join(f'<a href="{url}{p}/"><strong>{t}</strong><small>{s} →</small></a>' for p,t,s in NAV)+'</div></section>'

def build_guides(top, url, works, ed, k, photo, card, cards, ref, write, heading):
 W={w['id']:w for w in works}
 for x in k['periods']:x['works']=[w['id'] for w in works if x['id'] in w.get('period_ids',[])]
 for x in k['types']:x['works']=[w['id'] for w in works if x['id'] in w.get('type_ids',[])]
 for x in k['discoveries']:x['works']=[w['id'] for w in works if x['id'] in w.get('discovery_ids',[])]
 for x in k['sites']:x['works']=[w['id'] for w in works if any(link['id']==x['id'] for link in w.get('site_links',[]))]
 def related(ids):return cards(ids) if ids else '<p class="eg-small">历史参照 · 期待在以后的观看中补入现场照片。</p>'
 def search(label):return f'<label class="eg-search-label">{label}<input type="search" data-knowledge-search placeholder="名称、异名、材料或地点"></label><p data-knowledge-count aria-live="polite"></p>'
 def detail(id,title,memory,content,extra=''):
  text=' '.join([title,memory,content,aliases(title+' '+memory+' '+content)])
  return f'<details class="eg-knowledge" id="{id}" data-search="{e(text)}"><summary><span><strong>{e(title)}</strong><small>{e(memory)}</small></span><span class="eg-toggle" aria-hidden="true">＋</span></summary><div class="eg-knowledge-body">{content}</div></details>'
 def p(t):return '<p>'+e(t)+'</p>'
 # History: visible overview first, richer explanations inside.
 body=heading('历史与观看','先把作品放回时间，再留意同时存在的不同选择','TIME / SOCIETY / ART')+p('箱形棺、人形棺与面具常常同时使用。这里的十一段是便于温习的历史框架，年代边界随研究体系略有差别；具体作品仍以逐件记录为准。')
 body+='<div class="eg-table-wrap"><table class="eg-overview"><caption>一眼看见时间的轮廓</caption><thead><tr><th>时期</th><th>先记住什么</th><th>亲见入口</th></tr></thead><tbody>'
 for x in k['periods']:
  names='、'.join(W[i]['title'] for i in x['works'][:2]) or '未来重点补充'
  body+=f'<tr><td><a href="#{x["id"]}">{x["title"]}</a><small>{x["date"]}</small></td><td>{x["memory"]}</td><td>{e(names)}</td></tr>'
 body+='</tbody></table></div>'+search('查找时期、材料或作品')
 for x in k['periods']:
  content=p(x['context'])+'<h3>看形制与制作</h3>'+p(x['form'])+'<h3>看信仰怎样进入物件</h3>'+p(x['belief'])+ref(x['refs'])+related(x['works'])+p(x['next'])
  if x['id']=='yellow':content+=f'<a class="eg-read" href="{url}yellow-coffins/">棺椁成为一座宇宙 →</a>'
  body+=detail(x['id'],x['title'],x['date']+' · '+x['memory'],content)
 # Old icon URLs remain valid and jump to their fuller entries.
 old={'isis':'isis-nephthys','horus':'horus-sons','wedjat':'wedjat','texts':'texts','ba':'ba','osiris':'osiris','nut':'nut','djed':'djed','scarab':'scarab','anubis':'anubis','cartonnage':'cartonnage','eyes':'wedjat','hours':'solar-boat','judges':'judgment'}
 body+='<section class="eg-section" id="symbols"><h2>从年代走向图像</h2><div class="eg-pills">'
 for oldid,new in old.items():
  path='types/' if new=='cartonnage' else 'beliefs/'
  body+=f'<a id="{oldid}" href="{url}{path}#{new}">{e(({"cartonnage":"彩绘木乃伊外壳","texts":"葬礼文献"}.get(new,new)) if new not in {i["id"] for i in k["icons"]} else next(i["title"] for i in k["icons"] if i["id"]==new))} →</a>'
 body+='</div><p>从符号、人物到葬礼文本，继续阅读它们怎样共同保护身体。</p></section>'
 write('coffins/guide','历史与观看｜永恒的居所',body)
 # Types with quiet photographic contact index.
 body=heading('棺椁的形制','先认轮廓与材料，再读年代和名字','FORM / MATERIAL / LOOKING')+p('形制是观看的起点，不是单凭外观断代的口诀。同一种材料能服务于不同用途，嵌套则描述多件葬具之间的关系。')+search('查找类型、材料或年代')
 for x in k['types']:
  visual=photo(W[x['works'][0]]['main']) if x['works'] else ''
  content=f'<div class="eg-inset"><div>{visual}</div><div><p class="eg-small">{x["material"]}</p>{p(x["text"])}{ref(x["refs"])}</div></div>'+related(x['works'])
  body+=detail(x['id'],x['title'],x['date'],content)
 body+='<section class="eg-section eg-prose"><h2>在展柜前，按这个顺序看</h2><ol><li>先绕着确认头端、足端、棺盖与棺底。</li><li>看完整轮廓，再看材料接缝与表面处理。</li><li>把人物、神祇、文字和原来的身体位置联系起来。</li><li>拍下全貌、可见内侧、喜欢的局部及完整展牌。</li></ol><p>一个颜色、一种发式，都不足以代替馆藏记录。观察与查证可以来回进行。</p></section>'
 write('coffins/types','棺椁的形制｜永恒的居所',body)
 # Belief narrative, icon dictionary and textual families.
 body=heading('身体、名字与重生','棺椁如何成为居所、神圣身体与宇宙','BELIEF / IMAGES / TEXTS')+'<nav class="eg-pills"><a href="#connections">从身体出发</a><a href="#images">认识图像</a><a href="#texts">葬礼文献</a></nav><section id="connections" class="eg-section">'
 for x in k['beliefs']:
  content=p(x['text'])+ref(x['refs'])+cards(x['works'])
  body+=detail(x['id'],x['title'],'从本站作品进入',content)
 body+='</section><section id="images" class="eg-section"><h2>认识图像</h2><p class="eg-prose">先找轮廓、位置与相邻人物，再读名字。下面的局部来自现场原片；较小的图像保留原有清晰度，点击可回到完整作品。</p>'+search('查找神名、符号、异名或观看线索')
 for x in k['icons']:
  visual=photo(x['photo']) if x['photo'] else card(W[x['work']])
  content=f'<div class="eg-inset"><div>{visual}</div><div>{p(x["text"])}<p><strong>在照片里找：</strong>{e(x["look"])}</p>{ref([x["source"]])}<a class="eg-read" href="{url}atlas/#{x["work"]}">作品资料与展签 →</a></div></div>'
  body+=detail(x['id'],x['title'],x['memory'],content)
 body+='</section><section id="texts" class="eg-section"><h2>不同的经文，不同的载体</h2><p class="eg-prose">继承常常伴随选择与重组。古代使用者并不把这几种传统排成一套人人必须经过的固定课程。</p>'
 for x in k['texts']:
  content=f'<p class="eg-small">载体：{x["medium"]}</p>'+p(x['text'])+p(x['connection'])+ref(x['refs'])
  body+=detail(x['id'],x['title'],x['date'],content)
 body+='</section>';write('coffins/beliefs','身体、名字与重生｜永恒的居所',body)
 # Actual Natural Earth river geometry; approximate regional markers.
 river=json.loads((top/'data/nile.geojson').read_text());coords=river['features'][0]['geometry']['coordinates']
 if river['features'][0]['geometry']['type']=='MultiLineString':lines=coords
 else:lines=[coords]
 xy=lambda lon,lat:(70+(lon-29.5)*100,40+(31.7-lat)*87)
 paths=[]
 for line in lines:paths.append('<path d="'+' '.join(('M' if n==0 else 'L')+f'{xy(lon,lat)[0]:.1f},{xy(lon,lat)[1]:.1f}' for n,(lon,lat,*_) in enumerate(line))+'"/>')
 groups=[(['giza','memphis','saqqara'],'吉萨／孟菲斯／萨卡拉',31.19,29.91,(-20,-15)),(['hawara'],'法尤姆／哈瓦拉',30.90,29.27,(-12,22)),(['abusir-el-melek'],'Abusir el-Melek（推测）',31.09,29.25,(22,9)),(['bersha','antinoopolis'],'代尔拜尔沙／安提诺波利斯',30.88,27.78,(20,-14)),(['meir','asyut'],'梅厄／艾斯尤特',30.95,27.30,(-20,28)),(['akhmim'],'艾赫米姆',31.74,26.57,(18,-5)),(['abydos'],'阿拜多斯',31.92,26.18,(-20,20)),(['thebes','karnak','deir-bahri','kings-valley'],'底比斯及两岸圣地',32.62,25.72,(-18,28)),(['tanis'],'塔尼斯',31.88,30.98,(18,-6))]
 marks=''
 for ids,label,lon,lat,(dx,dy) in groups:
  observed=any(next(t for t in k['sites'] if t['id']==i)['works'] for i in ids)
  x,y=xy(lon,lat);anchor='end' if dx<0 else 'start'
  hitx=x-190 if dx<0 else x-16;hity=min(y-16,y+dy-16);hith=max(y+16,y+dy+6)-hity
  marks+=f'<a href="#{ids[0]}" aria-label="{label}"><rect x="{hitx}" y="{hity}" width="210" height="{hith}" fill="transparent" pointer-events="all"/><circle cx="{x}" cy="{y}" r="16" fill="transparent"/><circle cx="{x}" cy="{y}" r="5" class="{"eg-seen-site" if observed else "eg-context-site"}"/><text x="{x+dx}" y="{y+dy}" text-anchor="{anchor}">{label}</text></a>'
 svg=f'<svg class="eg-nile-svg" viewBox="0 0 490 630" role="group" aria-label="尼罗河沿岸古代地点，区域示意"><defs><clipPath id="nile-clip"><rect width="490" height="630"/></clipPath></defs><g clip-path="url(#nile-clip)"><g class="eg-river">{"".join(paths)}</g><text x="380" y="325" class="eg-river-label">尼罗河</text><text x="225" y="20">地中海方向 ↑</text><g class="eg-sites-markers">{marks}</g></g></svg>'
 body=heading('沿尼罗河，寻找原来的世界','古代地点与近代发现，与亲见博物馆分开观看','LANDSCAPE / TOMBS / DISCOVERY')+p('这张图标示区域关系，不是古代交通路线图，也不把博物馆所在地当作出土地。选一个地区，再读作品与当地之间究竟是什么联系。')
 body+='<div class="eg-sites-layout"><figure class="eg-nile">'+svg+'<figcaption>实心点：关联亲见作品；空心点：历史参照与未来探索。<br>河道：Natural Earth 1:110m，公有领域；地点为区域定位，参考UCL古埃及地图索引。相邻地点合并标注，各地点均可在索引中展开。<a href="https://www.naturalearthdata.com/about/terms-of-use/">底图署名 ↗</a></figcaption></figure><div>'+search('查找遗址、人物或相关作品')
 for x in k['sites']:
  content=p(x['text'])+ref(x['refs'])+(cards(x['works']) if x['works'] else '<p class="eg-small">历史背景节点，不计入亲见藏品。</p>')
  body+=detail(x['id'],x['title'],x['relation'],content)
 body+='</div></div><section class="eg-section" id="discoveries"><h2>发现之后，组合又去了哪里？</h2><p class="eg-prose">古代安葬、古代重新迁移、近代发掘与博物馆入藏，是不同的时间。把它们分开，才看得见一组葬具怎样成为今天的收藏。</p>'
 for x in k['discoveries']:
  body+=detail(x['id'],x['title'],x['date']+' · '+x['place'],p(x['text'])+p(x['connection'])+ref(x['refs'])+cards(x['works']))
 body+='</section>';write('coffins/sites','尼罗河与发现｜永恒的居所',body)
 # Future gaps are clear research questions, not fake visited artworks.
 body=heading('下次，带着这些问题看','把每次观看接在已有的知识上','QUESTIONS / RETURN VISITS')+p('还没见过的类型，也可以先成为一个问题。以下是下一步的观看方向；它们不计入亲见图录，也没有用外部作品照片替代我的现场记录。')
 for n,x in enumerate(k['future'],1):body+=f'<section class="eg-research-row"><span>{n:02d}</span><div><h2>{x["title"]}</h2>{p(x["text"])}</div></section>'
 body+='<section class="eg-section"><h2>两个具体的观看方向</h2>'+p('圣路易斯艺术博物馆的 Kay-neferwy 面具属第19王朝（Dynasty 19）。金贝尔“法老珍宝”展目前公布为2027年3月14日至9月19日；这是未来展览线索，尚未计为观看记录。')+ref(['slam','kimbell-future'])+'<p class="eg-small">展览日期核对：2026年12月8日。出发前仍宜查看馆方安排。</p></section>'
 body+='<section class="eg-section" id="people"><h2>在作品里遇见这些人</h2><div class="eg-person-index">'+''.join(f'<a href="{url}atlas/#{w["id"]}"><strong>{e(w["person"]["name"])}</strong><span>{e(bilingual(w["person"]["identity"] or "身份见作品资料"))}</span></a>' for w in works if w.get('person',{}).get('name'))+'</div></section>'
 body+='<section class="eg-section eg-prose"><h2>留给下一次自己的两行札记</h2><p><strong>这次确认了什么：</strong>记下终于看清的部位、展签变化或新找到的馆藏编号。</p><p><strong>还有什么没看清：</strong>写下需要重拍的角度、尚不明白的神祇与待查的文献。</p><p>一次重访，也许只是终于看清了棺盖背面的一位神祇。记下这个小小的发现，便能让前一次的观看继续下去。</p></section>'
 body+='<details class="eg-note"><summary>仍在追踪的具体问题</summary><p>Taymen的现场照片与展签继续保存在私人研究档案，当前尚未获得足以对应公开条目的馆藏编号；不以相近题名替代确认。另两条待核记录也未加入公开计数。</p><p>Meret-it-es 的墓地仍待确认。外棺的供奉铭文指向 Abusir el-Melek，原墓位置和发掘经过尚不清楚。Harkhebit比较中，莱顿有雅赫摩斯二世（Amasis II）王名的那一件仍待核定编号。</p>'+ref(['e21-research','e21-tech','E17'])+'</details>'
 write('coffins/research','下次带着问题看｜永恒的居所',body)
