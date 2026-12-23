"""Map for the main collection. Coordinates mark sites or regions, not findspots."""
from html import escape
import json
from pathlib import Path
from build_egypt_names import TERMS

# Site, approximate longitude/latitude, label side and baseline, reading, object groups.
# Groupings are editorial: keep a person's biography separate from an object's origin.
SITES = [
 ('tanis','塔尼斯',31.88,30.97,'R',73,
  '尼罗河三角洲东部的古都。看两尊石像上先后刻下的王名，出土时的地点和最初立像的地方可能相隔很远。',
  [('出土于塔尼斯','P03 P18')]),
 ('mendes','门德斯',31.52,30.96,'L',82,
  '在三角洲东部，门德斯人把公羊首神、头顶鱼的母神和幼神作为一家三神供奉。',
  [('当地信仰 · 碑的出土地不详','S06')]),
 ('heliopolis','赫利奥波利斯',31.31,30.13,'R',131,
  '这座太阳神的圣城在今天的开罗（Cairo）东北部。王后像后来被运到了罗马（Rome）。',
  [('原址与迁移','P06')]),
 ('giza','吉萨',31.14,29.98,'L',140,
  '大金字塔的东西两侧都有墓地。除了王室与官员的肖像，还能看到衣饰、墓门和墙上的猎禽图。',
  [('东墓地','P22 R04 R13'),('西墓地','A01 R10'),('吉萨及周边','R11 R20 R25'),('可能来自吉萨','A06')]),
 ('memphis','孟菲斯',31.25,29.85,'R',181,
  '古王国（Old Kingdom）的首都。普塔神庙附近发现了拉美西斯二世的狮身人面像。向西越过耕地，就到了萨卡拉墓区。',
  [('孟菲斯','P19 D03 S13'),('可能来自孟菲斯','P14 R05')]),
 ('saqqara','萨卡拉',31.21,29.87,'L',198,
  '孟菲斯城西的墓地。乔赛尔（Djoser）的阶梯金字塔以北，有朋内布的墓。把祭室、献供行列和备办祭品的浮雕放在一起看，就能想象家人如何来这里祭奠。',
  [('墓葬与祭室','P01 R21 R01 R27 E17 E11 E37'),('可能来自萨卡拉','P21 R24 R15 R16'),('人物关联 · 哈伦海布曾在这里建墓，雕像可能来自孟菲斯','P14')]),
 ('fayyum','法尤姆',30.85,29.30,'L',256,
  '尼罗河谷西面的盆地。拉洪的公主腰带和哈瓦拉的少女肖像，出自同一地区，相隔约两千年。',
  [('拉洪（Lahun）· 公主墓','A16'),('哈瓦拉（Hawara）','E22'),('据传来自法尤姆','P09')]),
 ('herakleopolis','赫拉克利奥波利斯',30.93,29.09,'L',314,
  '这座古城在法尤姆盆地以南。这里发现的花岗岩卧狮，前爪并排伸出，头却高高昂起。',
  [('石雕','D04')]),
 ('antinoopolis','安提诺波利斯',30.87,27.81,'R',237,
  '尼罗河东岸的罗马时期城市。这里的两幅肖像，一幅画在裹尸布上，一幅画在木板上。',
  [('葬礼肖像','E05 E19')]),
 ('hermopolis','赫尔莫波利斯',30.80,27.78,'L',372,
  '尼罗河西岸的古城。棺上铭文为判断这套葬具的来源提供了线索，具体墓址仍不清楚。',
  [('据铭文推测','E21')]),
 ('bersha','代尔拜尔沙',30.90,27.75,'R',294,
  '与赫尔莫波利斯隔河相望的东岸墓地。Satmeket的棺板上还保留着彩绘和铭文。',
  [('Djehutynakht 墓','E43')]),
 ('amarna','阿玛尔纳',30.90,27.65,'R',351,
  '阿肯那顿（Akhenaten）在东岸建立新都。这里既有王室肖像，也有描绘饲养牲畜的浮雕。',
  [('浮雕','R02'),('可能来自阿玛尔纳','P02')]),
 ('meir','梅厄',30.72,27.41,'L',430,
  '从尼罗河西岸走向沙漠边缘，就到了梅厄墓地。蓝河马和辛比的箱形木棺都来自这里。',
  [('墓中随葬品','D06 E25')]),
 ('asyut','艾斯尤特',31.18,27.18,'L',488,
  '在尼罗河西岸。这里的箱形木棺和捧神龛的跪像，分别属于中王国（Middle Kingdom）和新王国（New Kingdom）。',
  [('艾斯尤特','E06 P15'),('可能来自这一带','E48')]),
 ('akhmim','艾赫米姆',31.75,26.56,'R',408,
  '上埃及东岸的古城。并看木棺和石棺盖，留意工匠如何用不同材料表现假发和面容。',
  [('艾赫米姆','E41 E46'),('可能来自这里','E03 A11')]),
 ('naga','Naga ed-Deir',31.90,26.38,'R',465,
  '阿拜多斯下游的东岸墓地。石碑上留下了国王的在位年，连士兵夫妇生活的年代也有了依据。',
  [('纪年碑','S09')]),
 ('abydos','阿拜多斯',31.91,26.18,'L',546,
  '尼罗河西岸，奥西里斯（Osiris）崇拜的重镇。从古王国的木乃伊到新王国的祭堂，这片墓地和圣地沿用了上千年。',
  [('墓葬、神庙和祭堂','E07 S04 R22')]),
 ('dendera','丹德拉',32.66,26.14,'R',522,
  '尼罗河在这里向西转弯。石碑上的女歌者摇着叉铃，供桌上刻着面包和涌水的高罐。',
  [('石碑与供桌','S05 A05')]),
 ('thebes','底比斯',32.63,25.70,'L',604,
  '今天的卢克索（Luxor）。东岸有卡纳克和卢克索神庙，西岸有帝王谷、贵族墓地和一座座依山而建的祭庙。',
  [('东岸 · 卡纳克（Karnak）与卢克索神庙（Luxor Temple）','P20 D02 P16'),
   ('西岸 · 帝王谷（Valley of the Kings）','R19'),
   ('西岸 · Hatiay 墓，具体位置的记载有出入','E36'),
   ('西岸 · 代尔巴哈里（Deir el-Bahri）','R08 P10 P11 P12 A17 E18 E26'),
   ('西岸 · 梅克特墓与瓦赫墓','A15 P07 E16 P08'),
   ('底比斯地区','P04 S15 S14 A07 A13 E09 E23 R29 D05'),
   ('可能来自底比斯或附近墓区','S16 S17 R17 R18 E12')]),
 ('aswan','阿斯旺',32.90,24.09,'R',635,
  '尼罗河第一瀑布一带。阿斯旺高坝蓄水前，人们把上游的丹铎神庙逐块拆下，后来在纽约重新组装。',
  [('迁建与抢救 · 神庙原址在丹铎','R23')]),
 ('dendur','丹铎',32.95,23.38,'L',670,
  '下努比亚（Lower Nubia），阿斯旺以南的尼罗河西岸。今天在纽约大都会博物馆看到的神庙，原来坐落在这里。',
  [('神庙原址','R23')])
]

def site_map(works, periods):
    basin = json.loads((Path(__file__).resolve().parents[1] / 'museum-notes/ancient-egypt/nile-basin.json').read_text())
    def xy(lon, lat):
        return round((lon-27.55)*68,1),round((32.4-lat)*76,1)
    def paths(key):
        return ''.join('<path d="M'+' '.join('%g,%g'%xy(*pt) for pt in line)+'"/>' for line in basin[key])
    markers, entries, options = [], [], []
    assert len({s[0] for s in SITES}) == len(SITES)
    for key,zh,lon,lat,side,baseline,note,groups in SITES:
        en = TERMS[zh][0] if zh in TERMS else ''
        title = zh + (' · '+en if en else '')
        x,y=xy(lon,lat)
        left=side=='L'
        tx,tip,anchor,hit=(176,185,'end',1) if left else (370,361,'start',365)
        if key=='herakleopolis': tx,tip=188,195
        if key=='aswan': tx,tip=393,385
        if key=='dendera': tx,tip=400,390
        if key=='naga': tx,tip=390,380
        if key=='memphis': x+=3
        if key=='saqqara': x-=3
        if key=='bersha': x+=3
        if key=='hermopolis': x-=3
        links,seen=[],set()
        for label,group in groups:
            links.append(f'<h4>{escape(label)}</h4>')
            for wid in group.split():
                assert wid not in seen
                seen.add(wid)
                w=works[wid]
                links.append(f'<a href="#{wid}"><span>{escape(w["title"])}</span><small>{periods[w["period"]]}</small></a>')
        markers.append(f'''<a href="#site-{key}" aria-label="{title}，{len(seen)} 件">
          <path d="M{x},{y} L{tip},{baseline}"/><circle cx="{x}" cy="{y}" r="3.3"/>
          <rect x="{hit}" y="{baseline-26}" width="{179 if left else 153}" height="52" fill="transparent"/>
          <text x="{tx}" y="{baseline-1}" text-anchor="{anchor}">{zh}<tspan x="{tx}" dy="19" lang="en">{en}</tspan></text></a>''')
        options.append(f'<option value="site-{key}">{title}</option>')
        entries.append(f'''<section id="site-{key}" tabindex="-1" hidden>
          <h3>{zh} <span lang="en">{en}</span> <small>共 {len(seen)} 件（组）</small></h3><p>{note}</p>
          <div class="river-links">{"".join(links)}</div>
          <a class="river-return" href="#map">回到地图 ↑</a></section>''')
    return f'''<details id="map"><summary>古埃及地图 <small>沿尼罗河看藏品</small></summary>
    <div class="river-layout"><figure>
    <svg viewBox="0 0 520 714" aria-label="尼罗河流域，选择地名查看相关藏品" role="group">
     <g class="river-water">{paths('water')}</g><g class="river-course">{paths('rivers')}</g>
     <g class="river-label"><text x="253" y="35">地中海</text><text x="487" y="378">红海</text>
     <text x="278" y="260">尼罗河</text><text x="56" y="463">上埃及</text>
     <text x="56" y="133">下埃及</text><text x="489" y="36">北 ↑</text></g>
     <g class="river-points">{"".join(markers)}</g>
    </svg><figcaption>点地名看藏品。密集处的标记略作错开。河道与海岸线采用 <a href="https://www.naturalearthdata.com/downloads/10m-physical-vectors/" target="_blank" rel="noopener">Natural Earth</a> 现代地理数据。<br>对照阅读　<a href="https://egymonuments.gov.eg/world-heritage/memphis-and-its-necropolis" target="_blank" rel="noopener">孟菲斯与墓地</a> · <a href="https://egymonuments.gov.eg/world-heritage/ancient-thebes-and-its-necropolis/" target="_blank" rel="noopener">底比斯两岸</a></figcaption>
    </figure><div class="river-info"><label>按地点查找<select id="river-select">{"".join(options)}</select></label>
    <div class="river-reading" aria-live="polite">{"".join(entries)}</div></div></div></details>'''
