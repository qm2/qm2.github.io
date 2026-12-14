(() => {
  'use strict';
  const grid = document.getElementById('works');
  const selection = document.querySelector('.selection');
  const switcher = selection.querySelector('button');
  const items = [...grid.querySelectorAll('.tile')].map(tile => {
    const button = tile.querySelector('button');
    return {tile, button, study: document.getElementById(button.getAttribute('aria-controls'))};
  });
  const byId = new Map(items.map(item => [item.tile.id, item]));
  const featured = items.filter(item => item.tile.hasAttribute('data-featured'));
  const complete = [...items].sort((a, b) => a.tile.dataset.position - b.tile.dataset.position);
  let all = false;
  let current;

  function display(showAll, next) {
    if (current) {
      current.study.hidden = true;
      current.button.setAttribute('aria-expanded', 'false');
    }
    if (all !== showAll) {
      all = showAll;
      // Move the existing pairs together: one set of labels, anchors and viewer bindings.
      for (const {tile, study} of all ? complete : items) {
        tile.hidden = !all && !tile.hasAttribute('data-featured');
        grid.append(tile, study);
      }
      const heading = selection.querySelector('h2');
      heading.firstChild.textContent = all ? '全部作品 ' : '精选 ';
      heading.querySelector('small').textContent = (all ? items.length : featured.length) + ' 件';
      switcher.textContent = all ? '← 回到精选' : '查看全部（' + items.length + '） →';
    }
    current = next;
    if (current) {
      current.study.hidden = false;
      current.button.setAttribute('aria-expanded', 'true');
    }
  }

  function navigate(showAll, next, closing = false) {
    const url = new URL(location.href);
    if (showAll) url.searchParams.set('view', 'all');
    else url.searchParams.delete('view');
    url.hash = next ? next.tile.id : '';
    const previous = current;
    if (closing && history.state?.fromGrid) {
      // Return to the exact position at which this card was opened.
      previous.button.focus({preventScroll: true});
      history.back();
      return;
    }
    if (closing) history.replaceState(null, '', url);
    else history.pushState({fromGrid: Boolean(next && !previous && all === showAll)}, '', url);
    display(showAll, next);
    if (next) {
      next.button.focus({preventScroll: true});
      // Keep the selected title in view, with the start of the article directly below.
      next.tile.querySelector('.name').scrollIntoView({block: 'start'});
    } else if (closing) {
      previous.button.focus({preventScroll: true});
      previous.tile.scrollIntoView({block: 'nearest'});
    } else {
      selection.scrollIntoView({block: 'nearest'});
    }
  }

  switcher.addEventListener('click', () => navigate(!all));
  for (const item of items) {
    const close = () => navigate(all, undefined, true);
    item.button.addEventListener('click', () => current === item ? close() : navigate(all, item));
    item.study.querySelectorAll('.fold').forEach(button => button.addEventListener('click', close));
  }
  grid.addEventListener('click', event => {
    const link = event.target.closest('.related a');
    if (!link || event.metaKey || event.altKey || event.ctrlKey || event.shiftKey) return;
    const item = byId.get(link.hash.slice(1));
    if (!item) return;
    event.preventDefault();
    navigate(all || item.tile.hidden, item);
  });

  function restore(locate) {
    const item = byId.get(location.hash.slice(1));
    const showAll = new URL(location.href).searchParams.get('view') === 'all';
    display(showAll || Boolean(item && !featured.includes(item)), item);
    if (item && locate) item.tile.scrollIntoView({block: 'start'});
  }
  // Let the browser restore the previous reading position when traversing history.
  window.addEventListener('popstate', () => restore(false));
  window.addEventListener('hashchange', () => {
    if (byId.get(location.hash.slice(1)) !== current) restore(true);
  });
  restore(true);

  // The shared viewer uses native touch and keyboard scrolling. Also support dragging
  // a magnified textile with a mouse, particularly the two long scroll views.
  const viewport = document.querySelector('.zoom-viewport');
  viewport.addEventListener('pointerdown', event => {
    if (!viewport.classList.contains('zoomed') || event.pointerType !== 'mouse' || event.button !== 0) return;
    if (!event.target.closest('img')) return;
    event.preventDefault();
    viewport.setPointerCapture(event.pointerId);
    const x = viewport.scrollLeft + event.clientX;
    const y = viewport.scrollTop + event.clientY;
    function pan(move) {
      viewport.scrollTo(x - move.clientX, y - move.clientY);
    }
    viewport.addEventListener('pointermove', pan);
    viewport.addEventListener('lostpointercapture', () => viewport.removeEventListener('pointermove', pan), {once:true});
  });
})();
