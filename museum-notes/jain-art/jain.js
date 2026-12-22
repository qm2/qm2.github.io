(()=>{
'use strict';
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const grid=$('.object-grid'), cards=$$('.object-card'), buttons=$$('[data-tab]'), venue=$('#venue'), sort=$('#sort'), search=$('#search');
const controls=$('.controls'), heading=$('#heading'), result=$('#result');
const byId=new Map(cards.map(c=>[c.id,c]));
const terms=new Map(cards.map(c=>[c,c.textContent.toLowerCase()]));
const pairNames=['蛇冠下的祖师与龙王','银眼与空影','大雄的一生，祖师的世次','白石与柚木，五百年之间'];
const pairs=pairNames.map((name,i)=>{
 const label=document.createElement('div'), number=document.createElement('span');
 number.textContent=['I','II','III','IV'][i];number.setAttribute('aria-hidden','true');
 label.className='pair-title';label.append(number,name);
 return label;
});
let tab='pick', visible=[];
const initial=t=>{tab=t;venue.value='';search.value='';sort.value='curated';};
function render(){
 const needle=search.value.trim().toLowerCase().split(/\s+/);
 const ordered=cards.slice();
 const curated=tab==='pick';
 grid.classList.toggle('curated',curated);
 pairs.forEach(el=>el.remove());
 $('.filter-fields').hidden=curated;
 $('.results-line').hidden=curated;
 if(sort.value==='time')ordered.sort((a,b)=>a.dataset.century-b.dataset.century);
 if(sort.value==='place')ordered.sort((a,b)=>a.dataset.city.localeCompare(b.dataset.city)||a.dataset.century-b.dataset.century);
 if(tab==='all'&&sort.value==='curated')ordered.sort((a,b)=>'石金画建'.indexOf(a.dataset.kind)-'石金画建'.indexOf(b.dataset.kind)||a.dataset.century-b.dataset.century);
 if(tab.length===1&&sort.value==='curated')ordered.sort((a,b)=>a.dataset.century-b.dataset.century);
 if(ordered.some((c,i)=>c!==grid.children[i]))grid.append(...ordered);
 visible=ordered.filter(c=>{
  c.hidden=!((tab==='all'||(tab==='pick'&&+c.dataset.pick)||c.dataset.kind===tab)&&(!venue.value||venue.value===c.dataset.city)&&needle.every(t=>terms.get(c).includes(t)));
  return !c.hidden;
 });
 buttons.forEach(b=>b.setAttribute('aria-pressed',b.dataset.tab===tab));
 $$('[data-venue]').forEach(a=>a.classList.toggle('selected',a.dataset.venue===venue.value));
 if(curated)pairs.forEach((el,i)=>visible[2*i]?.before(el));
 heading.textContent=curated?'作品精选':tab==='all'?'全部图录':buttons.find(b=>b.dataset.tab===tab).firstChild.textContent.trim();
 result.textContent=(venue.value?venue.selectedOptions[0].text.split(' · ')[0]+'　·　':'')+visible.length+' 组　/　全辑 '+cards.length+' 组';
 $('#empty').hidden=visible.length>0;
 visible.forEach((c,i)=>{
  c.querySelector('.permalink').textContent=String(i+1).padStart(2,'0');
  const nav=c.querySelector('.adjacent');nav.hidden=false;nav.replaceChildren();
  for(const [v,t] of [[visible[i-1],'← 上一组'],[null,'收起资料'],[visible[i+1],'下一组 →']]){
   const a=document.createElement(v||t==='收起资料'?'a':'span');
   if(v){a.href='#'+v.id;a.textContent=t;a.setAttribute('aria-label',t+v.querySelector('h3').textContent);a.dataset.goto='';}
   else if(t==='收起资料'){a.href='#'+c.id;a.dataset.fold='';a.textContent=t}
   nav.append(a);
  }
 });
}
function state(){return {tab,venue:venue.value,sort:sort.value,q:search.value,open:cards.filter(c=>c.querySelector('details').open).map(c=>c.id),y:scrollY}}
function save(){history.replaceState(state(),'')}
function jump(el){if(!el)return;el.scrollIntoView({block:'start'});el.tabIndex=-1;el.focus({preventScroll:true});}
function go(key,fromHistory=false){
 if(key==='pasadena')key='dharanendra';
 const c=byId.get(key);
 if(c){
  if(c.hidden){initial('all');render()}
  c.querySelector('details').open=true;jump(c);
 }else if(key==='collection'||key==='all'||key.startsWith('museum-')&&key!=='museum-map'){
  initial(key==='collection'?'pick':'all');
  if(key.startsWith('museum-'))venue.value=key.slice(7);
  render();jump($('#collection'));
 }else if(document.getElementById(key)){
  const target=document.getElementById(key);
  if(target.matches('details'))target.open=true;
  jump(target);
 }
 if(!fromHistory)save();
}
function enter(key){
 const before=state();save();
 if(location.hash!=='#'+key)history.pushState(before,'','#'+key);
 go(key);
}
function revise(){
 render();const key=tab==='pick'?'collection':tab==='all'&&venue.value?'museum-'+venue.value:'all';
 history.replaceState(state(),'','#'+key);
}
buttons.forEach(b=>b.onclick=()=>{tab=b.dataset.tab;if(tab==='pick')initial(tab);revise()});
venue.onchange=()=>{if(tab==='pick'&&venue.value)tab='all';revise()};
sort.onchange=revise;
search.oninput=()=>{if(tab==='pick'&&search.value)tab='all';revise()};
$('#reset').onclick=$('#show-all').onclick=()=>{initial('all');revise()};
const dialog=$('#viewer'), big=$('#large'), stage=$('#stage');
let sequence=[],at=0;
function zoom(active){stage.classList.toggle('zoom',active);$('#zoom').textContent=active?'适应窗口 −':'放大细看 ＋';stage.scrollLeft=active?(stage.scrollWidth-stage.clientWidth)/2:0;stage.scrollTop=active?(stage.scrollHeight-stage.clientHeight)/2:0;}
function display(i){
 at=(i+sequence.length)%sequence.length;
 const a=sequence[at];big.src=a.href;big.alt=a.dataset.caption;$('#full').href=a.href;$('#cap').textContent=a.dataset.caption;zoom(false);
 $('#prev').hidden=$('#next').hidden=sequence.length===1;
}
function gallery(a){
 if(!dialog.showModal)return;
 const group=a.closest('.object-card,.pair,.hero-image');
 sequence=group?[...group.querySelectorAll('.photo-link')]:[a];
 dialog.showModal();display(sequence.indexOf(a));
}
$('#close').onclick=()=>dialog.close();$('#zoom').onclick=big.onclick=()=>zoom(!stage.classList.contains('zoom'));
$('#prev').onclick=()=>display(at-1);$('#next').onclick=()=>display(at+1);
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
dialog.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();display(at+(e.key==='ArrowRight'?1:-1))}});
document.addEventListener('click',e=>{
 const a=e.target.closest('a');
 if(!a||e.defaultPrevented||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button)return;
 if(a.matches('.photo-link')&&dialog.showModal){e.preventDefault();gallery(a);return}
 if(a.hasAttribute('data-fold')){e.preventDefault();const d=a.closest('details');d.open=false;jump(d.closest('article'));save();return}
 const hash=a.getAttribute('href')||'';
 if(!hash.startsWith('#'))return;
 e.preventDefault();enter(a.hasAttribute('data-venue')?'museum-'+a.dataset.venue:hash.slice(1));
});
if('scrollRestoration' in history)history.scrollRestoration='manual';
function restore(s){
 if(dialog.open)dialog.close();
 if(s&&s.tab){
  tab=s.tab;venue.value=s.venue;sort.value=s.sort;search.value=s.q;
  cards.forEach(c=>c.querySelector('details').open=s.open.includes(c.id));render();
  scrollTo(0,s.y);
 }else{render();go(decodeURIComponent(location.hash.slice(1)),true)}
}
window.addEventListener('popstate',e=>restore(e.state));
controls.hidden=false;render();
const hash=decodeURIComponent(location.hash.slice(1));
if(history.state?.tab)restore(history.state);else if(hash)go(hash,true);
save();
})();
