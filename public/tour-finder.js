/*
 * Tour finder on /tours/: filters the tour cards by departure city and length.
 * The choice is kept in the address (?from=fes&days=2-3), so it can be shared
 * and survives the back button. Sends a tour_filter event, without personal data.
 */
(function () {
  var box = document.querySelector('[data-tour-finder]');
  if (!box) return;

  var cards = [].slice.call(document.querySelectorAll('.tour-card[data-from]'));
  var chips = [].slice.call(box.querySelectorAll('[data-filter]'));
  var count = box.querySelector('[data-count]');
  var clear = box.querySelector('[data-clear]');
  var none = document.querySelector('[data-tour-none]');
  var ask = none.querySelector('a');
  var state = { from: '', days: '' };

  function chip(filter, value) {
    return chips.filter(function (c) {
      return c.dataset.filter === filter && c.dataset.value === value;
    })[0];
  }

  function matches(card) {
    if (state.from && card.dataset.from !== state.from) return false;
    if (!state.days) return true;
    var range = state.days.split('-').map(Number);
    return card.dataset.days.split(' ').some(function (d) {
      return +d >= range[0] && +d <= range[1];
    });
  }

  function render() {
    var shown = 0;
    cards.forEach(function (card) {
      card.hidden = !matches(card);
      if (!card.hidden) shown++;
    });
    chips.forEach(function (c) {
      c.setAttribute('aria-pressed', String(state[c.dataset.filter] === c.dataset.value));
    });
    count.textContent = shown === 1 ? count.dataset.one : count.dataset.many.replace('{n}', shown);
    clear.hidden = !state.from && !state.days;
    none.hidden = shown > 0;
    ask.href = 'https://wa.me/212668561321?text=' + encodeURIComponent(
      ask.dataset.text
        .replace('{city}', chip('from', state.from).textContent)
        .replace('{days}', chip('days', state.days).textContent)
    );
    return shown;
  }

  function save() {
    var q = new URLSearchParams(location.search);
    ['from', 'days'].forEach(function (k) {
      if (state[k]) q.set(k, state[k]); else q.delete(k);
    });
    var s = q.toString();
    history.replaceState(history.state, '', location.pathname + (s ? '?' + s : '') + location.hash);
  }

  function update() {
    var shown = render();
    save();
    if (window.hmTrack) {
      window.hmTrack('tour_filter', {
        filter_from: state.from || 'any', filter_days: state.days || 'any', filter_results: shown
      });
    }
  }

  box.addEventListener('click', function (e) {
    var c = e.target.closest('[data-filter]');
    if (c) {
      state[c.dataset.filter] = c.dataset.value;
      update();
    } else if (e.target.closest('[data-clear]')) {
      state.from = state.days = '';
      update();
      chip('from', '').focus();
    }
  });

  var q = new URLSearchParams(location.search);
  ['from', 'days'].forEach(function (k) {
    var v = q.get(k) || '';
    if (chip(k, v)) state[k] = v;
  });
  render();
})();
