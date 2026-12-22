/* TransContinental — site behaviour. Plain JavaScript, no outside calls. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var BASE = document.documentElement.getAttribute("data-base") || "";
  var EMAIL = document.documentElement.getAttribute("data-email") || "";

  // ---------------------------------------------------------------- desktop menus
  var openBtn = null;
  function closeMenus() {
    $$(".nav-link[aria-expanded]").forEach(function (b) { b.setAttribute("aria-expanded", "false"); });
    $$(".menu.open").forEach(function (m) { m.classList.remove("open"); });
    openBtn = null;
  }
  $$(".nav-link[aria-controls]").forEach(function (btn) {
    var menu = document.getElementById(btn.getAttribute("aria-controls"));
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var was = btn === openBtn;
      closeMenus();
      if (!was) { btn.setAttribute("aria-expanded", "true"); menu.classList.add("open"); openBtn = btn; }
    });
    menu.addEventListener("click", function (e) { e.stopPropagation(); });
  });
  document.addEventListener("click", closeMenus);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { if (openBtn) { var b = openBtn; closeMenus(); b.focus(); } closeDrawer(); }
  });

  // ---------------------------------------------------------------- mobile drawer
  var drawer = $(".drawer"), toggle = $(".menu-toggle");
  function closeDrawer() { if (drawer && drawer.classList.contains("open")) { drawer.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); document.body.style.overflow = ""; toggle.focus(); } }
  if (toggle) toggle.addEventListener("click", function () {
    drawer.classList.add("open"); toggle.setAttribute("aria-expanded", "true"); document.body.style.overflow = "hidden";
    var c = $(".drawer-close", drawer); if (c) c.focus();
  });
  $$(".drawer-close, .drawer-bg").forEach(function (el) { el.addEventListener("click", closeDrawer); });

  // ---------------------------------------------------------------- search
  var dlg = $("#search"), input = dlg && $("input", dlg), list = dlg && $(".search-results", dlg), index = null;
  function loadIndex(cb) {
    if (index) return cb();
    fetch(BASE + "/search-index.json").then(function (r) { return r.json(); }).then(function (d) { index = d; cb(); }).catch(function () { index = []; cb(); });
  }
  function render(q) {
    q = (q || "").trim().toLowerCase();
    var words = q.split(/\s+/).filter(Boolean);
    var hits = (index || []).map(function (p) {
      var hay = (p.t + " " + p.d + " " + p.k).toLowerCase(), s = 0;
      for (var i = 0; i < words.length; i++) { if (hay.indexOf(words[i]) < 0) return null; s += p.t.toLowerCase().indexOf(words[i]) >= 0 ? 3 : 1; }
      return { p: p, s: s };
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 12);
    if (!words.length) hits = (index || []).filter(function (p) { return p.f; }).map(function (p) { return { p: p }; });
    list.innerHTML = hits.length ? hits.map(function (h) {
      return '<li><a href="' + BASE + h.p.u + '"><b>' + esc(h.p.t) + "</b><span>" + esc(h.p.d) + "</span></a></li>";
    }).join("") : '<li class="search-empty">No pages match “' + esc(q) + '”.</li>';
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function openSearch() { if (!dlg) return; dlg.showModal(); input.value = ""; loadIndex(function () { render(""); }); input.focus(); }
  $$("[data-search]").forEach(function (b) { b.addEventListener("click", function () { closeDrawer(); openSearch(); }); });
  if (dlg) {
    input.addEventListener("input", function () { render(input.value); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    input.addEventListener("keydown", function (e) { if (e.key === "ArrowDown") { var a = $("a", list); if (a) { e.preventDefault(); a.focus(); } } });
    list.addEventListener("keydown", function (e) {
      var links = $$("a", list), i = links.indexOf(document.activeElement);
      if (e.key === "ArrowDown" && i < links.length - 1) { e.preventDefault(); links[i + 1].focus(); }
      if (e.key === "ArrowUp") { e.preventDefault(); (i > 0 ? links[i - 1] : input).focus(); }
    });
  }
  document.addEventListener("keydown", function (e) {
    if ((e.key === "k" && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))) { e.preventDefault(); openSearch(); }
  });

  // ---------------------------------------------------------------- reveal on scroll
  var rv = $$(".rv");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }); }, { rootMargin: "0px 0px -8% 0px" });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add("in"); });

  // ---------------------------------------------------------------- forms → visitor's email program
  function mailto(subject, lines) {
    var body = lines.filter(function (l) { return l[1]; }).map(function (l) { return l[0] + ": " + l[1]; }).join("\n");
    window.location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
  }
  function val(f, n) { var el = f.elements[n]; return el ? el.value.trim() : ""; }

  var contact = $("#contact-form");
  if (contact) contact.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!contact.reportValidity()) return;
    mailto(val(contact, "subject") || "Website enquiry", [["Name", val(contact, "name")], ["Email", val(contact, "email")], ["Subject", val(contact, "subject")], ["Message", val(contact, "message")]]);
    contact.closest(".form-card").classList.add("sent");
  });

  var quote = $("#quote-form");
  if (quote) {
    var steps = $$(".step", quote), dots = $$(".steps li"), title = $("[data-step-title]");
    var show = function (n) {
      steps.forEach(function (s, i) { s.hidden = i !== n - 1; });
      dots.forEach(function (d, i) { d.classList.toggle("on", i < n); });
      if (title) title.textContent = "Step " + n + " of 3";
      var first = $("input, select, textarea", steps[n - 1]); if (first) first.focus();
    };
    $$("[data-go]", quote).forEach(function (b) {
      b.addEventListener("click", function () {
        var to = +b.getAttribute("data-go"), cur = steps.filter(function (s) { return !s.hidden; })[0];
        if (to > steps.indexOf(cur) + 1) { var bad = $$("input, select, textarea", cur).filter(function (el) { return !el.checkValidity(); })[0]; if (bad) { bad.reportValidity(); return; } }
        show(to);
      });
    });
    quote.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!quote.reportValidity()) return;
      mailto("Quote request: " + (val(quote, "service") || "freight"), [
        ["First name", val(quote, "first")], ["Last name", val(quote, "last")], ["Company", val(quote, "company")], ["Phone", val(quote, "phone")], ["Email", val(quote, "email")],
        ["Service", val(quote, "service")], ["Origin", val(quote, "origin")], ["Destination", val(quote, "destination")], ["Cargo", val(quote, "cargo")],
        ["Weight (kg)", val(quote, "weight")], ["Dimensions (cm)", val(quote, "dims")], ["Notes", val(quote, "notes")]]);
      quote.closest(".form-card").classList.add("sent");
      if (title) title.textContent = "Quote request ready";
    });
    $$("[data-again]").forEach(function (b) { b.addEventListener("click", function () { quote.reset(); quote.closest(".form-card").classList.remove("sent"); show(1); }); });
  }

  var track = $("#track-form");
  if (track) track.addEventListener("submit", function (e) { e.preventDefault(); if (!track.reportValidity()) return; $("#track-result").hidden = false; });

  // ---------------------------------------------------------------- testimonial filter
  var filt = $(".filters");
  if (filt) filt.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    $$("button", filt).forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
    var f = b.getAttribute("data-filter");
    $$(".tcard").forEach(function (c) { c.hidden = f !== "all" && c.getAttribute("data-service") !== f; });
  });

  // ---------------------------------------------------------------- accessibility panel
  var KEY = "site_a11y", root = document.documentElement, st = {};
  try { st = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { st = {}; }
  function apply() {
    root.style.setProperty("--scale", { s: 0.9, m: 1, l: 1.15, xl: 1.3 }[st.size || "m"]);
    ["contrast", "links", "spacing", "motion"].forEach(function (k) { root.classList.toggle("a11y-" + k, !!st[k]); });
    $$(".a11y-panel [data-size]").forEach(function (b) { b.setAttribute("aria-pressed", String((st.size || "m") === b.getAttribute("data-size"))); });
    $$(".a11y-panel [data-opt]").forEach(function (b) { b.setAttribute("aria-pressed", String(!!st[b.getAttribute("data-opt")])); });
    try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {}
  }
  apply();
  var ab = $(".a11y-btn"), ap = $(".a11y-panel");
  if (ab) {
    ab.addEventListener("click", function () { var o = ap.hidden; ap.hidden = !o; ab.setAttribute("aria-expanded", String(o)); if (o) $("button", ap).focus(); });
    $$("[data-a11y-open]").forEach(function (b) { b.addEventListener("click", function () { ap.hidden = false; ab.setAttribute("aria-expanded", "true"); $("button", ap).focus(); }); });
    $$("[data-size]", ap).forEach(function (b) { b.addEventListener("click", function () { st.size = b.getAttribute("data-size"); apply(); }); });
    $$("[data-opt]", ap).forEach(function (b) { b.addEventListener("click", function () { var k = b.getAttribute("data-opt"); st[k] = !st[k]; apply(); }); });
    $(".reset", ap).addEventListener("click", function () { st = {}; apply(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !ap.hidden) { ap.hidden = true; ab.setAttribute("aria-expanded", "false"); ab.focus(); } });
  }

  // ---------------------------------------------------------------- footer year
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();

/* Site-specific first-visit terms acknowledgement (hosted copy only). 2026-12-22-v1 */
(function () {
  "use strict";
  const site = "solargulfshipping.com";
  const company = "Solar Gulf Shipping D.M.C.C.";
  const base = "/" + site;
  if (document.documentElement.getAttribute("data-base") !== base || (location.pathname !== base && !location.pathname.startsWith(base + "/"))) return;
  const version = "2026-12-22-v1";
  const key = "ww-site-terms:" + site;
  let accepted = false;
  function readAcceptance() { try { return localStorage.getItem(key) === version; } catch { return false; } }
  function storeAcceptance() { accepted = true; try { localStorage.setItem(key, version); } catch {} }
  const makeLink = (label, target) => {
    const a = document.createElement("a");
    a.textContent = label;
    a.href = target;
    return a;
  };
  const footer = document.querySelector(".foot-bottom") || document.querySelector("footer");
  if (footer && !footer.querySelector(".ww-legal-links")) {
    const legal = document.createElement("nav");
    legal.className = "ww-legal-links";
    legal.setAttribute("aria-label", "Site policies");
    legal.append(makeLink("Terms of use", base + "/terms.html"), makeLink("Privacy notice", base + "/privacy.html"));
    footer.append(legal);
  }
  const style = document.createElement("style");
  style.textContent = "#ww-terms-gate{border:1px solid #cbd5e1;border-radius:18px;padding:clamp(20px,4vw,34px);color:#172033;background:#fff;box-shadow:0 20px 70px #0b122940;width:min(90vw,520px);max-width:520px;max-height:85vh;overflow:auto;line-height:1.55;box-sizing:border-box}#ww-terms-gate::backdrop{background:#0b1229a6;backdrop-filter:blur(4px)}#ww-terms-gate h2{font-size:clamp(22px,5vw,28px);margin:0 0 10px;color:#172033;line-height:1.2}#ww-terms-gate p{margin:0 0 12px;color:#334155}#ww-terms-gate a{color:#0e426f;text-decoration:underline;text-underline-offset:3px}#ww-terms-gate .ww-terms-actions{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:18px}#ww-terms-gate button{border:0;border-radius:10px;background:#173d61;color:white;font:inherit;font-weight:600;padding:12px 20px;min-height:44px;cursor:pointer}#ww-terms-gate a:focus-visible,#ww-terms-gate button:focus-visible{outline:3px solid #c1732b;outline-offset:3px}.ww-legal-links{display:flex;flex-wrap:wrap;gap:14px;font-size:.9rem}.ww-legal-links a{color:inherit;text-decoration:underline;text-underline-offset:3px}";
  document.head.append(style);
  if (readAcceptance()) return;
  const dialog = document.createElement("dialog");
  dialog.id = "ww-terms-gate";
  dialog.setAttribute("aria-labelledby","ww-terms-title");
  dialog.setAttribute("aria-describedby","ww-terms-summary");
  const title = document.createElement("h2");
  title.id = "ww-terms-title";
  title.textContent = company + " — Website terms";
  const summary = document.createElement("p");
  summary.id = "ww-terms-summary";
  summary.textContent = "You are viewing a hosted website copy maintained by Wholewren. Please review the terms of use and privacy notice before continuing.";
  const notice = document.createElement("p");
  notice.append("Read the ",makeLink("Terms of use",base+"/terms.html"), " and ",makeLink("Privacy notice",base+"/privacy.html"), ".");
  const details = document.createElement("p");
  details.textContent = "Continuing accepts the website terms and acknowledges the privacy notice. It does not authorize marketing or unrelated data use.";
  const buttons = document.createElement("div");
  buttons.className = "ww-terms-actions";
  const proceed = document.createElement("button");
  proceed.type = "button";
  proceed.textContent = "Accept and continue";
  const leave = makeLink("Decline and visit original site", "https://" + site + "/");
  buttons.append(proceed,leave);
  dialog.append(title,summary,notice,details,buttons);
  document.body.append(dialog);
  dialog.addEventListener("cancel",event=>event.preventDefault());
  document.addEventListener("submit",event=>{
    if (!accepted && !readAcceptance()) { event.preventDefault(); event.stopImmediatePropagation(); }
  },true);
  let fallback = [];
  if (typeof dialog.showModal === "function") dialog.showModal();
  else {
    dialog.setAttribute("open","");
    dialog.setAttribute("role","dialog");
    dialog.setAttribute("aria-modal","true");
    Object.assign(dialog.style,{position:"fixed",top:"50%",left:"50%",transform:"translate(-50%,-50%)",zIndex:"999999"});
    fallback = Array.from(document.body.children).filter(el=>el!==dialog && !el.inert);
    fallback.forEach(el=>el.inert=true);
  }
  proceed.focus();
  proceed.addEventListener("click",()=>{
    storeAcceptance();
    if (typeof dialog.close === "function" && dialog.open) dialog.close();
    fallback.forEach(el=>el.inert=false);
    dialog.remove();
  });
})();
