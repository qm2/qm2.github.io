(() => {
  'use strict';
  const form = document.getElementById('vg-filter');
  const reveal = (node) => {
    if (!node) return;
    let parent = node.parentElement;
    while (parent) { if (parent.tagName === 'DETAILS') parent.open = true; parent = parent.parentElement; }
    if (node.tagName === 'DETAILS') node.open = true;
  };
  if (form) {
    const cards = [...document.querySelectorAll('.vg-work')];
    const fields = Object.fromEntries(['search', 'period', 'collection', 'viewing', 'topic'].map(k => [k, document.getElementById('vg-' + k)]));
    const match = card => {
      const terms = fields.search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
      return terms.every(t => card.dataset.search.toLocaleLowerCase().includes(t)) &&
        ['period', 'collection', 'viewing'].every(k => !fields[k].value || fields[k].value === card.dataset[k]) &&
        (!fields.topic.value || card.dataset.topics.split(' ').includes(fields.topic.value));
    };
    const render = () => {
      let n = 0;
      cards.forEach(card => { card.hidden = !match(card); if (!card.hidden) n++; });
      document.querySelectorAll('.vg-catalogue-era').forEach(s => { s.hidden = ![...s.querySelectorAll('.vg-work')].some(c => !c.hidden); });
      document.getElementById('vg-count').textContent = `${n} / ${cards.length} 件作品`;
      document.getElementById('vg-empty').hidden = n !== 0;
    };
    const push = (replace = false) => {
      const u = new URL(location.href); u.search = ''; u.hash = '';
      Object.entries(fields).forEach(([k, el]) => { if (el.value) u.searchParams.set(k === 'search' ? 'q' : k, el.value); });
      history[replace ? 'replaceState' : 'pushState'](null, '', u); render();
    };
    const load = () => {
      const u = new URL(location.href);
      Object.entries(fields).forEach(([k,el]) => { el.value = u.searchParams.get(k === 'search' ? 'q' : k) || ''; });
      const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (target?.classList.contains('vg-work') && !match(target)) Object.values(fields).forEach(el => { el.value = ''; });
      render();
      if (fields.viewing.value || fields.topic.value) document.querySelector('.vg-more-filters').open = true;
      if (target) { reveal(target); requestAnimationFrame(() => target.scrollIntoView({block: 'start'})); }
    };
    let timer;
    fields.search.addEventListener('input', () => { render(); clearTimeout(timer); timer = setTimeout(() => push(), 400); });
    Object.entries(fields).filter(([k]) => k !== 'search').forEach(([,el]) => el.addEventListener('change', () => push()));
    form.addEventListener('submit', e => { e.preventDefault(); clearTimeout(timer); push(); });
    form.addEventListener('reset', () => { clearTimeout(timer); setTimeout(() => push(), 0); });
    window.addEventListener('popstate', load); window.addEventListener('hashchange', load); load();
  } else {
    const hash = () => {
      const id = decodeURIComponent(location.hash.slice(1));
      if (/^vg-\d{3}$/.test(id) && !document.getElementById(id)) { location.replace(new URL('catalogue/#' + id, location.href.split('#')[0]).href); return; }
      const node = document.getElementById(id); reveal(node);
      if (node) requestAnimationFrame(() => node.scrollIntoView({block: 'start'}));
    };
    window.addEventListener('hashchange', hash); hash();
  }
})();
