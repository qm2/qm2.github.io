(() => {
  'use strict';
  const root='/museum-notes/chola-bronzes/';
  function openHash(){
    let target;
    try { target=document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch { return; }
    if(!target)return;
    if(target.hasAttribute('data-redirect')){location.replace(target.href);return;}
    for(let p=target;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;
    requestAnimationFrame(()=>target.scrollIntoView({block:'start',behavior:'instant'}));
  }
  addEventListener('hashchange',openHash);
  if(location.hash)openHash();
  document.addEventListener('click',event=>{
    const link=event.target.closest('a[href^="#"]');
    if(link && link.hash===location.hash && !event.ctrlKey && !event.metaKey)openHash();
  });
  const svg=document.getElementById('cb-map');if(!svg)return;
  const panel=svg.closest('[data-map-box]');
  const picks=panel.dataset.works?.split(' ');
  const form=document.getElementById('cb-filters');const fields=['search','museum','theme','religion','group','sort'];const controls=Object.fromEntries(fields.map(k=>[k,document.getElementById('cb-'+k)]));
  const esc=s=>String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  let records=[],museums=[],land=null,region='mainland',selected='',visible=[];
  const bounds={mainland:[-126,-66,23,50],east:[-97,-70,24,45],hawaii:[-161,-154,18,23]};
  const filter=()=>{const q=(controls.search?.value||'').trim().toLowerCase();return records.filter(w=>(!q||w.search.toLowerCase().includes(q))&&['museum','theme','religion','group'].every(k=>!controls[k]?.value||w[k==='museum'?'viewing_museum_id':k]===controls[k].value));};
  function readState(){if(!form)return;const qs=new URLSearchParams(location.search);fields.forEach(k=>{const c=controls[k];c.value=qs.get(k)|| (k==='sort'?'catalogue':'');if(c.tagName==='SELECT'&&c.selectedIndex<0)c.selectedIndex=0;});}
  function writeState(){if(!form)return;const qs=new URLSearchParams(location.search);fields.forEach(k=>{const v=controls[k].value;if(v&&!(k==='sort'&&v==='catalogue'))qs.set(k,v);else qs.delete(k);});const u=location.pathname+(qs.size?'?'+qs:'')+location.hash;if(u!==location.pathname+location.search+location.hash)history.pushState({},'',u);}
  function card(w){return `<a class="cb-card" href="${form?w.url:'#'+w.id}"><span class="cb-image-frame"><img style="max-width:min(100%, ${w.width}px)" src="${w.image}" alt="${esc(w.title)}" width="${w.width}" height="${w.height}" loading="lazy"></span><h3>${esc(w.title)}</h3><p>${esc(w.date)}</p></a>`;}
  function selection(){const box=document.getElementById('cb-map-selection');if(!selected){box.innerHTML='';return;}const m=museums.find(m=>m.museum_id===selected),ws=visible.filter(w=>w.viewing_museum_id===selected);if(!ws.length){box.innerHTML='';return;}if(picks){
      const links=ws.map(w=>`<a href="#${w.id}">${esc(w.title)} · ${esc(w.date)} →</a>`);
      box.innerHTML=`<p>${esc(m.label_zh)}　${links.join('　')}</p>`;
      return;
    }
    box.innerHTML=`<h3>${esc(m.label_zh)}</h3><p>${esc(m.city)} · 当前${ws.length}组作品 · <a href="${root}atlas/?museum=${m.museum_id}#catalogue">打开该馆完整图录</a></p><div class="cb-grid">${ws.map(card).join('')}</div>`;}
  function choose(id){selected=id;if(form){controls.museum.value=id;writeState();update();svg.querySelector(`[data-museum="${id}"]`)?.focus({preventScroll:true});}else selection();}
  let customBounds=null;
  const resetView=panel.querySelector('[data-fit]');
  if(picks){
    panel.querySelector('.cb-map-tools').hidden=true;
    resetView.addEventListener('click',()=>{
      customBounds=null;draw();svg.querySelector('[data-cluster]')?.focus({preventScroll:true});
    });
  }
  function fitSelection(){
    const places=museums.filter(m=>records.some(w=>w.viewing_museum_id===m.museum_id));
    const xs=places.map(m=>m.longitude),ys=places.map(m=>m.latitude);
    return [Math.min(...xs)-4,Math.max(...xs)+4,Math.min(...ys)-3,Math.max(...ys)+3];
  }
  // Place labels clear of nearby venues, including on a zoomed cluster.
  function positionLabels(width,height){
    const marks=Array.from(svg.querySelectorAll('[data-cluster]'),el=>{
      const {e:x,f:y}=el.transform.baseVal.getItem(0).matrix;
      return {x,y,text:el.querySelector('.cb-marker-label')};
    });
    const occupied=marks.map(({x,y})=>[x-18,y-18,x+18,y+18]);
    for(const {x,y,text} of marks){
      if(!text.textContent)continue;
      const w=text.getComputedTextLength(),side=x<width*.6?1:-1;
      for(const [dx,dy] of [[side*20,4],[-side*20,4],[0,-23],[0,32],[side*20,-20],[-side*20,-20],[side*20,27],[-side*20,27]]){
        const left=x+dx-(dx>0?0:dx<0?w:w/2),top=y+dy-13,right=left+w,bottom=top+17;
        if(left<4||top<4||right>width-4||bottom>height-4)continue;
        if(occupied.some(([l,t,r,b])=>right>l&&left<r&&top<b&&bottom>t))continue;
        text.setAttribute('x',dx);text.setAttribute('y',dy);
        text.setAttribute('text-anchor',dx>0?'start':dx<0?'end':'middle');
        occupied.push([left-5,top-4,right+5,bottom+4]);
        break;
      }
    }
  }
  function draw(){
    if(!land)return;
    const b=customBounds||(picks?fitSelection():bounds[region]),W=Math.max(280,svg.clientWidth||1000);
    const H=picks?Math.max(265,Math.min(390,W*.58)):(W<650?330:470);
    if(resetView)resetView.hidden=!customBounds;
    svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
    const cos=Math.cos((b[2]+b[3])/2*Math.PI/180),scale=Math.min((W-50)/((b[1]-b[0])*cos),(H-55)/(b[3]-b[2])),dx=(W-(b[1]-b[0])*cos*scale)/2,dy=(H-(b[3]-b[2])*scale)/2;
    const xy=([lon,lat])=>[dx+(lon-b[0])*cos*scale,H-dy-(lat-b[2])*scale];
    const polygons=land.features.flatMap(f=>f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates);
    const paths=polygons.map(poly=>poly.map(r=>r.map((p,i)=>{const q=xy(p);return(i?'L':'M')+q[0].toFixed(1)+','+q[1].toFixed(1);}).join('')+'Z').join('')).join('');
    const active=museums.filter(m=>visible.some(w=>w.viewing_museum_id===m.museum_id)&&m.longitude>=b[0]&&m.longitude<=b[1]&&m.latitude>=b[2]&&m.latitude<=b[3]);
    const clusters=[];
    active.forEach(m=>{const [x,y]=xy([m.longitude,m.latitude]);let c=clusters.find(c=>c.items.some(v=>Math.hypot(v.x-x,v.y-y)<42));if(!c){c={items:[]};clusters.push(c);}c.items.push({m,x,y});});
    svg.innerHTML=`<defs><clipPath id="cb-map-clip"><rect width="${W}" height="${H}"/></clipPath></defs><g clip-path="url(#cb-map-clip)"><path class="cb-land" d="${paths}"/></g>`+clusters.map((c,i)=>{
      const x=c.items.reduce((a,p)=>a+p.x,0)/c.items.length,y=c.items.reduce((a,p)=>a+p.y,0)/c.items.length,group=c.items.length>1,m=c.items[0].m,n=visible.filter(w=>w.viewing_museum_id===m.museum_id).length;
      const label=group?'':m.city,name=group?c.items.map(p=>p.m.label_zh).join('、')+'，点击放大':m.label_zh+'，'+n+'组作品';
      const right=x<W*.65,ox=right?19:-19,oy=group?-20:-16;
      return `<g class="cb-marker" tabindex="0" role="button" data-cluster="${i}" ${group?'':`data-museum="${m.museum_id}"`} aria-label="${esc(name)}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)})"><title>${esc(name)}</title><circle r="22" fill="transparent"/><circle class="cb-dot" r="${group?17:13}"/><text class="cb-number" y="4">${group?c.items.length+'馆':n}</text><text class="cb-marker-label" x="${ox}" y="${oy}" text-anchor="${right?'start':'end'}">${esc(label)}</text></g>`;
    }).join('');
    positionLabels(W,H);
    svg.querySelectorAll('[data-cluster]').forEach(el=>{
      const activate=()=>{const c=clusters[Number(el.dataset.cluster)];if(c.items.length===1){choose(c.items[0].m.museum_id);return;}
        const xs=c.items.map(p=>p.m.longitude),ys=c.items.map(p=>p.m.latitude);customBounds=[Math.min(...xs)-.6,Math.max(...xs)+.6,Math.min(...ys)-.6,Math.max(...ys)+.6];draw();svg.querySelector('[data-cluster]')?.focus();};
      el.addEventListener('click',activate);el.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();activate();}});
    });
  }
  function update(){
    visible=filter();
    if(form){
      for(const link of document.querySelectorAll('.cb-museum-buttons a')){
        const u=new URL(link.href);
        const museum=u.searchParams.get('museum');
        const n=visible.filter(w=>w.viewing_museum_id===museum).length;
        link.hidden=!n;
        link.textContent=link.textContent.split(' · ')[0]+' · '+n+'组';
        u.search=location.search;
        u.searchParams.set('museum',museum);
        link.href=u.href;
      }
      const ids=new Set(visible.map(w=>w.id));document.querySelectorAll('[data-record-id]').forEach(el=>el.hidden=!ids.has(el.dataset.recordId));document.getElementById('cb-result-count').textContent=`当前${visible.length}组 · ${visible.reduce((sum,w)=>sum+w.object_count,0)}件 / 全部${records.length}组`;document.getElementById('cb-empty').hidden=visible.length>0;const sorted=[...records];if(controls.sort.value==='date')sorted.sort((a,b)=>a.date_sort-b.date_sort);if(controls.sort.value==='museum')sorted.sort((a,b)=>a.viewing_museum_id.localeCompare(b.viewing_museum_id));const grid=document.querySelector('.cb-catalogue');sorted.forEach(w=>grid.append(document.querySelector(`[data-record-id="${w.id}"]`)));selected=controls.museum.value||'';}draw();selection();}
  const version=new URL(document.currentScript.src).search;
  Promise.all([fetch(root+'data/atlas-index.json'+version).then(r=>{if(!r.ok)throw Error();return r.json();}),fetch(root+'data/museums.json'+version).then(r=>{if(!r.ok)throw Error();return r.json();})]).then(([rs,ms])=>{records=picks?picks.map(id=>rs.find(w=>w.id===id)).filter(Boolean):rs;museums=ms;readState();if(form){form.hidden=false;form.addEventListener('submit',ev=>ev.preventDefault());let timer;controls.search.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(()=>{writeState();update();},220);});fields.filter(k=>k!=='search').forEach(k=>controls[k].addEventListener('change',()=>{writeState();update();}));form.addEventListener('reset',()=>{selected='';setTimeout(()=>{writeState();update();},0);});addEventListener('popstate',()=>{selected='';readState();update();});}update();return fetch('/museum-notes/homer/data/ne_110m_land.geojson').then(r=>{if(!r.ok)throw Error();return r.json();});}).then(data=>{land=data;panel.hidden=false;
  if(picks)document.querySelectorAll('[data-stop]').forEach(link=>{
    link.addEventListener('click',ev=>{
      if(ev.ctrlKey||ev.metaKey||ev.shiftKey)return;
      ev.preventDefault();
      choose(link.dataset.stop);
      document.querySelector('#cb-map-selection a')?.focus();
    });
  });
  document.querySelectorAll('[data-map]').forEach(b=>b.addEventListener('click',()=>{region=b.dataset.map;customBounds=null;document.querySelectorAll('[data-map]').forEach(a=>a.setAttribute('aria-pressed',String(a===b)));draw();}));draw();if(form&&location.hash==='#catalogue')openHash();let resize;addEventListener('resize',()=>{clearTimeout(resize);resize=setTimeout(draw,120);});}).catch(()=>{/* Static museum links and complete catalogue remain available. */});
})();
// Progressive timeline filter; static cards and place links remain usable without JS.
(()=>{const tools=document.getElementById('cb-time-filters');if(!tools)return;tools.hidden=false;const records=[...document.querySelectorAll('[data-time-work]')];const apply=()=>{const faith=new URL(location.href).searchParams.get('faith')||'';let n=0;for(const r of records){r.hidden=!!faith&&r.dataset.faith!==faith;if(!r.hidden)n++;}for(const b of tools.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.time===faith));document.getElementById('cb-time-count').textContent=`当前${n}组作品`;};tools.addEventListener('click',e=>{const b=e.target.closest('[data-time]');if(!b)return;const u=new URL(location.href);if(b.dataset.time)u.searchParams.set('faith',b.dataset.time);else u.searchParams.delete('faith');history.pushState({},'',u);apply();});window.addEventListener('popstate',apply);apply();})();

// Keep horizontal navigation within reach while reading the long century columns.
(()=>{
 const track=document.getElementById('cb-time-track');if(!track)return;
 const nav=document.querySelector('.cb-time-navigation'),prev=document.getElementById('cb-time-prev'),next=document.getElementById('cb-time-next'),period=document.getElementById('cb-time-period');
 const columns=[...track.querySelectorAll('.cb-century')];
 const update=()=>{prev.disabled=track.scrollLeft<=2;next.disabled=track.scrollLeft>=track.scrollWidth-track.clientWidth-2;};
 const move=left=>track.scrollTo({left,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
 prev.addEventListener('click',()=>move(track.scrollLeft-Math.max(245,track.clientWidth*.8)));
 next.addEventListener('click',()=>move(track.scrollLeft+Math.max(245,track.clientWidth*.8)));
 period.addEventListener('change',()=>{
  if(period.value==='')return;
  const column=columns[Number(period.value)];
  move(track.scrollLeft+column.getBoundingClientRect().left-track.getBoundingClientRect().left);
 });
 track.addEventListener('scroll',update,{passive:true});
 new ResizeObserver(update).observe(track);nav.hidden=false;update();
})();
