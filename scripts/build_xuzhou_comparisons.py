"""Illustrated viewing comparisons, separate from the Xuzhou collection inventory."""
from html import escape as e

def render(data, photo):
 out='<section class="wrap xz-section xz-terracotta" id="terracotta-comparisons"><h2>'+e(data['title'])+'</h2><p class="xz-prose">'+e(data['intro'])+'</p><div class="xz-terracotta-grid">'
 for item in data['items']:
  p=data['photos'][item['photo']];ratio=p['width']/p['height']
  out+='<article id="'+e(item['id'])+'"><h3>'+e(item['title'])+'</h3><p class="xz-original" lang="en">'+e(item['english_title'])+'</p><div class="xz-terracotta-media"><figure style="--comparison-ratio:'+str(ratio)+'">'+photo(item['photo'],item['caption'],'../')+'<figcaption>'+e(item['caption'])+'</figcaption></figure></div>'
  out+='<p class="xz-meta">'+e(item['region']+' · '+item['date']+' · '+item['medium'])+'<br>'+e(item['museum']+' · '+item['accession'])+'</p>'
  out+=''.join('<p>'+e(t)+'</p>' for t in item['paragraphs'])
  out+='<p class="source"><a href="'+e(item['source'])+'">馆方藏品记录 ↗</a></p><details><summary>尺寸、收藏记录与现场展签</summary><p>高 × 宽 × 厚：'+e(item['dimensions'])+'。</p><p>'+e(item['collection_note'])+'</p><p class="xz-meta">现场展签题名：<span lang="en">'+e(item['label_title'])+'</span></p><figure>'+photo(item['label'],item['museum']+'现场展签 · Merton摄','../')+'<figcaption>'+e(item['museum'])+'现场展签 · Merton摄 · 点击查看原图</figcaption></figure></details></article>'
 out+='</div><div class="xz-prose"><table><caption>三件陶塑，三种观看线索</caption><thead><tr><th scope="col">作品</th><th scope="col">年代</th><th scope="col">看哪里</th></tr></thead><tbody>'
 for row in data['table']:out+='<tr><th scope="row">'+e(row[0])+'</th>'+''.join('<td>'+e(c)+'</td>' for c in row[1:])+'</tr>'
 return out+'</tbody></table></div></section>'
