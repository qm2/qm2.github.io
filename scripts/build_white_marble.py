"""Build the white-marble notebook from its work and photo records.

All works live on one page; slugs are permanent fragment identifiers.
Original photographs are stored in R2, never rewritten by this builder.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'museum-notes' / 'white-marble'
CANONICAL = 'https://qm2.github.io/museum-notes/white-marble/'
e = html.escape


def build():
    works = json.loads((BASE / 'data/catalog.json').read_text())
    photos = json.loads((BASE / 'data/photos.json').read_text())
    by_id = {w['slug']: w for w in works}
    assert len(works) == len(by_id)
    assert all(w['featured'] for w in works[:8])
    assert not any(w['featured'] for w in works[8:])
    used = {p for w in works for p in w['photos'] + w['labels']}
    assert used == photos.keys(), 'Every photograph must have a work.'

    def photo(pid, *, caption=True, hero=False):
        p = photos[pid]
        variants = p['variants']
        src = next((v['url'] for v in variants if v['width'] == 900), variants[-1]['url'])
        srcset = ', '.join(f'{v["url"]} {v["width"]}w' for v in variants)
        alt = p.get('alt', p['caption'].rstrip('。') + '，Merton现场摄影')
        loading = 'eager' if hero else 'lazy'
        priority = ' fetchpriority="high"' if hero else ''
        link = f'''<a class="photo-link" href="{e(p['original'])}" data-full="{e(p['full'])}" data-photo="{e(pid)}" data-caption="{e(alt)}" aria-label="放大照片：{e(p['caption'])}"><img src="{e(src)}" srcset="{e(srcset)}" sizes="(max-width: 650px) calc(100vw - 36px), (max-width: 1050px) 45vw, 570px" width="{p['width']}" height="{p['height']}" alt="{e(alt)}" loading="{loading}" decoding="async"{priority}><span class="photo-hint" aria-hidden="true">查看大图 ↗</span></a>'''
        if caption:
            credit = ''
            if p.get('credit'):
                credit = f' <a href="{e(p["source_url"])}" target="_blank" rel="noopener noreferrer">{e(p["credit"])} ↗</a>'
            return f'<figure>{link}<figcaption>{e(p["caption"])}{credit}</figcaption></figure>'
        return link

    def gallery(ids):
        if not ids:
            return ''
        return '<div class="marble-photos">' + ''.join(photo(pid) for pid in ids) + '</div>'

    def quotation(q):
        modifier = ' marble-inscription' if q.get('kind') == 'inscription' else ''
        return f'<figure class="marble-quotation{modifier}"><blockquote>{e(q["text"])}</blockquote><figcaption>{e(q["caption"])}</figcaption></figure>'

    def section(w, s):
        if s.get('blocks'):
            body = ''.join(quotation(b) if b['type'] == 'quote' else f'<p>{e(b["text"])}</p>' for b in s['blocks'])
        else:
            body = ''.join(f'<p>{e(p)}</p>' for p in s['paragraphs'])
        if s.get('quote'):
            quote = quotation(s['quote'])
            body = quote + body if s.get('quote_first') else body + quote
        if s.get('family'):
            f = s['family']
            children = ''.join(f'<li><span>{e(name)}</span><small>{e(rank)}</small></li>' for name, rank in f['children'])
            body += f'<figure class="marble-family"><p class="family-parents">{e(f["parents"])}</p><p class="family-generation">四子</p><ul>{children}</ul><p class="family-descendants">{e(f["descendants"])}</p><figcaption>{e(f["note"])}</figcaption></figure>'
        if s.get('inventory'):
            rows = ''.join(f'<div><dt>{e(name)}</dt><dd>{e(size)}</dd></div>' for name, size in s['inventory'])
            body += f'<figure class="marble-inventory"><figcaption>{e(s["inventory_caption"])}</figcaption><dl>{rows}</dl></figure>'
        if s.get('composition'):
            body += '<p class="marble-composition" aria-label="研究推测的九尊组合，不表示原始位置">' + ' · '.join(e(c) for c in s['composition']) + '</p>'
        if s.get('timeline'):
            rows = ''.join(f'<li><span class="marble-year">{e(t["year"])}</span><span>{e(t["text"])}</span></li>' for t in s['timeline'])
            body += f'<ol class="marble-chronology" aria-label="相关历史年表">{rows}</ol>'
        if s.get('table'):
            table = s['table']
            headers = ''.join(f'<th scope="col">{e(label)}</th>' for label in table['headers'])
            rows = ''.join('<tr>' + ''.join(f'<th scope="row">{e(cell)}</th>' if i == 0 else f'<td>{e(cell)}</td>' for i, cell in enumerate(row)) + '</tr>' for row in table['rows'])
            body += f'<table class="marble-research-table"><caption>{e(table["caption"])}</caption><thead><tr>{headers}</tr></thead><tbody>{rows}</tbody></table>'
        body += ''.join(f'<p>{e(p)}</p>' for p in s.get('after', []))
        if s.get('links'):
            body += '<p class="marble-reading-links">' + ' · '.join(f'<a href="{e(link["href"])}">{e(link["label"])}</a>' for link in s['links']) + '</p>'
        if s.get('sources'):
            sources = {s['id']: s for s in w['sources']}
            refs = ' · '.join(f'<a href="#source-{w["slug"]}-{sid}">{e(s.get("source_labels", {}).get(sid, sources[sid].get("short_title", sources[sid]["title"])))}</a>' for sid in s['sources'])
            body += f'<p class="marble-citation">{refs}</p>'
        body += gallery(s.get('photos', []))
        anchor = f' id="{e(s["anchor"])}"' if s.get('anchor') else ''
        if s.get('collapsible'):
            return f'<details class="marble-reading marble-research-fold"{anchor}><summary>{e(s["title"])} <span class="disclosure-mark" aria-hidden="true"></span></summary><div>{body}</div></details>'
        return f'<section class="marble-reading"{anchor}><h4>{e(s["title"])}</h4>{body}</section>'

    def work(w, n):
        sid = w['slug']
        facts = [('年代', w['date']), ('地域', w['region']), ('材质', w['material']),
                 ('尺寸', w['dimensions']), ('收藏', w['museum']), ('编号', w['accession'])]
        if w.get('official_title'):
            facts.insert(0, ('名称', w['official_title']))
        facts_html = ''
        for k, v in facts:
            if not v:
                continue
            citations = ''
            if k == '尺寸' and w.get('dimension_sources'):
                source_by_id = {s['id']: s for s in w['sources']}
                links = ' · '.join(f'<a href="#source-{sid}-{ref}">{e(source_by_id[ref]["title"])}</a>' for ref in w['dimension_sources'])
                citations = f'<p class="marble-citation">{links}</p>'
            facts_html += f'<div><dt>{k}</dt><dd>{e(v)}{citations}</dd></div>'
        research = ''.join(section(w, s) for s in w['sections'])
        shown = {p for s in w['sections'] for p in s.get('photos', [])} | {w['cover']}
        extra = [p for p in w['photos'] if p not in shown]
        if extra:
            research += '<section class="marble-reading"><h4>再换一个角度</h4>' + gallery(extra) + '</section>'
        labels = f'''<details class="marble-supplement" id="labels-{sid}"><summary>现场展签 <span aria-hidden="true" class="disclosure-mark"></span></summary>{gallery(w['labels'])}</details>'''
        refs = ''.join(f'<li id="source-{sid}-{s["id"]}"><a href="{e(s["url"])}" target="_blank" rel="noopener noreferrer">{e(s["title"])} ↗</a>' + (f'<p>{e(s["note"])}</p>' if s['note'] else '') + '</li>' for s in w['sources'])
        notes = ''.join(f'<p>{e(t)}</p>' for t in w['notes'])
        notes_html = f'<div class="marble-record-notes">{notes}</div>' if notes else ''
        sources = f'<section class="marble-sources"><h4>资料与来源</h4><ol>{refs}</ol>{notes_html}</section>'
        if w.get('collapse_sources'):
            sources = f'<details class="marble-sources marble-research-fold"><summary>资料与来源 <span class="disclosure-mark" aria-hidden="true"></span></summary><ol>{refs}</ol>{notes_html}</details>'
        related = ' · '.join(f'<a href="#{r}">{e(by_id[r]["title"])}</a>' for r in w['related'])
        old_record = f'<p><a href="{e(w["existing_record"])}">在《造像与发愿》中继续看 →</a></p>' if w.get('existing_record') else ''
        return f'''<article class="object-card" id="{sid}" aria-labelledby="title-{sid}">
{photo(w['cover'], caption=False)}
<div class="object-body"><div class="object-topline"><span>{e(w['museum'])}</span><a class="permalink" href="#{sid}" aria-label="{e(w['title'])}的固定链接">{n:02d}</a></div>
<h3 id="title-{sid}">{e(w['title'])}</h3><p class="marble-date">{e(w['date'])}</p><p class="observation">{e(w['observation'])}</p>
<details class="work-details"><summary>详细资料 <span class="disclosure-mark" aria-hidden="true"></span></summary><div class="marble-notes">
<dl class="marble-facts">{facts_html}</dl>{research}{labels}{sources}
<nav class="marble-related" aria-label="{e(w['title'])}的相关作品"><p>放在一起看</p>{related}{old_record}</nav>
</div></details></div></article>'''

    cards = '\n'.join(work(w, i + 1) for i, w in enumerate(works))
    cover = photo(works[0]['cover'], hero=True)
    (BASE / 'index.html').write_text(f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>白石佛光：北朝至唐代佛教造像 | 博物馆札记</title>
<meta name="description" content="从房玄龄莲座到树下思惟，18件亲见白石造像的现场照片、发愿题记与收藏故事。">
<link rel="canonical" href="{CANONICAL}"><meta property="og:title" content="白石佛光：北朝至唐代佛教造像"><meta property="og:description" content="十八件亲见造像，白石之中的形体、颜色与愿望。"><meta property="og:type" content="website"><meta property="og:url" content="{CANONICAL}"><meta property="og:image" content="{e(photos[works[0]['cover']]['variants'][-1]['url'])}">
<link rel="stylesheet" href="../museum.css"><link rel="stylesheet" href="white-marble.css">
<script src="../museum.js?v=white-marble-1" defer></script><script src="white-marble.js" defer></script></head>
<body class="marble-page"><a class="skip-link" href="#collection">跳到作品</a>
<header class="site-header"><a class="signature" href="../">Merton</a><nav aria-label="专题导航"><a href="../chinese-buddhist-art/">中国佛教艺术</a><a href="#collection">造像</a><a href="#sources">资料</a></nav></header>
<main class="wrap"><section class="hero" aria-labelledby="page-title"><div class="hero-copy"><p class="eyebrow">MUSEUM NOTES · WHITE MARBLE</p><h1 id="page-title">白石佛光</h1><p class="subtitle">北朝至唐代佛教造像</p><p class="marble-english" lang="en">Buddhist Sculpture in White Marble:<br>Northern Dynasties to Tang</p>
<p class="intro">我第一次见到白石造像，是在山西博物院。那尊来自五台山佛光寺的白石释迦，最先吸引我的是一张肉嘟嘟的脸，看着很萌，甚至有点像卡通人物。当时还不了解它的来历，只觉得怎么会这么好看。</p><p class="intro">后来在海外的博物馆里，又陆续遇见了更多。有的可能来自河北，有的来处已难追寻。读过它们的题记与收藏故事，我越来越觉得，这些来自东方的大理石造像，完全可以与西方的大理石雕塑相媲美。</p><p class="intro">白石上的衣纹，有的细得像线，有的深深垂下。转到背后，还有另一幅佛国、另一段题记，让人愿意再多看一会儿。</p><a class="text-link" href="#collection">看这{len(works)}件造像 <span>↓</span></a></div><div class="hero-image">{cover}</div></section>
<section class="collection" id="collection" aria-labelledby="collection-title"><div class="collection-heading"><div><p class="eyebrow">SEEN IN MUSEUMS</p><h2 id="collection-title">所见白石造像</h2></div><p>{len(works)}件／组 · 现场摄影</p></div><div class="object-grid marble-grid">{cards}</div></section>
<aside class="editorial-note" id="sources"><h2>沿着照片，继续读</h2><p>基本信息参照现场展签与馆藏记录，具体出处见各件详细资料。</p><p>关于曲阳、定州一带的白石造像，可参读李静杰、田军《定州系白石佛像研究》，《故宫博物院院刊》1999年第3期：<a href="https://img.dpm.org.cn/Uploads/pdf/1522/T00066_00.pdf" target="_blank" rel="noopener noreferrer">论文全文 ↗</a>。</p><p><a href="../water-moon-guanyin/">水月观音：另一种材质中的自在形体 →</a>　<a href="../images-and-vows/">造像与发愿：从题记走近供养人 →</a></p></aside>
</main><footer class="site-footer wrap"><a href="../chinese-buddhist-art/">← 中国佛教艺术</a><a href="../">博物馆首页</a><span>现场摄影与观看札记 © Merton</span></footer>
<dialog id="lightbox" aria-labelledby="lightbox-caption"><button class="close-lightbox" type="button" aria-label="关闭大图">关闭 ×</button><img id="lightbox-image" alt=""><p id="lightbox-caption"></p><a id="original-link" href="#" target="_blank" rel="noopener">单独打开原始照片 ↗</a></dialog>
</body></html>''')

    # Marked inserts are repeatable when building alone or through build_museum.
    begin, end = '<!-- white-marble:start -->', '<!-- white-marble:end -->'
    def insert(path, content, pattern):
        s = path.read_text()
        s = re.sub(re.escape(begin) + r'.*?' + re.escape(end), '', s, flags=re.S)
        match = re.search(pattern, s, flags=re.S)
        if not match:
            raise ValueError(f'Missing navigation insertion point: {path}')
        at = match.end()
        s = s[:at] + begin + content + end + s[at:]
        path.write_text(s)

    topic_entry = f'''<a class="issue-link" href="../white-marble/"><img src="{e(photos[works[0]['cover']]['variants'][1]['url'])}" width="1280" height="1707" loading="lazy" alt="北齐佛坐像与唐代房玄龄莲座，克利夫兰美术馆，Merton现场摄影"><div><p class="eyebrow">BUDDHIST SCULPTURE IN WHITE MARBLE</p><h2>白石佛光</h2><p>从北朝到唐代，在衣纹、残彩与题记之间重看{len(works)}件白石造像。</p><p class="issue-meta">{len(works)}件／组 · 现场照片与作品精读</p><span class="text-link">进入白石造像图录 →</span></div></a>'''
    insert(ROOT/'museum-notes/chinese-buddhist-art/index.html', topic_entry, r'<a class="issue-link" href="../images-and-vows/">.*?</a>')
    # The directory count refers to its actual issue cards, not collection totals.
    directory = ROOT/'museum-notes/chinese-buddhist-art/index.html'
    s = directory.read_text()
    count = len(re.findall(r'<a class="issue-link"', s))
    s = re.sub(r'\d+(?=个专题)', str(count), s)
    directory.write_text(s)
    insert(ROOT/'museum-notes/index.html', f'<p class="featured-note"><a href="white-marble/">白石佛光：北朝至唐代的{len(works)}件亲见造像 →</a></p>', r'<a class="issue-link" href="chinese-buddhist-art/">.*?</a>')
    originals = sum(p['role'] in ('work', 'label') for p in photos.values())
    print(f'White marble: {len(works)} work entries, {originals} original photographs, {len(photos)-originals} supporting images, one page.')


if __name__ == '__main__':
    build()
