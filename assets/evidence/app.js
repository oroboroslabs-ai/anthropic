(function () {
  'use strict';

  var KEY = 'oa-evidence-theme.v3';
  var root = document.documentElement;
  var btn = document.getElementById('themeBtn');

  function label() {
    if (btn) btn.textContent = root.classList.contains('light') ? 'DARK' : 'LIGHT';
  }

  // Default is light. Dark applies only after an explicit toggle on this page.
  var dark = false;
  try {
    var raw = localStorage.getItem(KEY);
    if (raw) {
      var pref = JSON.parse(raw);
      if (pref && pref.theme === 'dark') dark = true;
    }
  } catch (e) {}
  root.classList.toggle('light', !dark);
  label();

  if (btn) {
    btn.addEventListener('click', function () {
      var nextLight = !root.classList.contains('light');
      root.classList.toggle('light', nextLight);
      try { localStorage.setItem(KEY, JSON.stringify({ theme: nextLight ? 'light' : 'dark' })); } catch (e) {}
      label();
    });
  }

  var printBtn = document.getElementById('printBtn');
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });

  // TOC highlight
  var links = Array.prototype.slice.call(document.querySelectorAll('.ep-toc a'));
  var map = {};
  links.forEach(function (a) {
    var id = a.getAttribute('href').replace('#', '');
    var el = document.getElementById(id);
    if (el) map[id] = a;
  });
  var sections = Object.keys(map).map(function (id) { return document.getElementById(id); });
  if ('IntersectionObserver' in window && sections.length) {
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) { a.classList.remove('active'); });
        var a = map[en.target.id];
        if (a) a.classList.add('active');
      });
    }, { rootMargin: '-15% 0px -70% 0px', threshold: 0 });
    sections.forEach(function (s) { obs.observe(s); });
  }
})();
