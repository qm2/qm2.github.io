(() => {
  'use strict';
  const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)];
  const openHash = () => {
    const el = document.getElementById(location.hash.slice(1));
    if (!el) return;
    for (let p = el; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
  };
  const data = $('#eb-data');
  if (!data) {
    openHash();
    window.addEventListener('hashchange', openHash);
    return;
  }
  // Reuse the very same viewport for a card, the map and the shared photo viewer.
  const frames = new Map($$('.eb-frame').map(el => [el.dataset.focus, el]));
  const large = $('#large-photo');
  if (large && frames.size) {
    new MutationObserver(() => {
      const frame = frames.get(new URL(large.src).hash.slice(1));
      $('#photo-stage .eb-frame')?.remove();
      large.hidden = !!frame;
      if (frame) large.after(frame.cloneNode(true));
    }).observe(large, {attributes:true, attributeFilter:['src']});
  }
  const {works, map} = JSON.parse(data.textContent), by = Object.fromEntries(works.map(w => [w.id, w]));
  const places = Object.fromEntries(map.places.map(p => [p.id, p]));
  const museums = Object.fromEntries(map.museums.map(m => [m.id, m]));
  const periods = Object.fromEntries(map.periods.map(p => [p.id, p.range]));
  let layer = 'ancient', selected = 'bharhut';
  const matchesPlace = (w, p) => w.place === p || places[w.place]?.parent === p;
  const matchesDate = (w, value) => value === 'all' || (value === 'unknown' ? !w.date_range : w.date_range && w.date_range[0] <= periods[value][1] && w.date_range[1] >= periods[value][0]);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const writeHash = id => history.replaceState({...history.state, view:$('#collection').dataset.view, layer, selected}, '', '#' + id);
  const render = () => {
    const p = layer === 'ancient' ? places[selected] : museums[selected];
    const title = p?.name_zh || '私人收藏／地点未详';
    const description = layer === 'ancient' ? p.description : selected === 'unlocated' ? '这些作品的现场展出地点尚未确认；已知的私人收藏名称见各件说明。' : '城市级参考位置。私人收藏与馆藏的关系见各件说明；这里不表示作品的古代产地。';
    const ws = works.filter(w => (layer === 'ancient' ? matchesPlace(w, selected) : (w.museum_map || 'unlocated') === selected) && matchesDate(w, $('#eb-period').value) && (!$('#eb-featured').checked || w.units.length || w.study));
    $('#eb-map-result').innerHTML = `<h3>${esc(title)}<small>${esc(p?.name_en || p?.city || '')}</small></h3><p>${esc(description)}</p><p class="eb-note">${ws.length} 条作品记录</p>` + (ws.length ? ws.map(w => `<a class="eb-mini" href="#${w.id}"><img src="${esc(w.thumbnail)}" alt="${esc(w.title)}" loading="lazy" width="95" height="105"><span>${esc(w.title)}<small>${esc(w.date)}<br>${esc(w.collection_display)}<br>${esc(w.place_relation)}</small></span></a>`).join('') : '<p>这个年代范围内暂无对应作品。可切换“全部年代”继续浏览。</p>');
    $$('#eb-map-result .eb-mini').forEach(link => {
      const frame = frames.get('focus-' + link.hash.slice(1));
      if (frame) link.querySelector('img').replaceWith(frame.cloneNode(true));
    });
    $('#eb-map-result').scrollTop = 0;
    $$('[data-map-layer]').forEach(el => el.hidden = el.dataset.mapLayer !== layer);
    $$('[data-layer]').forEach(el => el.setAttribute('aria-pressed', String(el.dataset.layer === layer)));
    $('.eb-place-buttons').hidden = layer !== 'ancient'; $('.eb-museum-buttons').hidden = layer !== 'modern';
    $$('[data-map-key], [data-select-place], [data-select-museum]').forEach(el => {
      const key = el.dataset.mapKey || el.dataset.selectPlace || el.dataset.selectMuseum;
      el.classList.toggle('is-active', key === selected);
      if (key === selected) el.setAttribute('aria-current', 'true'); else el.removeAttribute('aria-current');
    });
    $$('[data-child-of]').forEach(el => el.classList.toggle('is-revealed', el.dataset.childOf === selected || el.dataset.mapKey === selected || el.dataset.childOf === places[selected]?.parent));
  };
  const select = (key, mode = layer, hash = true) => {
    layer = mode; selected = key; render();
    if (hash) writeHash((layer === 'ancient' ? 'place-' : 'museum-') + selected);
  };
  $$('[data-select-place]').forEach(el => el.addEventListener('click', e => {e.preventDefault();select(el.dataset.selectPlace, 'ancient');}));
  $$('[data-select-museum]').forEach(el => el.addEventListener('click', e => {e.preventDefault();select(el.dataset.selectMuseum, 'modern');}));
  $$('[data-map-key]').forEach(el => el.addEventListener('click', e => {e.preventDefault();select(el.dataset.mapKey);}));
  $$('[data-layer]').forEach(el => el.addEventListener('click', () => select(el.dataset.layer === 'ancient' ? 'bharhut' : 'cma', el.dataset.layer)));
  [$('#eb-period'), $('#eb-featured')].forEach(el => el.addEventListener('change', render));
  const cards = $$('.eb-work');
  const gallery = $('#collection');
  const themes = $$('.eb-theme');
  const fields = ['eb-search', 'eb-region-filter', 'eb-museum-filter', 'eb-date-filter'].map(id => document.getElementById(id));
  const start = ['', 'all', 'all', 'all'];
  const queryValues = () => fields.map(field => field.value);
  const setValues = values => fields.forEach((field, i) => field.value = values[i]);
  const searchable = Object.fromEntries(works.map(w => [w.id,
    [w.title,w.title_original,w.official_title,w.date,w.material,w.accession,w.collection_display,w.place_relation,
     places[w.place]?.name_zh,places[w.place]?.name_en,...(places[w.place]?.aliases_zh || [])].join(' ').toLocaleLowerCase()
  ]));
  const filter = () => {
    const [query, place, museum, date] = queryValues();
    const words = query.trim().toLocaleLowerCase().split(/\s+/);
    let count = 0;
    for (const card of cards) {
      const w = by[card.id];
      card.hidden = !(words.every(t => searchable[w.id].includes(t))
        && (place === 'all' || matchesPlace(w, place))
        && (museum === 'all' || (w.museum_map || 'unlocated') === museum) && matchesDate(w, date));
      if (!card.hidden) count++;
    }
    for (const group of $$('.eb-group, .eb-theme')) group.hidden = !group.querySelector('.eb-work:not([hidden])');
    $('#eb-count').textContent = count + ' / ' + works.length + ' 件作品';
    $('#eb-empty').hidden = count !== 0;
  };
  // Each object occurs once. The overview, group views and searchable directory
  // change the visibility of the same cards, including their open notes.
  const views = new Map();
  for (const theme of themes) {
    views.set(theme.id, theme);
    views.set(theme.id + '-all', theme);
    theme.querySelectorAll('.eb-views a:not(.eb-related)').forEach(a => views.set(a.hash.slice(1), theme));
  }
  function showGallery(view, values = start) {
    const catalogue = view === 'catalogue';
    gallery.dataset.view = view;
    gallery.classList.toggle('is-catalogue', catalogue);
    $('#catalogue').hidden = !catalogue;
    if (catalogue) {
      setValues(values);
      filter();
      return;
    }
    for (const theme of themes) {
      const active = views.get(view) === theme ? view : theme.id;
      const overview = active === theme.id;
      const full = active === theme.id + '-all';
      theme.hidden = false;
      theme.classList.toggle('is-overview', overview);
      theme.classList.toggle('is-all', full);
      theme.querySelectorAll('.eb-views a:not(.eb-related)').forEach(a => {
        if (a.hash === '#' + active) a.setAttribute('aria-current', 'true');
        else a.removeAttribute('aria-current');
      });
      for (const group of theme.querySelectorAll('.eb-group')) {
        group.hidden = !(overview || full || group.querySelector('.eb-subtitle')?.id === active);
        for (const card of group.querySelectorAll('.eb-work')) {
          card.hidden = overview && !card.hasAttribute('data-highlight');
        }
        if (!group.querySelector('.eb-work:not([hidden])')) group.hidden = true;
      }
    }
  }
  const rememberFilters = () => {
    filter();
    history.replaceState({...history.state, filters:queryValues()}, '');
  };
  fields.forEach(field => field.addEventListener(field.type === 'search' ? 'input' : 'change', rememberFilters));
  $('#eb-reset').addEventListener('click', () => {setValues(start); rememberFilters();});
  const state = () => ({view:gallery.dataset.view, filters:queryValues(), layer, selected, y:scrollY,
    period:$('#eb-period').value, featured:$('#eb-featured').checked, resultY:$('#eb-map-result').scrollTop});
  function go(key, saved) {
    if (key === 'gandhara-bronzes') key = 'bronzes';
    let target = document.getElementById(key);
    if (!target) return;
    let view = saved?.view || gallery.dataset.view || 'collection';
    if (views.has(key) || key === 'collection') view = key;
    if (key === 'catalogue' || key === 'eb-catalogue') view = 'catalogue';
    if (view !== gallery.dataset.view || saved) showGallery(view, saved?.filters);
    if (views.has(key)) target = views.get(key);
    if (saved?.period) {
      $('#eb-period').value = saved.period;
      $('#eb-featured').checked = saved.featured;
    } else if (key.startsWith('museum-') || (key.startsWith('place-') && places[key.slice(6)])) {
      $('#eb-period').value = 'all';
      $('#eb-featured').checked = false;
    }
    if (key.startsWith('place-') && places[key.slice(6)]) {
      select(key.slice(6), 'ancient', false);
      target = $('#places');
    } else if (key.startsWith('museum-') && (museums[key.slice(7)] || key === 'museum-unlocated')) {
      select(key.slice(7), 'modern', false);
      target = $('#places');
    } else if (by[key]) {
      if (target.closest('[hidden]')) {
        const group = target.closest('.eb-group');
        showGallery(group.querySelector('.eb-subtitle')?.id || group.closest('.eb-theme').id + '-all');
      }
      target.querySelector('details').open = true;
    } else if (saved?.selected) select(saved.selected, saved.layer, false);
    if (!target.closest('.eb-map-fallback')) {
      for (let el = target; el; el = el.parentElement) if (el.tagName === 'DETAILS') el.open = true;
    }
    if (saved?.resultY) $('#eb-map-result').scrollTop = saved.resultY;
    if (saved?.y != null) window.scrollTo({top:saved.y, behavior:'instant'});
    else target.scrollIntoView({behavior:'instant'});
    if (!saved) {
      if (!target.matches('a, summary, details')) target.setAttribute('tabindex', '-1');
      target.focus({preventScroll:true});
    }
  }
  document.body.classList.add('is-enhanced');
  $$('.eb-map-controls, .eb-catalogue-controls, #eb-map-result').forEach(el => el.hidden = false);
  render();
  showGallery('collection');
  const hashKey = () => location.hash.slice(1) || 'top';
  if (location.hash || history.state?.view) go(hashKey(), history.state);
  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.button || event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
    const link = event.target.closest('a[href^="#"]');
    if (!link?.hash || !document.getElementById(link.hash.slice(1))) return;
    event.preventDefault();
    if (link.hash !== location.hash) {
      history.replaceState(state(), '');
      history.pushState(null, '', link.hash);
    }
    go(hashKey());
  });
  window.addEventListener('popstate', event => go(hashKey(), event.state));
})();
