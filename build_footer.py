"""فوتر موحّد لكل صفحات الموقع المكتوبة بإيد.

القاعدة (طلب المستخدم): عنصر واحد بس «مواقع شبكة إتقان» بيودّي على
https://sites.itqan-ifrs.com/ ، بعرض نص الصفحة، ومفيش أي روابط شبكة قديمة.

بيشتغل على أي <nav class="itqan-net"> موجود، وبيشيل بلوكات الشبكة القديمة
(#netFoot). آمن يتشغّل كل مرة (idempotent)، وبيتنادى في آخر كل سكربت بناء.
"""
import pathlib
import re

SITE = pathlib.Path('/downloads/riwaq-site')

NAV = (
    '<nav class="itqan-net" aria-label="مواقع شبكة إتقان" '
    'style="margin:28px 0 0;padding:16px 12px;border-top:1px solid rgba(128,128,128,.35);'
    'font-size:13px;line-height:1.9;text-align:center">'
    '<a href="https://sites.itqan-ifrs.com/" '
    'style="display:block;width:100%;box-sizing:border-box;padding:10px 12px;'
    'border:1px solid rgba(128,128,128,.35);border-radius:10px;color:inherit;'
    'text-decoration:none;font-weight:700;text-align:center">مواقع شبكة إتقان</a></nav>'
)

_NAV_RE = re.compile(r'<nav class="itqan-net".*?</nav>', re.S)
_NETFOOT_RE = re.compile(r'<div id="netFoot".*?</div>\s*', re.S)

TARGETS = [SITE / 'index.html', SITE / 'podcast' / 'index.html']


def apply_to(html):
    html = _NETFOOT_RE.sub('', html)
    html = _NAV_RE.sub(NAV, html)
    return html


def main():
    changed = []
    for p in TARGETS:
        if not p.exists():
            continue
        src = p.read_text(encoding='utf-8')
        out = apply_to(src)
        if out != src:
            p.write_text(out, encoding='utf-8')
            changed.append(str(p.relative_to(SITE)))
    print('footer:', ', '.join(changed) if changed else 'no change')
    return changed


if __name__ == '__main__':
    main()
