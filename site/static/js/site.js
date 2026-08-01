/* Progressive enhancements. Every one of these degrades to a working page if
   JavaScript never runs: the index is a full list, the bench is a full table,
   the hours are already darkened by CSS. Nothing here is load-bearing. */

(function () {
  'use strict';

  var reduceMotion = window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------------------------------------------------- "/" focuses search */

  document.addEventListener('keydown', function (ev) {
    if (ev.key !== '/' || ev.metaKey || ev.ctrlKey || ev.altKey) return;
    var el = document.activeElement;
    if (el && /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)) return;
    var q = document.getElementById('q');
    if (q) { ev.preventDefault(); q.focus(); q.select(); }
  });

  /* ---------------------------------------------------- index grade filter */

  (function indexFilter() {
    var bar = document.querySelector('.filter');
    if (!bar) return;
    var items = Array.prototype.slice.call(document.querySelectorAll('.idx__item'));
    var count = document.getElementById('filter-count');
    var groups = Array.prototype.slice.call(document.querySelectorAll('.idx__group'));

    function apply(mode) {
      var shown = 0;
      items.forEach(function (li) {
        var g = li.getAttribute('data-grade');
        var ok = mode === 'all' ||
                 (mode === 'researched' ? g !== 'stub' : g === mode);
        li.hidden = !ok;
        if (ok) shown++;
      });
      // hide a letter heading whose entries have all been filtered out
      groups.forEach(function (grp) {
        var any = grp.querySelector('.idx__item:not([hidden])');
        grp.hidden = !any;
      });
      if (count) {
        count.textContent = shown === items.length
          ? ''
          : 'Showing ' + shown + ' of ' + items.length + ' entries.';
      }
      try { history.replaceState(null, '', mode === 'all' ? location.pathname : '#' + mode); }
      catch (e) { /* file:// or blocked history — harmless */ }
    }

    bar.addEventListener('click', function (ev) {
      var btn = ev.target.closest('.filter__btn');
      if (!btn) return;
      bar.querySelectorAll('.filter__btn').forEach(function (b) { b.classList.remove('is-on'); });
      btn.classList.add('is-on');
      apply(btn.getAttribute('data-grade'));
    });

    var hash = (location.hash || '').replace('#', '');
    if (hash) {
      var preset = bar.querySelector('[data-grade="' + hash + '"]');
      if (preset) preset.click();
    }
  })();

  /* ------------------------------------------- the bench, read as a sequence

     BD 125 is a procession: the dead person addresses each judge in turn. The
     table shows all forty-two at once, which is useful and is not what the text
     does. This steps through them one at a time. */

  (function procession() {
    var start = document.getElementById('start-procession');
    var stage = document.getElementById('procession');
    if (!start || !stage) return;

    var seats = Array.prototype.slice.call(document.querySelectorAll('.seat'));
    var data = seats.map(function (li) {
      var name = li.querySelector('.seat__name');
      var place = li.querySelector('.seat__place');
      var sin = li.querySelector('.seat__sin');
      return {
        n: li.getAttribute('data-n'),
        name: name ? name.textContent.trim() : '',
        place: place ? place.textContent.trim() : '',
        sin: sin ? sin.textContent.trim() : '',
        missing: li.classList.contains('seat--lost'),
        thin: !!(sin && sin.classList.contains('seat__sin--none'))
      };
    });

    var i = 0;

    function draw() {
      var d = data[i];
      stage.innerHTML =
        '<div class="proc__card' + (d.missing ? ' proc__card--lost' : '') + '">' +
          '<p class="proc__n">Judge ' + d.n + ' of 42</p>' +
          '<h3 class="proc__name">' + d.name + '</h3>' +
          (d.place ? '<p class="proc__place">comes forth from ' + d.place + '</p>' : '') +
          '<p class="proc__sin">' + (d.sin || '') + '</p>' +
          (d.thin ? '<p class="proc__note">This declaration has not been recovered. ' +
                    'The 1901 anthology prints only the first twenty-five.</p>' : '') +
          (d.missing ? '<p class="proc__note">Number 16 was lost in the scan and has not ' +
                       'been reconstructed.</p>' : '') +
          '<div class="proc__bar"><span style="width:' +
            (((i + 1) / data.length) * 100).toFixed(1) + '%"></span></div>' +
          '<div class="proc__nav">' +
            '<button class="btn" data-step="-1"' + (i === 0 ? ' disabled' : '') + '>← Back</button>' +
            '<button class="btn btn--primary" data-step="1"' +
              (i === data.length - 1 ? ' disabled' : '') + '>Next judge →</button>' +
            '<button class="btn btn--quiet" data-step="0">See the whole bench</button>' +
          '</div>' +
        '</div>';
    }

    start.addEventListener('click', function () {
      stage.hidden = false;
      start.hidden = true;
      i = 0;
      draw();
      stage.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'center' });
    });

    stage.addEventListener('click', function (ev) {
      var btn = ev.target.closest('[data-step]');
      if (!btn) return;
      var step = parseInt(btn.getAttribute('data-step'), 10);
      if (step === 0) { stage.hidden = true; start.hidden = false; return; }
      i = Math.min(Math.max(i + step, 0), data.length - 1);
      draw();
    });

    document.addEventListener('keydown', function (ev) {
      if (stage.hidden) return;
      if (ev.key === 'ArrowRight') { i = Math.min(i + 1, data.length - 1); draw(); }
      if (ev.key === 'ArrowLeft') { i = Math.max(i - 1, 0); draw(); }
      if (ev.key === 'Escape') { stage.hidden = true; start.hidden = false; }
    });
  })();

})();
