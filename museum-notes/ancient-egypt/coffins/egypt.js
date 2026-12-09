(() => {
 'use strict';
 const $ = q => document.querySelector(q);
 const objects = [...document.querySelectorAll('.eg-object')];
 const form = $('.eg-filters');
 const ribbon=$('.eg-ribbon');
 let filtering = false;
 const state = () => ({q:$('#eg-search').value.trim(),museum:$('#eg-museum').value,period:$('#eg-period').value,type:$('#eg-type').value});
 function apply(push=false) {
  if (!form) return;
  const s=state(),terms=s.q.toLocaleLowerCase().split(/\s+/).filter(Boolean);let total=0;const visible=new Set();
  objects.forEach(el=>{const show=terms.every(t=>el.dataset.search.toLocaleLowerCase().includes(t)) && ['museum','period','type'].every(k=>s[k]==='all'||el.dataset[k]===s[k]);el.hidden=!show;if(show){total++;visible.add(el.id);}});
  document.querySelectorAll('.eg-time-card').forEach(el=>el.hidden=!visible.has(el.dataset.work));
  document.querySelectorAll('a[data-museum]').forEach(el=>el.setAttribute('aria-current',String(el.dataset.museum===s.museum)));
  $('#eg-count').textContent=`${total} / ${objects.length} 条作品与组合记录`;
  $('#eg-empty').hidden=total!==0;
  if(push){const u=new URL(location.href);u.search='';Object.entries(s).forEach(([k,v])=>{if(v&&v!=='all')u.searchParams.set(k,v);});history.pushState(null,'',u);}
  updateButtons();
 }
 function restore() {
  if(!form)return;const params=new URLSearchParams(location.search);
  ['q','museum','period','type'].forEach(k=>{const el=$(k==='q'?'#eg-search':'#eg-'+k),v=params.get(k)|| (k==='q'?'':'all');el.value=v;if(k!=='q'&&!el.value)el.value='all';});apply();
 }
 function revealHash(){
  let id;try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}
  const el=document.getElementById(id);if(!el)return;
  if(el.classList.contains('eg-object')&&el.hidden){form.reset();apply();}
  if(el.classList.contains('eg-glossary')&&el.hidden){$('#eg-guide-search').value='';searchGuide();}
  if(el.classList.contains('eg-knowledge')&&el.hidden){document.querySelectorAll('[data-knowledge-search]').forEach(input=>{input.value='';input.dispatchEvent(new Event('input'));});}
  for(let n=el;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;
  requestAnimationFrame(()=>el.scrollIntoView({block:'start',behavior:'instant'}));
 }
 if(form){
  form.addEventListener('submit',e=>e.preventDefault());
  form.addEventListener('change',()=>apply(true));
  let timer;$('#eg-search').addEventListener('input',()=>{clearTimeout(timer);apply();timer=setTimeout(()=>apply(true),250);});
  form.addEventListener('reset',()=>setTimeout(()=>apply(true),0));
  document.querySelectorAll('a[data-museum]').forEach(a=>a.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();form.reset();$('#eg-museum').value=a.dataset.museum;apply(true);$('#catalogue').scrollIntoView({block:'start',behavior:'instant'});$('#eg-museum').focus({preventScroll:true});}));
  restore();
 }
 function updateButtons(){if(!ribbon)return;$('#eg-prev').disabled=ribbon.scrollLeft<2;$('#eg-next').disabled=ribbon.scrollLeft>=ribbon.scrollWidth-ribbon.clientWidth-2;}
 if(ribbon){const step=d=>{ribbon.scrollBy({left:d*Math.min(440,Math.max(220,ribbon.clientWidth*.72)),behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});};$('#eg-prev').addEventListener('click',()=>step(-1));$('#eg-next').addEventListener('click',()=>step(1));ribbon.addEventListener('scroll',updateButtons,{passive:true});window.addEventListener('resize',updateButtons);updateButtons();}
 const guide=$('#eg-guide-search'),entries=[...document.querySelectorAll('.eg-glossary')];
 function searchGuide(){if(!guide)return;const t=guide.value.trim().toLocaleLowerCase();let n=0;entries.forEach(el=>{el.hidden=!el.dataset.search.toLocaleLowerCase().includes(t);if(!el.hidden)n++;});$('#eg-guide-count').textContent=`${n} / ${entries.length} 个图像与概念`;}
 if(guide){guide.addEventListener('input',searchGuide);searchGuide();}
 document.querySelectorAll('details').forEach(d=>d.addEventListener('toggle',()=>{const icon=d.querySelector(':scope > summary > .eg-toggle');if(icon)icon.textContent=d.open?'−':'＋';}));
 document.querySelectorAll('.eg-learning-nav a').forEach(a=>{if(a.pathname===location.pathname)a.setAttribute('aria-current','page');});
 document.querySelectorAll('[data-knowledge-search]').forEach(input=>{
  const scope=input.closest('section')||document.querySelector('main');
  const records=[...scope.querySelectorAll('.eg-knowledge')],count=input.parentElement.nextElementSibling;
  input.addEventListener('input',()=>{const terms=input.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);let total=0;records.forEach(el=>{el.hidden=!terms.every(t=>el.dataset.search.toLocaleLowerCase().includes(t));if(!el.hidden)total++;});count.textContent=terms.length?`${total} / ${records.length} 条相关内容`:'';});
 });
 document.querySelectorAll('.eg-sensitive').forEach(el=>el.addEventListener('toggle',()=>{if(el.open)el.querySelectorAll('img').forEach(im=>im.loading='eager');}));
 // Plain object links navigate normally; only an actual local fragment reveals a detail.
 window.addEventListener('hashchange',revealHash);window.addEventListener('popstate',()=>{restore();revealHash();});
 document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',()=>setTimeout(revealHash,0)));
 revealHash();
})();
