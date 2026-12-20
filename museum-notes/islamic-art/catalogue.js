(() => {
  const $=s=>document.getElementById(s), root=$('works'), grid=$('collection');
  const entries=[...root.querySelectorAll('article')];
  const choices=[...$('picks').querySelectorAll('[data-pick]')];
  const groups=new Map(choices.map(link=>[link.dataset.pick, {
    link, name:link.querySelector('span').textContent,
    works:link.dataset.ids.split(' ').map(id=>$('work-'+id))
  }]));
  let layout='';
  const fields=[...$('filters').querySelectorAll('fieldset button')];
  const view=$('viewer'), stage=$('stage'), large=$('large');
  const clean=s=>s.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f\s·.,，、。ʾ’'《》-]/g,'');
  for(const a of entries) {
    const fields=[...a.querySelectorAll('.facts,.name,.credit,dl,.body p,.body h3')];
    a.searchText=clean(fields.map(n=>n.textContent).join(' '))+' '+clean(a.dataset.aliases||'');
  }
  const initial=()=>({all:false,pick:'mixed',source:'',category:'',text:'',panel:false});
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
    $('picks').hidden=all;
    const group=groups.get(state.pick);
    for(const link of choices) {
      if(link===group.link)link.setAttribute('aria-current','page');
      else link.removeAttribute('aria-current');
    }
    const mode=all?'all':state.pick;
    if(layout!==mode){
      // Keep one live article per work, including its details, photos and stable ID.
      const order=all?entries:group.works;
      const fragment=document.createDocumentFragment();
      for(const item of order)fragment.append(item);
      root.prepend(fragment);
      layout=mode;
    }
    let count=0;
    root.classList.toggle('full',all);
    for(const a of entries){
      a.hidden=(!all&&!group.works.includes(a))||(!!source&&a.dataset.s!==source)||(!!category&&a.dataset.c!==category)||!a.searchText.includes(clean(text));
      if(!a.hidden) count++;
    }
    $('status').textContent=(all?(source||category||text?'筛选结果':'全部图录'):group.name)+' · '+count+(all?' 条记录':' 件精选');
    $('empty').hidden=!!count;
    const pickCategory=group.works[0].dataset.c;
    const total=entries.filter(a=>a.dataset.c===pickCategory).length;
    $('switch').textContent=all?'返回个人精选 ↑':state.pick==='mixed'?
      '查看全部 '+entries.length+' 条记录 ↑':'查看本类全部 '+total+' 条记录 ↑';
  }
  function save(push=false,anchor=''){
    const url=new URL(location.href);
    url.hash=anchor;
    url.search='';
    if(state.all)url.searchParams.set('view','all');
    if(state.pick!=='mixed')url.searchParams.set('pick',state.pick);
    for(const k of ['source','category','text'])if(state[k])url.searchParams.set(k,state[k]);
    if(location.protocol==='file:'){
      const safeURL=new URL(location.href);safeURL.hash=anchor;
      history[push?'pushState':'replaceState']({...state},'',safeURL);return
    }
    history[push?'pushState':'replaceState']({...state},'',url);
  }
  function choose(all,pick=state.pick,category='') {
    state={...initial(),all,pick,category,panel:!!category};
    for(const a of entries)a.querySelector('details').open=false;
    render();save(true);grid.scrollIntoView();
  }
  $('pick').onclick=()=>choose(false);
  $('all').onclick=()=>choose(true);
  choices.forEach(link=>link.onclick=e=>{
    if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    e.preventDefault();
    choose(false,link.dataset.pick);
  });
  $('switch').onclick=()=>{
    const category=!state.all&&state.pick!=='mixed'?groups.get(state.pick).works[0].dataset.c:'';
    choose(!state.all,state.pick,category);
  };
  $('options').onclick=()=>{state.panel=!state.panel;render()};
  $('reset').onclick=()=>{state={...initial(),pick:state.pick,all:true,panel:true};render();save(true)};
  fields.forEach(b=>b.onclick=()=>{
    const k=b.dataset.key;
    state[k]=state[k]===b.value?'':b.value;
    state.all=true;render();save(true);
  });
  $('query').oninput=e=>{state.text=e.target.value;state.all=true;render();save()};
  function restore() {
    const pars=new URLSearchParams(location.search);
    state=initial();
    if(groups.has(pars.get('pick')))state.pick=pars.get('pick');
    for(const k of ['category','source'])if(fields.some(b=>b.dataset.key===k&&b.value===pars.get(k)))state[k]=pars.get(k);
    state.text=pars.get('text')||'';
    state.panel=!!(state.category||state.source||state.text||history.state?.panel);
    state.all=pars.get('view')==='all'||!!(state.category||state.source||state.text);
    if(history.state && location.protocol==='file:')state={...history.state};
    render();
    const id=location.hash.slice(1);
    if(!id)return;
    if(id==='about'||id==='collectors')$(id).open=true;
    const a=$(id);
    if(!a||!a.matches('article'))return;
    if(a.hidden){
      state={...initial(),pick:state.pick,all:true};
      render();
    }
    a.querySelector('details').open=true;
    requestAnimationFrame(()=>a.scrollIntoView({block:'start'}));
  }
  window.addEventListener('popstate',restore);
  window.addEventListener('hashchange',restore);
  $('close-history').onclick=()=>{
    const panel=$('collectors');
    panel.open=false;
    panel.querySelector('summary').focus({preventScroll:true});
    panel.scrollIntoView({block:'start'});
  };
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
      if(target.hidden)state={...initial(),pick:state.pick,all:true};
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
