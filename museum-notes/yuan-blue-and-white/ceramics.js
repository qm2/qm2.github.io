(() => {
  'use strict';
  const comparison = document.getElementById('compare');
  const pair = comparison.querySelector('.yc-pair');
  const picks = [...pair.querySelectorAll('select')];

  function renderPair() {
    picks.forEach((pick, i) => {
      const work = document.getElementById(pick.value);
      const photo = work.querySelector('.yc-gallery figure:not([hidden]) a');
      const panel = pick.parentElement;
      const a = panel.querySelector('.photo-open');
      for (const name of ['href', 'data-full-src', 'data-caption', 'aria-label']) {
        a.setAttribute(name, photo.getAttribute(name));
      }
      a.replaceChildren(photo.querySelector('.image-box').cloneNode(true));
      const title = work.querySelector('h3 a').cloneNode(true);
      panel.querySelector('figcaption').replaceChildren(title, document.createElement('br'), work.dataset.measure);
      for (const option of pick.options) option.disabled = (option.value === picks[1 - i].value);
    });
  }

  document.querySelectorAll('.yc-switch').forEach(bar => {
    const views = [...bar.parentElement.querySelectorAll('figure')];
    const buttons = views.map((view, index) => {
      const button = document.createElement('button');
      button.textContent = view.dataset.view;
      button.type = 'button';
      button.setAttribute('aria-pressed', String(index === 0));
      view.hidden = index !== 0;
      button.addEventListener('click', () => {
        views.forEach((other, i) => {
          other.hidden = i !== index;
          buttons[i].setAttribute('aria-pressed', String(i === index));
        });
        if (comparison.open) renderPair();
      });
      bar.append(button);
      return button;
    });
    bar.hidden = false;
  });

  pair.hidden = false;
  picks.forEach(select => select.addEventListener('change', renderPair));
  comparison.addEventListener('toggle', () => { if (comparison.open) renderPair(); });
  if (comparison.open) renderPair();

  function reveal() {
    const dest = document.getElementById(location.hash.slice(1));
    if (dest?.matches('details:not([open])')) {
      dest.open = true;
      dest.scrollIntoView({block:'start', behavior:'instant'});
    }
  }
  window.addEventListener('hashchange', reveal);
  document.querySelector('a[href="#compare"]').addEventListener('click', () => {
    if (location.hash === '#compare') reveal();
  });
  reveal();
})();
