"""The chronological index and selections share the coffin catalogue records."""
from html import escape
from collections import OrderedDict

PERIODS = [
    ('predynastic','前王朝','前4000—3100','尼罗河沿岸的聚落逐渐扩大。器皿上的舟船、动物和人群，留下了文字出现以前的生活图景。'),
    ('early','早王朝','前3100—2686','第1至2王朝。上下埃及逐步统一。早期国王的名字常写在形似宫殿正面的方框里，上方立着一只鹰。'),
    ('old','古王国','前2686—2181','第3至6王朝。金字塔周围排列着官员的墓。假门前摆着供桌，墙上刻着备餐和狩猎，墓主从此有了取之不尽的食物。'),
    ('first','第一中间期','前2181—2025','中央王权衰落，各地形成自己的画法。地方家族立起小小的彩绘石碑，让人记住一家的名字和样貌。'),
    ('middle','中王国','前2025—1700','第11王朝后期，底比斯的门图霍特普二世重新统一埃及。箱形棺上画着一双向外看的眼睛，内侧则写下通往来世的咒语。'),
    ('second','第二中间期','前1700—1550','北方的喜克索斯君主与南方的底比斯政权并存。这里的几件碑和棺板断代较宽，可能早在中王国就已制成。'),
    ('new','新王国','前1550—1069','第18至20王朝。从阿蒙霍特普三世的宫廷到阿肯那顿营建的阿玛尔纳，再到拉美西斯诸王的时代，脸、衣褶和肢体的刻法都在变。'),
    ('intermediate','第三中间期','前1069—664','第21至25王朝。底比斯祭司的彩绘棺内外铺满神话，后来贴合身体的亚麻灰泥外壳上也画出太阳的再生。'),
    ('late','晚期','前664—332','第26至31王朝，经历赛斯王朝与波斯统治。工匠重新研究早期的石雕传统，祭司的木碑则将一昼夜的日行画在方寸之间。'),
    ('ptolemaic','马其顿与托勒密时期','前332—30','亚历山大进入埃及，随后托勒密王朝统治近三百年。神庙继续供奉当地神祇，古老的祷文也仍然写在棺上。'),
    ('roman','罗马时期','前30—公元395','埃及成为罗马行省。有人把木板肖像缚在木乃伊的面部，也有人沿用贴金面具。卷发与长假发甚至出现在同一张脸上。')
]
HIGHLIGHTS = 'E12 S12 R04 S04 E21 E18 A01 R11 E07 S01 R08 S02 E16 E43 R17 R06 A08 E36 E37 E09 E23 E54 E17 E46 E13 E30 E22 E05'.split()
SECTIONS = [
    ('coffins','棺椁与面具','E',None),
    ('reliefs','浮雕与壁画','R','R04 R11 R08 R17 R06 R05 R18 R14 R10 R01 R15 R12'),
    ('stelae','碑刻与王令','S','S04 S12 S02 S09 S01 S10 S11 S05 S03'),
    ('objects','神像与器物','A','A01 A08 A04 A02 A06 A03 A07 A11'),
]

def collection(records, coffin_picks, museums, object_card, ref):
    records = sorted((w for w in records if w['period']!='comparison'), key=lambda w:w['start'])
    works = {w['id']:w for w in records}
    assert len(works)==len(records)
    ids = list(works)
    def button(key, title, picks, full):
        assert set(picks)<=set(full)<=works.keys()
        assert len(picks)==len(set(picks))
        return f'<button type="button" id="{key}" data-picks="{" ".join(picks)}" data-full="{" ".join(full)}">{title}</button>'
    sections = button('highlights','总体精选',HIGHLIGHTS,ids)
    groups=[]
    for key,name,prefix,subset in SECTIONS:
        full = [i for i in ids if i.startswith(prefix)]
        groups.extend(full)
        sections+=button(key,name,subset.split() if subset else coffin_picks,full)
    assert sorted(groups)==sorted(ids)
    eras = OrderedDict((k,[]) for k,*_ in PERIODS)
    for i,w in works.items():
        cycles={'late-ptolemaic':['late','ptolemaic'],'transition':['ptolemaic','roman']}
        for key in w.get('eras',cycles.get(w['period'],[w['period']])):
            eras[key].append(i)
    dates=''
    for key,name,span,description in PERIODS:
        date=f'<small>{span}</small><strong>{name}</strong>'
        if eras[key]:
            dates+=f'<button type="button" id="{key}" data-full="{" ".join(eras[key])}" data-about="{escape(description)}">{date}</button>'
        else:
            dates+=f'<button type="button" id="{key}" data-about="{escape(description)}">{date}</button>'
    mus=''.join(f'<option value="{m["id"]}">{m["name"]}</option>' for m in museums if any(w["museum_id"]==m["id"] for w in records))
    order=HIGHLIGHTS+[i for i in ids if i not in HIGHLIGHTS]
    cards=''.join(object_card(works[i],hero=j<2) for j,i in enumerate(order))
    return f"""
<header class="nile-lead">
<div><p class="eyebrow">ANCIENT EGYPTIAN ART</p><h1>古埃及艺术</h1></div>
<div><p>每当我被眼前的烦恼困住，就喜欢到埃及展厅走走。把时间拉长到五千年，今天觉得过不去的事，忽然就小了许多。</p>
<p>最让我折服的，还是古埃及人怎样想象死亡。他们相信人死后还会醒来，于是把棺椁做得这样美，连合上棺盖后再也看不见的地方，也画得一丝不苟。</p></div>
</header>
<section id="browse" aria-label="按门类与年代浏览" hidden>
<nav class="nile-tabs" aria-label="门类">{sections}<button type="button" id="all" data-full="{' '.join(ids)}">总图录 · {len(ids)}</button></nav>
<details id="timeline"><summary>古埃及历史时间线 <small>前王朝至罗马时期</small></summary>
<div class="nile-years">{dates}</div>
<p class="nile-history" aria-live="polite">选择一个时期，沿着年代看作品。</p>
<p class="eg-small">年代为约数。跨期作品在两期均可见。{ref(['chronology'])}</p></details>
<div class="nile-tools">
<div class="nile-modes"><button id="chosen" type="button">精选</button><button id="entire" type="button">全部</button><span id="tally" aria-live="polite"></span></div>
<div><select aria-label="参观博物馆" id="place"><option value="">全部博物馆</option>{mus}</select><input id="find" type="search" aria-label="搜索全部作品" placeholder="搜作品、名字或编号"></div>
</div>
<p id="no-work" hidden>没有匹配的作品。<button type="button" id="reset-search">清除筛选</button></p>
</section>
<noscript><h2>古埃及历史时间线</h2>{''.join(f'<p><b>{name} · {span}</b>　{description}</p>' for _,name,span,description in PERIODS)}<h2>作品图录</h2></noscript>
<div class="eg-catalogue nile-works">{cards}</div>
<div class="eg-after"><a href="#browse">回到分类 ↑</a><a href="coffins/">棺椁专题 · 永恒的居所 →</a><a href="coffins/atlas/#map">棺椁地图 →</a></div>
<p class="eg-small">现场摄影与札记 · Merton　纪年与名称参照展签及馆藏档案。借展作品标明收藏者或出借方，展览编号沿用现场展签。</p>

"""
