// Neskhons, HMNS 22.2013.01ab. All directions refer to the photograph.
(() => {
const guide = document.getElementById('E12-guide')
if (!guide) return
const base = 'https://images.mertonmuseum.com/museum-notes/ancient-egypt/images/hmns/'
const pic = n => base + 'h56' + n + (n === 71 ? '-ba' : n === 75 ? '-wings' : '-1280') + '.webp'
const ink='#223d40', aqua='#82f3e0',amber='#ffdc72',white='#fffbe9',salmon='#ffb797'
const svg=(w,h,art)=>'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" style="width:100%;display:block" font-family="Noto Sans CJK SC,sans-serif">'+art+'</svg>'
// Plate coordinates use the 1280 × 1707 photographs. Two details are already cropped.
function im(n,x,y,w,h,v,r=false) {
  if(n===71 || n===75) return '<image href="'+pic(n)+'" x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" preserveAspectRatio="none"/>'
  return '<svg x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" viewBox="'+v+'" preserveAspectRatio="none"><image href="'+pic(n)+'" width="1280" height="1707" '+(r?'transform="translate(1707 0) rotate(90)"':'')+'/></svg>'
}
const tx=(x,y,size,s,c=ink,weight=500,anc='start')=>'<text x="'+x+'" y="'+y+'" font-weight="'+weight+'" font-size="'+size+'" fill="'+c+'" text-anchor="'+anc+'">'+s+'</text>'
const path=(d,col,w=3.5)=>[["#1c1e1cca",w+3],[col,w]].map(([c,z])=>'<path d="'+d+'" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-width="'+z+'" stroke="'+c+'"/>').join('')
const m=(x,y,v,c=white,r=21)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="#142c2f" stroke="'+c+'" stroke-width="3"/>'+tx(x,y+r*.4,r*1.24,v,c,700,'middle')
const lead=(x,y,a,b,id,col=white,r=21)=>path('M'+x+' '+y+'L'+a+' '+b,col,2.6)+'<circle cx="'+a+'" cy="'+b+'" r="6" fill="'+col+'" stroke="#172c31" stroke-width="2"/>'+m(x,y,id,col,r)
const fg=im(62,0,0,1110,870,'85 185 1110 870')
const shapes=[
['A',amber,'M432 172 Q435 146 456 150 Q479 151 471 177 L467 209 L471 260 L466 327 L440 327 L435 245 L441 206 Z','M597 167 Q599 141 620 146 Q640 149 629 177 L627 213 L628 278 L624 329 L599 329 L598 221 Z'],
['B',aqua,'M284 445 L318 414 L331 378 L355 369 L367 346 L505 345 L496 442 L373 448 Z','M562 346 L719 345 L724 371 L749 382 L778 436 L714 445 L565 441 Z'],
['A',amber,'M446 553 Q459 540 481 550 L482 592 L481 660 L476 704 L454 704 L448 616 Z','M589 555 Q591 530 609 531 Q636 532 628 562 L624 588 L620 701 L596 701 L594 621 Z']]
const emph=shapes.map(([k,c,a,b])=>'<g data-focus="'+k+'">'+path(a,c,3.6)+path(b,c,3.6)+'</g>').join('')
const ai=emph+'<g data-focus="A">'+[[429,115,444,151],[650,107,625,148],[409,737,456,705],[663,734,613,704]].map(([a,b,x,y])=>path('M'+a+' '+b+' L'+x+' '+y,amber,3)+m(a,b,'A',amber)).join('')+'</g><g data-focus="B">'+path('M235 397 L313 411 M837 391 L755 397',aqua)+m(235,397,'B',aqua)+m(837,391,'B',aqua)+'</g>'
const hot=(args)=>args.map(([v,c,...pts])=>'<g data-focus="'+v+'">'+pts.map(t=>lead(...t,v,c)).join('')+'</g>').join('')
const full=(n,x,y,w,h)=>im(n,0,0,w,h,[x,y,w,h].map(z=>z*1280/850).join(' '))
const items=[]
function add(title,sub,w,h,img,loc,lines,credit,source='cat'){
  items.push({title,sub,w,h,img,loc,lines,credit,source})
}
add('先找两位女神','棺盖正面 · 宽项圈下方',1110,870,fg,ai,[
['A','奈赫贝特','Nekhbet','黄框内是红裙立像。上排以圣甲虫为中心，下排以举枝的 Heh 为中心。每排各有两尊坐神，脸都朝外，所以身后的女神靠近中线。'],
['B','瓦吉特','Wadjet · Wadjyt','青框内是两位展翅的眼镜蛇女神。先找正中间的大红日轮，再向左右看两组短翅。各自外端还有一枚小红日轮。'],
['A','上排与下排','图录的用词略有区别','图录在上排点名左侧的奈赫贝特，右侧称为相似的女神。下排两侧都记作奈赫贝特。右上这位依据对称关系标出，身份尚有疑问。'],
['B','别把三层翅膀连成一只鸟','从短翅向下看','瓦吉特下方还有一整排更长的翅膀，属于中央的天空女神努特。左右边缘还伸出另外两组羽翼，见第 3 图。']
],'棺盖胸腹部','lid')
add('沿中线，从太阳读到永恒','棺盖正面 · 五处看点',1110,870,fg,
hot([['1',white,[265,65,495,77],[230,795,492,767]],['2',amber,[534,110,534,272]],['3',aqua,[131,477,511,437]],['4',amber,[793,671,543,631]],['5',salmon,[135,340,397,272],[962,324,666,269]]]),[
['1','展翅日轮','Winged sun disk','上下一对，中央都是圆日。最上方的白色羽毛沿项圈下缘展开，下方的日轮把神像和腿部供奉文隔开。'],
['2','戴冠的圣甲虫','Scarab · Triple Atef crown','看小甲虫两边的腿，再顺着上方三枚小圆点往上看。图录把这组复杂的冠饰辨认为三重阿特夫冠。'],
['3','天空女神努特','Nut','大日轮下是朝向右方的头，下面有红色屈膝双腿。顺着肩部往两侧看，最长的一对翅膀属于她。'],
['4','举棕榈枝的神','Heh','两臂向外举，身体下方为弯曲的腿。棕榈枝代表漫长的时间，这个形象表达“百万年”。'],
['5','戴日轮的坐神','上排两侧的祝语','左侧大意是赐予生命和稳固，右侧还提到统治权，并与太阳神拉（Re）相比。不能只凭日轮确定坐神的名字。']
],'棺盖胸腹部中线','lid')
const two=(n,v,hh,n2,v2,hh2)=>im(n,0,0,900,hh,v,true)+im(n2,0,hh+14,900,hh2,v2,true)
add('哪些羽翼从侧面伸出来？','棺盖的弧面 · 上方为棺主头部方向',960,815,
im(75,0,0,570,815,'37 914 555 793')+im(64,582,0,378,368,'390 180 490 477')+im(62,582,380,378,435,'702 319 368 423'),
hot([['1',aqua,[86,318,282,423],[926,72+380,750,504]],['2',amber,[78,636,315,690],[937,751,759,724]],['3',white,[83,503,347,554],[920,603,767,603]],['4',salmon,[634,63,689,154],[913,66,843,153]]]),[
['1','上方扇开的羽翼','侧面上组','靠近圣甲虫的高度。左图从侧面看，能看到一束羽毛沿着木棺弧面伸向正面。右下图是另一边的相应位置。'],
['2','下方扇开的羽翼','侧面下组','与 Heh 及两尊坐神同高。图录记载棺盖左右各有一位展翅女神和一只大隼。正面看不到完整的头与身体，很难判断哪组属于女神，哪组属于隼。'],
['3','努特的长翼','Nut','夹在两组羽翼之间，从正中一路向外伸。顺着长羽的方向往回找，就能找到第 2 图中屈膝的努特。'],
['4','双拳之间的蛇女神','Cobra goddesses','右上图是胸前另一个很小的场景。两枚凸起的红日下各有一位蛇女神。图录没有在这处指名瓦吉特。']
],'斜面、双拳与另一侧','side')
add('白袍、裹尸布和一只举手的鸟','棺身外壁 · 头端在右，沿画面向左读',900,778,
two(70,'0 561 1300 496',343,71,'302 570 1100 515',421),
hot([['1',white,[874,211,806,145],[216,56,111,136]],['2',amber,[460,94,596,67]],['3',aqua,[162,411,260,522]],['4',white,[32,639,86,566]],['5',salmon,[517,530,422,495]]]),[
['1','生者的装束','上图 · 举起双臂的礼拜者','看向左右的两个白袍人，手掌举在身前，腿部藏在有褶的长衣中。馆方把这样的形象解释为生前装束的棺主。'],
['2','日轮中的眼睛','Wedjat eye','顺着右侧白袍人的视线看，坐神头上的圆盘里还有一只眼。神与人之间是堆满供品的供桌。'],
['3','人首鸟身的巴','Ba-bird','下图左半的鸟有一张人脸，两只手朝坐神举起，背后垂下长长的尾羽。巴可以在死后离开墓室，再回到身体。'],
['4','包裹起来的形象','Mummiform figure','站在鸟的左边，躯干带条纹，双腿合拢。上、下两图可比较生者和木乃伊两种装束。'],
['5','头上有长羽的坐神','Plumes, disk and horns','面朝人首鸟。按图录，这组冠饰由长羽、日轮和角组成。仅凭外形还不足以给他确定的神名。']
],'转正后局部，两图略有重叠','ba')
add('胡狼头的神和山中的母牛','棺身外壁 · 从中段到足端',900,760,
two(72,'231 509 1110 480',389,74,'122 502 1540 610',357),
hot([['1',aqua,[739,172,587,116]],['2',amber,[145,105,305,103]],['3',white,[503,333,379,160]],['4',amber,[73,643,392,535]],['5',aqua,[133,445,247,475]],['6',white,[826,692,683,546]]]),[
['1','高冠胡狼头坐神','图录记作 Net','看向左侧的长吻，手中握着权杖。佳士得把这尊神的题名读作 Net，不能见到胡狼头就一律叫阿努比斯。'],
['2','以羽毛为头的形象','Feather-headed figure','后面一位的颈部伸出弯曲的羽毛，前面一位保留人头。图录没有给羽毛形象确定神名。'],
['3','供桌前的两位立像','Mummiform figures','两人都紧裹着彩色条纹。前方是供桌，正对胡狼头坐神。'],
['4','从山中走出的哈托尔','Hathor','找牛角中的红日、长长的牛脸和伸出的前腿。身后倾斜的彩色线条画的是山坡。底比斯墓地常画女神以母牛形态现身。'],
['5','牛背上方的鸟','翼与牛背重叠','鸟首向左，翅膀向右伸出。图录只明确了下方的哈托尔母牛，鸟的神名待考。'],
['6','另一幅供奉图','日轮与眼睛再次出现','坐神头顶的圆盘中也画了一只眼。对面紧裹的立像头顶有圣甲虫形符号，图录释为“变化、化生”。']
],'转正后局部','side')
add('两列文字夹着三幅小画','棺盖下部 · 从膝部到足面',690,1010,full(63,80,76,690,1010),
hot([['1',aqua,[61,277,224,288],[623,271,449,300]],['2',white,[512,134,397,263]],['3',amber,[513,497,337,490]],['4',white,[107,664,302,640]],['5',amber,[121,853,337,815]]]),[
['1','王赐供奉文','Ḥtp-dỉ-nsw · Offering formula','两条浅色竖带从展翅日轮下方一直延伸到足端。图录释读的祈愿包括食物、一切美好洁净的供品和甘美之物。'],
['2','两位相对而坐的神','上格','有别于第 1 图里背向而坐的神。两位都朝向中央，手中执杖，头顶有红色日轮。'],
['3','两隼与圣甲虫','中格','中间是日轮和甲虫。左右两只戴冠的隼相对而立。这里可直接看到收拢的鸟翼，和棺内的大隼相比较。'],
['4','双眼与生命符','Wedjat eyes · Ankh','两只眼睛之间是上面有环的生命符。眼纹叫 Wedjat，和女神 Wadjet 的英文拼法很像，指的却是不同形象。'],
['5','足面中央的祈愿','Osiris','足面向奥西里斯祈祷。按图录意译，称他为永恒之主、西方之首、从地平线升起的大神。此处反光较强。']
],'棺盖腿部、足面','cat')
add('头端有两只完全不同的鸟','棺内 · 头端与双肩',850,822,full(65,0,0,850,822),
hot([['1',amber,[184,73,412,87]],['2',aqua,[682,293,500,338]],['3',white,[203,379,433,425]],['4',salmon,[122,489,394,404]],['5',aqua,[705,475,510,567]],['6',amber,[559,783,370,677]]]),[
['1','人首鸟身的巴','Ba-bird','正面人脸，头靠在两只眼之间，双翼沿着弧形内壁垂下，尾羽有红白横带。图录将两侧的题铭释作“从地平线升起的主人”。'],
['2','太阳船与地平线','Sacred bark · Akhet','找红日下面向两端上翘的船身。船上载着两峰间升起的日轮，这就是表示地平线的符号。'],
['3','写着奥西里斯的椭圆框','Osiris','这两位神中间的椭圆框，图录读作“奥西里斯，永恒之主”。下方另有阿蒙霍特普一世的王名圈，不能把两处认成同一个名字。'],
['4','生命符','Ankh','相对的两位神各握着一个有环的十字形符号。下方横带两端的祈愿也献给奥西里斯。'],
['5','双眼夹着日轮','Wedjat eyes · Akhet','一双眼分别朝左右，中央又出现地平线。Wedjat 是眼纹，象征恢复与保护。'],
['6','展翅的隼','Falcon','看钩喙和侧转的鸟头，和最上方的人脸对比。图录把上方短铭释作“神圣的土丘”，没有凭这行字判定隼的神名。']
],'棺内上部','cat')
add('谁跪在国王面前？','棺内 · 蓝冠法老及身边的神祇',850,1050,full(66,0,0,850,1050),
hot([['1',amber,[238,288,388,374],[505,179,495,347]],['2',aqua,[744,330,607,375]],['3',white,[108,296,206,385]],['4',salmon,[768,508,587,590]],['5',aqua,[108,596,292,677]],['6',amber,[191,917,316,809]],['7',white,[623,938,517,831]]]),[
['1','阿蒙霍特普一世','Amenhotep I','蓝冠、弯杖和连枷，身体裹成木乃伊。脸前是王名圈，脑后有保护、生命和统治权的祝语。棺主的身体曾覆盖这幅王像。'],
['2','白衣献供人','可能是 Neskhons','馆方把他解释为跪着献水的棺主。图录对旁边短铭的读法有保留，人物身份仍宜注明出处。'],
['3','头顶西方标志的神','题作 Ba','在隼的翼下，头顶竖着代表西方的标志。他的身体是人形，和前一图头端的人首鸟形象不同。'],
['4','伏卧的黑胡狼','Anubis / Anupet','馆方展签称阿努比斯。图录认为题名用了特殊写法，读作阴性形式 Anupet。可与左下方站立的阿努比斯对看。'],
['5','小狮身人面像','Sphinx','侧面人脸，头上有饰物，前腿向右平伸。它就在下方站立神的正上方。'],
['6','站立的阿努比斯','Anubis','长吻、竖耳、人身，双手向前。周围题铭有墓地之主等称号，前面还提及衣物和雪花石膏器。'],
['7','供桌','Offering table','右下角，叠放面包、器皿及植物。向上看，供桌正对着右上角的献供者。']
],'棺底中央','king')
add('棺内两壁的守护者','棺内 · 认头形，也看相邻的铭文',850,932,full(66,0,0,850,932),
hot([['1',amber,[256,152,141,68],[577,152,715,52]],['2',aqua,[118,211,55,75],[754,196,772,58]],['3',white,[196,531,90,612],[657,537,769,611]],['4',amber,[51,631,172,718],[799,633,668,726]],['5',aqua,[206,626,115,775],[614,617,701,769]],['6',salmon,[185,894,85,842],[628,882,752,846]]]),[
['1','人头与条纹裹身','上段 · 人形神','棺内两壁都有一排排裹身神像，图录说其中包括荷鲁斯四子。人头是 Imsety 的常见特征，这里还有其他人首神，无法只凭外貌确定是哪一位。'],
['2','狒狒形的头','上段 · 可能对应 Hapi','看两侧人头之间伸出的灰色长脸。可与狒狒头的 Hapi 对看。这一排还有鸟首形象，别把所有人形都归入四子。'],
['3','分段写下的供奉文','Ḥtp-dỉ-nsw','两侧短铭可连起来读。内容从向奥西里斯献供，接到引领亡者的墓地之主阿努比斯，继而称颂天之主。'],
['4','圆眼、短钩喙','下段 · 隼头','靠近棺底的一对，可和隼头的 Qebehsenuef 比较。这里标的是头形，尚不能逐尊对上题名。'],
['5','弯角与下垂的吻','下段 · 羊头形象','夹在白色鸟头和黑色胡狼头之间。羊头不属于常见的荷鲁斯四子组合。'],
['6','黑色长吻、双耳直立','下段 · 胡狼头','可与 Duamutef 对看。阿努比斯也用胡狼形象，图录又在这里读到他的名字，不能仅凭头形逐一认定。']
],'两侧斜壁，编号标示形象，部分神名待定','sons')
add('足端有最容易辨认的两条蛇','棺内 · 王名圈下方',760,854,full(67,45,280,760,854),
hot([['1',amber,[103,116,310,119],[658,119,455,119]],['2',white,[134,262,379,215]],['3',aqua,[137,401,285,355],[635,394,468,353]],['4',aqua,[132,544,301,495],[625,544,460,495]],['5',salmon,[172,675,378,601]],['6',white,[228,796,378,762]],['7',amber,[575,775,454,759]]]),[
['1','红冠与白冠的秃鹫女神','Vulture goddesses','左戴下埃及红冠，右戴上埃及白冠。看细长的颈部、弯喙和收起的羽翼。此处图录只说是两位秃鹫女神，没有逐一给出名字。'],
['2','日轮下的王名圈','Amenhotep I','两只秃鹫向着中央，之间又写了一次国王的名字。两旁各有一个生命符。'],
['3','纸莎草与莲花','Papyrus and lotus','王名下方两丛植物分别与下、上埃及相联系。可与拉美西斯一世祭堂的两地统一题材对看。'],
['4','两位瓦吉特','Wadjet · Wadjyt','这次没有翅膀。沿着昂起的头、展开的颈部往下看，能找到盘曲的蛇尾。图录把两边的题名都读作瓦吉特。'],
['5','伊西斯结','Tyet · Knot of Isis','红日下方，中央有长环，左右两端向下垂。常用来表示保护。'],
['6','杰德柱','Djed','带有多道横杠，象征稳固，与奥西里斯密切相关。'],
['7','生命符','Ankh','位于最右边。上端有环，下面像十字。和上方两臂下垂的伊西斯结比较。']
],'棺底足端','sign')
const links={
cat:['佳士得 2006 年拍卖图录与铭文释读','https://www.christies.com/en/lot/lot-4821484'],
lid:['Merrin Gallery 棺盖旧照','https://www.flickr.com/photos/samuel-merrin/5931264843/'],
side:['Merrin Gallery 合棺侧视图','https://www.flickr.com/photos/samuel-merrin/5931281211/'],
ba:['大都会 · 巴的形象','https://www.metmuseum.org/art/collection/search/545942'],
king:['休斯顿馆方展签','https://images.mertonmuseum.com/museum-notes/ancient-egypt/images/hmns/h5668-1702.webp'],
sons:['大都会 · 荷鲁斯四子对照','https://www.metmuseum.org/art/collection/search/576906'],
sign:['大都会 · 埃及图像符号（第 50 页）','https://resources.metmuseum.org/resources/metpublications/pdf/The_Art_of_Ancient_Egypt_A_Resource_for_Educators.pdf#page=51'],
eye:['大都会 · 荷鲁斯之眼','https://www.metmuseum.org/art/collection/search/587566'],
similar:['大都会 · 同类棺身','https://www.metmuseum.org/art/collection/search/552634']}
const reader=guide.querySelector('.ng-reader')
const names=['两位女神','棺盖中线','侧翼与双手','外壁上段','外壁下段','腿部铭文','棺内头端','蓝冠王像','棺内两壁','棺内足端']
const number=i=>String(i+1).padStart(2,'0')
const find=sel=>reader.querySelector(sel)
let page=-1, selected='', marked=true
function mark(id='') {
  selected=id
  for(const g of reader.querySelectorAll('[data-focus]')) g.style.display=marked&&(!id||id===g.dataset.focus)?'':'none'
  for(const note of reader.querySelectorAll('[data-id]')) note.setAttribute('aria-pressed',String(id===note.dataset.id))
  find('.ng-hide').textContent=marked?'隐藏标记':'显示标记'
  find('.ng-reset').hidden=!selected
}
function display(i,move=false) {
  if(i<0||i>=items.length)return
  page=i
  const {title,sub,w,h,img,loc,lines,credit,source}=items[i]
  const [label,url]=links[source==='cat'?'eye':source]
  find('select').selectedIndex=i
  find('.ng-prev').disabled=!i
  find('.ng-next').disabled=i===items.length-1
  find('.ng-sheet').innerHTML=`
    <div class="ng-title"><small>${number(i)} / 10　${sub}</small><h3>${title}</h3></div>
    <div class="ng-layout">
      <div class="ng-left">
        <button type="button" class="ng-picture" aria-label="放大第 ${i+1} 图，${title}" style="--ratio:${w/h}">
          ${svg(w,h,img+loc)}
        </button>
        <div class="ng-controls"><button type="button" class="ng-hide"></button><button type="button" class="ng-reset">全部标记</button><button type="button" class="ng-zoom">放大图片 ⤢</button></div>
        <small>现场摄影 · Merton　${credit}　左右按图中方向</small>
      </div>
      <div class="ng-notes">
        <p class="ng-tip">点说明单独看一处标记，再点恢复全部。</p>
        ${lines.map(([id,a,b,c])=>`<button type="button" data-id="${id}"><span>${id}</span><span><strong>${a}</strong><small>${b}</small>${c}</span></button>`).join('')}
        <a href="${url}" target="_blank" rel="noopener">${label} ↗</a>
      </div>
    </div>`
  mark()
  if(move) {
    const u=new URL(location.href)
    u.hash=guide.id
    u.searchParams.set('plate',i+1)
    history.replaceState(history.state,'',u)
    guide.scrollIntoView({block:'start',behavior:'instant'})
  }
}
function zoom(){
  const dlg=find('dialog'),viewport=find('.ng-pan')
  const art=find('.ng-picture svg').cloneNode(true)
  viewport.replaceChildren(art)
  dlg.showModal()
  const {w,h}=items[page]
  let factor=1
  function size(k) {
    factor=k
    const width=Math.min(viewport.clientWidth,viewport.clientHeight*w/h)
    art.style.width=width*factor+'px'
    viewport.scrollLeft=(viewport.scrollWidth-viewport.clientWidth)/2
    viewport.scrollTop=(viewport.scrollHeight-viewport.clientHeight)/2
    find('.ng-less').disabled=k===1
    find('.ng-more').disabled=k===5
  }
  find('.ng-more').onclick=()=>size(Math.min(5,factor+1))
  find('.ng-less').onclick=()=>size(Math.max(1,factor-1))
  size(2)
}
function init(){
  reader.innerHTML=`
    <div class="ng-bar">
      <button type="button" class="ng-prev">← 上一图</button>
      <select aria-label="选择图解">${names.map((n,i)=>`<option>${number(i)}　${n}</option>`).join('')}</select>
      <button type="button" class="ng-next">下一图 →</button>
    </div>
    <div class="ng-sheet" aria-live="polite"></div>
    <dialog aria-label="放大查看图解">
      <div class="ng-controls"><button type="button" class="ng-less">缩小 −</button><button type="button" class="ng-more">放大 ＋</button><button type="button" class="ng-close" autofocus>关闭 ×</button></div>
      <div class="ng-pan" tabindex="0"></div>
    </dialog>`
  find('select').onchange=e=>display(e.target.selectedIndex,true)
  find('.ng-prev').onclick=()=>display(page-1,true)
  find('.ng-next').onclick=()=>display(page+1,true)
  find('.ng-close').onclick=()=>find('dialog').close()
  find('.ng-sheet').onclick=e=>{
    const b=e.target.closest('button')
    if(!b)return
    if(b.dataset.id){
      marked=true
      mark(selected===b.dataset.id?'':b.dataset.id)
      const pos=find('.ng-picture').getBoundingClientRect()
      if(pos.top<80||pos.bottom>innerHeight) find('.ng-left').scrollIntoView({block:'start',behavior:'instant'})
    } else if(b.matches('.ng-hide')){marked=!marked;mark()}
    else if(b.matches('.ng-reset'))mark()
    else zoom()
  }
  reader.onkeydown=e=>{
    if(e.target.matches('select')||find('dialog').open||e.altKey||e.ctrlKey||e.metaKey)return
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
      e.preventDefault()
      display(page+(e.key==='ArrowRight'?1:-1),true)
    }
  }
  find('dialog').onclose=()=>find('.ng-pan').replaceChildren()
}
function open(){
  if(!guide.open)return
  if(page<0)init()
  const p=Number(new URLSearchParams(location.search).get('plate'))
  const i=location.hash==='#'+guide.id&&Number.isInteger(p)&&p>0&&p<=items.length?p-1:Math.max(0,page)
  if(i!==page)display(i)
}
guide.addEventListener('toggle',open)
window.addEventListener('popstate',open)
open()
})()
