/*
 * Lead tracking. Pushes events to the dataLayer so Google Tag Manager can send
 * them to Analytics. No personal data (name, email, phone, message) is included.
 *
 * Events: generate_lead (quote form sent), quote_open (quote form opened),
 *         whatsapp_click, email_click
 */
(function () {
  window.dataLayer = window.dataLayer || [];

  window.hmTrack = function (name, params) {
    window.dataLayer.push(Object.assign({
      event: name,
      lead_page: location.pathname,
      lead_language: document.documentElement.lang || 'en'
    }, params));
  };

  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('a[href], [data-book]');
    if (!el) return;
    var href = el.getAttribute('href') || '';
    var placement = el.closest('[data-mbar]') ? 'mobile_bar' : 'page';
    if (href.indexOf('https://wa.me/') === 0) window.hmTrack('whatsapp_click', { lead_placement: placement });
    else if (href.indexOf('mailto:') === 0) window.hmTrack('email_click', { lead_placement: placement });
    else if (el.hasAttribute('data-book')) window.hmTrack('quote_open', { lead_placement: placement });
  }, true);
})();
