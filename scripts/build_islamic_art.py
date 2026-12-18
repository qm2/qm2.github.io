"""Regenerate the Islamic art catalogue and its Museum Notes entrance."""
import json
import re
from html import escape as e
from pathlib import Path
from string import Template

MUSEUM = Path(__file__).resolve().parents[1] / "museum-notes"
BASE = MUSEUM / "islamic-art"
DOMAIN = "https://images.mertonmuseum.com/museum-notes/islamic-art/images/"


def url(file):
    if not re.fullmatch(r"[a-f0-9]{22}\.webp", file):
        raise ValueError(f"Unexpected image name: {file}")
    return DOMAIN + file


def filters(title, field, names, records):
    buttons = []
    for key, name in names.items():
        count = sum(item[field] == key for item in records)
        buttons.append(f'<button type="button" data-key="{field}" value="{e(key)}" '
                       f'aria-pressed="false">{e(name)}<small>{count}</small></button>')
    return f'<fieldset><legend>{title}</legend>{"".join(buttons)}</fieldset>'


def image(photo, alt, priority=False):
    mode = 'fetchpriority="high"' if priority else 'loading="lazy"'
    return (f'<img src="{url(photo["thumb"])}" alt="{e(alt)}" width="{int(photo["width"])}" '
            f'height="{int(photo["height"])}" {mode} decoding="async">')


def card(item, data, titles, priority):
    work_id = item["id"]
    src, cat = item["source"], item["category"]
    name = item["name"]
    credit = "<br>".join(map(e, item["credit"]))
    photos = []
    for i, photo in enumerate(item["photos"]):
        caption = name + " · " + photo["caption"]
        tag = image(photo, caption, priority and i == 0)
        link = (f'<a class="photo" href="{url(photo["file"])}" data-t="{e(caption)}" '
                f'aria-label="放大 · {e(caption)}">{tag}</a>')
        if i:
            link = f'<figure>{link}<figcaption>{e(photo["caption"])}</figcaption></figure>'
        photos.append(link)
    signs = "".join(
        f'<a class="photo sign" href="{url(label["file"])}" '
        f'data-t="{e(name)} · {e(label["caption"])}">{e(label["caption"])} ↗</a>'
        for label in item["labels"]) or "<span>展签待补</span>"
    related = ""
    if item["related"]:
        links = "".join(f'<a href="#work-{key}">{e(titles[key])}</a>' for key in item["related"])
        related = f'<div class="related"><span>并看</span>{links}</div>'
    more = ""
    if "link" in item:
        link = item["link"]
        if not link["url"].startswith("https://"):
            raise ValueError(link["url"])
        more = f'<a class="more" href="{e(link["url"])}">{e(link["title"])} ↗</a>'
    return f"""<article id="work-{work_id}" data-s="{e(src)}" data-c="{e(cat)}" data-p="{int(item['featured'])}">
    {photos[0]}
    <details><summary><span class="facts">{e(item['facts'])}</span><span class="name">{e(name)}</span><span class="credit">{e(data['sources'][src])}</span><span class="expand" aria-hidden="true"></span></summary>
    <div class="body"><p>{e(item['note'])}</p>
    <dl><dt>材质</dt><dd>{e(item['material'])}</dd><dt>类别</dt><dd>{e(data['categories'][cat])}</dd><dt>收藏</dt><dd>{credit}</dd></dl>
    <div class="morepics">{''.join(photos[1:])}</div><div class="signs">{signs}<a class="perma" href="#work-{work_id}">本件链接</a></div>{related}{more}
    <button type="button" class="fold js">收起 ↑</button></div></details></article>"""


def build():
    data = json.loads((BASE / "data/works.json").read_text(encoding="utf-8"))
    records = sorted(data["works"], key=lambda item: not item["featured"])
    titles = {item["id"]: item["name"] for item in records}
    if len(titles) != len(records) or not all(re.fullmatch(r"[a-z0-9-]+", k) for k in titles):
        raise ValueError("Invalid or duplicate record ID")
    count = len(records)
    featured = sum(item["featured"] for item in records)
    cover = records[0]["photos"][0]
    panels = (filters("收藏", "source", data["sources"], records) + "\n" +
              filters("门类", "category", data["categories"], records))
    cards = "\n".join(card(w, data, titles, i < 2) for i, w in enumerate(records))
    visits = "".join(f'<li><a href="#work-{key}">{e(titles[key])}</a><span>{e(note)}</span></li>'
                     for key, note in data["revisits"].items())
    page = Template((BASE / "template.html").read_text(encoding="utf-8")).substitute(
        count=count, featured=featured, cover=cover["file"], cards=cards, filters=panels,
        visits=visits, visit_count=len(data["revisits"]))
    (BASE / "index.html").write_text(page, encoding="utf-8")

    home = MUSEUM / "index.html"
    contents = home.read_text(encoding="utf-8")
    hero = image(cover, records[0]["name"] + " · 休斯顿美术馆 · Merton参观照片")
    entry = f"""<!-- islamic-entry --><a class="issue-link" href="islamic-art/">{hero}<div><p class="eyebrow">ISLAMIC ART</p><h2>伊斯兰艺术</h2><p>从贾扎里的水钟到萨法维宫廷的《王书》，看休斯顿美术馆展出的萨巴赫与阿夫沙尔收藏。</p><p class="issue-meta">精选 {featured} 件 · 图录 {count} 条 · {len(data['categories'])} 个门类<br>贾扎里的奇妙机械 · 三张书页并看</p><span class="text-link">进入伊斯兰艺术 →</span></div></a><!-- /islamic-entry -->"""
    marker = r"<!-- islamic-entry -->.*?<!-- /islamic-entry -->"
    if "<!-- islamic-entry -->" in contents:
        contents, n = re.subn(marker, lambda _: entry, contents, flags=re.S)
        if n != 1:
            raise ValueError("Expected a single Islamic art entrance")
    else:
        anchor = '</section>\n<section class="future-collections"'
        if anchor not in contents:
            raise ValueError("Missing homepage anchor")
        contents = contents.replace(anchor, entry + anchor, 1)
    home.write_text(contents, encoding="utf-8")
    print(f"Built Islamic art: {count} records, {featured} featured.")


if __name__ == "__main__":
    build()
