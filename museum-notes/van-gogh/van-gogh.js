(() => {
  'use strict';
  const form = document.getElementById('vg-filter');
  const reveal = (node) => {
    if (!node) return;
    let parent = node.parentElement;
    while (parent) { if (parent.tagName === 'DETAILS') parent.open = true; parent = parent.parentElement; }
    if (node.tagName === 'DETAILS') node.open = true;
  };
  const nodeForHash = () => document.getElementById(location.hash.slice(1));
  const scroll = node => requestAnimationFrame(() => node.scrollIntoView({block:'start',behavior:'instant'}));
  if (form) {
    form.hidden = false;
    const toggle = form.querySelector('.vg-more-filters');
    const optional = document.getElementById('vg-optional');
    const showFilters = open => {
      optional.hidden = !open;
      toggle.setAttribute('aria-expanded', String(open));
    };
    toggle.addEventListener('click', () => showFilters(optional.hidden));
    const cards = [...document.querySelectorAll('.vg-work')];
    const fields = Object.fromEntries(['search', 'period', 'collection', 'viewing', 'topic'].map(k => [k, document.getElementById('vg-' + k)]));
    const match = card => {
      const terms = fields.search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
      return terms.every(t => card.dataset.search.toLocaleLowerCase().includes(t)) &&
        ['period', 'collection'].every(k => !fields[k].value || fields[k].value === card.dataset[k]) &&
        (!fields.viewing.value || card.dataset.viewing.split(' ').includes(fields.viewing.value)) &&
        (!fields.topic.value || card.dataset.topics.split(' ').includes(fields.topic.value));
    };
    const render = () => {
      let n = 0;
      cards.forEach(card => { card.hidden = !match(card); if (!card.hidden) n++; });
      document.querySelectorAll('.vg-catalogue-era').forEach(s => { s.hidden = ![...s.querySelectorAll('.vg-work')].some(c => !c.hidden); });
      document.getElementById('vg-count').textContent = `${n} / ${cards.length} 件`;
      document.getElementById('vg-empty').hidden = n !== 0;
    };
    const push = () => {
      const u = new URL(location.href); u.search = ''; u.hash = '';
      Object.entries(fields).forEach(([k, el]) => { if (el.value) u.searchParams.set(k === 'search' ? 'q' : k, el.value); });
      if (u.href !== location.href) history.pushState(null, '', u);
      render();
    };
    form.parentElement.addEventListener('toggle', event => {
      if (event.target.matches('.vg-evidence[open]') && window.matchMedia('(max-width:560px)').matches) {
        scroll(event.target);
      }
    }, true);
    const load = () => {
      clearTimeout(timer);
      const u = new URL(location.href);
      Object.entries(fields).forEach(([k,el]) => { el.value = u.searchParams.get(k === 'search' ? 'q' : k) || ''; if (el.selectedIndex === -1) el.selectedIndex = 0; });
      const target = nodeForHash();
      const work = target?.closest('.vg-work');
      if (work && !match(work)) Object.values(fields).forEach(el => { el.value = ''; });
      render();
      showFilters(Boolean(fields.viewing.value || fields.topic.value));
      if (target) { reveal(target); scroll(work || target); }
    };
    let timer;
    fields.search.addEventListener('input', () => { render(); clearTimeout(timer); timer = setTimeout(() => push(), 400); });
    Object.entries(fields).filter(([k]) => k !== 'search').forEach(([,el]) => el.addEventListener('change', () => { clearTimeout(timer); push(); }));
    form.addEventListener('submit', e => { e.preventDefault(); clearTimeout(timer); push(); });
    form.addEventListener('reset', () => { clearTimeout(timer); setTimeout(() => push(), 0); });
    window.addEventListener('popstate', load); window.addEventListener('hashchange', load); load();
  } else if (document.getElementById('vg-selection')) {
    const gallery = document.getElementById('vg-selection');
    const picker = document.getElementById('readings');
    const topic = picker.querySelector('select');
    const nav = document.getElementById('years');
    const tabs = [...nav.querySelectorAll('[data-set]')];
    const groups = [...document.querySelectorAll('.vg-context [data-works]')];
    const cards = [...gallery.children];
    const find = id => groups.find(g => g.id === id);
    const selection = find('selection');
    const ids = group => group.dataset.works.split(' ');
    let current;

    function display(group) {
      if (group === current) return;
      current = group;
      const keys = ids(group);
      for (const card of cards) {
        card.hidden = !keys.includes(card.id);
        card.querySelector('details').open = false;
      }
      for (const id of keys) gallery.append(document.getElementById(id));
      for (const item of groups) item.hidden = item !== group || item === selection;
      for (const tab of tabs) {
        if (tab.dataset.set === group.id) tab.setAttribute('aria-current','true');
        else tab.removeAttribute('aria-current');
      }
      topic.value = group.id.startsWith('reading-') ? group.id : '';
      picker.classList.toggle('active', Boolean(topic.value));
      gallery.classList.toggle('vg-few', keys.length <= 4);
      gallery.classList.toggle('vg-favorites', group === selection);
      gallery.classList.toggle('vg-single', keys.length === 1);
    }

    function navigate(id) {
      if (!find(id)) return;
      if (location.hash !== '#' + id) history.pushState(null, '', '#' + id);
      display(find(id));
      if (nav.getBoundingClientRect().top < 0) scroll(nav);
    }

    function load() {
      const target = nodeForHash();
      const work = target?.closest('.vg-work');
      let group = target?.id === 'flowers' ? find('reading-flowers') : find(target?.id);
      if (work) {
        group = [current, ...groups].find(g => g && ids(g).includes(work.id));
      }
      if (!target || group) display(group || selection);
      if (target) {
        if (!group || work) reveal(target);
        scroll(work || (group ? nav : target));
      }
    }

    picker.hidden = false;
    tabs.forEach(tab => { tab.href = '#' + tab.dataset.set; });
    tabs.forEach(tab => tab.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      navigate(tab.dataset.set);
    }));
    topic.addEventListener('change', () => navigate(topic.value || 'selection'));
    window.addEventListener('popstate', load);
    window.addEventListener('hashchange', load);
    load();
  } else {
    const load = () => {
      const target = nodeForHash();
      if (target) { reveal(target); scroll(target); }
    };
    window.addEventListener('hashchange', load);
    load();
  }
})();
