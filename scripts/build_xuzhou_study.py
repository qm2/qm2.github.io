"""Render sourced work comparisons without adding to the personal inventory."""
from html import escape as e


def render(study, photo, references):
    def refs(keys):
        return '<p class="source">' + ' · '.join(
            f'<a href="{e(references[k]["url"])}">{e(references[k]["short_title"])} ↗</a>'
            for k in keys) + '</p>' if keys else ''

    s = '<section class="wrap xz-section xz-prose xz-sri-lanka" id="' + e(study.get('comparison_id', 'sri-lanka-comparisons')) + '"><h2>' + e(study.get('comparison_title', '放在斯里兰卡造像传统中看')) + '</h2>'
    s += '<p>' + e(study['comparison_intro']) + '</p>'
    s += refs(study.get('comparison_intro_references', []))
    s += '<table class="xz-study-table"><caption>' + e(study.get('table_caption', '五件铜坐佛的比较')) + '</caption><thead><tr><th scope="col">作品与收藏</th><th scope="col">年代、材料与高度</th><th scope="col">一起看什么</th></tr></thead><tbody>'
    for row in study['comparisons']:
        r = references[row['reference']]
        s += f'<tr><th scope="row"><a href="{e(r["url"])}">{e(row["title"])} ↗</a><span>{e(row["collection"])}</span></th><td data-label="年代、材料与高度">{e(row["facts"])}</td><td data-label="一起看什么">{e(row["looking"])}</td></tr>'
    s += '</tbody></table><p class="xz-meta">下列两图便于观察造型，并非按相同比例缩放；实际高度见图注和表格。</p><div class="xz-study-images">'
    for item in study['comparison_images']:
        p = study['photos'][item['photo']]
        s += f'<figure id="{item["photo"]}" style="--figure-ratio:{p["width"]/p["height"]:.8f}">' + photo(item['photo'], item['caption'], '../') + '<figcaption>' + e(item['caption']) + '</figcaption></figure>'
    s += '</div>'
    if study.get('stone'):
        s += '<h3>更早的石雕坐姿</h3><p>' + e(study['stone']['text']) + '</p>' + refs([study['stone']['reference']])
    s += '</section>'
    for section in study['sections']:
        s += f'<section class="wrap xz-section xz-prose" id="{e(section["id"])}"><h2>{e(section["title"])}</h2>'
        for p in section['paragraphs']:
            s += '<p>' + e(p['text']) + '</p>' + refs(p['references'])
        s += '</section>'
    return s


def notes(study, references):
    s = '<section class="wrap xz-section xz-prose" id="study-notes"><h2>资料说明</h2>'
    for note in study['notes']:
        s += '<details class="xz-record"><summary>' + e(note['title']) + '</summary>'
        s += ''.join('<p>' + e(p) + '</p>' for p in note['paragraphs'])
        s += '<p class="source">' + ' · '.join(f'<a href="{e(references[k]["url"])}">{e(references[k]["short_title"])} ↗</a>' for k in note['references']) + '</p></details>'
    return s + '</section>'
