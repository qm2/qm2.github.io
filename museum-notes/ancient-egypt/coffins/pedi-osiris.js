// Six plates from the original gallery photographs. Coordinates are normalized to 600 × 800.
(() => {
'use strict'
const guide=document.getElementById('E29-guide')
if(!guide)return
const reader=guide.querySelector('.ng-reader'), images=JSON.parse(reader.dataset.images)
const url=n=>images[n>=90?'n59'+n:'46'+n]
const ink='#173c3d', bronze='#914528',grey='#435857',paper='#faf6eb',gold='#ffda71',teal='#78f8e4',white='#fffdec'
let figs=[],art='',ann=''
const rect=(x,y,w,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>'
const text=(x,y,s,z=32,c=ink,anchor='start',weight=500)=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" font-size="'+z+'" font-weight="'+weight+'" text-anchor="'+anchor+'">'+s+'</text>'
function line(x,y,a,b,c='#b9b9a9',w=2){return '<path d="M'+x+' '+y+'L'+a+' '+b+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round"/>'}
function head(t,b){
 art=rect(0,0,1000,1550,paper)+text(32,48,'MFAH   /   PEDI-OSIRIS     ·     2000.560.A, B',26,bronze,'start',700)+text(968,48,'0'+(figs.length+1)+'   /   06',26,bronze,'end',700)+text(30,116,t,51,ink,'start',700)+text(32,166,b,30,grey)
 ann=''
}
function end(s){
 art+=line(32,1482,968,1482)+text(32,1526,s,25,grey)+text(968,1526,'Merton 现场摄影',24,bronze,'end')
 figs.push('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1550" font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">'+art+'<g class="marks">'+ann+'</g></svg>')
}
function img(n,x,y,w,l=0,t=0,cw=600,ch=800){
 const h=w*ch/cw
 art+='<svg x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" viewBox="'+[l,t,cw,ch].join(' ')+'" preserveAspectRatio="none" overflow="hidden"><image href="'+url(n)+'" width="600" height="'+([74,75,92].includes(n)?450:800)+'"/></svg>'
 return (a,b)=>[x+(a-l)*w/cw,y+(b-t)*w/cw]
}
function aim(ax,ay,[a,b],c=gold){
 ann+=line(ax,ay,a,b,'#122220',7)+line(ax,ay,a,b,c,3.7)+'<circle cx="'+a+'" cy="'+b+'" r="7" stroke="#132627" stroke-width="3" fill="'+c+'"/>'
}
function tag(d,y,name,en,desc,p,c=gold){
 const left=d==='L', x=left?23:977, a=left?'start':'end'
 const ax=left?190:810
 if(p)aim(ax,y+(y===578?-44:13),p,c)
 ann+=text(x,y,name,name.length>5?29:33,ink,a,700)+text(x,y+44,en,en.length>10?25:28,bronze,a)
 if(desc)ann+=text(x,y+88,desc,27,grey,a)
}
function note(y,s,size=30,c=ink){art+=text(32,y,s,size,c)}
head('正面  ·  沿两双翅膀找荷鲁斯四子','按面对木棺的左右。上面两位要绕到侧面，下面两位正面可见。')
let f=img(66,235,202,530,89,0,358,781)
let l=img(73,24,206,188,269,302,65,111)
let r=img(69,788,206,188,260,344,60,106)
tag('L',578,'① 伊姆塞特','Imsety','人头 · 肝',l(292,336),teal)
tag('R',578,'② 哈碧','Hapy','狒狒头 · 肺',r(291,378),teal)
tag('L',762,'③ 多姆泰夫','Duamutef','胡狼头 · 胃',f(145,319),teal)
tag('R',762,'④ 凯布山纳夫','Qebehsenuef','隼头 · 肠',f(395,340),teal)
tag('L',934,'七列铭文','Inscriptions','在双腿之间',f(215,494))
tag('R',967,'彩绘珠网','Bead net','红底菱格',f(386,535))
tag('L',1225,'阿努比斯','Anubis','伏卧的胡狼',f(199,704))
tag('R',1225,'阿努比斯','Anubis','与左侧相对',f(324,709))
function inside(x,y,t,p,side=1){
 const w=t.length*31+30
 aim(x+(side>0?w:0),y-10,p)
 ann+=rect(x,y-41,w,54,'#102d2eef')+text(x+15,y,t,31,white)
}
inside(246,304,'凯普里',f(293,117))
inside(644,585,'努特',f(284,249),-1)
note(1412,'上层的凯普里（Khepri）托着日轮。下层的努特（Nut）屈膝展翼。',28)
note(1456,'青线标四子。两边的小图取自侧面，编号沿用正面展签。',28,grey)
end('正面展签与馆方教学卡   ·   中图从宽项圈下方到足座')
head('背面上段  ·  从献祭到哀悼','先看中央三层，再看红色珠网上的四位站像。左右按照片。')
let a=img(71,200,205,600,0,0,600,777)
tag('L',250,'北方的法老','Lower Egypt','下埃及红冠',a(60,137),teal)
tag('R',250,'南方的法老','Upper Egypt','上埃及白冠',a(511,131),teal)
tag('L',418,'奥西里斯','Osiris','接受祭献',a(222,149))
tag('R',421,'献祭者','Offerer','朝左献供',a(370,161))
tag('L',610,'伊西斯','Isis','跪姿哀悼',a(242,427))
tag('R',610,'奈芙蒂斯','Nephthys','屈膝哀悼',a(373,430))
tag('L',792,'哈托尔','Hathor','左侧长裙',a(93,611),teal)
tag('R',792,'奈赫贝特','Nekhbet','右侧秃鹫首',a(477,599),teal)
tag('L',938,'棺主卧像','Pedi-Osiris','',a(293,612))
tag('R',938,'狮形床','Lion bier','',a(387,631))
note(1041,'床下的四只罐子  ·  又见荷鲁斯四子',37)
let j=img(72,109,1072,782,222.5,110,145,49)
;[[219,260,"② 狒狒头","哈碧"],[402,279,"③ 胡狼头","多姆泰夫"],[586,299,"④ 隼头","凯布山纳夫"],[777,324,"① 人头","伊姆塞特"]].forEach(([x,xx,t,b])=>{aim(x,1340,j(xx,151),teal);ann+=text(x,1384,t,31,ink,"middle",700)+text(x,1431,b,29,bronze,"middle")})
end('背面图例   ·   金线指向背柱，青线指向两侧')
head('背面下段  ·  举臂者和头顶日轮的女神','以狮形床为起点。中央两格各有一尊大像，外侧各有两尊小像。')
let k=img(72,202,203,596,75,0,450,778)
tag('L',298,'四只罐子','Canopic jars','接上幅',k(255,157))
tag('R',274,'狮首','Lion head','向右看',k(354,81))
tag('L',493,'托特','Thoth','朱鹭头',k(161,292),teal)
tag('R',493,'阿蒙','Amun','高耸双羽',k(409,323),teal)
tag('L',676,'盖布','Geb','双臂高举',k(301,267))
tag('R',810,'伊西斯','Isis','红色网裙',k(306,482))
tag('L',912,'北方女神','Lower Egypt','面朝左方',k(175,568),teal)
tag('R',945,'南方女神','Upper Egypt','双手举起',k(414,570),teal)
tag('L',1122,'蝎子','Scorpion','向左卷尾',k(283,728))
note(1282,'再往下看一格',37)
note(1336,'伊西斯脚下、彩色方格上方，画着一只卷尾的蝎子。',31)
note(1385,'大都会有一块足底饰板，凉鞋下也各压着一只蝎子。这里可以',29,grey)
note(1431,'对照看。仅凭这只蝎子，还无法断定画的是蝎子女神。',29,grey)
end('举臂者与女神沿用现场图例的定名   ·   蝎子据照片辨形')
head('肩部  ·  金面两侧的小狒狒','先正对金面，再向两旁走几步。隔着玻璃，很容易漏看肩上的小像。')
let m=img(65,207,203,586,59,46,411,491)
tag('L',291,'贴金面容','Gold leaf','棺主的脸',m(227,264))
tag('R',270,'深蓝假发','Wig','仿青金石色',m(381,372))
tag('L',525,'狒狒','Baboon','举起前爪',m(121,349),teal)
tag('R',555,'狒狒','Baboon','另一侧',m(426,383),teal)
tag('L',730,'假须','False beard','条纹交错',m(284,355))
tag('R',807,'宽项圈','Broad collar','层层花瓣',m(335,517))
let left=img(73,50,936,420,266,174,93,78)
let right=img(69,530,936,420,226,211,94,79)
ann+=text(72,979,'左肩局部',26,white,'start',700)+text(550,979,'右肩局部',26,white,'start',700)
note(1341,'宽项圈两端各有一只顶着圆盘的隼头。往下找，就是四子的上排。',28)
note(1391,'馆方教学卡把肩上举手的狒狒解释为迎接日出。别和下方长方框里',28,grey)
note(1434,'的哈碧混在一起。哈碧有狒狒的头，身体像包裹着的木乃伊。',28,grey)
end('正面与两个侧面   ·   左右按观者面对金面时的方向')
head('胸口  ·  早晨的太阳与夜晚的天空','先看翅膀中间的身体。上面是甲虫，下面是屈膝跪坐的女神。')
let v=img(67,192,207,616,0,0,600,686)
tag('L',317,'金色日轮','Sun disk','初升的太阳',v(305,154))
tag('R',420,'凯普里','Khepri','圣甲虫',v(316,261))
tag('L',569,'蓝绿色圆盘','Disk','一半已残损',v(316,380),teal)
tag('R',653,'努特','Nut','面朝右侧',v(288,454),teal)
tag('L',802,'屈膝跪坐','Kneeling','双腿向右折',v(341,642),teal)
note(979,'同样是胡狼，先看它有没有人的身体。',35)
let e=img(68,34,1019,265,64,68,95,153)
let q=img(68,323,1019,640,16,607,500,202)
art+=text(335,1327,'阿努比斯    Anubis',34,ink,'start',700)
note(1382-1,'',28)
art+=text(335,1380,'两只黑胡狼伏在神龛上，面朝中央。',29,grey)+text(335,1424,'细看每只背后还有一道斜伸的鞭形线条。',28,grey)
ann+=rect(42,1352,241,77,'#112b2cef')+text(162,1384,'③ 多姆泰夫',27,white,'middle')+text(162,1416,'直立 · 胡狼头',24,white,'middle')
end('正面局部   ·   荷鲁斯四子之一与足端阿努比斯')
head('附近的两尊木像  ·  棺主的儿子','在同一处中庭找两尊头戴高羽冠、脚下带长方形底座的小像。')
let s1=img(90,35,204,455,85,0,420,800)
let s2=img(91,510,204,455,85,0,420,800)
art+=text(260,1122,'方格纹底座',32,ink,'middle',600)+text(740,1122,'素色底座',32,ink,'middle',600)
note(1191,'“Pedi-Osiris 之子 Ankh-Hapi”',39,bronze)
note(1246,'展签说，较大的一尊刻有这行铭文。名字把小像和大棺联系起来。',28)
note(1294,'父子可能曾合葬，但没有确切的发掘记录可核对。',29)
note(1367,'两像与木棺的收藏经历相同，先后见于纽约、墨西哥城和日本，',28,grey)
note(1413,'2000 年由休斯顿美术馆购藏。注意两像的羽冠和底座花纹。',28,grey)
end('两尊配套木像   ·   MFAH 2000.563.A–C 与 2000.564.A–C')
const ui=['正面与四子','背面上段','背面下段','金面与双肩','胸口与足座','配套木像']
const root='https://emuseum.mfah.org/objects/', met='https://www.metmuseum.org/art/collection/search/'
const ref=(s,u)=>'<a href="'+u+'" target="_blank" rel="noopener">'+s+' ↗</a>'
const lect='https://static.mfah.com/documents/kinder-art-cards-pedi-osiris.14653316914008744913.pdf'
const rec=root+'49617/coffin-of-pediosiris'
const notes=[
['认头形，也看位置','正面照片里，圣甲虫翅尖两边的上排人物绕到了侧面。往左移，可看清人头的伊姆塞特（Imsety）。往右移，可找到狒狒头的哈碧（Hapy）。回到正面，努特翅尖下的胡狼头和隼头分别是多姆泰夫（Duamutef）和凯布山纳夫（Qebehsenuef）。展签使用 Dua-mut-ef 和 Qebeh-Senu-ef 等拼法。','记下正面的顺序，转到背面，看四个罐盖的头形能否对上。七列文字在照片中可见，展签没给出逐行译文。',ref('休斯顿美术馆教学卡',lect)],
['狮形床下，次序变了','中央上段是向奥西里斯（Osiris）献供。两旁的法老戴不同的冠，指向北方的下埃及和南方的上埃及。下一格中，两位女神都把一只手抬到面前，这是哀悼的姿势。','看狮形床下四只罐子的盖子。从左到右，按头形可辨为狒狒、胡狼、隼、人，正好对应正面编号 ②③④①。展柜里的棺身画着四罐，实际随葬容器的下落仍不详。',ref('大都会 · 哀悼的奈芙蒂斯',met+'551501')+'　'+ref('埃及文物部门 · 内脏罐','https://egymonuments.gov.eg/collections/canopic-jars-8/')],
['伊西斯的两种姿态','上段的伊西斯（Isis）屈膝哀悼。下段的她穿着红色网裙、头顶日轮，与棺盖上棺主的红色珠网呼应。两旁的女神，现场图例只写北方女神与南方女神，未给出专名。','狮形床下方的举臂者，展签明确标成盖布（Geb）。在其他作品中，舒（Shu）也会举臂托天。这幅图依照现场展签。脚下小动物据照片辨为蝎子，未给它附加神名。',ref('大都会 · 脚底的蝎子',met+'548560')+'　'+ref('对照举臂的舒',met+'545347')],
['在侧面看木棺怎样拼合','馆方教学卡记载，木棺用四块雕成的木构件拼合。沿着假发下缘找到横缝，再往侧面走，看棺盖和棺身之间的纵缝。转到背面，横缝正好从献供与哀悼两格之间经过。','棺主是奥西里斯的祭司。脸贴金箔，假发模仿青金石的颜色。仔细看红底菱格交叉处的圆点，珠网是画在木头上的。',ref('馆方木棺档案',rec)+'　'+ref('馆方研究书目','https://static.mfah.com/documents/library-research-guidecoffin-of-pedi-osiris.16741212494692936357.pdf')],
['为什么让甲虫和女神上下相邻？','展签把凯普里与晨日联系起来，把天空女神努特与傍晚的太阳联系起来。古埃及人讲述努特傍晚吞下太阳、次日清晨又将太阳生出来的故事。放在一起看，两双翅膀也就讲出了日落到再生的过程。','Neskhons 的木棺也有努特和圣甲虫。对比两件作品，先认相同的形象，再看这里的画师怎样用红色网格和两组宽大的翅膀安排画面。',ref('大都会 · 努特与太阳的循环',met+'550801')+'　'+ref('对看 Neskhons 木棺','/museum-notes/ancient-egypt/#E12-guide')],
['木像上的父子姓名','两尊木像的馆藏记录都有 Figure of Ankh-Hapi 这个别名。展签说，较大一尊上的铭文称 Ankh-Hapi 为 Pedi-Osiris 之子。这是父子关系的线索，不能单凭这行字断定两人合葬。','馆方记录从 20 世纪 70 年代纽约 Merrin Gallery 开始。1978 年进入墨西哥城 Fundación Cultural Televisa，1991 年转入日本私人收藏。2000 年经纽约 Merrin Gallery，由休斯顿美术馆购入。原墓址没有公布。',ref('馆藏 2000.563',root+'49937/companion-statue')+'　'+ref('馆藏 2000.564',root+'49938/companion-statue')]
]

function start(){
 if (!guide.open) return
 guide.removeEventListener('toggle',start)
 const $=q=>reader.querySelector(q)
 reader.innerHTML=`
  <div class="ng-bar">
   <button class="po-prev" aria-label="上一幅">← 上一幅</button>
   <label><span aria-live="polite"></span><select aria-label="选择图解">${ui.map((t,i)=>'<option>0'+(i+1)+'　'+t+'</option>').join('')}</select></label>
   <button class="po-next" aria-label="下一幅">下一幅 →</button>
  </div>
  <div class="ng-layout">
   <div class="ng-left">
    <button class="po-art" aria-label="放大图解"></button>
    <div class="ng-controls"><button class="po-mark">隐藏标记</button><button class="po-label">看展签</button><button class="po-zoom">放大图解 ⤢</button></div>
   </div>
   <div class="po-info"></div>
  </div>
  <dialog aria-label="放大查看"><div class="ng-controls">
   <button class="po-minus">缩小 −</button><button class="po-plus">放大 ＋</button>
   <button class="po-mark">隐藏标记</button><button class="po-close">关闭 ×</button>
  </div><div class="ng-pan" tabindex="0"></div></dialog>`
 const select=$('select'), dialog=$('dialog'), pan=$('.ng-pan')
 let page=0
 function show(i,move=true){
  if(i<0||i>=figs.length)return
  page=i
  select.selectedIndex=i
  $('.ng-bar span').textContent=select.value+' ▾'
  $('.po-prev').disabled=i===0
  $('.po-next').disabled=i===figs.length-1
  $('.po-art').innerHTML=figs[i]
  const [title,one,two,refs]=notes[i]
  const label=url(i===5?92:i===1||i===2?75:74)
  $('.po-info').innerHTML=`<h3>${title}</h3><p>${one}</p><p>${two}</p><p>${refs}</p>
   <button aria-label="放大现场展签"><img src="${label}" alt="${ui[i]} · 休斯顿美术馆现场展签"></button>`
  $('.po-info button').onclick=$('.po-label').onclick=()=>view($('.po-info img'))
  if(move){
   const link=new URL(location.href)
   link.hash=guide.id
   link.searchParams.set('pedi',i+1)
   history.replaceState(history.state,'',link)
   guide.scrollIntoView({behavior:'instant',block:'start'})
  }
 }
 function view(el){
  const copy=el.cloneNode(true),photo=el.localName==='img'
  pan.replaceChildren(copy)
  $('dialog .po-mark').hidden=photo
  dialog.showModal()
  let z=2
  function scale(n){
   z=n
   copy.style.width=(Math.min(pan.clientWidth,760)*z)+'px'
   pan.scrollLeft=(pan.scrollWidth-pan.clientWidth)/2
   pan.scrollTop=photo?(pan.scrollHeight-pan.clientHeight)/2:0
   $('.po-minus').disabled=z===1
   $('.po-plus').disabled=z===5
  }
  $('.po-minus').onclick=()=>scale(z-1)
  $('.po-plus').onclick=()=>scale(z+1)
  scale(2)
 }
 $('.po-close').onclick=()=>dialog.close()
 dialog.onclose=()=>{if(!dialog.open)pan.replaceChildren()}
 $('.po-art').onclick=$('.po-zoom').onclick=()=>view($('.po-art svg'))
 $('.po-prev').onclick=()=>show(page-1)
 $('.po-next').onclick=()=>show(page+1)
 select.onchange=()=>show(select.selectedIndex)
 const marks=reader.querySelectorAll('.po-mark')
 for(const btn of marks)btn.onclick=()=>{
  const clear=reader.classList.toggle('po-clear')
  for(const b of marks)b.textContent=clear?'显示标记':'隐藏标记'
 }
 reader.addEventListener('keydown',event=>{
  if(dialog.open||event.target===select||event.altKey||event.ctrlKey||event.metaKey)return
  if(event.key==='ArrowLeft')show(page-1)
  if(event.key==='ArrowRight')show(page+1)
 })
 function restorePlate(){
  const n=Number(new URLSearchParams(location.search).get('pedi'))
  const selected=Number.isInteger(n)&&n>=1&&n<=figs.length?n-1:0
  if(!$('.po-art svg')||selected!==page)show(selected,false)
 }
 window.addEventListener('popstate',()=>{if(location.hash==='#'+guide.id)restorePlate()})
 restorePlate()
}
guide.addEventListener('toggle',start)
start()
})()
