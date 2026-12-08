"""Build full-frame R2 assets; deduplicate the shared label without altering originals."""
from pathlib import Path
from PIL import Image,ImageOps
from concurrent.futures import ThreadPoolExecutor
import json,hashlib,shutil,sys
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'museum-notes/van-gogh';HOST='https://images.mertonmuseum.com/museum-notes/van-gogh/'
def prepare(pack,out,research):
 works=json.loads((BASE/'data/works.json').read_text());manifest=json.loads((BASE/'data/photo-manifest.json').read_text());by={w['id']:w for w in works};jobs=[];media={}
 def emit(key,src,original_name,record):
  im=ImageOps.exif_transpose(Image.open(src)).convert('RGB');w,h=im.size
  orig=out/'originals'/original_name;orig.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,orig)
  files=[(orig,'image/jpeg')];variants=[]
  for width in sorted({min(w,n) for n in [400,960,1600]}):
   dest=out/'images'/f'{key}-{width}.webp';dest.parent.mkdir(exist_ok=True)
   im.resize((width,round(h*width/w)),Image.Resampling.LANCZOS).save(dest,'WEBP',quality=88,method=4)
   variants.append(dict(url=HOST+dest.relative_to(out).as_posix(),width=width,height=round(h*width/w)));files.append((dest,'image/webp'))
  return key,dict(record,width=w,height=h,original_url=HOST+'originals/'+original_name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),variants=variants),[dict(source=str(p),key='museum-notes/van-gogh/'+p.relative_to(out).as_posix(),size=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),content_type=ct) for p,ct in files]
 def personal(r):
  n=r['source_number'];paths=[pack/by[i]['photo'] if r['role']=='artwork' else pack/'photos'/i/f'label-{n:03d}.jpg' for i in r['record_ids']]
  assert len({hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})==1
  title='／'.join(by[i]['title_zh'] for i in r['record_ids'])
  caption=title+(' · 现场局部' if n in [138,140,144] else ' · 展厅说明' if n==84 else ' · 现场展签' if r['role']!='artwork' else ' · 现场照片')
  return emit(f'p{n:03d}',paths[0],r['source_filename'],dict(r,kind='personal',caption=caption,credit='Merton摄'))
 with ThreadPoolExecutor(max_workers=4) as pool:
  for key,m,js in pool.map(personal,manifest):media[key]=m;jobs+=js
 for wid,acc in [('vg-138','1958.32'),('vg-140','1947.209'),('vg-144','1958.31')]:
  a=json.loads((research/(acc+'.json')).read_text());assert a['share_license_status']=='CC0'
  key,m,js=emit('cma-'+acc,research/(acc+'.jpg'),'cma-'+acc+'.jpg',dict(kind='supplement',work_id=wid,caption=by[wid]['title_zh']+' · 馆方完整图',credit='Cleveland Museum of Art · CC0',license='https://creativecommons.org/publicdomain/zero/1.0/',source_url='https://www.clevelandart.org/art/'+acc,download_url=a['images']['print']['url']))
  media[key]=m;jobs+=js
 (BASE/'data/media.json').write_text(json.dumps(media,ensure_ascii=False,indent=2)+'\n')
 (out/'upload-manifest.json').write_text(json.dumps(jobs,indent=2)+'\n')
 print(len(manifest),'personal originals;',len(media)-len(manifest),'CC0 supplements;',len(jobs),'assets;',round(sum(j['size'] for j in jobs)/1e6,1),'MB')
if __name__=='__main__':prepare(*map(Path,sys.argv[1:]))
