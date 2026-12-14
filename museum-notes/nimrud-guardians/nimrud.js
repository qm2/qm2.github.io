(() => {
  'use strict';

  // Keep the cards and their native disclosures available without scripting.
  const compare = document.querySelector('.ng-compare');
  const choices = [...compare.querySelectorAll('select')];
  function showPair() {
    choices.forEach((select, index) => {
      const card = document.getElementById(select.value);
      const original = card.querySelector('.ng-photo a');
      const panel = select.parentElement;
      const link = panel.querySelector('.photo-open');
      // Keep the shared lightbox handler on the existing link.
      for (const attr of ['href', 'aria-label', 'data-caption', 'data-full-src']) {
        link.setAttribute(attr, original.getAttribute(attr));
      }
      link.replaceChildren(original.querySelector('.image-box').cloneNode(true));
      const title = card.querySelector('h3 a').cloneNode(true);
      panel.querySelector('figcaption').replaceChildren(title, document.createElement('br'), card.dataset.size);
      for (const option of select.options) option.disabled = option.value === choices[1 - index].value;
    });
  }
  choices.forEach(select => select.addEventListener('change', showPair));
  const fold = document.getElementById('compare');
  fold.addEventListener('toggle', () => { if (fold.open) showPair(); });
  if (fold.open) showPair();
  compare.hidden = false;

  const cities = document.getElementById('cities');
  cities.addEventListener('click', event => {
    if (event.target.closest('a')) cities.open = false;
  });
  document.addEventListener('click', event => {
    if (cities.open && !cities.contains(event.target)) cities.open = false;
  });
  cities.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      cities.open = false;
      cities.querySelector('summary').focus();
    }
  });

  function reveal() {
    const dest = document.getElementById(location.hash.slice(1));
    if (dest?.matches('details:not([open])')) {
      dest.open = true;
      dest.scrollIntoView({block: 'start', behavior: 'instant'});
    }
  }
  window.addEventListener('hashchange', reveal);
  // A visitor can close an anchored panel and follow the same link again.
  document.querySelector('.ng-nav').addEventListener('click', event => {
    if (event.target.closest('a')?.hash === location.hash) reveal();
  });
  reveal();
})();
