"""Selected works and close views for the Xuzhou catalogue."""
import re

BASE_URL = 'https://images.mertonmuseum.com/museum-notes/xuzhou/details/20261220/'
VIEWS = {
 'x14': (1, ['嵌银双眼、披肩垂饰与说法印','垂足、双狮与上下两层莲瓣','侧看座下的小狮与透空座架','侧影中的眼睑、长耳与前伸的双手']),
 'x15': (5, ['侧前方看垂足与莲茎','从另一侧看盘起的右腿与座沿花环','冠中小佛、耳环与未开的莲苞']),
 'x22': (8, ['低首、伸掌与撑座的左手','火焰头光、冠饰与肩侧盛开的莲花']),
 'x23': (10, ['正面看银身与局部鎏金','侧面看发髻与垂至膝前的手','斜侧看臂钏、肩侧花朵与裙纹'])
}
PICKS = {
 'x14':'我总在这双眼睛前停下来。眼睑压住一线银光，嘴角似乎含笑，神情里却有几分忧郁。',
 'x15':'右手食指将近未近脸颊，另一边，一枝未开的莲花贴着肩头。',
 'x22':'莲花在肩侧盛开。观音低首向右，一手撑座，一手向前摊开。',
 'x23':'金色沿着项圈、臂钏和裙裾铺开，衬出银质面庞上细细的眉眼。',
 'x17':'方座上的题记，把造像的比丘、父母和师长留在了一起。',
 'x07':'水晶嵌入双眼，薄衣贴着宽阔的肩背落下。',
 'x27':'皇兴四年，王钟夫妇把与观音共生一处的心愿刻在像座上。',
 'x28':'一层层漆布塑出眼睑和唇线。移去泥芯，留下中空的佛首。'
}
READ = """<details class="xz-texts"><summary>经与像 · 从《法华经》读起</summary>
<p>鸠摩罗什译《妙法莲华经》的开头，弥勒见佛放光，向文殊问起眼前的瑞相。回到展柜，一边是<a href="x14/">可能表现弥勒的垂足佛</a>，一边是<a href="x23/">童子相文殊</a>。经中一问一答的两位菩萨，在相隔数百年的两件造像中各有面貌。</p>
<p>读到〈观世音菩萨普门品〉，经文写的是众生在危难中称念观音名号。<a href="x27/">北魏的发愿铭</a>留下了具体的祈愿。再看<a href="x15/">斯瓦特</a>与<a href="x22/">尼泊尔</a>，同一枝莲花在一尊像上含苞，在另一尊像上盛开。</p>
<p>这些作品可以和经文对读，尚不足以认定它们依据同一部经典制作。沿着地图看僧侣与译本的行迹，再回到各地的造像。</p>
<p class="source"><a href="https://cbetaonline.dila.edu.tw/zh/T0262_001">〈序品〉 ↗</a> · <a href="https://cbetaonline.dila.edu.tw/zh/T0262_007">〈普门品〉 ↗</a> · <a href="map/">山海之间 · 传播地图 →</a></p></details>"""

def selected(byid, photo):
    parts = ['<section class="wrap xz-section" id="reading"><p class="eyebrow">SELECTED WORKS</p><h2>精选</h2><div class="xz-reading-grid">']
    for key, note in PICKS.items():
        w = byid[key]
        title = w['title']
        if key in VIEWS:
            start, captions = VIEWS[key]
            src = BASE_URL + f'view-{start:02}-'
            pic = f'<span class="image-box"><img src="{src}480.webp" srcset="{src}480.webp 480w, {src}1280.webp 1280w" sizes="(max-width:700px) 90vw, 480px" alt="{captions[0]}" loading="lazy"></span>'
        else:
            pic = photo(w['main_photo'], title, card=True)
        parts.append(f'<article class="xz-feature"><a href="{key}/">{pic}<h3>{title}</h3></a><p class="xz-meta">{w["region_label"]} · {w["date_display"]}</p><p>{note}</p></article>')
    return ''.join(parts) + '</div></section>'

def close_views(page, key):
    if key not in VIEWS:
        return page
    start, captions = VIEWS[key]
    section = '<section class="wrap xz-section"><h2>细看</h2>'
    if key == 'x14':
        section += '<p class="xz-prose">从侧面看，双狮在座前，细柱在座后，佛足越过莲瓣边缘。展签题作《宝座上的佛陀》。Donald S. Lopez Jr. 在虚舟图录文章中以未来佛弥勒解读此像，并推测它可能出自斯瓦特河谷。<a href="https://tricycle.org/article/maitreya-future-buddha/">原文 ↗</a></p>'
    section += '<div class="xz-close">'
    for n, caption in enumerate(captions, start):
        url = BASE_URL + f'view-{n:02}-1280.webp'
        section += f'<figure><a class="photo-open" href="{url}" data-full-src="{url}" data-caption="{caption}"><img src="{url}" alt="{caption}" width="1280" height="1707" loading="lazy"></a><figcaption>{caption}</figcaption></figure>'
    return page.replace('<section class="wrap work-gallery',section+'</div></section><section class="wrap work-gallery',1) if '<section class="wrap work-gallery' in page else page.replace('<section class="wrap xz-prose xz-section" id="label"',section+'</div></section><section class="wrap xz-prose xz-section" id="label"',1)
