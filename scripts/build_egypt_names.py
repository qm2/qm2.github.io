"""Chinese is the reading language. Use attested forms in names.json, then
the English catalogue spelling. Without a reliable Chinese source retain
the catalogue name alone. Keep variant spellings searchable, never guess
the identity of a namesake. Do not change accession numbers or source URLs.
"""
from html import escape
import json
from pathlib import Path
import re

DATA = Path(__file__).resolve().parents[1] / 'museum-notes/ancient-egypt/coffins/data'
GROUPS = json.loads((DATA / 'names.json').read_text())
TERMS = {zh: (en, *variants) for group in GROUPS.values() for zh,en,*variants in group}
assert sum(map(len,GROUPS.values())) == len(TERMS)
ERAS = dict((row[0],row[1]) for row in GROUPS['历史时期'])
# Avoid matching 拉 in 萨卡拉 or 晚期 in 中王国晚期.
PHRASES = {zh: zh for zh in TERMS if zh not in ('拉','晚期','盘腿而坐的书吏','人首鸟')}
PHRASES.update({'太阳神拉':'拉','《盘腿而坐的书吏》':'盘腿而坐的书吏'})
MATCH = re.compile('|'.join(map(re.escape,sorted(PHRASES,key=len,reverse=True))))
SPECIAL = {'阿蒙霍特普四世':'Amenhotep IV','太阳神拉-哈拉赫提':'Ra-Horakhty'}
INLINE = re.compile('|'.join(map(re.escape,sorted([*PHRASES,*SPECIAL],key=len,reverse=True))))

def bilingual(text, seen=None):
    """Annotate first mention per independent record or article."""
    if seen is None:
        seen=set()
    def render(m):
        term=m[0]
        if term in seen:
            return term
        seen.add(term)
        if text[m.end():].startswith(('（',' · ')):
            return term
        en=SPECIAL[term] if term in SPECIAL else TERMS[PHRASES[term]][0]
        return f'{term}（{en}）'
    return INLINE.sub(render,text)

def aliases(text):
    found=dict.fromkeys(PHRASES[m[0]] for m in MATCH.finditer(text))
    return ' '.join(part for zh in found for part in TERMS[zh])

def annotate_fields(row, fields, seen):
    for key in fields:
        if key in row and isinstance(row[key], str):
            row[key]=bilingual(row[key],seen)

def dated(text):
    text = re.sub(r'(^|至)晚期(?=至|，|$)', r'\1晚期（Late Period）', text)
    def dynasty(m):
        first, last = m.groups()
        en=f'Dynasties {first}–{last}' if last else f'Dynasty {first}'
        return f'{m[0]}（{en}）'
    return re.sub(r'第(\d+)(?:至(\d+))?王朝', dynasty, text)

def prepare(works,ed,knowledge):
    for w in works:
        seen=set()
        annotate_fields(w,('date','text','origin','note'),seen)
        w['date']=dated(w['date'])
        if 'paragraphs' in w:
            w['paragraphs']=[bilingual(p,seen) for p in w['paragraphs']]
        for part in w.get('study',[]):
            part['paragraphs']=[bilingual(p,seen) for p in part['paragraphs']]
        for item in w.get('comparisons',[]):
            item['text']=bilingual(item['text'],seen)
    for chapter in ed['chapters']:
        annotate_fields(chapter,('intro','after'),set())
    for story in ed['readings']:
        seen=set()
        annotate_fields(story,('subtitle',),seen)
        for b in story['blocks']:
            annotate_fields(b,('text','caption'),seen)
            for key in ['captions','items']:
                if key in b:
                    b[key]=[bilingual(x,seen) if isinstance(x,str) else
                            [bilingual(y,seen) for y in x] for x in b[key]]
    for group,rows in knowledge.items():
        if not isinstance(rows,list):
            continue
        for row in rows:
            seen=set()
            if group in ('beliefs','future'):
                annotate_fields(row,('title',),seen)
            elif '（' in row['title']:
                seen.update(m[0] for m in INLINE.finditer(row['title']))
            annotate_fields(row,('memory','place','context','form','belief','text',
                                 'look','connection','next'),seen)

# These names are linked to the actual photographed records, not to
# similar names in king lists, tomb catalogues or other collections.
CATALOGUE_NAMES = {
    'E12':('Neskhons','阿蒙祭司的彩绘木棺与木乃伊'),
    'E21':('Meret-it-es','成套葬具'),
    'E18':('Tabakenkhonsu','三重棺'),
    'E23':('Bakenmut / Nesykhonsu','两位棺主的彩绘棺'),
    'E09':('Tanakhtnettahat / Ta-Aset','先后使用同一口棺的两人'),
    'E37':('Kay-neferwy / Ka-Nefer-Nefer','木乃伊面具'),
    'E46':('Takhonsuiiua / Takhonsuiiu','石棺盖'),
    'P21':('Ka-nefer','工匠总管一家'),
    'S16':('Maati / Maaty','守门人的墓碑'),
    'R04':('Qar / Idu','猎禽图'),
    'R11':('Inti','女祭司的假门'),
    'R29':('Mentuemhat','墓室里的宰牛图'),
    'S13':('Ankh-Hapy','有阿拉米文铭刻的墓碑'),
    'A19':('Pedi-Osiris / Ankh-Hapi','棺旁的两尊木像'),
}

def glossary(ref):
    parts=['''<details id="names"><summary>中英文名称对照 <small>常用译名与不同拼法</small></summary>
    <p>同一位法老，在不同博物馆里可能有不同的名字。这里先列常用中文名和英文名，下一行列其他写法。暂时查不到可靠中文译名的，沿用馆藏拼写。</p>
    <label>查名称　<input type="search" id="term" placeholder="例如 赫伦赫布、Haremhab"></label>
    <span id="term-result" role="status"></span>''']
    for title,group in GROUPS.items():
        parts.append(f'<section><h3>{escape(title)}</h3><dl>')
        for zh,en,*variants in group:
            other='<small>又作 '+escape('、'.join(variants))+'</small>' if variants else ''
            parts.append(f'<div><dt>{escape(zh)}</dt><dd><span lang="en">{escape(en)}</span>{other}</dd></div>')
        parts.append('</dl></section>')
    parts.append('<section><h3>按馆藏拼写找人</h3><dl>')
    for wid,(name,label) in CATALOGUE_NAMES.items():
        parts.append(f'<div><dt><a href="#{wid}" lang="en">{escape(name)} ↗</a></dt><dd>{escape(label)}</dd></div>')
    parts.append('</dl></section>')
    parts.append('<p>中文参考　'+ref(['zh-'+k for k in (
        'sh','scribe','metg','metc','jewels','metk','shroud','seti','king','god')])+'</p></details>')
    return ''.join(parts)
