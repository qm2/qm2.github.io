(() => {
  const $=s=>document.getElementById(s), root=$('works'), grid=$('collection');
  const entries=[...root.querySelectorAll('article')];
  const fields=[...$('filters').querySelectorAll('fieldset button')];
  const view=$('viewer'), stage=$('stage'), large=$('large');
  const clean=s=>s.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f\s·.,，、。ʾ’'《》-]/g,'');
  for(const a of entries) {
    const fields=[...a.querySelectorAll('.facts,.name,.credit,dl,.body p,.body h3')];
    a.searchText=clean(fields.map(n=>n.textContent).join(' '))+' '+clean(a.dataset.aliases||'');
  }
  const initial=()=>({all:false,source:'',category:'',text:'',panel:false});
  let state=initial(), photos=[], index=0;
  document.body.classList.add('ready');
  function render() {
    const {all,source,category,text,panel}=state;
    $('filters').hidden=!panel;
    $('options').setAttribute('aria-expanded',panel);
    $('options').querySelector('b').textContent=panel?'−':'＋';
    $('all').setAttribute('aria-pressed',all);
    $('pick').setAttribute('aria-pressed',!all);
    fields.forEach(b=>b.setAttribute('aria-pressed',b.value===state[b.dataset.key]));
    if($('query').value!==text) $('query').value=text;
    let count=0;
    root.classList.toggle('full',all);
    for(const a of entries){
      a.hidden=(!all&&a.dataset.p!=='1')||(!!source&&a.dataset.s!==source)||(!!category&&a.dataset.c!==category)||!a.searchText.includes(clean(text));
      if(!a.hidden) count++;
    }
    $('status').textContent=(all?(source||category||text?'筛选结果':'全部图录'):'休斯顿美术馆')+' · '+count+' 条记录';
    $('empty').hidden=!!count;
    $('switch').textContent=all?'返回个人精选 ↑':'查看全部 '+entries.length+' 条记录 ↑';
  }
  function save(push=false,anchor=''){
    const url=new URL(location.href);
    url.hash=anchor;
    url.search='';
    if(state.all)url.searchParams.set('view','all');
    for(const k of ['source','category','text'])if(state[k])url.searchParams.set(k,state[k]);
    if(location.protocol==='file:'){
      const safeURL=new URL(location.href);safeURL.hash=anchor;
      history[push?'pushState':'replaceState']({...state},'',safeURL);return
    }
    history[push?'pushState':'replaceState']({...state},'',url);
  }
  function choose(all) {
    state={...initial(),all};
    for(const a of entries)a.querySelector('details').open=false;
    render();save(true);grid.scrollIntoView();
  }
  $('pick').onclick=()=>choose(false);
  $('all').onclick=()=>choose(true);
  $('switch').onclick=()=>choose(!state.all);
  $('options').onclick=()=>{state.panel=!state.panel;render()};
  $('reset').onclick=()=>{state={...initial(),all:true,panel:true};render();save(true)};
  fields.forEach(b=>b.onclick=()=>{
    const k=b.dataset.key;
    state[k]=state[k]===b.value?'':b.value;
    state.all=true;render();save(true);
  });
  $('query').oninput=e=>{state.text=e.target.value;state.all=true;render();save()};
  function restore() {
    const pars=new URLSearchParams(location.search);
    state=initial();
    for(const k of ['category','source'])if(fields.some(b=>b.dataset.key===k&&b.value===pars.get(k)))state[k]=pars.get(k);
    state.text=pars.get('text')||'';
    state.panel=!!(state.category||state.source||state.text||history.state?.panel);
    state.all=pars.get('view')==='all'||!!(state.category||state.source||state.text);
    if(history.state && location.protocol==='file:')state={...history.state};
    render();
    const id=location.hash.slice(1);
    if(!id)return;
    if(id==='about')$(id).open=true;
    const a=$(id);
    if(!a||!a.matches('article'))return;
    if(a.hidden){
      state={...initial(),all:true};
      render();
    }
    a.querySelector('details').open=true;
    requestAnimationFrame(()=>a.scrollIntoView({block:'start'}));
  }
  window.addEventListener('popstate',restore);
  window.addEventListener('hashchange',restore);
  document.addEventListener('click',e=>{
    if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    const a=e.target.closest('a');
    if(a?.matches('a.photo')){
      e.preventDefault();
      photos=[...a.closest('article').querySelectorAll('a.photo')];
      index=photos.indexOf(a);view.showModal();show();return;
    }
    if(a?.hash.startsWith('#work-')){
      e.preventDefault();
      const target=$(a.hash.slice(1));
      if(target.hidden)state={...initial(),all:true};
      save(true,target.id);restore();
      target.querySelector('summary').focus({preventScroll:true});
    }
    if(e.target.closest('.fold')){
      const section=e.target.closest('article');
      section.querySelector('details').open=false;
      section.querySelector('summary').focus({preventScroll:true});
      section.scrollIntoView({block:'center'});
    }
  });
  function show(){
    const a=photos[index];
    stage.classList.remove('big');large.style.width='';$('zoom').textContent='放大 ＋';
    $('direct').href=large.src=a.href;large.alt=a.dataset.t;
    $('caption').textContent=(index+1)+' / '+photos.length+'　'+large.alt;
    $('prev').disabled=$('next').disabled=photos.length<2;
    stage.scrollTo(0,0);
  }
  function move(delta){index=(index+delta+photos.length)%photos.length;show()}
  function zoom(e){
    const r=large.getBoundingClientRect(),w=large.naturalWidth,h=large.naturalHeight;
    if(!w||!h)return;
    const scale=Math.min(r.width/w,r.height/h);
    const mouse=e&&e.target===large;
    const rx=mouse ? .5+(e.clientX-r.left-r.width/2)/(w*scale):.5;
    const ry=mouse ? .5+(e.clientY-r.top-r.height/2)/(h*scale):.5;
    const z=stage.classList.toggle('big');
    $('zoom').textContent=z?'适应窗口':'放大 ＋';
    large.style.width=z?Math.max(w,stage.clientWidth*1.6)+'px':'';
    if(z)stage.scrollTo(large.width*rx-stage.clientWidth/2,large.height*ry-stage.clientHeight/2);
  }
  $('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);
  $('close').onclick=()=>view.close();
  $('zoom').onclick=zoom;stage.onclick=zoom;
  view.addEventListener('keydown',e=>{
    if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
    e.preventDefault();move(e.key==='ArrowLeft'?-1:1);
  });
  view.addEventListener('close',()=>{large.removeAttribute('src');large.style.width=''});
  
  restore();
})();
