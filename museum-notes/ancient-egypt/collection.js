(() => {
  const get = id => document.getElementById(id);
  const controls = get('browse'), grid = document.querySelector('.nile-works');
  const tabs = [...controls.querySelectorAll('.nile-tabs button, .nile-years button')];
  const cards = [...grid.querySelectorAll('.eg-object')];
  const search = get('find'), museum = get('place');
  const historyText = controls.querySelector('.nile-history');
  let active, full;
  function display() {
    const historical = !!active.dataset.about && !active.dataset.full;
    const all = active.dataset.full || '';
    const featured = active.dataset.picks;
    const list = (full || !featured ? all : featured).split(' ').filter(Boolean);
    const words = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    const visible = new Set(list);
    for (const item of cards) {
      const d = item.dataset;
      item.hidden = !visible.has(item.id) || (museum.value && d.museum !== museum.value)
          || !words.every(word => d.search.toLowerCase().includes(word));
      if (!item.hidden) count++;
    }
    for (const id of list) grid.append(get(id));
    tabs.forEach(b => b.setAttribute('aria-pressed', b===active));
    get('chosen').hidden = !featured;
    get('entire').hidden = !featured;
    get('chosen').textContent = active.id==='highlights' ? '精选' : '门类精选';
    get('entire').textContent = active.id==='highlights' ? '全部作品' : '本类全部';
    get('chosen').setAttribute('aria-pressed', !full);
    get('entire').setAttribute('aria-pressed', full);
    const period = active.querySelector('strong');
    const title = period ? period.textContent : '';
    get('tally').textContent = historical ? title + ' · 历史背景' : title + '　' + count + ' 件（组）';
    historyText.textContent = active.dataset.about || '选择一个时期，沿着年代看作品。';
    get('no-work').hidden = count!==0 || historical;
    if (historical) historyText.textContent += ' 图录中最早的作品始于古王国。';
  }
  function save(replace=false) {
    const url = new URL(location.href);
    url.hash = active.id;
    url.search = '';
    if (active.dataset.picks && full) url.searchParams.set('view','all');
    if (museum.value) url.searchParams.set('museum',museum.value);
    if (search.value) url.searchParams.set('q',search.value);
    history[replace?'replaceState':'pushState'](null,'',url);
  }
  function select(tab, all=false) {
    active=tab;
    full=all || !tab.dataset.picks;
    museum.value=search.value='';
    display();
    save();
  }
  const atlas=get('map'), sites=get('river-select');
  const view=get('river-view'), zoom=get('river-zoom');
  function centerSite() {
    if (!view.classList.contains('zoomed') || !atlas.open) return;
    const label=atlas.querySelector('[aria-current="location"] text');
    if (!label) return;
    const frame=view.getBoundingClientRect(), box=label.getBoundingClientRect();
    // Keep the name and the river in view when the current site changes.
    const left=label.getAttribute('text-anchor')==='end';
    view.scrollLeft+=left ? box.left-frame.left-16 : box.right-frame.right+16;
    view.scrollTop+=box.top-frame.top+(box.height-view.clientHeight)/2;
  }
  zoom.onclick=()=>{
    const enlarged=view.classList.toggle('zoomed');
    zoom.setAttribute('aria-pressed',String(enlarged));
    zoom.textContent=enlarged ? '还原地图 −' : '放大地图 ＋';
    if (enlarged) centerSite();
    else view.scrollTo(0,0);
  };
  const sitePanels=[...atlas.querySelectorAll('.river-reading section')];
  const pins=[...atlas.querySelectorAll('.river-points a')];
  function showSite(key) {
    const selected=get(key);
    for (const pane of sitePanels) pane.hidden=pane!==selected;
    for (const pin of pins) {
      if (pin.getAttribute('href')==='#'+key) pin.setAttribute('aria-current','location');
      else pin.removeAttribute('aria-current');
    }
    sites.value=key;
    centerSite();
    atlas.querySelector('.river-reading').scrollTop=0;
    for (const link of selected.querySelectorAll('.river-links a')) {
      if (link.querySelector('img')) continue;
      const cover=get(link.hash.slice(1)).querySelector('.eg-cover img').cloneNode();
      cover.alt='';
      cover.onerror=()=>{ cover.style.visibility='hidden'; };
      cover.sizes='56px';
      cover.loading='lazy';
      link.prepend(cover);
    }
  }
  sites.onchange=()=>{ location.hash=sites.value; };
  showSite('site-saqqara');
  function restore() {
    const id=location.hash.slice(1), p=new URLSearchParams(location.search);
    if (id==='map' || sitePanels.some(s=>s.id===id)) {
      if (id!=='map') showSite(id);
      atlas.open=true;
      if (id!=='map' && window.matchMedia('(min-width:851px)').matches) {
        requestAnimationFrame(()=>atlas.scrollIntoView({block:'start',behavior:'instant'}));
      }
      if (active) return;
    }
    if ((id==='browse'||id==='top') && active) return;
    active = tabs.find(b=>b.id===id) || get('highlights');
    // A link to a reading or diagram must also reveal its catalogue entry.
    const card=get(id)?.closest('.eg-object');
    if (card) {
      if (!active.dataset.picks.split(' ').includes(card.id)) active=get('all');
      museum.value=search.value='';
    } else {
      museum.value=p.get('museum')||'';
      search.value=p.get('q')||'';
    }
    full=!active.dataset.picks || p.get('view')==='all';
    if(id==='names') get('names').open=true;
    if(active.dataset.about || id==='timeline') get('timeline').open=true;
    display();
  }
  for(const b of tabs) b.onclick=()=>select(b);
  get('chosen').onclick=()=>select(active);
  get('entire').onclick=()=>select(active,true);
  get('reset-search').onclick=()=>select(get('all'));
  function filter() {
    active=get('all');
    full=true;
    display();
    save(true);
  }
  search.oninput=museum.onchange=filter;
  const term=get('term');
  term.oninput=()=>{
    const query=term.value.trim().toLowerCase();
    let total=0;
    for (const section of get('names').querySelectorAll('section')) {
      let matches=0;
      for (const item of section.querySelectorAll('dl > div')) {
        item.hidden=!item.textContent.toLowerCase().includes(query);
        if (!item.hidden) matches++;
      }
      section.hidden=!matches;
      total+=matches;
    }
    get('term-result').textContent=query ? (total ? total+' 条' : '没有找到。可在下方搜索作品。') : '';
  };
  controls.hidden=false;
  restore();
  window.addEventListener('popstate',restore);
  window.addEventListener('hashchange',restore);
})();
