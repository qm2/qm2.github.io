(() => {
  function reveal() {
    const card = document.getElementById(location.hash.slice(1));
    if (!card?.matches('.object-card')) return;
    card.querySelector('.record').open = true;
    requestAnimationFrame(() => card.scrollIntoView({block: 'start'}));
  }
  document.querySelectorAll('a[href^="#"]').forEach(link => {
    link.addEventListener('click', event => {
      if (link.hash && link.hash === location.hash && !event.metaKey && !event.ctrlKey) reveal();
    });
  });
  window.addEventListener('hashchange', reveal);
  reveal();
})();
