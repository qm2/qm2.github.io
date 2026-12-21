"""Selected works and close views for the Xuzhou catalogue."""

BASE_URL = 'https://images.mertonmuseum.com/museum-notes/xuzhou/details/20261220/'
VIEWS = {
 'x14': (1, ['嵌银双眼、披肩垂饰与说法印','垂足、双狮与上下两层莲瓣','侧看座下的小狮与透空座架','侧影中的眼睑、长耳与前伸的双手']),
 'x15': (5, ['侧前方看垂足与莲茎','从另一侧看盘起的右腿与座沿花环','冠中小佛、耳环与未开的莲苞']),
 'x22': (8, ['低首、伸掌与撑座的左手','火焰头光、冠饰与肩侧盛开的莲花']),
 'x23': (10, ['正面看银身与局部鎏金','侧面看发髻与垂至膝前的手','斜侧看臂钏、肩侧花朵与裙纹'])
}
PICKS = {
    'x01': '起初经过它时，我没有停留很久。读过它的身世，再来看，才从低垂的眉眼，一直看到背后敞开的像身。',
    'x24': '沿着层层垂下的衣摆，目光落到双狮之间的石座上。比丘法兴把父母、眷属和一切众生都写进了愿文。',
    'x28': '头顶的发纹多已脱落，额际还留着几缕细线。薄薄的漆布塑出了饱满的面颊与微垂的眼睑。',
    'x02': '魔罗持弓，魔军举臂俯身。越是看遍两侧翻腾的面孔，越能感到中央那张脸的安静。',
    'x05': '灰泥塑出的衣褶从领口一层层垂到相叠的双手，在膝前又聚成几道深折。',
    'x07': '薄衣贴着肩背，胸前几乎看不见褶皱。双眼嵌入的水晶接住了展柜里的光。',
    'x04': '从嵌银的双眼看到越过膝头的指尖，下面两层莲瓣一仰一覆。',
    'x22': '一手撑座，一手向前摊开。头微微低下，手却向人伸出。',
    'x26': '绕到背光之后，还能看见一位树下沉思的菩萨。座上刻着为父母发下的愿。',
    'x27': '莲花升到肩旁。王钟夫妇在像座上写下心愿，愿与观音菩萨共生一处。',
    'x25': '从高冠、窄腰到垂直的裙纹，双手一高一低，打破了修长身形的对称。',
    'x17': '层层衣褶之下，方座上的铭文留下了一位比丘的名字，也提到了他的父母与师长。',
}


def selected(byid, photo):
    parts = ['<section class="wrap xz-section" id="reading"><p class="eyebrow">SELECTED WORKS</p><h2>精选</h2><div class="xz-reading-grid">']
    for key, note in PICKS.items():
        w = byid[key]
        title = w['title']
        pic = photo(w['main_photo'], title + ' · ' + w['region_label'], card=True)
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
