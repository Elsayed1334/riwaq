/* قائمة القراءة — تُحفظ في المتصفح (localStorage)، بلا تسجيل دخول. */
(function () {
  var KEY = 'riwaq:list';
  function read() {
    try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { return []; }
  }
  function write(list) {
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) {}
  }
  function has(slug) {
    return read().some(function (x) { return x.slug === slug; });
  }
  var btn = document.getElementById('readBtn');
  if (btn) {
    var slug = btn.getAttribute('data-slug');
    var title = btn.getAttribute('data-title');
    function paint() {
      var on = has(slug);
      btn.classList.toggle('on', on);
      btn.textContent = on ? '✓ في قائمة القراءة — إزالة' : 'أضف إلى قائمة القراءة';
    }
    btn.addEventListener('click', function () {
      var list = read();
      if (has(slug)) {
        write(list.filter(function (x) { return x.slug !== slug; }));
      } else {
        list.push({ slug: slug, title: title });
        write(list);
      }
      paint();
    });
    paint();
  }
})();
