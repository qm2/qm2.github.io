"""The same in-page bronze study is displayed in two catalogues."""
from html import escape as e
from pathlib import Path
import hashlib


def study_assets():
    base = Path(__file__).resolve().parents[1]/'museum-notes/early-buddhist-art'
    def asset(name):
        digest = hashlib.sha256((base/name).read_bytes()).hexdigest()[:10]
        return f'../early-buddhist-art/{name}?v={digest}'
    return (f'<link rel="stylesheet" href="{asset("bronze-study.css")}">'
            f'<script src="{asset("photo-frames.js")}" defer></script>')


def study_views(w, m):
    out='<div class="eb-study-views compare-group" role="group" aria-label="现场照片局部">'
    for i,(title,x,y,width,height) in enumerate(w['study']['details']):
        assert 0<=x<x+width<=m['width'] and 0<=y<y+height<=m['height']
        key=f'focus-{w["id"]}-{i}'
        label=e(w['title']+' · '+title+'（现场照片局部）')
        out+=f'<a data-photo href="{m["full"]}#{key}" data-caption="{label}" data-original="{m["full"]}">'
        out+=f'<svg class="eb-frame" data-focus="{key}" style="--zoom-width:{width*2}px" role="img" aria-label="{label}" width="{width}" height="{height}" viewBox="{x} {y} {width} {height}" overflow="hidden"><image href="{m["full"]}" width="{m["width"]}" height="{m["height"]}"/></svg>{e(title)}</a>'
    return out+'</div>'


def study_text(w, sources, *, pala=False):
    heading='h3' if pala else 'h4'
    def href(link):
        if not pala:return link
        if link.startswith('../pala-stone/#'):return link.split('/',2)[-1]
        if link.startswith('../'):return link
        return '../early-buddhist-art/'+link
    study=w['study']
    out='<div class="eb-study-text">'
    for i,(title,*paragraphs) in enumerate(study['sections']):
        out+=f'<{heading}>{e(title)}</{heading}>'+''.join('<p>'+e(p)+'</p>' for p in paragraphs)
        if i==0:
            out+='<p class="eb-study-links">大都会高清图（公共领域）<br>'+ ' · '.join(f'<a href="https://collectionapi.metmuseum.org/api/collection/v1/iiif/{study["met_id"]}/{n}/main-image">{e(name)} ↗</a>' for name,n in study['views'])+'</p>'
        if i==1:
            out+=f'<p class="eb-study-links"><a href="{e(sources[study["radiography"]]["url"])}">分层影像与解说 ↗</a>　<a href="{e(study["xray_pdf"])}">X 光片与修补位置（图15a）↗</a></p>'
    out+='<nav class="eb-study-links" aria-label="并看作品">'+''.join(f'<a href="{e(href(a["href"]))}">{e(a["label"])} →</a>' for a in w.get('site_links',[]))+'</nav>'
    out+=f'<{heading}>馆藏记录与研究</{heading}><ol class="eb-study-links">'
    for k in w['sources']:
        source=sources[k]
        out+=f'<li><a href="{e(source["url"])}">{e(source["title"])} ↗</a></li>'
    return out+'</ol></div>'
