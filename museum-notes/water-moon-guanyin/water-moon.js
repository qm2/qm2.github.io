(() => {
  'use strict';
  function reveal() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target) return;
    if (target.dataset.extensionTarget) {
      location.replace(target.dataset.extensionTarget);
    } else if (target.matches('a[data-museum-link]')) {
      // Old city bookmarks now lead to the catalogue entry itself.
      location.replace(target.hash);
    } else if (target.matches('details.wm-dealer, #posture-dunhuang')) {
      target.open = true;
      requestAnimationFrame(() => target.scrollIntoView({block: 'start'}));
    }
  }
  window.addEventListener('hashchange', reveal);
  reveal();
})();
