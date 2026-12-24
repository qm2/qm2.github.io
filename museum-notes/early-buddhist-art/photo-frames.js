(() => {
  'use strict';
  // Reuse the photograph's SVG viewBox in the shared viewer on both catalogues.
  const $ = selector => document.querySelector(selector);
  const frames = new Map([...document.querySelectorAll('.eb-frame')].map(el => [el.dataset.focus, el]));
  const large = $('#large-photo');
  if (large && frames.size) {
    new MutationObserver(() => {
      const frame = frames.get(new URL(large.src).hash.slice(1));
      $('#photo-stage .eb-frame')?.remove();
      large.hidden = !!frame;
      if (frame) large.after(frame.cloneNode(true));
    }).observe(large, {attributes:true, attributeFilter:['src']});
  }
})();
