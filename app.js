const SECTIONS = [
    { id: 'turath', name: 'كتب عربية وتراث', short: 'كتب عربية', blurb: 'أمهات الكتب في الأدب والتاريخ والفكر واللغة، بنصوصها الكاملة.' },
    { id: 'riwayat', name: 'روايات', short: 'روايات', blurb: 'روايات عربية من زمن انتهاء حقوقها، وروايات مترجمة قديمة.' },
    { id: 'qisas', name: 'قصص قصيرة ونصوص', short: 'قصص قصيرة', blurb: 'قصص ومقالات ورسائل أدبية كاملة النص.' },
    { id: 'ajnabi', name: 'ركن الروايات الأجنبية', short: 'روايات أجنبية', blurb: 'كلاسيكيات عالمية بنصها الأصلي، مع تعريف عربي لكل عمل.' },
    { id: 'shir', name: 'شعر ودواوين', short: 'شعر', blurb: 'دواوين ومختارات شعرية من التراث.' },
    { id: 'mutarjama', name: 'ترجمات قديمة', short: 'ترجمات', blurb: 'ترجمات عربية انتهت مدة حماية حقوقها.' },
];
const SECTION_NAME = Object.fromEntries(SECTIONS.map((s) => [s.id, s.name]));
const SITE = location.origin + location.pathname.replace(/index\.html$/, '');

const state = {
    books: [],
    byId: {},
    dl: {},
    q: '',
    topic: '',
    limit: 24,
    text: null,
    page: 0,
};

const store = {
    get(key, fallback) {
        try {
            const v = localStorage.getItem(key);
            return v === null ? fallback : JSON.parse(v);
        } catch (e) {
            return fallback;
        }
    },
    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (e) {}
    },
};

const nf = (n) => Number(n).toLocaleString('ar-EG');
const esc = (s) =>
    String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const hasText = (b) => Boolean(b.chapters && b.chapters > 0);
const textBooks = () => state.books.filter(hasText);
const words = () => textBooks().reduce((s, b) => s + (b.words || 0), 0);
const inSection = (id) => state.books.filter((b) => b.section === id);

/* ---------- pieces ---------- */

function cover(b, big) {
    const tone = b.section === 'shir' ? 'is-gold' : b.section === 'ajnabi' ? 'is-ink' : 'is-navy';
    return `<div class="cover ${tone} ${big ? 'is-big' : ''}" aria-hidden="true">
        <span class="cover-mark">رواق</span>
        <span class="cover-title">${esc(b.title)}</span>
        <span class="cover-author">${esc(b.author)}</span>
    </div>`;
}

function bookRow(b) {
    return `<a class="row" href="#/book/${encodeURIComponent(b.id)}">
        ${cover(b)}
        <span class="row-body">
            <span class="row-title">${esc(b.title)}</span>
            <span class="row-author">${esc(b.author)}</span>
            <span class="row-meta">${hasText(b) ? nf(b.words || 0) + ' كلمة' : 'تعريف بالكتاب فقط'}</span>
        </span>
    </a>`;
}

function searchBooks(q) {
    const t = q.trim();
    if (!t) return [];
    return state.books.filter(
        (b) =>
            b.title.includes(t) ||
            b.author.includes(t) ||
            (b.topic || '').includes(t) ||
            (b.subjects || '').toLowerCase().includes(t.toLowerCase()),
    );
}

/* ---------- views ---------- */

function viewHome() {
    const featured = [];
    const wanted = ['البخلاء', 'كليلة ودمنة', 'مقدمة ابن خلدون', 'رسالة الغفران', 'حي بن يقظان', 'رحلة ابن بطوطة'];
    for (const w of wanted) {
        const f = textBooks().find((b) => b.title === w);
        if (f) featured.push(f);
    }
    for (const b of textBooks()) {
        if (featured.length >= 6) break;
        if (!featured.includes(b)) featured.push(b);
    }
    return `<header class="hero">
        <div class="brand">
            <img class="logo" src="logo.jpg" alt="شعار رواق" />
            <div><span class="name">رواق</span><span class="tag">عالم من الكتب بين يديك</span></div>
        </div>
        <h1 class="hero-title">اقرأ من رواق</h1>
        <p class="hero-text">مكتبة عربية للنصوص الحرة: كتب تراثية وكلاسيكيات عالمية انتهت مدة حماية حقوقها، بنصوصها الكاملة وواجهة قراءة مريحة.</p>
        <div class="search"><input id="q" type="search" placeholder="ابحث باسم كتاب أو مؤلف" aria-label="بحث" /></div>
        <div id="qres"></div>
        <div class="stats">
            <div><b>${nf(state.books.length)}</b><span>عنوان في الفهرس</span></div>
            <div><b>${nf(textBooks().length)}</b><span>كتاب بنص كامل</span></div>
            <div><b>${nf(words())}</b><span>كلمة للقراءة</span></div>
        </div>
    </header>
    <section class="block">
        <h2 class="block-title">الأقسام</h2>
        <div class="sections">
            ${SECTIONS.map(
                (s) => `<a class="section-card" href="#/section/${s.id}">
                    <span class="section-name">${esc(s.name)}</span>
                    <span class="section-count">${nf(inSection(s.id).length)} عنوان</span>
                    <span class="section-blurb">${esc(s.blurb)}</span>
                </a>`,
            ).join('')}
        </div>
    </section>
    <section class="block">
        <h2 class="block-title">مختارات للقراءة الآن</h2>
        <div class="grid">
            ${featured
                .slice(0, 6)
                .map(
                    (b) => `<a class="card" href="#/book/${encodeURIComponent(b.id)}">
                        ${cover(b)}
                        <span class="card-title">${esc(b.title)}</span>
                        <span class="card-meta">${esc(b.author)}</span>
                    </a>`,
                )
                .join('')}
        </div>
    </section>
    <p class="note">كل نص منشور هنا إما أن مدة حماية حقوقه انتهت، أو أنه منشور بترخيص حر من مصدره. الكتب التي لم تتأكد حالتها لا تُنشر نصوصها. <a href="#/about">سياسة الحقوق والمصادر</a></p>`;
}

function viewSection(id) {
    const section = SECTIONS.find((s) => s.id === id);
    if (!section) return `<div class="block"><h1 class="h1">قسم غير موجود</h1><a class="btn" href="#/">العودة للرئيسية</a></div>`;
    const all = inSection(id);
    const counts = {};
    for (const b of all) counts[b.topic] = (counts[b.topic] || 0) + 1;
    const topics = Object.keys(counts)
        .sort((a, b) => counts[b] - counts[a])
        .slice(0, 8);
    let list = all;
    if (state.topic) list = list.filter((b) => b.topic === state.topic);
    const term = state.q.trim();
    if (term)
        list = list.filter(
            (b) =>
                b.title.includes(term) ||
                b.author.includes(term) ||
                (b.subjects || '').toLowerCase().includes(term.toLowerCase()),
        );
    return `<nav class="crumbs"><a href="#/">رواق</a><span>/</span><span>${esc(section.name)}</span></nav>
    <h1 class="h1">${esc(section.name)}</h1>
    <p class="lead">${esc(section.blurb)}</p>
    <p class="count">${nf(list.length)} من ${nf(all.length)} عنوان</p>
    <div class="search"><input id="sq" type="search" value="${esc(state.q)}" placeholder="ابحث داخل ${esc(section.short)}" aria-label="بحث" /></div>
    ${
        topics.length > 1
            ? `<div class="chips">
                <button type="button" class="chip ${state.topic ? '' : 'is-on'}" data-topic="">الكل</button>
                ${topics.map((t) => `<button type="button" class="chip ${state.topic === t ? 'is-on' : ''}" data-topic="${esc(t)}">${esc(t)} · ${counts[t]}</button>`).join('')}
            </div>`
            : ''
    }
    <div class="list">${list.slice(0, state.limit).map(bookRow).join('')}</div>
    ${list.length === 0 ? '<p class="empty">لا كتب بهذا الوصف.</p>' : ''}
    ${list.length > state.limit ? `<button type="button" class="more" id="more">اعرض المزيد</button>` : ''}`;
}

function viewBook(id) {
    const b = state.byId[id];
    if (!b) return `<div class="block"><h1 class="h1">الكتاب غير موجود</h1><a class="btn" href="#/">العودة للرئيسية</a></div>`;
    const text = hasText(b);
    const file = state.dl[b.id];
    return `<nav class="crumbs"><a href="#/">رواق</a><span>/</span><a href="#/section/${b.section}">${esc(SECTION_NAME[b.section])}</a></nav>
    <div class="book-top">
        ${cover(b, true)}
        <div class="book-head">
            <h1 class="h1">${esc(b.title)}</h1>
            <p class="book-author">${esc(b.author)}</p>
            <p class="book-topic">${esc(b.topic)}</p>
            ${text ? `<a class="btn" href="#/read/${encodeURIComponent(b.id)}">ابدأ القراءة</a>` : ''}
        </div>
    </div>
    <dl class="facts">
        <div><dt>المؤلف</dt><dd>${esc(b.author)}</dd></div>
        <div><dt>سنة وفاة المؤلف</dt><dd>${b.died ? nf(b.died) + 'م' : 'غير مسجلة في المصدر'}</dd></div>
        <div><dt>القسم</dt><dd>${esc(SECTION_NAME[b.section])}</dd></div>
        ${b.lang ? `<div><dt>اللغة الأصلية</dt><dd>${esc(b.lang)}</dd></div>` : ''}
        ${b.issued ? `<div><dt>تاريخ إصدار نسخة المصدر</dt><dd>${esc(b.issued)}</dd></div>` : ''}
        ${text ? `<div><dt>حجم النص</dt><dd>${nf(b.words || 0)} كلمة في ${nf(b.chapters || 0)} فصل</dd></div>` : ''}
        <div><dt>المصدر</dt><dd>${esc(b.provider)}</dd></div>
        <div><dt>الترخيص</dt><dd>${esc(b.license)}</dd></div>
    </dl>
    ${
        text
            ? `<section class="block"><h2 class="block-title">الفصول</h2><ol class="toc" id="toc"></ol></section>`
            : `<div class="callout"><b>لا نص منشور لهذا الكتاب على رواق.</b><p>هذه صفحة تعريف فقط: المؤلف والعمل ومعلومات المصدر. النص الأصلي الكامل متاح مجانًا على ${esc(b.provider)}، ولا ننشر ترجمة عربية حديثة لأن حقوقها للمترجم والناشر.</p></div>`
    }
    <div class="actions">
        ${text && file ? `<a class="btn" href="dl/${encodeURIComponent(file)}" download="${esc(b.title)}.pdf">حمّل الكتاب (PDF)</a>` : ''}
        <button type="button" class="btn btn-ghost" id="share">شارك الكتاب</button>
    </div>
    <p id="sharemsg" class="sharemsg"></p>
    ${text ? `<p class="dlnote">التحميل مجاني وللاستخدام الشخصي. ملف PDF يفتح على الموبايل بدون إنترنت، وفي آخره المصدر والترخيص فاذكرهما إن أعدت النشر.</p>` : ''}
    <p class="src"><a href="${esc(b.source)}" target="_blank" rel="noreferrer">صفحة المصدر على ${esc(b.provider)}</a></p>`;
}

function paginate(chapters) {
    const pages = [];
    chapters.forEach((ch, ci) => {
        let buf = [];
        let size = 0;
        for (const p of ch.p) {
            buf.push(p);
            size += p.length;
            if (size > 1500) {
                pages.push({ ci, title: ch.t, paras: buf });
                buf = [];
                size = 0;
            }
        }
        if (buf.length) pages.push({ ci, title: ch.t, paras: buf });
    });
    return pages;
}

function para(p) {
    if (p.indexOf('\n') >= 0) {
        const lines = p.split('\n').map((s) => s.trim()).filter(Boolean);
        if (lines.length === 2) return `<div class="bayt"><span>${esc(lines[0])}</span><span>${esc(lines[1])}</span></div>`;
        return `<div class="bayt-lines">${lines.map((l) => `<span>${esc(l)}</span>`).join('')}</div>`;
    }
    return `<p>${esc(p)}</p>`;
}

const THEME_LABEL = { day: 'نهاري', sepia: 'ورقي', night: 'ليلي' };

function viewReader(b) {
    if (!state.text) return '<p class="loading">جارٍ تحميل النص…</p>';
    const pages = paginate(state.text.chapters);
    const total = pages.length;
    const i = Math.min(Math.max(state.page, 0), total - 1);
    const page = pages[i];
    const pct = total ? Math.round(((i + 1) / total) * 100) : 0;
    const rtheme = store.get('riwaq.readerTheme', 'day');
    const font = store.get('riwaq.font', 19);
    return `<div class="reader is-${rtheme}" id="reader">
        <div class="reader-bar">
            <a class="reader-back" href="#/book/${encodeURIComponent(b.id)}">رجوع</a>
            <span class="reader-title">${esc(b.title)}</span>
        </div>
        <div class="progress" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><span style="width:${pct}%"></span></div>
        <div class="reader-tools">
            <div class="tool-group" aria-label="حجم الخط">
                <button type="button" id="fontdown" aria-label="تصغير الخط">أ−</button>
                <button type="button" id="fontup" aria-label="تكبير الخط">أ+</button>
            </div>
            <div class="tool-group" aria-label="وضع القراءة">
                ${['day', 'sepia', 'night']
                    .map((t) => `<button type="button" class="rtheme ${rtheme === t ? 'is-on' : ''}" data-rtheme="${t}">${THEME_LABEL[t]}</button>`)
                    .join('')}
            </div>
        </div>
        <p class="reader-meta">${esc(page.title)} · صفحة ${nf(i + 1)} من ${nf(total)} · ${pct}% · حجم الخط ${nf(font)} · وضع ${THEME_LABEL[rtheme]}</p>
        <article class="reader-text" style="font-size:${font}px">${page.paras.map(para).join('')}</article>
        <div class="reader-nav">
            <button type="button" id="prev" aria-label="الصفحة السابقة" ${i === 0 ? 'disabled' : ''}>السابق</button>
            <button type="button" id="next" aria-label="الصفحة التالية" ${i >= total - 1 ? 'disabled' : ''}>التالي</button>
        </div>
        <p class="reader-saved">يُحفظ موضعك تلقائيًا في هذا الجهاز.</p>
    </div>`;
}

function viewAbout() {
    return `<nav class="crumbs"><a href="#/">رواق</a><span>/</span><span>الحقوق والمصادر</span></nav>
    <h1 class="h1">سياسة الحقوق والمصادر</h1>
    <div class="prose">
        <p>رواق لا ينشر إلا نصًا انتهت مدة حماية حقوقه أو نصًا منشورًا بترخيص حر. لكل كتاب صفحة تذكر المؤلف وسنة وفاته والمصدر والترخيص ورابط المصدر.</p>
        <p>النصوص العربية مأخوذة من ويكي مصدر، حيث تُنشر النصوص التراثية في الملكية العامة وبنصوص موسومة برخصة المشاع الإبداعي. أما الروايات الأجنبية في هذا الموقع فهي نصوص أصلية بلغاتها من مشروع جوتنبرج، مع تعريف عربي، لأن الترجمات العربية الحديثة محمية بحقوق المترجم والناشر ولا ننشرها.</p>
        <p>أي عمل لم تتأكد حالة حقوقه لا يُعرض له نص، بل صفحة تعريف بالمؤلف والكتاب ومعلومات المصدر فقط.</p>
    </div>
    <dl class="facts">
        <div><dt>العناوين في الفهرس</dt><dd>${nf(state.books.length)}</dd></div>
        <div><dt>كتب بنص كامل على الموقع</dt><dd>${nf(textBooks().length)}</dd></div>
        <div><dt>مجموع كلمات النصوص</dt><dd>${nf(words())}</dd></div>
    </dl>`;
}

/* ---------- router ---------- */

function parse() {
    const h = location.hash.replace(/^#\/?/, '');
    return h.split('/').filter(Boolean).map(decodeURIComponent);
}

async function route() {
    const parts = parse();
    const app = document.getElementById('app');
    let html = '';
    if (parts.length === 0) {
        html = viewHome();
    } else if (parts[0] === 'about') {
        html = viewAbout();
    } else if (parts[0] === 'section') {
        html = viewSection(parts[1] || '');
    } else if (parts[0] === 'book') {
        html = viewBook(parts[1] || '');
    } else if (parts[0] === 'read') {
        const b = state.byId[parts[1] || ''];
        if (!b) {
            html = `<div class="block"><h1 class="h1">الكتاب غير موجود</h1><a class="btn" href="#/">العودة للرئيسية</a></div>`;
        } else {
            const key = 'riwaq.text.' + b.id;
            state.text = null;
            state.page = 0;
            html = viewReader(b);
            app.innerHTML = html;
            wire(parts, b);
            try {
                const cached = sessionStorage.getItem(key);
                const data = cached ? JSON.parse(cached) : await (await fetch('data/texts/' + encodeURIComponent(b.id) + '.json')).json();
                if (!cached) {
                    try {
                        sessionStorage.setItem(key, JSON.stringify(data));
                    } catch (e) {}
                }
                state.text = data;
                const pos = store.get('riwaq.pos', {});
                state.page = Number(pos[b.id] || 0) || 0;
            } catch (e) {
                state.text = null;
            }
            app.innerHTML = viewReader(b);
            wire(parts, b);
            return;
        }
    } else {
        html = viewHome();
    }
    app.innerHTML = html;
    wire(parts, null);
}

function wire(parts, readerBook) {
    const app = document.getElementById('app');
    const q = document.getElementById('q');
    if (q) {
        q.addEventListener('input', () => {
            const res = searchBooks(q.value).slice(0, 20);
            document.getElementById('qres').innerHTML = q.value
                ? `<div class="results"><p class="results-count">${nf(res.length)} نتيجة</p>${res
                      .map(
                          (b) => `<a class="result" href="#/book/${encodeURIComponent(b.id)}">
                        <span class="result-title">${esc(b.title)}</span>
                        <span class="result-meta">${esc(b.author)} · ${esc(SECTION_NAME[b.section])}</span></a>`,
                      )
                      .join('')}${res.length === 0 ? '<p class="empty">لا نتائج مطابقة.</p>' : ''}</div>`
                : '';
        });
    }
    const sq = document.getElementById('sq');
    if (sq) {
        sq.addEventListener('input', () => {
            state.q = sq.value;
            state.limit = 24;
            const scrollY = window.scrollY;
            const list = document.querySelector('.list');
            const counts = document.querySelector('.count');
            const section = SECTIONS.find((s) => s.id === parts[1]);
            if (section) {
                const html = viewSection(section.id);
                const tmp = document.createElement('div');
                tmp.innerHTML = html;
                const newList = tmp.querySelector('.list');
                const newCount = tmp.querySelector('.count');
                if (list && newList) list.innerHTML = newList.innerHTML;
                if (counts && newCount) counts.textContent = newCount.textContent;
                const more = document.getElementById('more');
                if (more && !tmp.querySelector('#more')) more.remove();
            }
            window.scrollTo(0, scrollY);
        });
    }
    app.querySelectorAll('.chip').forEach((chip) => {
        chip.addEventListener('click', () => {
            state.topic = chip.getAttribute('data-topic') || '';
            state.limit = 24;
            const section = SECTIONS.find((s) => s.id === parts[1]);
            if (section) {
                document.getElementById('app').innerHTML = viewSection(section.id);
                wire(parts, null);
            }
        });
    });
    const more = document.getElementById('more');
    if (more) {
        more.addEventListener('click', () => {
            state.limit += 36;
            const section = SECTIONS.find((s) => s.id === parts[1]);
            if (section) {
                document.getElementById('app').innerHTML = viewSection(section.id);
                wire(parts, null);
            }
        });
    }
    if (parts[0] === 'book') {
        const b = state.byId[parts[1] || ''];
        const toc = document.getElementById('toc');
        if (b && toc && hasText(b)) {
            fetch('data/texts/' + encodeURIComponent(b.id) + '.json')
                .then((r) => r.json())
                .then((d) => {
                    toc.innerHTML = d.chapters
                        .map((c, i) => `<li><a href="#/read/${encodeURIComponent(b.id)}/${i}">${esc(c.t)}</a></li>`)
                        .join('');
                })
                .catch(() => {
                    toc.innerHTML = '<li class="toc-loading">الفهرس غير متاح.</li>';
                });
        }
        const share = document.getElementById('share');
        if (share && b) {
            share.addEventListener('click', async () => {
                const url = SITE + '#/book/' + encodeURIComponent(b.id);
                const msg = document.getElementById('sharemsg');
                if (navigator.share) {
                    try {
                        await navigator.share({ title: b.title, text: b.title + ' — ' + b.author + ' · من مكتبة رواق', url });
                        msg.textContent = 'تم فتح نافذة المشاركة.';
                        return;
                    } catch (e) {
                        if (e && e.name === 'AbortError') {
                            msg.textContent = 'أُلغيت المشاركة.';
                            return;
                        }
                    }
                }
                try {
                    await navigator.clipboard.writeText(url);
                    msg.textContent = 'تم نسخ رابط الكتاب: ' + url;
                } catch (e) {
                    msg.textContent = 'رابط الكتاب: ' + url;
                }
            });
        }
    }
    if (parts[0] === 'read' && readerBook) {
        const go = (delta) => {
            const pages = paginate(state.text.chapters);
            const next = Math.min(Math.max(state.page + delta, 0), pages.length - 1);
            state.page = next;
            const pos = store.get('riwaq.pos', {});
            pos[readerBook.id] = next;
            store.set('riwaq.pos', pos);
            document.getElementById('app').innerHTML = viewReader(readerBook);
            wire(parts, readerBook);
            window.scrollTo(0, 0);
        };
        const prev = document.getElementById('prev');
        const next = document.getElementById('next');
        if (prev) prev.addEventListener('click', () => go(-1));
        if (next) next.addEventListener('click', () => go(1));
        const fu = document.getElementById('fontup');
        const fd = document.getElementById('fontdown');
        if (fu) fu.addEventListener('click', () => {
            store.set('riwaq.font', Math.min(30, store.get('riwaq.font', 19) + 2));
            document.getElementById('app').innerHTML = viewReader(readerBook);
            wire(parts, readerBook);
        });
        if (fd) fd.addEventListener('click', () => {
            store.set('riwaq.font', Math.max(15, store.get('riwaq.font', 19) - 2));
            document.getElementById('app').innerHTML = viewReader(readerBook);
            wire(parts, readerBook);
        });
        document.querySelectorAll('.rtheme').forEach((btn) => {
            btn.addEventListener('click', () => {
                store.set('riwaq.readerTheme', btn.getAttribute('data-rtheme'));
                document.getElementById('app').innerHTML = viewReader(readerBook);
                wire(parts, readerBook);
            });
        });
    }
    const themeBtn = document.getElementById('themebtn');
    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            const night = store.get('riwaq.theme', 'day') === 'night';
            store.set('riwaq.theme', night ? 'day' : 'night');
            applyTheme();
        });
    }
}

function applyTheme() {
    const night = store.get('riwaq.theme', 'day') === 'night';
    document.body.classList.toggle('night', night);
    const btn = document.getElementById('themebtn');
    if (btn) {
        btn.textContent = night ? 'الوضع النهاري ☀' : 'الوضع الليلي ☾';
        btn.setAttribute('aria-label', night ? 'الوضع النهاري' : 'الوضع الليلي');
    }
}

async function boot() {
    const [books, dl] = await Promise.all([fetch('data/books.json').then((r) => r.json()), fetch('data/dl_index.json').then((r) => r.json())]);
    state.books = books;
    state.byId = Object.fromEntries(books.map((b) => [b.id, b]));
    state.dl = dl;
    applyTheme();
    window.addEventListener('hashchange', () => {
        state.q = '';
        state.topic = '';
        state.limit = 24;
        route();
    });
    route();
}

boot();
