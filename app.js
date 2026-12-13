const SECTIONS = [
    { id: 'turath', ar: 'كتب عربية وتراث', en: 'Arabic books and heritage', arShort: 'كتب عربية', enShort: 'Arabic books', blurbAr: 'أمهات الكتب في الأدب والتاريخ والفكر واللغة، بنصوصها الكاملة.', blurbEn: 'Core works of Arabic literature, history, thought and language, in full.' },
    { id: 'riwayat', ar: 'روايات', en: 'Novels', arShort: 'روايات', enShort: 'Novels', blurbAr: 'روايات عربية من زمن انتهاء حقوقها، وروايات مترجمة قديمة.', blurbEn: 'Arabic novels from the public-domain era, and older translated novels.' },
    { id: 'qisas', ar: 'قصص قصيرة ونصوص', en: 'Short stories and texts', arShort: 'قصص قصيرة', enShort: 'Short stories', blurbAr: 'قصص ومقالات ورسائل أدبية كاملة النص.', blurbEn: 'Short stories, essays and literary letters in full.' },
    { id: 'ajnabi', ar: 'ركن الروايات الأجنبية', en: 'Foreign novels', arShort: 'روايات أجنبية', enShort: 'Foreign novels', blurbAr: 'كلاسيكيات عالمية بنصها الأصلي، مع تعريف عربي لكل عمل.', blurbEn: 'World classics in their original language, with an introduction to each.' },
    { id: 'shir', ar: 'شعر ودواوين', en: 'Poetry', arShort: 'شعر', enShort: 'Poetry', blurbAr: 'دواوين ومختارات شعرية من التراث.', blurbEn: 'Poetry collections and anthologies from the Arabic tradition.' },
    { id: 'mutarjama', ar: 'ترجمات قديمة', en: 'Old translations', arShort: 'ترجمات', enShort: 'Translations', blurbAr: 'ترجمات عربية انتهت مدة حماية حقوقها.', blurbEn: 'Arabic translations whose copyright term has ended.' },
];

const state = { books: [], byId: {}, dl: {}, i18n: {}, q: '', topic: '', limit: 24, text: null, page: 0, lang: 'ar' };

const store = {
    get(k, f) { try { const v = localStorage.getItem(k); return v === null ? f : JSON.parse(v); } catch (e) { return f; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
};

const isEn = () => state.lang === 'en';
const t = (ar, en) => (isEn() ? en : ar);
const nf = (n) => Number(n).toLocaleString(isEn() ? 'en-US' : 'ar-EG');
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const hasText = (b) => Boolean(b.chapters && b.chapters > 0);
const textBooks = () => state.books.filter(hasText);
const words = () => textBooks().reduce((s, b) => s + (b.words || 0), 0);
const inSection = (id) => state.books.filter((b) => b.section === id);
const secName = (id) => { const s = SECTIONS.find((x) => x.id === id); return s ? t(s.ar, s.en) : id; };
const i18 = (b) => state.i18n[b.id] || {};
const bTitle = (b) => t(b.title, i18(b).title_en || b.title);
const bAuthor = (b) => t(b.author, i18(b).author_en || b.author);
const bTopic = (b) => t(b.topic, i18(b).topic_en || b.topic);

function cover(b, big) {
    const tone = b.section === 'shir' ? 'is-gold' : b.section === 'ajnabi' ? 'is-ink' : 'is-navy';
    return `<div class="cover ${tone} ${big ? 'is-big' : ''}" aria-hidden="true">
        <span class="cover-mark">${t('رواق', 'RIWAQ')}</span>
        <span class="cover-title" dir="${isEn() && b.section === 'ajnabi' ? 'ltr' : 'rtl'}">${esc(bTitle(b))}</span>
        <span class="cover-author">${esc(bAuthor(b))}</span>
    </div>`;
}

function bookRow(b) {
    return `<a class="row" href="#/book/${encodeURIComponent(b.id)}">
        ${cover(b)}
        <span class="row-body">
            <span class="row-title">${esc(bTitle(b))}</span>
            <span class="row-author">${esc(bAuthor(b))}</span>
            <span class="row-meta">${hasText(b) ? nf(b.words || 0) + t(' كلمة', ' words') : t('تعريف بالكتاب فقط', 'Introduction only')}</span>
        </span>
    </a>`;
}

function searchBooks(q) {
    const term = q.trim().toLowerCase();
    if (!term) return [];
    return state.books.filter((b) => {
        const en = i18(b);
        return (
            b.title.includes(term) ||
            b.author.includes(term) ||
            (b.topic || '').includes(term) ||
            String(en.title_en || '').toLowerCase().includes(term) ||
            String(en.author_en || '').toLowerCase().includes(term) ||
            String(b.subjects || '').toLowerCase().includes(term)
        );
    });
}

function viewHome() {
    const featured = [];
    for (const w of ['البخلاء', 'كليلة ودمنة', 'مقدمة ابن خلدون', 'رسالة الغفران', 'حي بن يقظان', 'رحلة ابن بطوطة']) {
        const f = textBooks().find((b) => b.title === w);
        if (f) featured.push(f);
    }
    for (const b of textBooks()) {
        if (featured.length >= 6) break;
        if (!featured.includes(b)) featured.push(b);
    }
    return `<header class="hero">
        <div class="brand">
            <img class="logo" src="logo.jpg" alt="${t('شعار رواق', 'Riwaq logo')}" />
            <div><span class="name">${t('رواق', 'Riwaq')}</span><span class="tag">${t('عالم من الكتب بين يديك', 'A world of books in your hands')}</span></div>
        </div>
        <h1 class="hero-title">${t('اقرأ من رواق', 'Read from Riwaq')}</h1>
        <p class="hero-text">${t(
            'مكتبة عربية للنصوص الحرة: كتب تراثية وكلاسيكيات عالمية انتهت مدة حماية حقوقها، بنصوصها الكاملة وواجهة قراءة مريحة.',
            'A library of free texts: Arabic heritage and world classics whose copyright has expired, in full, with a comfortable reader.',
        )}</p>
        <div class="search"><input id="q" type="search" placeholder="${t('ابحث باسم كتاب أو مؤلف', 'Search by title or author')}" aria-label="${t('بحث', 'Search')}" /></div>
        <div id="qres"></div>
        <div class="stats">
            <div><b>${nf(state.books.length)}</b><span>${t('عنوان في الفهرس', 'titles in the catalogue')}</span></div>
            <div><b>${nf(textBooks().length)}</b><span>${t('كتاب بنص كامل', 'books in full')}</span></div>
            <div><b>${nf(words())}</b><span>${t('كلمة للقراءة', 'words to read')}</span></div>
        </div>
    </header>
    <section class="block">
        <h2 class="block-title">${t('الأقسام', 'Sections')}</h2>
        <div class="sections">
            ${SECTIONS.map(
                (s) => `<a class="section-card" href="#/section/${s.id}">
                    <span class="section-name">${esc(t(s.ar, s.en))}</span>
                    <span class="section-count">${nf(inSection(s.id).length)} ${t('عنوان', 'titles')}</span>
                    <span class="section-blurb">${esc(t(s.blurbAr, s.blurbEn))}</span>
                </a>`,
            ).join('')}
        </div>
    </section>
    <section class="block">
        <h2 class="block-title">${t('مختارات للقراءة الآن', 'Selected for reading now')}</h2>
        <div class="grid">
            ${featured
                .slice(0, 6)
                .map(
                    (b) => `<a class="card" href="#/book/${encodeURIComponent(b.id)}">
                        ${cover(b)}
                        <span class="card-title">${esc(bTitle(b))}</span>
                        <span class="card-meta">${esc(bAuthor(b))}</span>
                    </a>`,
                )
                .join('')}
        </div>
    </section>
    <p class="note">${t(
        'كل نص منشور هنا إما أن مدة حماية حقوقه انتهت، أو أنه منشور بترخيص حر من مصدره. الكتب التي لم تتأكد حالتها لا تُنشر نصوصها.',
        'Every text here is either out of copyright or published under a free licence by its source. Works whose status is unconfirmed are listed without text.',
    )} <a href="#/about">${t('سياسة الحقوق والمصادر', 'Rights and sources')}</a></p>`;
}

function viewSection(id) {
    const section = SECTIONS.find((s) => s.id === id);
    if (!section) return `<div class="block"><h1 class="h1">${t('قسم غير موجود', 'Section not found')}</h1><a class="btn" href="#/">${t('العودة للرئيسية', 'Back home')}</a></div>`;
    const all = inSection(id);
    const counts = {};
    for (const b of all) counts[bTopic(b)] = (counts[bTopic(b)] || 0) + 1;
    const topics = Object.keys(counts).sort((a, b) => counts[b] - counts[a]).slice(0, 8);
    let list = all;
    if (state.topic) list = list.filter((b) => bTopic(b) === state.topic);
    const term = state.q.trim().toLowerCase();
    if (term)
        list = list.filter((b) => {
            const en = i18(b);
            return (
                b.title.includes(term) ||
                b.author.includes(term) ||
                String(en.title_en || '').toLowerCase().includes(term) ||
                String(en.author_en || '').toLowerCase().includes(term) ||
                String(b.subjects || '').toLowerCase().includes(term)
            );
        });
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${esc(t(section.ar, section.en))}</span></nav>
    <h1 class="h1">${esc(t(section.ar, section.en))}</h1>
    <p class="lead">${esc(t(section.blurbAr, section.blurbEn))}</p>
    <p class="count">${nf(list.length)} ${t('من', 'of')} ${nf(all.length)} ${t('عنوان', 'titles')}</p>
    <div class="search"><input id="sq" type="search" value="${esc(state.q)}" placeholder="${t('ابحث داخل ' + section.arShort, 'Search in ' + section.enShort)}" aria-label="${t('بحث', 'Search')}" /></div>
    ${topics.length > 1 ? `<div class="chips"><button type="button" class="chip ${state.topic ? '' : 'is-on'}" data-topic="">${t('الكل', 'All')}</button>${topics
        .map((tp) => `<button type="button" class="chip ${state.topic === tp ? 'is-on' : ''}" data-topic="${esc(tp)}">${esc(tp)} · ${counts[tp]}</button>`)
        .join('')}</div>` : ''}
    <div class="list">${list.slice(0, state.limit).map(bookRow).join('')}</div>
    ${list.length === 0 ? `<p class="empty">${t('لا كتب بهذا الوصف.', 'No books match.')}</p>` : ''}
    ${list.length > state.limit ? `<button type="button" class="more" id="more">${t('اعرض المزيد', 'Show more')}</button>` : ''}`;
}

function viewBook(id) {
    const b = state.byId[id];
    if (!b) return `<div class="block"><h1 class="h1">${t('الكتاب غير موجود', 'Book not found')}</h1><a class="btn" href="#/">${t('العودة للرئيسية', 'Back home')}</a></div>`;
    const text = hasText(b);
    const file = state.dl[b.id];
    const en = i18(b);
    const provider = t(b.provider, en.provider_en || b.provider);
    const license = t(b.license, en.license_en || b.license);
    const desc = t(en.desc_ar, en.desc_en);
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><a href="#/section/${b.section}">${esc(secName(b.section))}</a></nav>
    <div class="book-top">
        ${cover(b, true)}
        <div class="book-head">
            <h1 class="h1">${esc(bTitle(b))}</h1>
            <p class="book-author">${esc(bAuthor(b))}</p>
            <p class="book-topic">${esc(bTopic(b))}</p>
            ${text ? `<a class="btn" href="#/read/${encodeURIComponent(b.id)}">${t('ابدأ القراءة', 'Start reading')}</a>` : ''}
        </div>
    </div>
    ${desc ? `<p class="desc">${esc(desc)}</p>` : ''}
    <dl class="facts">
        <div><dt>${t('المؤلف', 'Author')}</dt><dd>${esc(bAuthor(b))}</dd></div>
        <div><dt>${t('سنة وفاة المؤلف', 'Author died')}</dt><dd>${b.died ? nf(b.died) : t('غير مسجلة في المصدر', 'Not recorded in the source')}</dd></div>
        <div><dt>${t('القسم', 'Section')}</dt><dd>${esc(secName(b.section))}</dd></div>
        ${b.lang ? `<div><dt>${t('اللغة الأصلية', 'Original language')}</dt><dd>${esc(t(b.lang, en.lang_en || b.lang))}</dd></div>` : ''}
        ${b.issued ? `<div><dt>${t('تاريخ إصدار نسخة المصدر', 'Source release date')}</dt><dd>${esc(b.issued)}</dd></div>` : ''}
        ${text ? `<div><dt>${t('حجم النص', 'Text size')}</dt><dd>${nf(b.words || 0)} ${t('كلمة في', 'words in')} ${nf(b.chapters || 0)} ${t('فصل', 'chapters')}</dd></div>` : ''}
        <div><dt>${t('المصدر', 'Source')}</dt><dd>${esc(provider)}</dd></div>
        <div><dt>${t('الترخيص', 'Licence')}</dt><dd>${esc(license)}</dd></div>
    </dl>
    ${text
        ? `<section class="block"><h2 class="block-title">${t('الفصول', 'Chapters')}</h2><ol class="toc" id="toc"></ol></section>`
        : `<div class="callout"><b>${t('لا نص منشور لهذا الكتاب على رواق.', 'No text is published for this work on Riwaq.')}</b><p>${t(
              `هذه صفحة تعريف فقط: المؤلف والعمل ومعلومات المصدر. النص الأصلي الكامل متاح مجانًا على ${provider}، ولا ننشر ترجمة عربية حديثة لأن حقوقها للمترجم والناشر.`,
              `This is an introduction only: author, work and source details. The complete original text is free at ${provider}. We do not publish modern Arabic translations, whose rights belong to the translator and publisher.`,
          )}</p></div>`}
    <div class="actions">
        ${text && file ? `<a class="btn" href="dl/${encodeURIComponent(file)}" download="${esc(bTitle(b))}.pdf">${t('حمّل الكتاب (PDF)', 'Download (PDF)')}</a>` : ''}
        <button type="button" class="btn btn-ghost" id="share">${t('شارك الكتاب', 'Share this book')}</button>
    </div>
    <p id="sharemsg" class="sharemsg"></p>
    ${text ? `<p class="dlnote">${t(
        'التحميل مجاني وللاستخدام الشخصي. ملف PDF يفتح على الموبايل بدون إنترنت، وفي آخره المصدر والترخيص فاذكرهما إن أعدت النشر.',
        'The download is free for personal use. The PDF opens offline on a phone; the source and licence are printed at the end, so keep them if you republish.',
    )}</p>` : ''}
    <p class="src"><a href="${esc(b.source)}" target="_blank" rel="noreferrer">${t('صفحة المصدر على', 'Source page at')} ${esc(provider)}</a></p>`;
}

function paginate(chapters) {
    const pages = [];
    chapters.forEach((ch, ci) => {
        let buf = [];
        let size = 0;
        for (const p of ch.p) {
            buf.push(p);
            size += p.length;
            if (size > 1500) { pages.push({ ci, title: ch.t, paras: buf }); buf = []; size = 0; }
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

const THEME_LABEL = { day: ['نهاري', 'Day'], sepia: ['ورقي', 'Paper'], night: ['ليلي', 'Night'] };

function viewReader(b) {
    if (!state.text) return `<p class="loading">${t('جارٍ تحميل النص…', 'Loading the text…')}</p>`;
    const pages = paginate(state.text.chapters);
    const total = pages.length;
    const i = Math.min(Math.max(state.page, 0), total - 1);
    const page = pages[i];
    const pct = total ? Math.round(((i + 1) / total) * 100) : 0;
    const rtheme = store.get('riwaq.readerTheme', 'day');
    const font = store.get('riwaq.font', 19);
    return `<div class="reader is-${rtheme}" id="reader">
        <div class="reader-bar">
            <a class="reader-back" href="#/book/${encodeURIComponent(b.id)}">${t('رجوع', 'Back')}</a>
            <span class="reader-title">${esc(bTitle(b))}</span>
        </div>
        <div class="progress" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><span style="width:${pct}%"></span></div>
        <div class="reader-tools">
            <div class="tool-group" aria-label="${t('حجم الخط', 'Text size')}">
                <button type="button" id="fontdown" aria-label="${t('تصغير الخط', 'Smaller text')}">${t('أ−', 'A−')}</button>
                <button type="button" id="fontup" aria-label="${t('تكبير الخط', 'Larger text')}">${t('أ+', 'A+')}</button>
            </div>
            <div class="tool-group" aria-label="${t('وضع القراءة', 'Reading mode')}">
                ${['day', 'sepia', 'night']
                    .map((x) => `<button type="button" class="rtheme ${rtheme === x ? 'is-on' : ''}" data-rtheme="${x}">${t(THEME_LABEL[x][0], THEME_LABEL[x][1])}</button>`)
                    .join('')}
            </div>
        </div>
        <p class="reader-meta">${esc(page.title)} · ${t('صفحة', 'page')} ${nf(i + 1)} ${t('من', 'of')} ${nf(total)} · ${pct}% · ${t('حجم الخط', 'size')} ${nf(font)} · ${t('وضع', 'mode')} ${t(THEME_LABEL[rtheme][0], THEME_LABEL[rtheme][1])}${isEn() ? ' · text in Arabic' : ''}</p>
        <article class="reader-text" dir="rtl" style="font-size:${font}px">${page.paras.map(para).join('')}</article>
        <div class="reader-nav">
            <button type="button" id="prev" aria-label="${t('الصفحة السابقة', 'Previous page')}" ${i === 0 ? 'disabled' : ''}>${t('السابق', 'Previous')}</button>
            <button type="button" id="next" aria-label="${t('الصفحة التالية', 'Next page')}" ${i >= total - 1 ? 'disabled' : ''}>${t('التالي', 'Next')}</button>
        </div>
        <p class="reader-saved">${t('يُحفظ موضعك تلقائيًا في هذا الجهاز.', 'Your place is saved on this device.')}</p>
    </div>`;
}

function viewAbout() {
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${t('الحقوق والمصادر', 'Rights and sources')}</span></nav>
    <h1 class="h1">${t('سياسة الحقوق والمصادر', 'Rights and sources')}</h1>
    <div class="prose">
        <p>${t(
            'رواق لا ينشر إلا نصًا انتهت مدة حماية حقوقه أو نصًا منشورًا بترخيص حر. لكل كتاب صفحة تذكر المؤلف وسنة وفاته والمصدر والترخيص ورابط المصدر.',
            'Riwaq publishes only texts whose copyright has expired or that are released under a free licence. Every book has a page naming the author, year of death, source, licence and a link to the source.',
        )}</p>
        <p>${t(
            'النصوص العربية مأخوذة من ويكي مصدر، حيث تُنشر النصوص التراثية في الملكية العامة وبنصوص موسومة برخصة المشاع الإبداعي. أما الروايات الأجنبية في هذا الموقع فهي نصوص أصلية بلغاتها من مشروع جوتنبرج، مع تعريف عربي، لأن الترجمات العربية الحديثة محمية بحقوق المترجم والناشر ولا ننشرها.',
            'Arabic texts come from Arabic Wikisource, where heritage works are public domain and pages carry a Creative Commons licence. Foreign novels are original-language texts from Project Gutenberg with an introduction, because modern Arabic translations are protected by the translator and publisher and we do not publish them.',
        )}</p>
        <p>${t(
            'أي عمل لم تتأكد حالة حقوقه لا يُعرض له نص، بل صفحة تعريف بالمؤلف والكتاب ومعلومات المصدر فقط.',
            'Any work whose rights status is unconfirmed is shown without text: an introduction with the author, the work and its source details only.',
        )}</p>
    </div>
    <dl class="facts">
        <div><dt>${t('العناوين في الفهرس', 'Titles in the catalogue')}</dt><dd>${nf(state.books.length)}</dd></div>
        <div><dt>${t('كتب بنص كامل على الموقع', 'Books in full')}</dt><dd>${nf(textBooks().length)}</dd></div>
        <div><dt>${t('مجموع كلمات النصوص', 'Total words')}</dt><dd>${nf(words())}</dd></div>
    </dl>`;
}

function parse() {
    const h = location.hash.replace(/^#\/?/, '');
    return h.split('/').filter(Boolean).map(decodeURIComponent);
}

async function route() {
    const parts = parse();
    const app = document.getElementById('app');
    if (parts[0] === 'read') {
        const b = state.byId[parts[1] || ''];
        if (!b) { app.innerHTML = `<div class="block"><h1 class="h1">${t('الكتاب غير موجود', 'Book not found')}</h1><a class="btn" href="#/">${t('العودة للرئيسية', 'Back home')}</a></div>`; return; }
        state.text = null;
        state.page = parts[2] ? Number(parts[2]) : 0;
        app.innerHTML = viewReader(b);
        wire(parts, b);
        try {
            const key = 'riwaq.text.' + b.id;
            const cached = sessionStorage.getItem(key);
            const data = cached ? JSON.parse(cached) : await (await fetch('data/texts/' + encodeURIComponent(b.id) + '.json')).json();
            if (!cached) { try { sessionStorage.setItem(key, JSON.stringify(data)); } catch (e) {} }
            state.text = data;
            if (!parts[2]) {
                const pos = store.get('riwaq.pos', {});
                state.page = Number(pos[b.id] || 0) || 0;
            }
        } catch (e) { state.text = null; }
        app.innerHTML = viewReader(b);
        wire(parts, b);
        return;
    }
    let html = '';
    if (parts.length === 0) html = viewHome();
    else if (parts[0] === 'about') html = viewAbout();
    else if (parts[0] === 'section') html = viewSection(parts[1] || '');
    else if (parts[0] === 'book') html = viewBook(parts[1] || '');
    else html = viewHome();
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
                ? `<div class="results"><p class="results-count">${nf(res.length)} ${t('نتيجة', 'results')}</p>${res
                      .map((b) => `<a class="result" href="#/book/${encodeURIComponent(b.id)}"><span class="result-title">${esc(bTitle(b))}</span><span class="result-meta">${esc(bAuthor(b))} · ${esc(secName(b.section))}</span></a>`)
                      .join('')}${res.length === 0 ? `<p class="empty">${t('لا نتائج مطابقة.', 'No matches.')}</p>` : ''}</div>`
                : '';
        });
    }
    const sq = document.getElementById('sq');
    if (sq) {
        sq.addEventListener('input', () => {
            state.q = sq.value;
            state.limit = 24;
            const section = SECTIONS.find((s) => s.id === parts[1]);
            if (section) {
                const y = window.scrollY;
                document.getElementById('app').innerHTML = viewSection(section.id);
                const inp = document.getElementById('sq');
                if (inp) { inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length); }
                wire(parts, null);
                window.scrollTo(0, y);
            }
        });
    }
    app.querySelectorAll('.chip').forEach((chip) => {
        chip.addEventListener('click', () => {
            state.topic = chip.getAttribute('data-topic') || '';
            state.limit = 24;
            const section = SECTIONS.find((s) => s.id === parts[1]);
            if (section) { document.getElementById('app').innerHTML = viewSection(section.id); wire(parts, null); }
        });
    });
    const more = document.getElementById('more');
    if (more) more.addEventListener('click', () => {
        state.limit += 36;
        const section = SECTIONS.find((s) => s.id === parts[1]);
        if (section) { document.getElementById('app').innerHTML = viewSection(section.id); wire(parts, null); }
    });
    if (parts[0] === 'book') {
        const b = state.byId[parts[1] || ''];
        const toc = document.getElementById('toc');
        if (b && toc && hasText(b)) {
            fetch('data/texts/' + encodeURIComponent(b.id) + '.json')
                .then((r) => r.json())
                .then((d) => { toc.innerHTML = d.chapters.map((c, i) => `<li><a href="#/read/${encodeURIComponent(b.id)}/${i}">${esc(c.t)}</a></li>`).join(''); })
                .catch(() => { toc.innerHTML = `<li class="toc-loading">${t('الفهرس غير متاح.', 'Contents unavailable.')}</li>`; });
        }
        const share = document.getElementById('share');
        if (share && b) share.addEventListener('click', async () => {
            const url = location.origin + location.pathname + '#/book/' + encodeURIComponent(b.id);
            const msg = document.getElementById('sharemsg');
            if (navigator.share) {
                try {
                    await navigator.share({ title: bTitle(b), text: bTitle(b) + ' — ' + bAuthor(b) + t(' · من مكتبة رواق', ' · from Riwaq'), url });
                    msg.textContent = t('تم فتح نافذة المشاركة.', 'Share sheet opened.');
                    return;
                } catch (e) {
                    if (e && e.name === 'AbortError') { msg.textContent = t('أُلغيت المشاركة.', 'Share cancelled.'); return; }
                }
            }
            try { await navigator.clipboard.writeText(url); msg.textContent = t('تم نسخ رابط الكتاب: ', 'Link copied: ') + url; }
            catch (e) { msg.textContent = t('رابط الكتاب: ', 'Book link: ') + url; }
        });
    }
    if (parts[0] === 'read' && readerBook) {
        const save = (idx) => { const pos = store.get('riwaq.pos', {}); pos[readerBook.id] = idx; store.set('riwaq.pos', pos); };
        const go = (delta) => {
            const pages = paginate(state.text.chapters);
            const next = Math.min(Math.max(state.page + delta, 0), pages.length - 1);
            state.page = next;
            save(next);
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
        if (fu) fu.addEventListener('click', () => { store.set('riwaq.font', Math.min(30, store.get('riwaq.font', 19) + 2)); document.getElementById('app').innerHTML = viewReader(readerBook); wire(parts, readerBook); });
        if (fd) fd.addEventListener('click', () => { store.set('riwaq.font', Math.max(15, store.get('riwaq.font', 19) - 2)); document.getElementById('app').innerHTML = viewReader(readerBook); wire(parts, readerBook); });
        document.querySelectorAll('.rtheme').forEach((btn) => btn.addEventListener('click', () => {
            store.set('riwaq.readerTheme', btn.getAttribute('data-rtheme'));
            document.getElementById('app').innerHTML = viewReader(readerBook);
            wire(parts, readerBook);
        }));
    }
    const themeBtn = document.getElementById('themebtn');
    if (themeBtn) themeBtn.addEventListener('click', () => {
        const night = store.get('riwaq.theme', 'day') === 'night';
        store.set('riwaq.theme', night ? 'day' : 'night');
        applyTheme();
    });
    const langBtn = document.getElementById('langbtn');
    if (langBtn) langBtn.addEventListener('click', () => {
        state.lang = isEn() ? 'ar' : 'en';
        store.set('riwaq.lang', state.lang);
        applyLang();
        state.q = '';
        state.topic = '';
        state.limit = 24;
        route();
    });
}

function applyTheme() {
    const night = store.get('riwaq.theme', 'day') === 'night';
    document.body.classList.toggle('night', night);
    const btn = document.getElementById('themebtn');
    if (btn) {
        btn.textContent = night ? t('الوضع النهاري ☀', 'Day mode ☀') : t('الوضع الليلي ☾', 'Night mode ☾');
        btn.setAttribute('aria-label', btn.textContent);
    }
}

function applyLang() {
    document.documentElement.lang = state.lang;
    document.documentElement.dir = isEn() ? 'ltr' : 'rtl';
    const btn = document.getElementById('langbtn');
    if (btn) btn.textContent = isEn() ? 'العربية' : 'English';
    document.title = t('رواق — عالم من الكتب بين يديك', 'Riwaq — a world of books in your hands');
    applyTheme();
}

async function boot() {
    const qp = new URLSearchParams(location.search).get('lang');
    state.lang = qp === 'en' || qp === 'ar' ? qp : store.get('riwaq.lang', 'ar');
    if (qp) store.set('riwaq.lang', qp);
    applyLang();
    const [books, dl, i18n] = await Promise.all([
        fetch('data/books.json').then((r) => r.json()),
        fetch('data/dl_index.json').then((r) => r.json()),
        fetch('data/i18n.json').then((r) => r.json()),
    ]);
    state.books = books;
    state.byId = Object.fromEntries(books.map((b) => [b.id, b]));
    state.dl = dl;
    state.i18n = i18n;
    window.addEventListener('hashchange', () => { state.q = ''; state.topic = ''; state.limit = 24; route(); });
    route();
}

boot();
