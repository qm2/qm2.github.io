(() => {
 'use strict';
 document.querySelectorAll('.iv-gallery').forEach(gallery => {
  const slides=[...gallery.querySelectorAll('.iv-slides>.iv-figure')];
  const controls=gallery.querySelector('.iv-gallery-controls'),tabs=gallery.querySelector('.iv-gallery-tabs');
  let index=0,all=false;
  const update=()=>{
   gallery.classList.toggle('is-single',!all);
   slides.forEach((s,i)=>s.hidden=!all&&i!==index);
   [...tabs.children].forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
   gallery.querySelector('.iv-gallery-count').textContent=`${index+1} / ${slides.length}`;
   gallery.querySelector('[data-prev]').disabled=all||index===0;
   gallery.querySelector('[data-next]').disabled=all||index===slides.length-1;
   const b=gallery.querySelector('[data-all]');b.setAttribute('aria-expanded',String(all));b.textContent=all?'收起为单张':'展开全部照片';
  };
  slides.forEach((slide,i)=>{
   const b=document.createElement('button');b.type='button';b.textContent=slide.dataset.view;b.setAttribute('aria-controls',slide.id);
   b.addEventListener('click',()=>{index=i;all=false;update();});tabs.append(b);
  });
  gallery.querySelector('[data-prev]').addEventListener('click',()=>{index=Math.max(0,index-1);update();});
  gallery.querySelector('[data-next]').addEventListener('click',()=>{index=Math.min(slides.length-1,index+1);update();});
  gallery.querySelector('[data-all]').addEventListener('click',()=>{all=!all;update();});
  gallery.revealPhoto=id=>{const i=slides.findIndex(s=>s.id===id);if(i>=0){index=i;all=false;update();}};
  if(slides.length>1){controls.hidden=false;tabs.hidden=false;}update();
 });
 // Keep native disclosure and keyboard behaviour. The shared grid can then
 // place each open reading below its row, even when the column count changes.
 const entries=document.querySelectorAll('.iv-entry');
 entries.forEach(card=>{
  const panel=card.querySelector('.iv-panel'),summary=card.querySelector('summary'),close=panel.querySelector('[data-fold]');
  card.classList.add('iv-enhanced');
  card.after(panel);panel.hidden=!card.open;close.hidden=false;
  const mark=()=>history.replaceState(history.state,'',location.pathname+location.search+(card.open?'#'+card.id:''));
  card.addEventListener('toggle',()=>{
   panel.hidden=!card.open;
   if(!card.open&&location.hash==='#'+card.id)mark();
  });
  summary.addEventListener('click',()=>{
   requestAnimationFrame(()=>{
    if(!card.open)return;
    panel.hidden=false;mark();
    // A second open work on this row may be far below the first reading.
    if(panel.getBoundingClientRect().top-card.getBoundingClientRect().bottom>innerHeight*.5)panel.scrollIntoView({block:'start',behavior:'instant'});
   });
  });
  close.addEventListener('click',()=>{
   card.open=false;panel.hidden=true;summary.focus({preventScroll:true});
   if(summary.getBoundingClientRect().top<0)card.scrollIntoView({block:'start',behavior:'instant'});
  });
 });
 const reveal=()=>{
  let id;try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}
  const target=document.getElementById(id);if(!target)return;
  target.closest('.iv-gallery')?.revealPhoto?.(id);
  if(target.matches('.iv-entry'))document.getElementById('panel-'+id).hidden=false;
  for(let p=target;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;
  requestAnimationFrame(()=>target.scrollIntoView({block:'start',behavior:'instant'}));
 };
 window.addEventListener('hashchange',reveal);
 document.addEventListener('click',event=>{
  const a=event.target.closest('a[href^="#"]');
  if(a&&a.hash===location.hash){event.preventDefault();reveal();}
 });
 if(location.hash)reveal();
})();
