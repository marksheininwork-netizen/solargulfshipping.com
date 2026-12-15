(function () {
  var els = [].slice.call(document.querySelectorAll('[data-reveal]'));
  els.forEach(function (el) {
    el.style.transform = el.getAttribute('data-reveal');
    var d = parseFloat(el.getAttribute('data-delay') || '0');
    if (d) el.style.transitionDelay = d + 's';
  });
  function show(el) { el.classList.add('is-in'); }
  // Hero content animates on load.
  requestAnimationFrame(function () {
    requestAnimationFrame(function () {
      els.filter(function (el) { return el.hasAttribute('data-reveal-load'); }).forEach(show);
    });
  });
  var rest = els.filter(function (el) { return !el.hasAttribute('data-reveal-load'); });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -50px 0px' });
    rest.forEach(function (el) { io.observe(el); });
  } else {
    rest.forEach(show);
  }
  // "Explore Services" and the arrow scroll to the services section.
  [].forEach.call(document.querySelectorAll('[data-scroll]'), function (el) {
    function go() {
      var t = document.getElementById(el.getAttribute('data-scroll'));
      if (t) t.scrollIntoView({ behavior: 'smooth' });
    }
    el.addEventListener('click', go);
    el.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); }
    });
  });
  var quoteForm = document.getElementById('quote-form');
  if (quoteForm) {
    quoteForm.addEventListener('submit', function (event) {
      event.preventDefault();
      if (!quoteForm.reportValidity()) return;
      var data = new FormData(quoteForm);
      var subject = 'Shipping quote request - ' + data.get('service');
      var body = [
        'Name: ' + data.get('name'),
        'Business email: ' + data.get('email'),
        'Phone: ' + (data.get('phone') || 'Not provided'),
        'Service: ' + data.get('service'),
        '',
        'Shipment details:',
        data.get('details')
      ].join(String.fromCharCode(10));
      var status = document.getElementById('quote-form-status');
      status.textContent = 'Your email app should open with the request ready to send. The message will not be sent until you send it.';
      window.location.href = 'mailto:client.broker@solar-group.com?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    });
  }
})();
