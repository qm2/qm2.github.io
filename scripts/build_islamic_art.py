"""Regenerate the Islamic art catalogue and its Museum Notes entrance."""
import json
import re
from html import escape as e
from pathlib import Path
from string import Template
from urllib.parse import urlsplit

MUSEUM = Path(__file__).resolve().parents[1] / "museum-notes"
BASE = MUSEUM / "islamic-art"
DOMAIN = "https://images.mertonmuseum.com/museum-notes/islamic-art/images/"
PICK_KEYS = {"1": "books", "2": "ceramics", "3": "metalwork",
             "4": "textiles", "5": "jewelry", "6": "science"}


def selection_links(data, records):
    by_id = {w["id"]: w for w in records}
    picks = data["selections"]
    if set(picks) != set(data["categories"]) or set(picks) != set(PICK_KEYS):
        raise ValueError("Expected one selection per category")
    mixed = [w["id"] for w in records if w["featured"]]
    groups = [("mixed", "六类合看", mixed)]
    for key, label in data["categories"].items():
        ids = picks[key]
        if not ids or len(ids) != len(set(ids)) or any(by_id[i]["category"] != key for i in ids):
            raise ValueError(f"Check selection for {label}")
        groups.append((PICK_KEYS[key], label, ids))
    if not mixed or any(i not in picks[by_id[i]["category"]] for i in mixed):
        raise ValueError("Overall highlights must belong to their category selections")
    return "\n".join(
        f'<a href="?pick={slug}#collection" data-pick="{slug}" data-ids="{" ".join(ids)}">'
        f'<span>{e(label)}</span><small>{len(ids)}</small></a>'
        for slug, label, ids in groups)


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


def carpet_pair(data, records):
    by_id = {item["id"]: item for item in records}
    links = []
    for key in ("5051", "5085"):
        item = by_id[key]
        photo = image(item["photos"][0], item["name"])
        source = e(data["sources"][item["source"]])
        links.append(f'<a href="#work-{key}">{photo}<span>{source} ↓</span></a>')
    return "".join(links)


def reading(item, data):
    paragraphs = []
    for heading, text in item.get("reading", []):
        paragraphs.append(f'<h3>{e(heading)}</h3><p>{e(text)}</p>')
    refs = []
    for key in item.get("references", []):
        title, href = data["bibliography"][key]
        parsed = urlsplit(href)
        if parsed.scheme != 'https' or not parsed.hostname:
            raise ValueError(href)
        refs.append(f'<li><a href="{e(href)}">{e(title)} ↗</a></li>')
    if refs:
        paragraphs.append(f'<ul class="refs" aria-label="延伸阅读">{"".join(refs)}</ul>')
    return "".join(paragraphs)


def card(item, data, titles, priority):
    work_id = item["id"]
    src, cat = item["source"], item["category"]
    name = item["name"]
    credit = "<br>".join(map(e, item["credit"]))
    material_line = f'<dt>材质</dt><dd>{e(item["material"])}</dd>' if item["material"] else ""
    credit_line = f"<dt>收藏</dt><dd>{credit}</dd>" if credit else ""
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
        for label in item["labels"])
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
    keywords = e(" ".join(item.get("aliases", [])))
    aliases = f' data-aliases="{keywords}"' if keywords else ''
    return f"""<article id="work-{work_id}" data-s="{e(src)}" data-c="{e(cat)}" data-p="{int(item['featured'])}"{aliases}>
    {photos[0]}
    <details><summary><span class="facts">{e(item['facts'])}</span><span class="name">{e(name)}</span><span class="credit">{e(data['sources'][src])}</span><span class="expand" aria-hidden="true"></span></summary>
    <div class="body"><p>{e(item['note'])}</p>{reading(item, data)}
    <dl>{material_line}<dt>类别</dt><dd>{e(data['categories'][cat])}</dd>{credit_line}</dl>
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
    page = Template((BASE / "template.html").read_text(encoding="utf-8")).substitute(
        count=count, featured=featured, cover=cover["file"], cards=cards, filters=panels,
        picks=selection_links(data, records), carpets=carpet_pair(data, records))
    (BASE / "index.html").write_text(page, encoding="utf-8")

    home = MUSEUM / "index.html"
    contents = home.read_text(encoding="utf-8")
    hero = image(cover, records[0]["name"] + " · 休斯顿美术馆 · Merton参观照片")
    entry = f"""<!-- islamic-entry --><a class="issue-link" href="islamic-art/">{hero}<div><p class="eyebrow">ISLAMIC ART</p><h2>伊斯兰艺术</h2><p>贾扎里的水钟、伊朗花丝金珠项链与塔赫玛斯普本《列王纪》。在休斯顿美术馆看萨巴赫与阿夫沙尔收藏。</p><p class="issue-meta">六类合看 {featured} 件 · 分类精选 · 图录 {count} 条<br>贾扎里的奇妙机械 · 三张书页并看</p><span class="text-link">进入伊斯兰艺术 →</span></div></a><!-- /islamic-entry -->"""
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
