/* Site menu: opens the panels on hover, tap and keyboard. */
(function () {
  var header = document.querySelector('.hm-header');
  if (!header) return;
  var items = [].slice.call(header.querySelectorAll('.hm-item')).filter(function (i) { return i.querySelector('.hm-panel'); });
  var desktop = window.matchMedia('(min-width:1260px)');
  var timer, pointer = '';

  function set(item, open) {
    item.classList.toggle('is-open', open);
    item.querySelector('.hm-top').setAttribute('aria-expanded', String(open));
  }
  function show(item) {
    clearTimeout(timer);
    items.forEach(function (i) { set(i, i === item); });
  }
  header.setAttribute('data-ready', '');
  header.addEventListener('pointerdown', function (e) { pointer = e.pointerType; });
  header.addEventListener('keydown', function () { pointer = 'key'; });

  items.forEach(function (item) {
    var top = item.querySelector('.hm-top');
    item.addEventListener('pointerenter', function (e) {
      if (!desktop.matches || e.pointerType !== 'mouse') return;
      clearTimeout(timer);
      // A short wait lets the pointer cross other items on its way to an open panel.
      timer = setTimeout(function () { show(item); }, header.querySelector('.is-open') ? 140 : 60);
    });
    item.addEventListener('pointerleave', function (e) {
      if (!desktop.matches || e.pointerType !== 'mouse') return;
      clearTimeout(timer);
      timer = setTimeout(function () { show(null); }, 220);
    });
    top.addEventListener('click', function () {
      // With a mouse the hover has already opened it, so a click must not close it.
      var keep = desktop.matches && pointer === 'mouse';
      show(keep || !item.classList.contains('is-open') ? item : null);
    });
    item.addEventListener('focusout', function (e) {
      if (desktop.matches && e.relatedTarget && !item.contains(e.relatedTarget)) set(item, false);
    });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var open = header.querySelector('.is-open');
    if (!open) return;
    if (open.contains(document.activeElement)) open.querySelector('.hm-top').focus();
    show(null);
  });
  document.addEventListener('pointerdown', function (e) {
    if (desktop.matches && !header.contains(e.target)) show(null);
  });
  desktop.addEventListener('change', function () { show(null); });
})();
