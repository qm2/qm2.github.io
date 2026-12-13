"""The compact, dynasty-ordered view of the same records used by the atlas."""
from html import escape
from urllib.parse import urljoin
import posixpath


def link(ref):
    return f'<a href="{escape(ref["url"])}">{escape(ref["title"])} ↗</a>'


def plate(photos, n, title, thumbnail=False):
    photo = photos[str(n)]
    variants = photo['variants']
    caption = f"{title} · {photo['caption']}"
    sizes = ('(max-width: 479px) 92vw, (max-width: 759px) 46vw, 340px'
             if thumbnail else '(max-width: 720px) 92vw, 580px')
    srcset = ', '.join(f"{urljoin('atlas/', v['file'])} {v['width']}w" for v in variants)
    img = (f'<img src="{urljoin("atlas/", photo["file"])}" srcset="{srcset}" sizes="{sizes}"'
           f' width="{photo["width"]}" height="{photo["height"]}" alt="{escape(caption)}"'
           ' loading="lazy" decoding="async">')
    if thumbnail:
        return img
    full = variants[-1]['file'] if photo['rotation_ccw'] else photo['original']
    return (f'<figure><a href="{urljoin("atlas/", full)}" data-photo data-caption="{escape(caption)} · Merton摄"'
            f' aria-label="放大{escape(caption)}">{img}</a><figcaption>{escape(photo["caption"])}</figcaption></figure>')


def reading(record, original, sources, photos):
    excerpt = record.get('excerpt')
    if excerpt:
        if 'photo' in excerpt:
            source = {'title': '现场展签', 'url': urljoin('atlas/', photos[str(excerpt['photo'])]['original'])}
        else:
            source = sources[excerpt['source_id']]
        return (f'<p class="iv-rubric">{escape(excerpt["label"])} · {link(source)}</p>'
                f'<blockquote>{escape(excerpt["text"])}</blockquote>')
    if record['status'] != 'text':
        return ''
    text = original.get('inscription_data', record)
    source = sources[text['full_source_id']]
    selected = text['passages'][record['passage'] - 1] if record.get('passage') else None
    quote = selected['original'] if selected else text['full_text']
    translation = selected['translation'] if selected else text['translation']
    label = '铭文节录' if selected else '铭文'
    out = (f'<p class="iv-rubric">{label} · {link(source)}</p>'
           f'<blockquote>{escape(quote)}</blockquote><p><span class="iv-small-label">白话释读</span>{escape(translation)}</p>')
    if selected:
        out += ('<details><summary>查看完整录文</summary>'
                f'<p class="iv-meta">{escape(text["full_note"])}</p>'
                f'<div class="iv-transcription">{escape(text["full_text"])}</div></details>')
    elif record.get('full_note'):
        out += f'<p class="iv-meta">{escape(record["full_note"])}</p>'
    return out


def entry(w, photos, original, sources):
    key, title, ins = w['id'], w['title'], w['inscription']
    heading = escape(title).replace('、', '、<wbr>')
    focus = ins.get('focus', w['hero'])
    note = (ins.get('viewing_note') or '').strip()
    personal = (f'<p class="iv-viewing-note"><span class="iv-small-label">观看札记</span>{escape(note)}</p>'
                if note else '')
    date = w['period'] + ' · ' + w['date']
    collection = w.get('owner') or w['museum']
    where = w['museum']
    if w.get('credit_line'):
        where = w['credit_line']
    anchor = f' id="{escape(ins["summary_anchor"])}"' if ins.get('summary_anchor') else ''
    facts = [('收藏', collection), ('馆藏号', w.get('accession')), ('年号', ins.get('era')),
             ('形制', w['form']), ('材质', w['material']), ('尺寸', w.get('dimensions')),
             ('地域', w.get('origin')), ('出土', w.get('discovery')),
             ('供养人', ins.get('donors')), ('发愿', ins.get('intent'))]
    facts_html = ''.join(f'<dt>{k}</dt><dd>{escape(v)}</dd>' for k, v in facts if v)
    others = ''.join(plate(photos, p['number'], title) for p in w['photos'] if p['number'] != focus)
    links = [f'<a href="{original["slug"]}/">阅读完整研究 →</a>'] if original else []
    topics = ins.get('topics', [])
    atlas_label = '查看图录' if any(t.get('compare') for t in topics) else '图录并看'
    links.append(f'<a href="atlas/#work-{key}">{atlas_label} →</a>')
    for topic in topics:
        links.append(link(topic))
        if topic.get('compare'):
            other = topic['url'].removeprefix('#')
            links.append(f'<a href="atlas/?compare={key},{escape(other)}#compare">两件并看 →</a>')
    if original.get('existing_record'):
        ref = original['existing_record']
        links.append(f'<a href="{posixpath.normpath(posixpath.join(original["slug"], ref["url"])) + "/"}">虚舟收藏 →</a>')
    provenance = original.get('provenance', {})
    history = ins.get('history') or provenance.get('text')
    notes = history.split('\n\n') if history else []
    if w.get('date_note') and w['date_kind'] != 'retrospective' and not ins.get('era'):
        notes.append(w['date_note'])
    refs = list(w['sources'])
    for k in provenance.get('sources', []):
        ref = sources[k]
        if not any(s['url'] == ref['url'] for s in refs):
            refs.append(ref)
    return f'''<details class="iv-entry" id="{key}">
<summary{anchor} aria-controls="panel-{key}">{plate(photos,w['hero'],title,True)}
<strong>{heading}</strong><span>{escape(date)}</span><span>{escape(where)}</span></summary>
<div id="panel-{key}" class="iv-panel compare-group">
<div class="iv-plates">{plate(photos,focus,title)}<div class="iv-strips">{others}</div></div>
<div class="iv-notes"><h3>{heading}</h3>{personal}<p>{escape(ins['evidence'])}</p>
{reading(ins,original,sources,photos)}
<dl>{facts_html}</dl>
{''.join('<p>'+escape(note)+'</p>' for note in notes)}
<ul class="iv-refs">{''.join('<li>'+link(ref)+'</li>' for ref in refs)}</ul>
<nav aria-label="{escape(title)}延伸阅读">{''.join(links)}</nav></div>
<button type="button" hidden data-fold>收起资料 ↑</button></div></details>'''


def grid(data, originals, sources, editorial):
    groups = data['groups']
    chapters_title = escape(editorial['chapters_title'])
    nav = ''.join(f'<a href="#{g["id"]}">{g["title"]}</a>' for g in groups)
    body = f'''<header class="iv-preface"><p class="eyebrow">Images and Vows</p>
<h1>造像与发愿</h1><p>{escape(editorial["subtitle"])}</p>
<p class="iv-motto">{escape(editorial["motto"])}</p>
<p class="iv-opening">{escape(editorial["opening"])}</p></header>
<nav id="catalogue" class="iv-index" aria-label="朝代与图录工具"><div>{nav}</div>
<div><a href="atlas/#museum-map">博物馆地图</a><a href="atlas/#timeline">沿年代看</a><a href="#research">{chapters_title}</a></div></nav>'''
    for group in groups:
        works = [w for w in data['works'] if w['group'] == group['id']]
        works.sort(key=lambda w: w['inscription']['order'])
        body += f'<section class="iv-dynasty" id="{group["id"]}"><h2>{group["title"]}</h2><div class="iv-plates-grid">'
        body += ''.join(entry(w, data['photos'], originals.get(w['id'], {}), sources) for w in works)
        body += '</div></section>'
    return body + f'<section class="iv-studies" id="research"><h2>{chapters_title}</h2>'
