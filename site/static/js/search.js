/* Client-side search over the whole corpus.
   The requirement (SITE-SPEC §5): it must index display names, headwords, AND
   every "also known as" variant. A reader typing "Auset" has to land on Isis,
   and a search that only matches display names throws away the entire point of
   the transliteration standard. */

(function () {
  var input = document.getElementById('q');
  var box = document.getElementById('results');
  if (!input || !box) return;

  var data = null, sel = -1;

  function norm(s) {
    return (s || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[̀-ͯ]/g, '')   // strip accents
      .replace(/[^a-z0-9 ]/g, '');       // strip ꜣ ꜥ ḥ, hyphens, punctuation
  }

  function load() {
    if (data) return Promise.resolve(data);
    return fetch('/search-index.json')
      .then(function (r) { return r.json(); })
      .then(function (j) {
        data = j.map(function (e) {
          return {
            s: e.s, n: e.n, e: e.e, g: e.g,
            kn: norm(e.n),
            kv: norm(e.v),
            variants: (e.v || '').split(/[;·]/).map(function (x) { return x.trim(); }).filter(Boolean)
          };
        });
        return data;
      });
  }

  function score(item, q) {
    if (item.kn === q) return 0;
    if (item.kn.indexOf(q) === 0) return 1;
    if (item.kv.indexOf(q) === 0) return 2;
    if (item.kn.indexOf(q) > -1) return 3;
    if (item.kv.indexOf(q) > -1) return 4;
    return -1;
  }

  /* If the hit came from a variant rather than the display name, say so —
     "Auset → Isis" is more useful than silently showing Isis. */
  function why(item, q) {
    if (item.kn.indexOf(q) > -1) return item.e || '';
    var hit = item.variants.find(function (v) { return norm(v).indexOf(q) > -1; });
    return hit ? 'matched “' + hit + '”' : (item.e || '');
  }

  function render(items, q) {
    if (!items.length) {
      box.innerHTML = '<p class="search__empty">No name matches that. Try a variant spelling — ' +
                      'Asar, Auset, Djehuty.</p>';
      box.hidden = false;
      return;
    }
    box.innerHTML = items.map(function (it, i) {
      return '<a href="/god/' + it.s + '/" data-i="' + i + '">' +
             '<span class="search__hit-name">' + it.n + '</span>' +
             '<span class="search__hit-why">' + why(it, q) + '</span></a>';
    }).join('');
    box.hidden = false;
    sel = -1;
  }

  function run() {
    var q = norm(input.value);
    if (q.length < 2) { box.hidden = true; return; }
    load().then(function (all) {
      var out = [];
      for (var i = 0; i < all.length; i++) {
        var sc = score(all[i], q);
        if (sc > -1) out.push([sc, all[i]]);
      }
      out.sort(function (a, b) { return a[0] - b[0] || a[1].n.length - b[1].n.length; });
      render(out.slice(0, 12).map(function (x) { return x[1]; }), q);
    });
  }

  var t;
  input.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 90); });
  input.addEventListener('focus', function () { if (input.value.length > 1) run(); });

  input.addEventListener('keydown', function (ev) {
    var links = box.querySelectorAll('a');
    if (!links.length || box.hidden) return;
    if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
      ev.preventDefault();
      sel += (ev.key === 'ArrowDown' ? 1 : -1);
      if (sel < 0) sel = links.length - 1;
      if (sel >= links.length) sel = 0;
      links.forEach(function (a) { a.classList.remove('is-sel'); });
      links[sel].classList.add('is-sel');
      links[sel].scrollIntoView({ block: 'nearest' });
    } else if (ev.key === 'Enter' && sel > -1) {
      ev.preventDefault();
      window.location = links[sel].getAttribute('href');
    } else if (ev.key === 'Escape') {
      box.hidden = true;
    }
  });

  document.addEventListener('click', function (ev) {
    if (!box.contains(ev.target) && ev.target !== input) box.hidden = true;
  });
})();
