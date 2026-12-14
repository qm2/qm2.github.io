"""Shared image and page markup, without building unrelated catalogues on import."""
from html import escape as e


def picture(p,prefix,alt,eager=False):
    from museum_assets import asset_url, responsive_attributes
    rotated=p['rotation']!=0
    w,h=(p['height'],p['width']) if rotated else (p['width'],p['height'])
    style=f'--ratio:{w/h:.8f};--native-width:{w}px;'
    if rotated:style+=f'--inner-width:{p["width"]/p["height"]*100:.8f}%;--inner-height:{p["height"]/p["width"]*100:.8f}%;'
    return f'<span class="image-box{" rotated" if rotated else ""}" style="{style}"><img src="{asset_url(prefix,p["photo"])}"{responsive_attributes(p)} alt="{e(alt)}" width="{p["width"]}" height="{p["height"]}" loading="{"eager" if eager else "lazy"}" decoding="async"></span>'

def frame(title,content,depth=0,description='',sibling=False):
    up='../'*(depth+1);home='./' if depth==0 else '../'
    if sibling:up='../';home='../chinese-painting/'
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} | Merton · 博物馆札记</title><meta name="description" content="{e(description)}"><link rel="stylesheet" href="{up}museum.css"><link rel="stylesheet" href="{home}painting.css"><script src="{home}painting.js" defer></script></head>
<body id="top"><a class="skip-link" href="#content">跳至正文</a><header class="site-header"><a class="signature" href="{up}">Merton</a><nav aria-label="主导航"><a href="{up}">博物馆首页</a><a href="{home}">中国书画</a></nav></header>
<main id="content">{content}</main><footer class="site-footer wrap"><a href="{up}">← 博物馆首页</a><span>摄影 / Merton</span><a href="#top">回到顶部 ↑</a></footer>
<dialog id="painting-lightbox" aria-labelledby="zoom-caption"><div class="zoom-toolbar"><button type="button" id="zoom-toggle" aria-pressed="false">放大细节</button><button type="button" id="zoom-close">关闭 ×</button></div><div class="zoom-viewport"></div><p id="zoom-caption"></p><a id="zoom-original" href="#" target="_blank" rel="noopener">打开原始照片 ↗</a></dialog>
</body></html>'''
