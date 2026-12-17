/* علامة القارئ — يحفظ آخر فصل وآخر موضع تمرير في المتصفح نفسه (localStorage). */
(function () {
  var bar = document.getElementById('resumeBar');
  var holder = document.getElementById('reader');
  if (!bar && !holder) return;

  function key(book) { return 'riwaq:read:' + book; }
  function get(book) {
    try { return JSON.parse(localStorage.getItem(key(book)) || 'null'); } catch (e) { return null; }
  }
  function set(book, o) {
    try { localStorage.setItem(key(book), JSON.stringify(o)); } catch (e) {}
  }
  function clear(book) {
    try { localStorage.removeItem(key(book)); } catch (e) {}
  }
  function pct() {
    var h = document.documentElement;
    var max = h.scrollHeight - window.innerHeight;
    return max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
  }

  /* ---------- صفحة فصل ---------- */
  if (holder) {
    var book = holder.getAttribute('data-book');
    var ch = parseInt(holder.getAttribute('data-ch'), 10) || 1;
    var total = parseInt(holder.getAttribute('data-total'), 10) || 1;
    var timer = null;

    function save() {
      if (timer) return;
      timer = setTimeout(function () {
        timer = null;
        var p = get(book) || {};
        p.ch = ch; p.pos = pct(); p.total = total; p.ts = Date.now();
        set(book, p);
      }, 900);
    }
    window.addEventListener('scroll', save, { passive: true });
    window.addEventListener('beforeunload', function () {
      var p = get(book) || {};
      p.ch = ch; p.pos = pct(); p.total = total; p.ts = Date.now();
      set(book, p);
    });

    var saved = get(book);
    var q = /[?&]resume=1/.test(location.search);
    if (q && saved && saved.ch === ch) {
      window.addEventListener('load', function () {
        var h = document.documentElement;
        var max = h.scrollHeight - window.innerHeight;
        if (max > 0) window.scrollTo(0, Math.round((saved.pos || 0) * max));
      });
    }

    if (bar && saved && saved.ch && saved.ch !== ch) {
      var back = 'chapter-' + saved.ch + '.html?resume=1';
      bar.innerHTML = '<span>آخر موضع لك في الفصل ' + saved.ch + ' من ' + total + '</span>' +
        '<a class="btn sm" href="' + back + '">روح له</a>' +
        '<button type="button" class="btn sm ghost" id="clearProg">ابدأ من الأول</button>';
      bar.hidden = false;
      document.getElementById('clearProg').addEventListener('click', function () {
        clear(book); bar.hidden = true;
      });
    }
  }

  /* ---------- صفحة الكتاب (الغلاف) ---------- */
  if (bar && bar.getAttribute('data-cover') === '1') {
    var bslug = bar.getAttribute('data-book');
    var titles = {};
    try { titles = JSON.parse(bar.getAttribute('data-titles') || '{}'); } catch (e) {}
    var sv = get(bslug);
    if (sv && sv.ch) {
      var label = titles[sv.ch] ? ('الفصل ' + sv.ch + ': ' + titles[sv.ch]) : ('الفصل ' + sv.ch);
      bar.innerHTML = '<span>كمّل من حيث وقفت — ' + label + '</span>' +
        '<a class="btn sm" href="/tarjama/' + bslug + '/chapter-' + sv.ch + '.html?resume=1">كمّل القراءة</a>' +
        '<button type="button" class="btn sm ghost" id="clearProg">ابدأ من الأول</button>';
      bar.hidden = false;
      document.getElementById('clearProg').addEventListener('click', function () {
        clear(bslug); bar.hidden = true;
      });
    }
  }
})();
