(() => {
 'use strict';
 const data=JSON.parse(document.getElementById('atlas-data').textContent), land=JSON.parse(document.getElementById('atlas-land').textContent);
 const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)], esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const works=data.works, by=Object.fromEntries(works.map(w=>[w.id,w])), photos=data.photos, museums=data.museums;
 const form=$('#filters'), keys=['q','period','region','form_group','material_group','museum_id','status','sort'];
 const museumNames=Object.fromEntries(museums.map(m=>[m.id,[m.name_en,...(m.aliases||[])].join(' ')]));
 const venueNames=new Set(museums.map(m=>m.name));
 let visible=works, selected=[], mapView='world', timelineExtent=null;
 const timeline=$('#timeline-scroll'), position=$('#timeline-position');
 function syncTimelineNavigation(){
  const maxScroll=Math.max(0,timeline.scrollWidth-timeline.clientWidth), left=timeline.scrollLeft;
  position.disabled=!timelineExtent||maxScroll<1;
  position.value=maxScroll?Math.round(left/maxScroll*1000):0;
  $('#timeline-prev').disabled=position.disabled||left<1;
  $('#timeline-next').disabled=position.disabled||left>=maxScroll-1;
  let label='暂无作品';
  if(timelineExtent){
   const {min,max,scale}=timelineExtent;
   const from=Math.max(min,Math.min(max,Math.floor(min+(left-90)/scale)));
   const to=Math.max(from,Math.min(max,Math.ceil(min+(left+timeline.clientWidth-90)/scale)));
   label=`${from}—${to}年`;
  }
  $('#timeline-window').textContent=label;
  position.setAttribute('aria-valuetext',`当前视窗：${label}`);
 }
 timeline.addEventListener('scroll',syncTimelineNavigation,{passive:true});
 new ResizeObserver(syncTimelineNavigation).observe(timeline);
 position.addEventListener('input',()=>{timeline.scrollLeft=Number(position.value)/1000*(timeline.scrollWidth-timeline.clientWidth);syncTimelineNavigation();});
 for(const [id,direction] of [['timeline-prev',-1],['timeline-next',1]])$('#'+id).addEventListener('click',()=>{
  // Keep the small 90px nudge even on a wide screen.
  timeline.scrollBy({left:direction*90,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
 });
 const controls=()=>Object.fromEntries(keys.map(k=>[k,form.elements[k].value]));
 function image(n,cls='') { const p=photos[n], v=p.variants[0];return `<img class="${cls}" src="${esc(v.file)}" width="${p.width}" height="${p.height}" alt="${esc(p.caption)}" loading="lazy" decoding="async">`; }
 const dateLabel=w=>w.date.includes(w.period)?w.date:w.period+' · '+w.date;
 function sorting(a,b,sort) {if(sort==='museum')return a.museum.localeCompare(b.museum,'zh')||a.year_start-b.year_start;if(sort==='title')return a.title.localeCompare(b.title,'zh');return (sort==='year-desc'?-1:1)*((a.year_start??9999)-(b.year_start??9999))||a.id.localeCompare(b.id);}
 function readURL(){const p=new URL(location).searchParams;keys.forEach(k=>{form.elements[k].value=p.get(k)|| (k==='sort'?'year':'');if(form.elements[k].selectedIndex===-1)form.elements[k].value=k==='sort'?'year':'';});}
 function urlState(push=true){const u=new URL(location);keys.forEach(k=>{const v=form.elements[k].value;if(v&&!(k==='sort'&&v==='year'))u.searchParams.set(k,v);else u.searchParams.delete(k);});if(u.href!==location.href)history[push?'pushState':'replaceState']({},'',u);}
 // A full museum name refers to the visit, even when a note compares two collections.
 const searchText=new Map(works.map(w=>[w.id,[
  w.title,w.title_en,w.accession,w.iconography,w.museum,w.city,museumNames[w.museum_id],
  w.period,w.date,w.material,w.discovery,w.inscription.era,w.inscription.donors,
  w.inscription.intent,w.inscription.evidence,w.inscription.excerpt?.text,w.inscription.full_text,w.inscription.aliases
 ].join(' ').toLowerCase()]));
 function update(){const state=controls(),terms=state.q.toLowerCase().trim().split(/\s+/).filter(Boolean);visible=works.filter(w=>terms.every(t=>venueNames.has(t)?w.museum===t:searchText.get(w.id).includes(t))&&keys.filter(k=>!['q','sort'].includes(k)).every(k=>!state[k]||w[k]===state[k])).sort((a,b)=>sorting(a,b,state.sort));const ids=new Set(visible.map(w=>w.id));
  $$('.va-card').forEach(c=>c.hidden=!ids.has(c.dataset.work));visible.forEach(w=>$('.va-catalogue').append(document.getElementById('work-'+w.id)));
  $('#result').textContent=`${visible.length} / ${works.length}件作品 · ${new Set(visible.map(w=>w.museum_id).filter(Boolean)).size}家博物馆 · ${new Set(visible.flatMap(w=>w.photos.map(p=>p.number))).size}张现场照片`;$('#empty').hidden=!!visible.length;
  $$('[data-museum]').forEach(el=>{const ws=visible.filter(w=>w.museum_id===el.dataset.museum);el.hidden=!ws.length;el.querySelector('[data-museum-count]').textContent=ws.length+'件';el.querySelectorAll('[data-museum-work]').forEach(li=>li.hidden=!ids.has(li.dataset.museumWork));el.querySelector('.va-miniatures').innerHTML=ws.slice(0,3).map(w=>`<a href="#work-${w.id}">${image(w.hero)}<span>${esc(w.title)}</span></a>`).join('');});
  drawMap();drawTimeline();
 }
 function drawMap(){const bounds={world:[-135,160,-5,75],america:[-105,-66,24,49],asia:[95,145,20,48],europe:[2.23,2.36,48.82,48.91]}[mapView];const [x0,x1,y0,y1]=bounds,W=1000,H=mapView==='world'?410:460;const xy=([x,y])=>[(x-x0)/(x1-x0)*W,(y1-y)/(y1-y0)*H];
  const paths=[];for(const f of land.features){const ps=f.geometry.type==='MultiPolygon'?f.geometry.coordinates:[f.geometry.coordinates];for(const rs of ps){const ring=rs[0];if(Math.max(...ring.map(p=>p[0]))<x0||Math.min(...ring.map(p=>p[0]))>x1||Math.max(...ring.map(p=>p[1]))<y0||Math.min(...ring.map(p=>p[1]))>y1)continue;paths.push('<path d="'+ring.map((p,i)=>(i?'L':'M')+xy(p).map(n=>n.toFixed(1)).join(',')).join(' ')+'Z"/>');}}
  const active=museums.filter(m=>visible.some(w=>w.museum_id===m.id));const points=active.map(m=>({m,xy:xy([m.lon,m.lat])})).filter(p=>p.xy[0]>=0&&p.xy[0]<=W&&p.xy[1]>=0&&p.xy[1]<=H);const slots=[];
  // Reserve a legible number and a clear gap for each museum on narrow screens.
  const radius=Math.max(20,Math.min(41,Math.round(11900/$('#map-canvas').clientWidth)));
  const inset=radius+3;
  const clamp=(p,limit)=>Math.max(inset,Math.min(limit-inset,p));
  const connectors=[];const pins=points.map(({m,xy:[x,y]})=>{let tx=clamp(x,W),ty=clamp(y,H);
   for(let tries=0;tries<120&&slots.some(p=>Math.hypot(tx-p[0],ty-p[1])<radius*2.32);tries++){
    const angle=tries*2.4,distance=radius*(2.4+Math.floor(tries/8)*.75);
    tx=clamp(x+Math.cos(angle)*distance,W);
    ty=clamp(y+Math.sin(angle)*distance,H);
   }
   slots.push([tx,ty]);const num=museums.findIndex(q=>q.id===m.id)+1,count=visible.filter(w=>w.museum_id===m.id).length;connectors.push(`<line x1="${x}" y1="${y}" x2="${tx}" y2="${ty}"/><circle class="va-dot" cx="${x}" cy="${y}" r="3"/>`);return `<a href="#museum-${m.id}" data-map-museum="${m.id}" aria-label="${esc(m.name)}，${count}件；展开作品"><title>${esc(m.name)} · ${esc(m.city)} · ${count}件</title><circle class="va-pin" cx="${tx}" cy="${ty}" r="${radius}"/><text style="font-size:${radius*.87}px" x="${tx}" y="${ty+radius*.29}" text-anchor="middle">${num}</text></a>`;}).join('');
  $('#map-canvas').innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="group" aria-label="博物馆观看地点，编号对应下方馆名"><defs><clipPath id="land-clip"><rect width="${W}" height="${H}"/></clipPath></defs><g class="va-land" clip-path="url(#land-clip)">${paths.join('')}</g>${mapView==='europe'?'<text class="va-geolabel" x="400" y="400">巴黎 · 市区定位</text>':''}<g class="va-markers">${connectors.join('')}${pins}</g></svg><div class="va-map-key">${points.map(({m})=>`<a href="#museum-${m.id}" data-map-museum="${m.id}"><span>${museums.findIndex(q=>q.id===m.id)+1}</span>${esc(m.name)}</a>`).join('')||'<p>当前地区没有符合筛选条件的作品。</p>'}</div>`;
 }
 function drawTimeline(){const dated=visible.filter(w=>Number.isFinite(w.year_start)&&Number.isFinite(w.year_end));$('#timeline-unplaced').textContent='';if(!dated.length){timelineExtent=null;$('#timeline-board').style.width='';$('#timeline-board').innerHTML='<p>当前筛选没有可以定位的年代。</p>';syncTimelineNavigation();return;}const min=Math.floor(Math.min(...dated.map(w=>w.year_start))/10)*10-10,max=Math.ceil(Math.max(...dated.map(w=>w.year_end))/10)*10+10,scale=14,W=(max-min)*scale+240,cardW=176;timelineExtent={min,max,scale};const x=y=>90+(y-min)*scale;$('#timeline-board').style.setProperty('--tick',scale*10+'px');let out='<div class="va-axis" style="width:'+W+'px">';for(let y=min;y<=max;y+=10)out+=`<span style="left:${x(y)}px">${y}</span>`;out+='</div>';
  for(const track of new Set(dated.map(w=>w.track||'其他／待定'))){const list=dated.filter(w=>(w.track||'其他／待定')===track);if(!list.length)continue;const ends=[],items=[];for(const w of list.slice().sort((a,b)=>a.year_start-b.year_start)){const start=x(w.year_start),end=x(w.year_end);let lane=ends.findIndex(z=>z+18<start);if(lane<0)lane=ends.length;ends[lane]=Math.max(start+cardW,end);const top=45+lane*255;items.push(`<div class="va-time-item" style="left:${start}px;top:${top}px"><span class="va-date-span ${w.date_kind==='exact'?'exact':w.date_kind==='range'?'range':w.date_kind==='retrospective'?'later':'approx'}" style="width:${Math.max(5,end-start)}px" title="${esc(w.date_kind_label+'：'+w.date)}"></span><a href="#work-${w.id}" class="va-time-card">${image(w.hero)}<strong>${esc(w.title)}</strong><span>${esc(dateLabel(w))}</span><small>${esc(w.museum)}</small></a></div>`);}
   out+=`<section class="va-track" aria-label="${esc(track)}轨道" style="width:${W}px;height:${ends.length*255+55}px"><h3>${esc(track)}</h3>${items.join('')}</section>`;
  }
  $('#timeline-board').style.width=W+'px';$('#timeline-board').innerHTML=out;const first=x(Math.min(...dated.map(w=>w.year_start)));timeline.scrollLeft=timeline.clientWidth<first+cardW+24?Math.max(0,first-24):0;$('#timeline-unplaced').textContent=visible.length>dated.length?`${visible.length-dated.length}件年代未定，可在下方图录中查看。`:'';syncTimelineNavigation();
 }
 function reveal(){const id=decodeURIComponent(location.hash.slice(1)),target=document.getElementById(id);if(!target)return;
  if(target.matches('.va-card,.va-legacy')){if(target.hidden){form.reset();urlState(false);update();}target.querySelector('details').open=true;}
  for(let p=target;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;
  requestAnimationFrame(()=>target.scrollIntoView({block:'start',behavior:'instant'}));
 }
 function readPair(){
  const ids=(new URL(location).searchParams.get('compare')||'').split(',');
  const valid=ids.length<=2&&new Set(ids).size===ids.length&&ids.every(id=>Object.hasOwn(by,id));
  selected=valid?ids:[];
 }
 function savePair(){
  const url=new URL(location);
  if(selected.length)url.searchParams.set('compare',selected.join(','));
  else url.searchParams.delete('compare');
  history.replaceState(history.state,'',url);
  compare();
 }
 function compare(){const box=$('#compare-pair');box.innerHTML=selected.map(id=>{const w=by[id],ps=w.photos.filter(p=>p.role!=='label');return `<article data-compare-work="${id}"><h3><a href="#work-${id}">${esc(w.title)}</a></h3><p class="va-meta">${esc(dateLabel(w))}<br>${esc(w.museum)}<br>${esc(w.dimensions||'尺寸未取得')}</p><label>照片视角<select data-compare-view="${id}">${ps.map(p=>`<option value="${p.number}">${esc(photos[p.number].caption)}</option>`).join('')}</select></label><div class="va-compare-photo"></div><button type="button" data-remove="${id}">移出并看</button></article>`;}).join('');selected.forEach(id=>comparePhoto(id,by[id].photos.find(p=>p.role!=='label').number));$('#compare-status').textContent=selected.length?`已选${selected.length} / 2件${selected.length===1?'，再选一件即可并看':''}`:'尚未选择作品';$$('[data-compare]').forEach(el=>el.checked=selected.includes(el.dataset.compare));$('#compare-jump').hidden=!selected.length;$('#compare-jump').textContent=`查看并看（${selected.length}/2） ↑`;}
 function comparePhoto(id,n){const p=photos[n],url=p.rotation_ccw?p.variants.at(-1).file:p.original,cap=by[id].title+' · '+p.caption+' · Merton摄';const figure=`<figure class="va-photo" style="--photo-width:${Math.min(520,620*p.width/p.height)}px"><a href="${esc(url)}" data-photo data-caption="${esc(cap)}"><img src="${esc(p.file)}" srcset="${p.variants.map(v=>v.file+' '+v.width+'w').join(', ')}" sizes="(max-width:650px) 90vw, 500px" width="${p.width}" height="${p.height}" alt="${esc(cap)}" loading="lazy"></a><figcaption>${esc(cap)}</figcaption></figure>`;$(`[data-compare-work="${id}"] .va-compare-photo`).innerHTML=figure;}
 $$('.va-gallery').forEach(g=>{const fs=[...g.querySelectorAll('.va-slides>.va-photo')],tabs=g.querySelector('.va-photo-tabs'),c=g.querySelector('.va-photo-controls');let at=0,all=false;function show(){fs.forEach((f,i)=>f.hidden=!all&&i!==at);c.querySelector('span').textContent=(at+1)+' / '+fs.length;c.querySelector('[data-step="-1"]').disabled=all||at===0;c.querySelector('[data-step="1"]').disabled=all||at===fs.length-1;c.querySelector('[data-all]').textContent=all?'收起为单张':'展开全部';c.querySelector('[data-all]').setAttribute('aria-expanded',String(all));tabs.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(at===i)));}if(fs.length>1){c.hidden=false;tabs.hidden=false;}g.addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;if(b.hasAttribute('data-view')){at=Number(b.dataset.view);all=false;}if(b.hasAttribute('data-step'))at+=Number(b.dataset.step);if(b.hasAttribute('data-all'))all=!all;show();});show();});
 form.hidden=false;$('#map-tools').hidden=false;$('#map-canvas').hidden=false;timeline.hidden=false;$('#timeline-nav').hidden=false;$('#compare-tools').hidden=false;
 const jump=document.createElement('a');jump.id='compare-jump';jump.href='#compare';jump.hidden=true;document.body.append(jump);
 // Don't cover the photographs while a visitor is already looking at the pair.
 new IntersectionObserver(([entry])=>{jump.style.visibility=entry.isIntersecting?'hidden':'';}).observe($('#compare-pair'));
 form.addEventListener('submit',ev=>ev.preventDefault());let timer;form.addEventListener('input',ev=>{if(ev.target.name!=='q')return;clearTimeout(timer);timer=setTimeout(()=>{urlState();update();},160);});form.addEventListener('change',()=>{clearTimeout(timer);urlState();update();});form.addEventListener('reset',()=>setTimeout(()=>{urlState();update();},0));
 document.addEventListener('change',ev=>{const t=ev.target;if(t.matches('[data-compare]')){const id=t.dataset.compare;if(t.checked&&selected.length===2){t.checked=false;$('#compare-status').textContent='已选择两件；移出一件后可更换。';return;}selected=t.checked?[...selected,id]:selected.filter(x=>x!==id);savePair();}if(t.matches('[data-compare-view]'))comparePhoto(t.dataset.compareView,Number(t.value));});
 document.addEventListener('click',ev=>{const b=ev.target.closest('button');if(b?.dataset.mapView){mapView=b.dataset.mapView;$$('[data-map-view]').forEach(el=>el.setAttribute('aria-pressed',String(el===b)));drawMap();}if(b?.dataset.remove){selected=selected.filter(x=>x!==b.dataset.remove);savePair();}if(b?.id==='compare-clear'){selected=[];savePair();}const a=ev.target.closest('a[href^="#"]');if(a&&a.hash===location.hash){ev.preventDefault();reveal();}});
 window.addEventListener('hashchange',reveal);window.addEventListener('popstate',()=>{
  readURL();update();
  const previous=selected.join(',');
  readPair();
  if(previous!==selected.join(','))compare();
  reveal();
 });
 // Delegation includes the comparison figures generated after page load.
 const dialog=$('#art-lightbox'),stage=$('#photo-stage'),large=$('#large-photo');let opener=null,active=[],index=0;
 function resetZoom(){stage.classList.remove('is-zoomed');$('#zoom-toggle').setAttribute('aria-pressed','false');$('#zoom-toggle').textContent='放大细看 ＋';stage.scrollTop=stage.scrollLeft=0;}
 function display(){resetZoom();const a=active[index];large.src=a.href;large.alt=a.dataset.caption;$('#original-photo').href=a.href;$('#lightbox-caption').textContent=`${index+1} / ${active.length} · ${a.dataset.caption}`;$('#photo-prev').disabled=index===0;$('#photo-next').disabled=index===active.length-1;}
 document.addEventListener('click',ev=>{const a=ev.target.closest('a[data-photo]');if(!a||ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return;ev.preventDefault();opener=a;const group=a.closest('.va-detail,.va-compare')||document;active=[...group.querySelectorAll('a[data-photo]')].filter(el=>el.getClientRects().length&&!el.closest('[hidden]'));index=active.indexOf(a);display();dialog.showModal();document.body.classList.add('photo-open');$('#photo-close').focus();});
 $('#photo-close').addEventListener('click',()=>dialog.close());$('#zoom-toggle').addEventListener('click',()=>{const on=stage.classList.toggle('is-zoomed');$('#zoom-toggle').setAttribute('aria-pressed',String(on));$('#zoom-toggle').textContent=on?'适合屏幕 －':'放大细看 ＋';});
 function step(d){if(index+d>=0&&index+d<active.length){index+=d;display();}}
 $('#photo-prev').addEventListener('click',()=>step(-1));$('#photo-next').addEventListener('click',()=>step(1));dialog.addEventListener('keydown',ev=>{if(stage.classList.contains('is-zoomed'))return;if(ev.key==='ArrowLeft'||ev.key==='ArrowRight'){ev.preventDefault();step(ev.key==='ArrowLeft'?-1:1);}});dialog.addEventListener('click',ev=>{if(ev.target===dialog)dialog.close();});dialog.addEventListener('close',()=>{document.body.classList.remove('photo-open');resetZoom();if(document.activeElement===document.body)opener?.focus();});
 let mapWidth=0;
 new ResizeObserver(([entry])=>{
  if(entry.contentRect.width!==mapWidth){mapWidth=entry.contentRect.width;drawMap();}
 }).observe($('#map-canvas'));
 readURL();update();readPair();compare();reveal();
})();
