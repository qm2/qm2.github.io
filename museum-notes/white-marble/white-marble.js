/* Native details remain independent; deep links also open nested source/label content. */
(() => {
  'use strict';
  function reveal() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (!target) return;
    const card = target.closest('.object-card');
    if (!card) return;
    card.querySelector('.work-details').open = true;
    if (target.tagName === 'DETAILS') target.open = true;
    let parent = target.parentElement;
    while (parent && parent !== card) {
      if (parent.tagName === 'DETAILS') parent.open = true;
      parent = parent.parentElement;
    }
    requestAnimationFrame(() => target.scrollIntoView({block: 'start', behavior: 'instant'}));
  }
  window.addEventListener('hashchange', reveal);
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && link.hash === location.hash && !event.metaKey && !event.ctrlKey) reveal();
  });
  reveal();
})();
