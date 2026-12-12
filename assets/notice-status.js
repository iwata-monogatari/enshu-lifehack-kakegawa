// A dated announcement remains readable at its original URL. The home page only lists unexpired entries.
(() => {
  const dateInJapan = new Intl.DateTimeFormat('sv-SE', {timeZone:'Asia/Tokyo', year:'numeric', month:'2-digit', day:'2-digit'});
  function refresh() {
    const today = dateInJapan.format(new Date());
    for (const item of document.querySelectorAll('[data-until]')) {
      const ended = today > item.dataset.until;
      if (item.hasAttribute('data-hide-expired')) item.hidden = ended;
      else {
        const label = item.querySelector('[data-expiry-label]');
        if (label) {
          if (!label.dataset.original) label.dataset.original = label.textContent;
          label.textContent = ended ? (label.dataset.expiryLabel || '掲載期間終了') : label.dataset.original;
        }
        item.classList.toggle('notice-ended', ended);
      }
    }
    const empty = document.querySelector('[data-no-news]');
    if (empty) empty.hidden = !!document.querySelector('.news-grid article:not([hidden])');
  }
  refresh();
  window.addEventListener('pageshow', refresh);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
  setInterval(refresh, 60000);
})();
