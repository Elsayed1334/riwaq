const SECTIONS = [
    { id: 'turath', ar: 'كتب عربية وتراث', en: 'Arabic books and heritage', arShort: 'كتب عربية', enShort: 'Arabic books', blurbAr: 'أمهات الكتب في الأدب والتاريخ والفكر واللغة، بنصوصها الكاملة.', blurbEn: 'Core works of Arabic literature, history, thought and language, in full.' },
    { id: 'riwayat', ar: 'روايات', en: 'Novels', arShort: 'روايات', enShort: 'Novels', blurbAr: 'روايات عربية من زمن انتهاء حقوقها، وروايات مترجمة قديمة.', blurbEn: 'Arabic novels from the public-domain era, and older translated novels.' },
    { id: 'qisas', ar: 'قصص قصيرة ونصوص', en: 'Short stories and texts', arShort: 'قصص قصيرة', enShort: 'Short stories', blurbAr: 'قصص ومقالات ورسائل أدبية كاملة النص.', blurbEn: 'Short stories, essays and literary letters in full.' },
    { id: 'ajnabi', ar: 'ركن الروايات الأجنبية', en: 'Foreign novels', arShort: 'روايات أجنبية', enShort: 'Foreign novels', blurbAr: 'كلاسيكيات عالمية بنصها الأصلي، مع تعريف عربي لكل عمل.', blurbEn: 'World classics in their original language, with an introduction to each.' },
    { id: 'shir', ar: 'شعر ودواوين', en: 'Poetry', arShort: 'شعر', enShort: 'Poetry', blurbAr: 'دواوين ومختارات شعرية من التراث.', blurbEn: 'Poetry collections and anthologies from the Arabic tradition.' },
    { id: 'mutarjama', ar: 'ترجمات قديمة', en: 'Old translations', arShort: 'ترجمات', enShort: 'Translations', blurbAr: 'ترجمات عربية انتهت مدة حماية حقوقها.', blurbEn: 'Arabic translations whose copyright term has ended.' },
];

const audioIdx = {};
/* مسار الصوت: يقرأ أولًا حقل audio في بيانات الكتاب (data/books.json) ثم data/audio_index.json */
function bookAudio(b){ if(!b) return null; if(b.audio && b.audio.src) return b.audio; return audioIdx[b.id] || null; }
function audioClips(b){ const a = bookAudio(b); if(!a) return []; if(a.clips && a.clips.length) return a.clips; return [{t: a.label_ar || '', src: a.src, secs: a.secs || 0}]; }
const state = { books: [], byId: {}, dl: {}, i18n: {}, q: '', topic: '', limit: 24, text: null, page: 0, part: 0, partList: null, lang: 'ar', index: [], iq: '', ie: '', ifull: false, ilimit: 60, ipage: 0, epub: {}, authors: {} };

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

function coverText(txt, max) {
    const s = String(txt || '').replace(/\s+/g, ' ').trim();
    if (s.length <= max) return s;
    let cut = s.slice(0, max);
    const sp = cut.lastIndexOf(' ');
    if (sp > max * 0.55) cut = cut.slice(0, sp);
    return cut.replace(/[\s،,.;:—-]+$/, '') + '…';
}
function sizeClass(txt) {
    const n = (txt || '').length;
    if (n <= 18) return 't-s';
    if (n <= 34) return 't-m';
    if (n <= 60) return 't-l';
    return 't-xl';
}
function coverTone(b) {
    if (b.section === 'shir') return 'is-gold';
    if (b.section === 'ajnabi' || b.section === 'riwayat') return 'is-ink';
    if (b.section === 'qisas') return 'is-hikayat';
    const topic = (b.topic || '') + ' ' + (b.title || '');
    if (/فلسفة|منطق|حكمة|كلام/.test(topic)) return 'is-falsafa';
    if (/تاريخ|طبقات|مغازي|دولة|خلافة|رحل/.test(topic)) return 'is-tarikh';
    if (/دين|فقه|حديث|تفسير|سيرة|عقيدة|أصول|قرآن/.test(topic)) return 'is-deen';
    return 'is-navy';
}
function cover(b, big) {
    const tone = coverTone(b);
    const ctitle = coverText(bTitle(b), 74);
    const cauthor = coverText(bAuthor(b), 42);
    const tcls = sizeClass(ctitle);
    const acls = cauthor.length > 26 ? 'a-l' : 'a-m';
    return `<div class="cover ${tone} ${tcls} ${acls} ${big ? 'is-big' : ''}" aria-hidden="true">
        <span class="cover-mark">${t('رواق', 'RIWAQ')}</span>
        <span class="cover-title" dir="${isEn() && b.section === 'ajnabi' ? 'ltr' : 'rtl'}">${esc(ctitle)}</span>
        <span class="cover-author">${esc(cauthor)}</span>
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

function libraryTotal() {
    return state.books.length;
}

function langName(code) {
    const m = cat.manifest;
    const l = m && m.langs.find((x) => x.code === code);
    return l ? t(l.ar, l.en) : code;
}

function catTotalLabel() {
    const m = cat.manifest;
    if (!m) return t('فهرس جوتنبرج كامل', 'The whole Gutenberg catalogue');
    return nf(m.total) + t(' عنوان في ', ' titles in ') + nf(m.langs.length) + t(' لغة', ' languages');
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
            'مكتبة عربية للنصوص الحرة: ' + nf(textBooks().length) + ' كتاب بنصه الكامل جوه الموقع. كل كتاب هنا بيفتح ويقرأ — مفيش عنوان بدون نص.',
            'A library of free texts: ' + nf(textBooks().length) + ' books in full, every one of them readable here. No title without a text.',
        )}</p>
        <div class="search"><input id="q" type="search" placeholder="${t('ابحث باسم كتاب أو مؤلف', 'Search by title or author')}" aria-label="${t('بحث', 'Search')}" /></div>
        <div id="qres"></div>
        <div class="stats">
            <div><b>${nf(libraryTotal())}</b><span>${t('عنوان في المكتبة', 'titles in the library')}</span></div>
            <div><b>${nf(textBooks().length)}</b><span>${t('كتاب بنص كامل', 'books in full')}</span></div>
            <div><b>${nf(words())}</b><span>${t('كلمة للقراءة', 'words to read')}</span></div>
        </div>
        <div class="quick">
            <a class="quick-card" href="#/podcast"><b>${t('بودكاست رواق', 'Riwaq podcast')}</b><span>${t('حلقات عن الكتب والروايات', 'Episodes on books and novels')}</span></a>
            <a class="quick-card" href="#/audio"><b>${t('الكتب الصوتية', 'Audiobooks')}</b><span>${t('اسمع الكتاب من صفحته', 'Listen from the book page')}</span></a>
            <a class="quick-card" href="#/index"><b>${t('فهرس الكتب', 'Book index')}</b><span>${t('كل الكتب والأدباء', 'Every book and author')}</span></a>
            <a class="quick-card" href="#/authors"><b>${t('الأدباء', 'Authors')}</b><span>${t('صفحة لكل كاتب', 'A page per writer')}</span></a>
        </div>
    </header>
    ${carousel('shLatest', t('أحدث الإضافات', 'Newly added'), latestBooks(12), '#/all')}
    ${carousel('shMost', t('الأكثر قراءة', 'Most read'), mostRead(12), '#/all')}
    ${carousel('shEra', t('مختارات من التراث والشعر', 'Picks from heritage and poetry'), eraPicks(8), '#/all')}
    <section class="block">
        <h2 class="block-title">${t('الأقسام', 'Sections')}</h2>
        <div class="sections">
            ${SECTIONS.filter((s) => inSection(s.id).some(hasText)).map(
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
    const license = t(b.licenseLabel || b.license, en.license_en || b.licenseLabel || b.license);
    const desc = t(en.desc_ar, en.desc_en);
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><a href="#/section/${b.section}">${esc(secName(b.section))}</a></nav>
    <div class="book-top" data-nc="${isNCBook(b) ? 1 : 0}">
        ${cover(b, true)}
        <div class="book-head">
            <h1 class="h1">${esc(bTitle(b))}</h1>
            <p class="book-author">${esc(bAuthor(b))}</p>
            <p class="book-topic">${esc(bTopic(b))}</p>
            ${isNCBook(b) ? `<p class="nc-flag">${t('للقراءة فقط — غير تجاري', 'Read-only — non-commercial')}</p>` : ''}
            ${b.ocr ? `<p class="ocr-flag">${t('نص مستخرج آليًا من نسخة مصورة — فيه أخطاء محتملة، ومش نص محقَّق مقابل المطبوع', 'Machine-extracted text from a scanned copy — it may contain errors and is not a verified text checked against the printed edition')}</p>` : ''}
            ${b.incomplete ? `<p class="inc-flag">${t('نص غير مكتمل — النسخة المنشورة مقطوعة وجارٍ استكمالها من المصدر', 'Incomplete text: this copy is cut short and is being completed from the source')}</p>` : ''}
            ${(() => { const a = bookAudio(b); if (!a) return ''; const cl = audioClips(b); return `<p class="audio-parts">${t('الصوت: ' + nf(cl.length) + ' جزء' + (a.partial ? ' من الكتاب — الباقي قيد الإضافة' : ''), 'Audio: ' + nf(cl.length) + ' part(s)' + (a.partial ? ' of the book — more being added' : ''))}</p>`; })()}
            ${text ? `<a class="btn" href="#/read/${encodeURIComponent(b.id)}">${t('ابدأ القراءة', 'Start reading')}</a>` : ''}
        </div>
    </div>
    ${desc ? `<p class="desc">${esc(desc)}</p>` : ''}
    <h2 class="block-title" id="src-lic">${t('المصدر والترخيص', 'Source and licence')}</h2>
    <dl class="facts">
        <div><dt>${t('المؤلف', 'Author')}</dt><dd>${esc(bAuthor(b))}</dd></div>
        <div><dt>${t('سنة وفاة المؤلف', 'Author died')}</dt><dd>${b.died ? nf(b.died) : t('غير مسجلة في المصدر', 'Not recorded in the source')}</dd></div>
        <div><dt>${t('القسم', 'Section')}</dt><dd>${esc(secName(b.section))}</dd></div>
        ${b.lang ? `<div><dt>${t('اللغة الأصلية', 'Original language')}</dt><dd>${esc(t(b.lang, en.lang_en || b.lang))}</dd></div>` : ''}
        ${b.issued ? `<div><dt>${t('تاريخ إصدار نسخة المصدر', 'Source release date')}</dt><dd>${esc(b.issued)}</dd></div>` : ''}
        ${text ? `<div><dt>${t('حجم النص', 'Text size')}</dt><dd>${nf(b.words || 0)} ${t('كلمة في', 'words in')} ${nf(b.chapters || 0)} ${t('فصل', 'chapters')}</dd></div>` : ''}
        ${b.translator ? `<div><dt>${t('المترجم', 'Translator')}</dt><dd>${esc(b.translator)}</dd></div>` : ''}
        ${b.translatorDied ? `<div><dt>${t('سنة وفاة المترجم', 'Translator died')}</dt><dd>${nf(b.translatorDied)}</dd></div>` : ''}
        ${b.origTitle ? `<div><dt>${t('العنوان الأصلي', 'Original title')}</dt><dd>${esc(b.origTitle)}</dd></div>` : ''}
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
        ${state.epub[b.id] ? `<a class="btn btn-ghost" href="dl/epub/${encodeURIComponent(state.epub[b.id])}" download="${esc(bTitle(b))}.epub">${t('حمّل EPUB', 'Download EPUB')}</a>` : ''}
        <button type="button" class="btn btn-ghost" id="share">${t('شارك الكتاب', 'Share this book')}</button>
        ${(() => { const a = bookAudio(b); return `<button type="button" class="btn${a ? '' : ' btn-ghost'}" id="listen" ${a ? '' : 'disabled aria-disabled="true"'}>${a ? '🎧 ' + t('اسمع', 'Listen') : '🎧 ' + t('اسمع', 'Listen') + ' · ' + t('قريبًا', 'Soon')}</button>`; })()}
    </div>
    <p id="sharemsg" class="sharemsg"></p>
    ${(() => { const a = bookAudio(b); if (!a) return ''; const cl = audioClips(b); return `<div class="audiobar" id="audiobar" hidden>
        <p class="audiobar-label">${t('اسمع الكتاب', 'Listen to the book')} · ${nf(cl.length)} ${t('تسجيل', 'recordings')} · ${nf(Math.round((a.secs || 0) / 60))} ${t('دقيقة', 'min')}</p>
        <audio id="bookaudio" controls preload="metadata" src="${esc(cl[0].src)}"></audio>
        ${cl.length > 1 ? cl.slice(1).map((c) => `<div class="clip"><p class="clip-title">${esc(c.t)}</p><audio controls preload="none" src="${esc(c.src)}"></audio></div>`).join('') : ''}
        <p class="dlnote">${t('تسجيلات عربية مسجّلة، متاحة للاستماع والتحميل، وتعمل بدون إنترنت بعد حفظها.', 'Recorded Arabic audio you can play, download and keep offline.')}</p>
    </div>`; })()}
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
    return `<div class="reader is-${rtheme}" id="reader" data-nc="${isNCBook(b) ? 1 : 0}">
        <div class="reader-bar">
            <a class="reader-back" href="#/book/${encodeURIComponent(b.id)}">${t('رجوع', 'Back')}</a>
            <span class="reader-title">${esc(bTitle(b))}</span>
            ${isNCBook(b) ? `<span class="nc-flag nc-flag-bar">${t('غير تجاري', 'Non-commercial')}</span>` : ''}
        </div>
        ${state.partList ? `<div class="reader-parts"><label>${t('الجزء', 'Volume')}: <select id="partsel">${state.partList.map((p, i) => `<option value="${i}"${i === state.part ? ' selected' : ''}>${esc(p.t)}</option>`).join('')}</select></label><span class="part-count">${nf(state.part + 1)} / ${nf(state.partList.length)}</span></div>` : ''}
        <div class="progress" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><span style="width:${pct}%"></span></div>
        <div class="reader-tools">
            <div class="tool-group" aria-label="${t('حجم الخط', 'Text size')}">
                <button type="button" id="fontdown" aria-label="${t('تصغير الخط', 'Smaller text')}">${t('أ−', 'A−')}</button>
                <button type="button" id="fontup" aria-label="${t('تكبير الخط', 'Larger text')}">${t('أ+', 'A+')}</button>
            </div>
            <div class="tool-group" aria-label="${t('الاستماع', 'Listen')}">
                <button type="button" id="ttsplay" ${ttsAvailable() ? '' : 'disabled aria-disabled="true"'}>🔊 ${t('اسمع الصفحة', 'Listen')}</button>
                <select id="ttsrate" aria-label="${t('سرعة القراءة', 'Speed')}" title="${t('سرعة القراءة', 'Speed')}">
                    ${[0.8, 1, 1.25, 1.5].map((r) => `<option value="${r}" ${Number(store.get('riwaq.ttsRate', 1)) === r ? 'selected' : ''}>${r}×</option>`).join('')}
                </select>
            </div>
            <div class="tool-group" aria-label="${t('وضع القراءة', 'Reading mode')}">
                ${['day', 'sepia', 'night']
                    .map((x) => `<button type="button" class="rtheme ${rtheme === x ? 'is-on' : ''}" data-rtheme="${x}">${t(THEME_LABEL[x][0], THEME_LABEL[x][1])}</button>`)
                    .join('')}
            </div>
        </div>
        ${(() => { const a = bookAudio(b); if (!a) return ''; const cl = audioClips(b); return `<div class="audiobar">
            <p class="audiobar-label">${t('تسجيل صوتي', 'Recorded audio')} · ${esc(cl[0].t || t(a.label_ar || '', a.label_en || ''))}</p>
            <audio controls preload="none" src="${esc(cl[0].src)}"></audio>
        </div>`; })()}
        <p class="reader-meta">${esc(page.title)} · ${t('صفحة', 'page')} ${nf(i + 1)} ${t('من', 'of')} ${nf(total)} · ${pct}% · ${t('حجم الخط', 'size')} ${nf(font)} · ${t('وضع', 'mode')} ${t(THEME_LABEL[rtheme][0], THEME_LABEL[rtheme][1])}${isEn() ? ' · text in Arabic' : ''}</p>
        <article class="reader-text" dir="rtl" style="font-size:${font}px">${page.paras.map(para).join('')}</article>
        <div class="reader-nav">
            <button type="button" id="prev" aria-label="${t('الصفحة السابقة', 'Previous page')}" ${i === 0 ? 'disabled' : ''}>${t('السابق', 'Previous')}</button>
            <button type="button" id="next" aria-label="${t('الصفحة التالية', 'Next page')}" ${i >= total - 1 ? 'disabled' : ''}>${t('التالي', 'Next')}</button>
        </div>
        <button type="button" class="quote-fab" id="qshare" hidden>❝ ${t('اقتباس كصورة', 'Quote as image')}</button>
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


/* ================= speech (device voice) ================= */
const tts = { on: false, idx: 0, chunks: [], rate: 1, voice: null, onDone: null };

function ttsAvailable() { return typeof window !== 'undefined' && !!window.speechSynthesis; }

function ttsPickVoice() {
    if (!ttsAvailable()) return null;
    const vs = window.speechSynthesis.getVoices() || [];
    return vs.find((v) => /^ar/i.test(v.lang)) || vs.find((v) => /^ar/i.test(v.name)) || null;
}
if (ttsAvailable() && typeof window.speechSynthesis.addEventListener === 'function') {
    window.speechSynthesis.addEventListener('voiceschanged', () => { tts.voice = ttsPickVoice(); });
}

function ttsChunks(text) {
    const raw = String(text || '').replace(/\s+/g, ' ').trim();
    const parts = raw.match(/[^.!?؟\n]+[.!?؟]?/g) || [raw];
    const out = [];
    let buf = '';
    for (const p of parts) {
        const piece = p.trim();
        if (!piece) continue;
        if ((buf + ' ' + piece).length > 200 && buf) { out.push(buf); buf = piece; }
        else buf = buf ? buf + ' ' + piece : piece;
    }
    if (buf) out.push(buf);
    return out.filter((x) => x.trim().length > 0);
}

function ttsStop() {
    tts.on = false;
    tts.chunks = [];
    tts.onDone = null;
    if (ttsAvailable()) window.speechSynthesis.cancel();
}

function ttsSpeak(text, onDone, rate) {
    if (!ttsAvailable()) return false;
    window.speechSynthesis.cancel();
    tts.chunks = ttsChunks(text);
    if (!tts.chunks.length) return false;
    tts.idx = 0;
    tts.on = true;
    tts.onDone = onDone || null;
    tts.rate = rate || tts.rate || 1;
    if (!tts.voice) tts.voice = ttsPickVoice();
    const step = () => {
        if (!tts.on) return;
        if (tts.idx >= tts.chunks.length) {
            const cb = tts.onDone;
            tts.on = false;
            tts.chunks = [];
            tts.onDone = null;
            if (cb) cb();
            return;
        }
        const u = new SpeechSynthesisUtterance(tts.chunks[tts.idx++]);
        u.lang = 'ar-SA';
        if (tts.voice) u.voice = tts.voice;
        u.rate = tts.rate;
        u.pitch = 1;
        u.onend = step;
        u.onerror = () => { tts.on = false; };
        window.speechSynthesis.speak(u);
    };
    step();
    return true;
}

function ttsStatusText() {
    if (!ttsAvailable()) return t('هذا المتصفح لا يدعم القراءة الصوتية.', 'This browser has no speech support.');
    if (!ttsPickVoice()) return t('المتصفح شغّال لكن مفيش صوت عربي متاح على هذا الجهاز.', 'Speech works, but no Arabic voice is installed on this device.');
    return '';
}

/* ================= full library: Project Gutenberg catalogue ================= */
const cat = { manifest: null, lang: '', items: [], q: '', subj: '', limit: 60, loading: false, progress: '' };
const SUBJ = [['', 'الكل', 'All'], ['history', 'تاريخ', 'History'], ['religion', 'دين', 'Religion'], ['science', 'علوم', 'Science'], ['philosophy', 'فلسفة', 'Philosophy'], ['poetry', 'شعر', 'Poetry'], ['literature', 'أدب وروايات', 'Literature']];

async function catManifest() {
    if (cat.manifest) return cat.manifest;
    cat.manifest = await (await fetch('data/cat/manifest.json')).json();
    return cat.manifest;
}

async function catLoad(code) {
    const m = await catManifest();
    const l = m.langs.find((x) => x.code === code);
    if (!l) return;
    cat.lang = code;
    cat.items = [];
    cat.loading = true;
    cat.limit = 60;
    for (let i = 1; i <= l.chunks; i++) {
        cat.progress = t('جارٍ تحميل الفهرس ' + nf(i) + ' من ' + nf(l.chunks) + '…', 'Loading catalogue ' + nf(i) + ' of ' + nf(l.chunks) + '…');
        if (typeof catOnProgress === 'function') catOnProgress();
        const arr = await (await fetch('data/cat/' + code + '-' + i + '.json')).json();
        for (let j = 0; j < arr.length; j++) cat.items.push(arr[j].concat([i, j]));
    }
    cat.loading = false;
    cat.progress = '';
}

let catOnProgress = null;

function libList() {
    const term = cat.q.trim().toLowerCase();
    let list = textBooks();
    if (cat.subj) list = list.filter((b) => b.section === cat.subj);
    if (term)
        list = list.filter((b) => {
            const en = i18(b);
            return b.title.includes(term) || b.author.includes(term) || String(b.topic || '').includes(term) ||
                String(en.title_en || '').toLowerCase().includes(term) || String(en.author_en || '').toLowerCase().includes(term);
        });
    return list;
}

function catListHTML() {
    const list = libList();
    if (!list.length) return `<p class="empty">${t('لا كتب مطابقة.', 'No books match.')}</p>`;
    const shown = list.slice(0, cat.limit);
    return `<p class="count">${nf(list.length)} ${t('كتاب', 'books')}</p>
    <div class="grid">${shown.map(bookCard).join('')}</div>
    ${list.length > cat.limit ? `<button type="button" class="more" id="catmore">${t('اعرض المزيد', 'Show more')}</button>` : ''}`;
}

function viewAll() {
    const all = textBooks();
    const secs = SECTIONS.filter((x) => inSection(x.id).some(hasText));
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${t('كل الكتب', 'All books')}</span></nav>
    <h1 class="h1">${t('كل الكتب', 'All books')}</h1>
    <p class="lead">${t(
        'كل كتاب في رواق بنصه الكامل جوه الموقع: ' + nf(all.length) + ' كتاب، ' + nf(words()) + ' كلمة. مفيش عنوان بدون نص.',
        'Every book in Riwaq is here in full: ' + nf(all.length) + ' books, ' + nf(words()) + ' words. No title without a text.',
    )}</p>
    <p class="audio-count">${t(
        nf(audioBooks().length) + ' كتاب بصوت من إجمالي ' + nf(all.length) + ' كتاب.' + (partialCount() ? ' منها ' + nf(partialCount()) + ' جزئي (عيّنة صوتية، الباقي قيد الإضافة).' : ''),
        nf(audioBooks().length) + ' books have audio out of ' + nf(all.length) + '.' + (partialCount() ? ' ' + nf(partialCount()) + ' of them partial (sample audio; the rest is being added).' : ''),
    )}</p>
    <div class="chips" id="subjchips"><button type="button" class="chip ${cat.subj ? '' : 'is-on'}" data-subj="">${t('الكل', 'All')} · ${nf(all.length)}</button>${secs
        .map((x) => `<button type="button" class="chip ${cat.subj === x.id ? 'is-on' : ''}" data-subj="${x.id}">${esc(t(x.arShort, x.enShort))} · ${nf(inSection(x.id).filter(hasText).length)}</button>`)
        .join('')}</div>
    <div class="search"><input id="cq" type="search" value="${esc(cat.q)}" placeholder="${t('ابحث باسم كتاب أو مؤلف', 'Search by title or author')}" aria-label="${t('بحث', 'Search')}" /></div>
    <div id="catbody">${catListHTML()}</div>`;
}

function viewCatBook(parts) {
    const lang = parts[1] || '';
    const chunk = parts[2] || '';
    const idx = parts[3] || '';
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><a href="#/all">${t('المكتبة الكاملة', 'Full library')}</a></nav>
    <div id="catbook"><p class="loading">${t('جارٍ تحميل بيانات الكتاب…', 'Loading book details…')}</p></div>`;
}

async function fillCatBook(parts) {
    const box = document.getElementById('catbook');
    if (!box) return;
    try {
        const arr = await (await fetch('data/cat/' + parts[1] + '-' + parts[2] + '.json')).json();
        const r = arr[Number(parts[3])];
        if (!r) throw new Error('missing');
        const [gid, title, author, lang, year, died] = r;
        const gurl = 'https://www.gutenberg.org/ebooks/' + gid;
        box.innerHTML = `<h1 class="h1" dir="${/[\u0600-\u06FF]/.test(title) ? 'rtl' : 'ltr'}">${esc(title)}</h1>
        <p class="book-author">${esc(author || t('مؤلف غير معروف', 'Unknown author'))}</p>
        <dl class="facts">
            <div><dt>${t('اللغة', 'Language')}</dt><dd>${esc(langName(lang))}</dd></div>
            ${year ? `<div><dt>${t('سنة إصدار نسخة المصدر', 'Source release year')}</dt><dd>${year}</dd></div>` : ''}
            ${died ? `<div><dt>${t('سنة وفاة المؤلف', 'Author died')}</dt><dd>${nf(died)}</dd></div>` : ''}
            <div><dt>${t('المصدر', 'Source')}</dt><dd>${t('مشروع جوتنبرج', 'Project Gutenberg')}</dd></div>
            <div><dt>${t('الحقوق', 'Rights')}</dt><dd>${t('ملكية عامة', 'Public domain')}</dd></div>
        </dl>
        <div class="actions">
            <a class="btn" href="${gurl}" target="_blank" rel="noreferrer">${t('اقرأ النص الكامل على جوتنبرج', 'Read the full text at Gutenberg')}</a>
            <a class="btn btn-ghost" href="${gurl}.epub.noimages" target="_blank" rel="noreferrer">${t('تحميل EPUB', 'Download EPUB')}</a>
        </div>
        <p class="dlnote">${t(
            'هذا العنوان من فهرس جوتنبرج: بيانات الكتاب هنا، والنص الكامل (الملكية العامة) على موقعهم. لا ننسخ النص إلى رواق.',
            'This title comes from the Gutenberg catalogue: the details are here and the public-domain full text lives on their site. We do not copy the text into Riwaq.',
        )}</p>
        <p class="src"><a href="${gurl}" target="_blank" rel="noreferrer">${t('صفحة الكتاب على جوتنبرج', 'Book page at Gutenberg')} · ${t('رقم', 'no.')} ${gid}</a></p>`;
    } catch (e) {
        box.innerHTML = `<p class="empty">${t('تعذر تحميل بيانات هذا الكتاب.', 'Could not load this book.')}</p>`;
    }
}

/* ================= podcast ================= */
const pod = { eps: null, i: 0, on: false };

async function podEps() {
    if (!pod.eps) pod.eps = await (await fetch('data/podcast.json')).json();
    return pod.eps;
}

function epTitle(e) { return isEn() ? e.title_en || e.title_ar : e.title_ar; }
function epDesc(e) { return isEn() ? e.desc_en || e.desc_ar : e.desc_ar; }
function epScript(e) { return isEn() ? e.script_en || e.script_ar : e.script_ar; }
function fmtMin(secs) { const m = Math.round(secs / 60); return nf(Math.max(1, m)) + t(' دقيقة', ' min'); }

function podRow(e, i) {
    return `<button type="button" class="podrow ${pod.i === i ? 'is-on' : ''}" data-ep="${i}">
        <span class="podrow-play" aria-hidden="true">▶</span>
        <span class="podrow-body">
            <span class="podrow-title">${esc(epTitle(e))}</span>
            <span class="podrow-meta">${esc(secName(e.section))} · ${fmtMin(e.secs)}</span>
        </span>
    </button>`;
}

function audioBooks() {
    return state.books.filter((b) => bookAudio(b)).sort((a, b) => (bookAudio(b).secs || 0) - (bookAudio(a).secs || 0));
}

function partialCount() {
    return state.books.filter((b) => { const a = bookAudio(b); return a && a.partial; }).length;
}
function viewAudioBooks() {
    const list = audioBooks();
    const mins = Math.round(list.reduce((s, b) => s + (bookAudio(b).secs || 0), 0) / 60);
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${t('الكتب الصوتية', 'Audiobooks')}</span></nav>
    <h1 class="h1">${t('الكتب الصوتية', 'Audiobooks')}</h1>
    <p class="lead">${t(
        nf(list.length) + ' كتاب بصوت عربي مسجّل، ' + nf(mins) + ' دقيقة استماع. كل تسجيل مربوط بكتابه، وبعضه حلقات من بودكاست رواق.',
        nf(list.length) + ' books with recorded Arabic audio, ' + nf(mins) + ' minutes of listening. Every recording is linked to its book, and some are Riwaq podcast episodes.',
    )}</p>
    <div class="list">${list
        .map((b) => {
            const a = bookAudio(b);
            const n = (a.clips && a.clips.length) || a.n || 1;
            return `<a class="row" href="#/book/${encodeURIComponent(b.id)}">
                ${cover(b)}
                <span class="row-body">
                    <span class="row-title">${esc(bTitle(b))}</span>
                    <span class="row-author">${esc(bAuthor(b))}</span>
                    <span class="row-meta">${nf(n)} ${t('تسجيل', 'recordings')} · ${nf(Math.round((a.secs || 0) / 60))} ${t('دقيقة', 'min')}</span>
                </span>
            </a>`;
        })
        .join('')}</div>`;
}

const POD_LINKS = {
    spotify: '',
    apple: 'https://podcasts.apple.com/us/podcast/%D8%A8%D9%88%D8%AF%D9%83%D8%A7%D8%B3%D8%AA-%D8%B1%D9%88%D8%A7%D9%82/id6846600823',
    rss: 'https://elsayed1334.github.io/riwaq/podcast.xml',
};

function subscribeBar() {
    const btn = (href, label, soon) =>
        href
            ? `<a class="subbtn" href="${esc(href)}" target="_blank" rel="noreferrer">${label}</a>`
            : `<span class="subbtn subbtn-soon" aria-disabled="true">${label} <em>${t('قريبًا', 'soon')}</em></span>`;
    return `<div class="subscribe" id="subscribe">
        ${btn(POD_LINKS.spotify, t('اسمع على سبوتيفاي', 'Listen on Spotify'))}
        ${btn(POD_LINKS.apple, t('اسمع على أبل بودكاست', 'Listen on Apple Podcasts'))}
        <button type="button" class="subbtn subbtn-rss" id="rsscopy">${t('رابط RSS', 'RSS feed')}</button>
    </div>
    <p class="subnote">${t(
        'الحلقات منشورة على RSS جاهزة للإضافة على سبوتيفاي وأبل بودكاست. أزرار المنصتين بتتفعّل أول ما نربط حساب البودكاست.',
        'Episodes are published on RSS, ready for Spotify and Apple Podcasts. Those two buttons turn on once the podcast account is linked.',
    )}</p>`;
}

function indexRow(x) {
    const link = x.w
        ? `<a class="idx-link" href="${esc(x.w)}" target="_blank" rel="noreferrer">${t('صفحة الكتاب', 'About the book')}</a>`
        : '';
    const full = x.full
        ? `<a class="idx-full" href="#/all?q=${encodeURIComponent(x.t)}">${t('اقرأه هنا', 'Read it here')}</a>`
        : '';
    return `<div class="idx-row">
        <div class="idx-main"><span class="idx-title">${esc(x.t)}</span>
        <span class="idx-meta">${x.a ? `<a class="author-link" href="#/author/${encodeURIComponent(x.a)}">${esc(x.a)}</a>` : esc(t('غير معروف', 'Unknown'))}${x.y ? ' · ' + esc(x.y) : ''}${x.g ? ' · ' + esc(x.g) : ''}</span></div>
        <div class="idx-actions">${full}${link}</div>
    </div>`;
}

function indexFiltered() {
    const q = state.iq.trim();
    let rows = state.index;
    if (state.ie) rows = rows.filter((x) => x.e === state.ie);
    if (state.ifull) rows = rows.filter((x) => x.full);
    if (q) {
        const nq = q.replace(/[\u064B-\u0652]/g, '');
        rows = rows.filter((x) => (x.t + ' ' + x.a).replace(/[\u064B-\u0652]/g, '').includes(nq));
    }
    return rows;
}

function viewIndex() {
    const all = state.index;
    const rows = indexFiltered();
    const eras = ['', 'تراث', 'نهضة', 'حديث'];
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${t('فهرس الكتب', 'Book index')}</span></nav>
    <h1 class="h1">${t('فهرس الكتب والأدباء', 'Books and authors index')}</h1>
    <p class="lead">${t(
        nf(all.length) + ' عنوان في الفهرس، لأكثر من ' + nf(new Set(all.map((x) => x.a)).size) + ' مؤلف، من التراث إلى اليوم. الكتب اللي نصها الكامل عندنا مكتوب عليها «اقرأه هنا»؛ والباقي نبذة ولينك للمصدر.',
        nf(all.length) + ' titles by ' + nf(new Set(all.map((x) => x.a)).size) + ' authors, from the classics to today. Titles whose full text we host say "Read it here"; the rest link to their source page.',
    )}</p>
    <div class="search"><input id="iq" type="search" value="${esc(state.iq)}" placeholder="${t('ابحث باسم كتاب أو مؤلف', 'Search by title or author')}" aria-label="${t('بحث', 'Search')}" /></div>
    <div class="idx-filters">
        ${eras.map((e) => `<button type="button" class="chip${state.ie === e ? ' on' : ''}" data-era="${esc(e)}">${e || t('الكل', 'All')}</button>`).join('')}
        <button type="button" class="chip${state.ifull ? ' on' : ''}" id="ifull">${t('عندنا نصه كامل', 'Full text here')}</button>
    </div>
    ${(() => {
        const size = 50;
        const pages = Math.max(1, Math.ceil(rows.length / size));
        const pg = Math.min(state.ipage, pages - 1);
        const slice = rows.slice(pg * size, pg * size + size);
        return `<p class="idx-count">${t(nf(rows.length) + ' نتيجة · صفحة ' + nf(pg + 1) + ' من ' + nf(pages), nf(rows.length) + ' results · page ' + nf(pg + 1) + ' of ' + nf(pages))}</p>
        <div class="idx-list">${slice.map(indexRow).join('')}</div>
        <div class="idx-pager">
            <button type="button" class="btn btn-ghost" id="iprev" ${pg === 0 ? 'disabled' : ''}>${t('السابق', 'Previous')}</button>
            <button type="button" class="btn btn-ghost" id="inext" ${pg >= pages - 1 ? 'disabled' : ''}>${t('التالي', 'Next')}</button>
        </div>`;
    })()}`;
}

function authorBooks(name) {
    const inLib = state.books.filter((b) => (b.author || '') === name);
    const idxRows = state.index.filter((x) => (x.a || '') === name);
    return { inLib, idxRows };
}

function viewAuthors() {
    const curated = Object.keys(state.authors);
    const counts = {};
    state.index.forEach((x) => { if (x.a) counts[x.a] = (counts[x.a] || 0) + 1; });
    const names = Array.from(new Set([...curated, ...Object.keys(counts)]));
    names.sort((a, b) => (state.authors[b] ? state.authors[b].length : counts[b] || 0) - (state.authors[a] ? state.authors[a].length : counts[a] || 0));
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${t('الأدباء', 'Authors')}</span></nav>
    <h1 class="h1">${t('الأدباء والكتّاب', 'Authors')}</h1>
    <p class="lead">${t(nf(names.length) + ' مؤلف، ولكل واحد صفحة فيها نبذة وكل كتبه بسنة النشر ونوعها.', nf(names.length) + ' authors, each with a page holding a bio and all their books with year and genre.')}</p>
    <div class="authgrid">${names.map((n) => {
        const c = (state.authors[n] || []).length || counts[n] || 0;
        return `<a class="authcard" href="#/author/${encodeURIComponent(n)}"><b>${esc(n)}</b><span>${nf(c)} ${t('كتاب', 'books')}</span></a>`;
    }).join('')}</div>`;
}

function viewAuthor(name) {
    const { inLib, idxRows } = authorBooks(name);
    const seen = new Set(inLib.map((b) => b.title));
    const rest = idxRows.filter((x) => !seen.has(x.t));
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><a href="#/index">${t('الفهرس', 'Index')}</a><span>/</span><span>${esc(name)}</span></nav>
    <h1 class="h1">${esc(name)}</h1>
    <div class="author-bio" id="authorbio"><p class="loading">${t('جارٍ تحميل النبذة…', 'Loading the bio…')}</p></div>
    <div class="stats">
        <div><b>${nf(inLib.length)}</b><span>${t('كتاب بنص كامل عندنا', 'books in full here')}</span></div>
        <div><b>${nf(inLib.length + rest.length)}</b><span>${t('عنوان في الفهرس', 'titles in the index')}</span></div>
    </div>
    ${inLib.length ? `<section class="block"><h2 class="block-title">${t('اقرأ له هنا', 'Read here')}</h2>
        <div class="list">${inLib.map((b) => `<a class="row" href="#/book/${encodeURIComponent(b.id)}">${cover(b)}<span class="row-body"><span class="row-title">${esc(bTitle(b))}</span><span class="row-author">${esc(secName(b.section))} · ${nf(b.words)} ${t('كلمة', 'words')}</span></span></a>`).join('')}</div></section>` : ''}
    ${(state.authors[name] || []).length ? `<section class="block"><h2 class="block-title">${t('كل كتبه', 'All his books')} (${nf(state.authors[name].length)})</h2>
        <div class="idx-list">${state.authors[name].map((b) => `<div class="idx-row">
            <div class="idx-main"><span class="idx-title">${esc(b.t)}</span>
            <span class="idx-meta">${b.y ? esc(b.y) : ''}${b.k ? (b.y ? ' · ' : '') + esc(b.k) : ''}</span>
            <span class="idx-note">${esc(b.n)}</span></div>
            <div class="idx-actions">${b.src ? `<a class="idx-link" href="${esc(b.src)}" target="_blank" rel="noreferrer">${t('صفحة الكتاب', 'About')}</a>` : ''}</div>
        </div>`).join('')}</div></section>` : ''}
    ${rest.length ? `<section class="block"><h2 class="block-title">${t('كتبه في الفهرس', 'In the index')}</h2>
        <div class="idx-list">${rest.map(indexRow).join('')}</div></section>` : ''}
    ${!inLib.length && !rest.length ? `<p class="empty">${t('مفيش كتب مسجّلة لهذا المؤلف.', 'No books recorded for this author.')}</p>` : ''}`;
}

function loadAuthorBio(name) {
    const box = document.getElementById('authorbio');
    if (!box) return;
    const url = 'https://ar.wikipedia.org/w/api.php?action=query&format=json&origin=*&prop=extracts&exintro=1&explaintext=1&redirects=1&titles=' + encodeURIComponent(name);
    fetch(url)
        .then((r) => r.json())
        .then((j) => {
            const pages = (j.query && j.query.pages) || {};
            const page = Object.values(pages)[0];
            const text = page && page.extract ? page.extract.trim() : '';
            if (!text) {
                box.innerHTML = `<p class="muted">${t('مفيش نبذة متاحة لهذا الاسم على ويكيبيديا.', 'No Wikipedia bio found for this name.')}</p>`;
                return;
            }
            const short = text.length > 900 ? text.slice(0, 900).replace(/\s+\S*$/, '') + '…' : text;
            const link = 'https://ar.wikipedia.org/wiki/' + encodeURIComponent(name);
            box.innerHTML = `<p class="author-text">${esc(short)}</p><p class="src"><a href="${link}" target="_blank" rel="noreferrer">${t('النبذة من ويكيبيديا', 'Bio from Wikipedia')}</a></p>`;
        })
        .catch(() => { box.innerHTML = `<p class="muted">${t('تعذّر تحميل النبذة.', 'Could not load the bio.')}</p>`; });
}

function buildQuoteImage(text, title, author, cb) {
    const W = 1080;
    const H = 1080;
    const c = document.createElement('canvas');
    c.width = W;
    c.height = H;
    const g = c.getContext('2d');
    g.fillStyle = '#faf5ea';
    g.fillRect(0, 0, W, H);
    g.strokeStyle = '#c9922f';
    g.lineWidth = 6;
    g.strokeRect(34, 34, W - 68, H - 68);
    g.direction = 'rtl';
    g.textAlign = 'right';
    g.fillStyle = '#17305c';
    g.font = '700 34px system-ui, "Noto Naskh Arabic", serif';
    g.fillText('رواق', W - 90, 130);
    g.font = '400 22px system-ui, sans-serif';
    g.fillStyle = '#5b6478';
    g.fillText('عالم من الكتب بين يديك', W - 90, 168);

    const maxW = W - 200;
    const quote = String(text || '').replace(/\s+/g, ' ').trim().slice(0, 420);
    let size = 44;
    let lines = [];
    const wrap = (fs) => {
        g.font = `${fs}px "Noto Naskh Arabic", Georgia, serif`;
        const words = quote.split(' ');
        const out = [];
        let line = '';
        for (const w of words) {
            const test = line ? line + ' ' + w : w;
            if (g.measureText(test).width > maxW && line) { out.push(line); line = w; }
            else line = test;
        }
        if (line) out.push(line);
        return out;
    };
    lines = wrap(size);
    while (lines.length * (size * 1.5) > H - 480 && size > 26) {
        size -= 4;
        lines = wrap(size);
    }
    g.fillStyle = '#1c2434';
    g.font = `${size}px "Noto Naskh Arabic", Georgia, serif`;
    let y = 330;
    for (const l of lines) {
        g.fillText('«' + l + (l === lines[lines.length - 1] ? '»' : ''), W - 100, y);
        y += size * 1.5;
    }
    g.fillStyle = '#c9922f';
    g.fillRect(W - 100 - 60, H - 250, 60, 4);
    g.fillStyle = '#17305c';
    g.font = '700 34px system-ui, sans-serif';
    g.fillText(title || '', W - 100, H - 190);
    g.fillStyle = '#5b6478';
    g.font = '400 26px system-ui, sans-serif';
    g.fillText(author || '', W - 100, H - 146);
    g.font = '400 20px system-ui, sans-serif';
    g.fillText('elsayed1334.github.io/riwaq', W - 100, H - 96);
    c.toBlob((blob) => cb(blob, c), 'image/png');
}

function quoteShare(blob, title) {
    const file = new File([blob], 'riwaq-quote.png', { type: 'image/png' });
    if (navigator.canShare && navigator.canShare({ files: [file] })) {
        navigator.share({ files: [file], title: title || 'رواق' }).catch(() => {});
        return;
    }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'riwaq-quote.png';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

function viewCounts() { return store.get('riwaq.views', {}); }

function bumpView(id) {
    const v = viewCounts();
    v[id] = (v[id] || 0) + 1;
    store.set('riwaq.views', v);
}

function bookCard(b) {
    const a = bookAudio(b);
    return `<a class="bcard" href="#/book/${encodeURIComponent(b.id)}">
        ${cover(b)}
        <span class="bcard-title">${esc(bTitle(b))}</span>
        <span class="bcard-author">${esc(bAuthor(b))}</span>
        <span class="bcard-line">${esc(secName(b.section))} · ${nf(b.words)} ${t('كلمة', 'words')}</span>
        <span class="bcard-badges">${hasText(b) ? `<em class="badge badge-full">${t('نص كامل', 'Full text')}</em>` : ''}${b.ocr ? `<em class="badge badge-ocr">${t('نص آلي', 'OCR')}</em>` : ''}${b.incomplete ? `<em class="badge badge-inc">${t('غير مكتمل', 'Incomplete')}</em>` : ''}${a ? `<em class="badge badge-audio">🎧</em>` : ''}</span>
    </a>`;
}

function carousel(id, title, books, href) {
    if (!books.length) return '';
    return `<section class="shelf">
        <div class="shelf-head"><h2 class="block-title">${title}</h2>${href ? `<a class="shelf-all" href="${href}">${t('الكل', 'All')} ←</a>` : ''}</div>
        <div class="carousel" id="${id}">${books.map(bookCard).join('')}</div>
    </section>`;
}

function latestBooks(n) {
    const withText = textBooks();
    const byDate = withText.slice().reverse();
    return byDate.slice(0, n);
}

function mostRead(n) {
    const v = viewCounts();
    const scored = state.books.map((b) => ({ b, s: v[b.id] || 0 }));
    scored.sort((x, y) => y.s - x.s);
    const top = scored.filter((x) => x.s > 0).slice(0, n).map((x) => x.b);
    if (top.length >= n) return top;
    const feat = [];
    for (const w of ['البخلاء', 'كليلة ودمنة', 'مقدمة ابن خلدون', 'رسالة الغفران', 'حي بن يقظان', 'الأيام']) {
        const f = textBooks().find((b) => b.title === w);
        if (f && !top.includes(f)) feat.push(f);
    }
    return top.concat(feat).slice(0, n);
}

function eraPicks(n) {
    const pick = (sec) => textBooks().filter((b) => b.section === sec).slice(0, n);
    return pick('turath').concat(pick('shir')).slice(0, n * 2);
}

function viewPodcast() {
    const eps = (pod.eps || []).filter((e) => e.audio);
    const totalSecs = eps.reduce((a, e) => a + (e.secs || 0), 0);
    const cur = eps[pod.i];
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${t('بودكاست رواق', 'Riwaq podcast')}</span></nav>
    <h1 class="h1">${t('بودكاست رواق', 'Riwaq podcast')}</h1>
    <p class="lead">${t(
        'حلقات عن الكتب والروايات والقصص: تعريف بالعمل ثم قراءة من نصه. ' + nf(eps.length) + ' حلقة مسجّلة بصوت عربي، حوالي ' + nf(Math.round(totalSecs / 60)) + ' دقيقة، بتشتغل من أي متصفح.',
        'Episodes on books, novels and stories: an introduction to the work, then a reading from its text. ' + nf(eps.length) + ' episodes recorded in Arabic, about ' + nf(Math.round(totalSecs / 60)) + ' minutes, playable in any browser.',
    )}</p>
    ${subscribeBar()}
    ${cur
        ? `<div class="player" id="player">
            <p class="player-label">${t('الآن', 'Now playing')}</p>
            <h2 class="player-title">${esc(epTitle(cur))}</h2>
            <p class="player-desc">${esc(epDesc(cur))}</p>
            ${cur.audio ? `<audio id="podaudio" controls preload="metadata" src="${cur.audio}" style="width:100%;margin:0 0 10px"></audio>` : `<p class="ttsnote">${t('الحلقة دي لسه من غير تسجيل صوتي.', 'This episode has no recording yet.')}</p>`}
            <div class="player-controls">
                <button type="button" class="btn btn-ghost" id="podprev" ${pod.i === 0 ? 'disabled' : ''}>${t('السابق', 'Previous')}</button>
                <button type="button" class="btn btn-ghost" id="podnext" ${pod.i >= eps.length - 1 ? 'disabled' : ''}>${t('التالي', 'Next')}</button>
            </div>
            <p class="ttsnote" id="podnote">${cur.audio ? esc(t('صوت الحلقة مسجّل ومتاح للتشغيل والتحميل.', 'This episode has recorded audio you can play or download.')) : esc(ttsStatusText())}</p>
            <details class="podscript"><summary>${t('نص الحلقة', 'Episode script')}</summary><p>${esc(epScript(cur)).replace(/\n/g, '<br>')}</p></details>
        </div>`
        : `<p class="loading">${t('جارٍ تحميل الحلقات…', 'Loading episodes…')}</p>`}
    <p class="src"><a href="podcast.xml" target="_blank" rel="noreferrer">${t('اشترك في البودكاست (RSS)', 'Subscribe to the podcast (RSS)')}</a> · ${t('الحلقات مسجّلة بصوت عربي وبتشتغل من غير إنترنت بعد التحميل.', 'Episodes are recorded in Arabic and play offline once downloaded.')}</p>
    <section class="block"><h2 class="block-title">${t('كل الحلقات', 'All episodes')}</h2>
    <div class="podlist">${eps.map(podRow).join('')}</div></section>`;
}

function podPlay(i, autoplay) {
    pod.i = i;
    const eps = pod.eps || [];
    const e = eps[i];
    if (!e) return;
    if (e.audio) {
        renderPodcast();
        const el = document.getElementById('podaudio');
        if (el) {
            el.src = e.audio;
            el.addEventListener('ended', () => { if (pod.i < eps.length - 1) podPlay(pod.i + 1, true); }, { once: true });
            if (autoplay !== false) el.play().catch(() => {});
        }
        pod.on = false;
        return;
    }
    pod.on = false;
    renderPodcast();
}

function renderPodcast() {
    const app = document.getElementById('app');
    if (!app) return;
    const y = window.scrollY;
    app.innerHTML = viewPodcast();
    wirePodcast();
    window.scrollTo(0, y);
}

function wirePodcast() {

    const rss = document.getElementById('rsscopy');
    if (rss) rss.addEventListener('click', () => {
        const url = POD_LINKS.rss;
        const done = () => { rss.textContent = t('اتنسخ الرابط ✓', 'Link copied ✓'); setTimeout(() => { rss.textContent = t('رابط RSS', 'RSS feed'); }, 1800); };
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, () => window.open(url, '_blank'));
        else window.open(url, '_blank');
    });
    const prev = document.getElementById('podprev');
    if (prev) prev.addEventListener('click', () => { ttsStop(); podPlay(Math.max(0, pod.i - 1)); });
    const next = document.getElementById('podnext');
    if (next) next.addEventListener('click', () => { ttsStop(); podPlay(Math.min((pod.eps || []).length - 1, pod.i + 1)); });
    const audio = document.getElementById('podaudio');
    if (audio) audio.addEventListener('error', () => {
        const n = document.getElementById('podnote');
        if (n) n.textContent = t('الملف الصوتي مش متاح.', 'Audio file unavailable.');
    });
    document.querySelectorAll('.podrow').forEach((row) => row.addEventListener('click', () => {
        const i = Number(row.getAttribute('data-ep'));
        ttsStop();
        podPlay(i);
        window.scrollTo(0, 0);
    }));
}

function renderAllBody() {
    const body = document.getElementById('catbody');
    if (body) body.innerHTML = catListHTML();
    const more = document.getElementById('catmore');
    if (more) more.addEventListener('click', () => { cat.limit += 60; renderAllBody(); });
}

function renderAll() {
    const app = document.getElementById('app');
    if (!app) return;
    const y = window.scrollY;
    const q = cat.q;
    app.innerHTML = viewAll();
    cat.q = q;
    wire(parse(), null);
    renderAllBody();
    window.scrollTo(0, y);
}

function parse() {
    const h = location.hash.replace(/^#\/?/, '');
    return h.split('/').filter(Boolean).map(decodeURIComponent);
}

/* ===== OpenITI NC (غير تجاري) — عزل صارم عن أي إعلان =====
   كل كتاب ترخيصه CC BY-NC-SA بيتعلّم بحقل nc=true وlicense="openiti-nc".
   enforceAdPolicy(true) بيطفي الإعلانات على مستوى الصفحة كلها وبيشيل أي وحدة
   إعلانية موجودة أو بتتحقن بعد كده (MutationObserver)، وده اللي بيمنع
   ظهور إعلان على صفحة نص غير تجاري. */
const NC_IDS = new Set();
/* الافتراضي آمن: الكتاب مش بياخد إعلان غير لو ترخيصه متطابق مع نمط آمن معروف.
   أي ترخيص غير معروف أو مش متطابق (ومش مسجّل nc) بيتعامل كأنه غير تجاري. */
const SAFE_LICENSE = /(?:ال)?ملكية\s*(?:ال)?عامة|(?:ال)?ملك\s*(?:ال)?عام|public\s*domain|CC0|CC[ -]?BY(?!-NC)|(?:ال)?ترخيص\s*(?:ال)?حر|رخصة\s*حرة/i;
const isNCBook = (b) => {
    if (!b) return false;   /* مفيش كتاب = صفحة عادية، الإعلانات شغالة */
    if (b.nc === true || b.license === 'openiti-nc' || NC_IDS.has(b.id)) return true;
    const lic = String(b.licenseLabel || b.license || '').trim();
    if (!lic) return true;
    return !SAFE_LICENSE.test(lic);
};
let ncObserver = null;
function stripAdUnits() {
    document.querySelectorAll('.adsx,[data-adsx-slot],.adsbygoogle').forEach((n) => {
        const box = n.closest ? (n.closest('.adsx') || n) : n;
        if (box && box.remove) box.remove();
    });
}
function enforceAdPolicy(nc) {
    const root = document.documentElement;
    root.setAttribute('data-ads', nc ? 'off' : 'on');
    if (nc) stripAdUnits();
    if (nc && !ncObserver && document.body) {
        ncObserver = new MutationObserver(() => {
            if (document.documentElement.getAttribute('data-ads') === 'off') stripAdUnits();
        });
        ncObserver.observe(document.body, { childList: true, subtree: true });
    }
}

async function route() {
    const parts = parse();
    const curBook = (parts[0] === 'book' || parts[0] === 'read') ? state.byId[parts[1] || ''] : null;
    enforceAdPolicy(curBook ? isNCBook(curBook) : false);
    const app = document.getElementById('app');
    if (parts[0] === 'read') {
        const b = state.byId[parts[1] || ''];
        if (!b) { app.innerHTML = `<div class="block"><h1 class="h1">${t('الكتاب غير موجود', 'Book not found')}</h1><a class="btn" href="#/">${t('العودة للرئيسية', 'Back home')}</a></div>`; return; }
        state.text = null;
        state.page = parts[2] ? Number(parts[2]) : 0;
        state.partList = (b.parts && b.parts.length) ? b.parts : null;
        const posmap = store.get('riwaq.part', {});
        state.part = state.partList ? Math.min(Math.max(Number(posmap[b.id] || 0), 0), state.partList.length - 1) : 0;
        app.innerHTML = viewReader(b);
        wire(parts, b);
        try {
            const key = 'riwaq.text.' + b.id + (state.partList ? '.' + state.part : '');
            const cached = sessionStorage.getItem(key);
            const data = cached ? JSON.parse(cached) : (state.partList ? await loadPartJson(state.partList[state.part].f) : await loadTextJson(b.id, b.repo === 't2'));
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
    else if (parts[0] === 'all') html = viewAll();
    else if (parts[0] === 'podcast') html = viewPodcast();
    else if (parts[0] === 'audio') html = viewAudioBooks();
    else if (parts[0] === 'index') html = viewIndex();
    else if (parts[0] === 'authors') html = viewAuthors();
    else if (parts[0] === 'author') html = viewAuthor(decodeURIComponent(parts.slice(1).join('/')));
    else if (parts[0] === 'about') html = viewAbout();
    else if (parts[0] === 'section') html = viewSection(parts[1] || '');
    else if (parts[0] === 'book') { html = viewBook(parts[1] || ''); try { bumpView(parts[1] || ''); } catch (e) {} }
    else html = viewHome();
    app.innerHTML = html;
    wire(parts, null);
    if (parts[0] === 'podcast') podEps().then(() => { if (!pod.eps.length) return; renderPodcast(); });
    if (parts[0] === 'author') loadAuthorBio(decodeURIComponent(parts.slice(1).join('/')));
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
                      .join('')}${res.length === 0 ? `<p class="empty">${t('لا نتائج مطابقة.', 'No matches.')}</p>` : ''}<button type="button" class="more" id="qall">${t('ابحث في المكتبة الكاملة', 'Search the full library')}</button></div>`
                : '';
        });
    }
    const iq = document.getElementById('iq');
    if (iq) {
        iq.addEventListener('input', () => {
            state.iq = iq.value;
            state.ilimit = 60;
            state.ipage = 0;
            const app2 = document.getElementById('app');
            const y = window.scrollY;
            app2.innerHTML = viewIndex();
            wire(['index'], null);
            window.scrollTo(0, y);
            const box = document.getElementById('iq');
            if (box) { box.focus(); box.setSelectionRange(box.value.length, box.value.length); }
        });
    }
    document.querySelectorAll('.chip[data-era]').forEach((c) => c.addEventListener('click', () => {
        state.ie = c.getAttribute('data-era') || '';
        state.ilimit = 60;
        state.ipage = 0;
        document.getElementById('app').innerHTML = viewIndex();
        wire(['index'], null);
    }));
    const ifull = document.getElementById('ifull');
    if (ifull) ifull.addEventListener('click', () => {
        state.ifull = !state.ifull;
        state.ilimit = 60;
        state.ipage = 0;
        document.getElementById('app').innerHTML = viewIndex();
        wire(['index'], null);
    });
    const iprev = document.getElementById('iprev');
    if (iprev) iprev.addEventListener('click', () => {
        state.ipage = Math.max(0, state.ipage - 1);
        document.getElementById('app').innerHTML = viewIndex();
        wire(['index'], null);
        window.scrollTo(0, 0);
    });
    const inext = document.getElementById('inext');
    if (inext) inext.addEventListener('click', () => {
        state.ipage += 1;
        document.getElementById('app').innerHTML = viewIndex();
        wire(['index'], null);
        window.scrollTo(0, 0);
    });
    document.querySelectorAll('.quick-card[data-subj]').forEach((card) => card.addEventListener('click', () => {
        cat.subj = card.getAttribute('data-subj') || '';
        cat.q = '';
        location.hash = '#/all';
    }));
    const qall = document.getElementById('qall');
    if (qall) qall.addEventListener('click', () => {
        cat.q = (document.getElementById('q') || {}).value || '';
        location.hash = '#/all';
    });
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
            if (b.parts && b.parts.length) {
                toc.innerHTML = b.parts.map((p, i) => `<li><a href="#/read/${encodeURIComponent(b.id)}/0" data-part="${i}">${esc(p.t)}</a></li>`).join('');
                toc.querySelectorAll('a[data-part]').forEach((a) => a.addEventListener('click', () => {
                    const pm = store.get('riwaq.part', {}); pm[b.id] = Number(a.dataset.part); store.set('riwaq.part', pm);
                }));
            } else
            loadTextJson(b.id)
                .then((d) => d)
                .then((d) => { toc.innerHTML = d.chapters.map((c, i) => `<li><a href="#/read/${encodeURIComponent(b.id)}/${i}">${esc(c.t)}</a></li>`).join(''); })
                .catch(() => { toc.innerHTML = `<li class="toc-loading">${t('الفهرس غير متاح.', 'Contents unavailable.')}</li>`; });
        }
        const listen = document.getElementById('listen');
        if (listen && b && !listen.disabled) listen.addEventListener('click', () => {
            const bar = document.getElementById('audiobar');
            const au = document.getElementById('bookaudio');
            if (!bar || !au) return;
            bar.hidden = false;
            bar.scrollIntoView({ behavior: 'smooth', block: 'center' });
            const pr = au.play();
            if (pr && pr.catch) pr.catch(() => {});
        });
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
        const psel = document.getElementById('partsel');
        if (psel && state.partList) psel.addEventListener('change', () => {
            const idx = Number(psel.value) || 0;
            const pm = store.get('riwaq.part', {}); pm[readerBook.id] = idx; store.set('riwaq.part', pm);
            state.part = idx; state.page = 0; state.text = null;
            document.getElementById('app').innerHTML = viewReader(readerBook);
            wire(parts, readerBook);
            window.scrollTo(0, 0);
            loadPartJson(state.partList[idx].f).then((d) => {
                state.text = d;
                document.getElementById('app').innerHTML = viewReader(readerBook);
                wire(parts, readerBook);
            }).catch(() => {});
        });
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
        const qf = document.getElementById('qshare');
        if (qf) {
            const onSel = () => {
                const sel = window.getSelection();
                const txt = sel ? String(sel).trim() : '';
                const inReader = sel && sel.anchorNode && sel.anchorNode.parentElement && sel.anchorNode.parentElement.closest('.reader-text');
                qf.hidden = !(txt.length > 15 && inReader);
                qf.dataset.text = qf.hidden ? '' : txt;
            };
            if (!window.__qselBound) {
                window.__qselBound = true;
                document.addEventListener('selectionchange', () => {
                    const btn = document.getElementById('qshare');
                    if (!btn) return;
                    const sel = window.getSelection();
                    const txt = sel ? String(sel).trim() : '';
                    const node = sel && sel.anchorNode;
                    const el = node && (node.nodeType === 1 ? node : node.parentElement);
                    const inReader = el && el.closest && el.closest('.reader-text');
                    btn.hidden = !(txt.length > 15 && inReader);
                    btn.dataset.text = btn.hidden ? '' : txt;
                });
            }
            qf.addEventListener('click', () => {
                const txt = qf.dataset.text || '';
                if (!txt) return;
                buildQuoteImage(txt, bTitle(readerBook), bAuthor(readerBook), (blob) => quoteShare(blob, bTitle(readerBook)));
                qf.hidden = true;
            });
        }
        const tp = document.getElementById('ttsplay');
        if (tp) {
            const pageText = () => {
                const art = document.querySelector('.reader-text');
                return art ? art.innerText : '';
            };
            const label = () => (tts.on ? '⏸ ' + t('إيقاف مؤقت', 'Pause') : '🔊 ' + t('اسمع الصفحة', 'Listen'));
            tp.textContent = label();
            tp.addEventListener('click', () => {
                if (!ttsAvailable()) return;
                if (tts.on) {
                    window.speechSynthesis.pause();
                    tts.on = false;
                    tp.textContent = '▶ ' + t('كمّل', 'Resume');
                    tts.paused = true;
                    return;
                }
                if (tts.paused) {
                    tts.paused = false;
                    tts.on = true;
                    window.speechSynthesis.resume();
                    tp.textContent = '⏸ ' + t('إيقاف مؤقت', 'Pause');
                    return;
                }
                const rate = Number(store.get('riwaq.ttsRate', 1)) || 1;
                const ok = ttsSpeak(pageText(), () => { tp.textContent = label(); }, rate);
                if (!ok) {
                    tp.textContent = '🔊 ' + t('مفيش صوت عربي على الجهاز', 'No Arabic voice');
                    return;
                }
                tp.textContent = '⏸ ' + t('إيقاف مؤقت', 'Pause');
            });
            const rate = document.getElementById('ttsrate');
            if (rate) rate.addEventListener('change', () => {
                store.set('riwaq.ttsRate', rate.value);
                if (tts.on) {
                    window.speechSynthesis.cancel();
                    tts.on = false;
                    tts.paused = false;
                    const ok = ttsSpeak(pageText(), () => { tp.textContent = label(); }, Number(rate.value) || 1);
                    if (ok) tp.textContent = '⏸ ' + t('إيقاف مؤقت', 'Pause');
                }
            });
        }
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
    if (parts[0] === 'all') {
        const cq = document.getElementById('cq');
        if (cq) cq.addEventListener('input', () => {
            cat.q = cq.value;
            cat.limit = 60;
            renderAllBody();
        });
        catOnProgress = () => renderAllBody();
        document.querySelectorAll('#subjchips .chip').forEach((chip) => chip.addEventListener('click', () => {
            cat.subj = chip.getAttribute('data-subj') || '';
            cat.limit = 60;
            renderAll();
        }));
        document.querySelectorAll('#langchips .chip').forEach((chip) => chip.addEventListener('click', () => {
            const code = chip.getAttribute('data-lang');
            cat.q = '';
            catLoad(code).then(() => renderAll());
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
    const navAll = document.getElementById('navall');
    if (navAll) navAll.textContent = t('المكتبة الكاملة', 'Library');
    const navPod = document.getElementById('navpod');
    if (navPod) navPod.textContent = t('بودكاست', 'Podcast');
    const navAud = document.getElementById('navaud');
    if (navAud) navAud.textContent = t('كتب صوتية', 'Audio books');
    const brand = document.querySelector('.sitebrand');
    if (brand) brand.textContent = t('رواق', 'Riwaq');
    const foot = document.getElementById('netFoot');
    if (foot) {
        const nm = {'شبكة الحكايات': 'Story network', 'رواق': 'Riwaq', 'مملكة الحواديت': 'Story Kingdom', 'التاريخ يروي': 'Tarikh Yarwi', 'اقتباس': 'Eqtbas', 'تحدي الحروف': 'Word Connect', 'جاوب لو تقدر': 'Jawab', 'ألواني': 'Alwani'};
        foot.querySelectorAll('a,span').forEach(function (el) {
            if (el.__ar === undefined) el.__ar = el.textContent.trim();
            const en = nm[el.__ar];
            el.textContent = isEn() && en ? en : el.__ar;
        });
    }
    applyTheme();
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', applyLang, {once: true});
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
    /* الكتب الموسومة hidden مخفية من العرض (نسخ مكرّرة/أقل جودة) لكنها باقية في البيانات والريبو */
    const visible = books.filter((b) => !b.hidden);
    state.books = visible;
    state.byId = Object.fromEntries(visible.map((b) => [b.id, b]));
    state.dl = dl;
    try {
        const idx = await fetch('data/audio_index.json').then((r) => r.json());
        Object.assign(audioIdx, idx);
    } catch (e) {}
    try {
        state.index = await fetch('data/index.json').then((r) => r.json());
    } catch (e) { state.index = []; }
    try {
        const ncl = await fetch('data/nc-ids.json').then((r) => r.json());
        (ncl.ids || []).forEach((id) => NC_IDS.add(id));
    } catch (e) {}
    try {
        state.epub = await fetch('data/epub_index.json').then((r) => r.json());
    } catch (e) { state.epub = {}; }
    try {
        state.authors = await fetch('data/authors.json').then((r) => r.json());
    } catch (e) { state.authors = {}; }
    state.i18n = i18n;
    window.addEventListener('hashchange', () => { state.q = ''; state.topic = ''; state.limit = 24; ttsStop(); route(); });
    route();
}

boot();

const TEXTS_CDN = 'https://cdn.jsdelivr.net/gh/Elsayed1334/riwaq-texts-pd@main/texts/';
const TEXTS_RAW = 'https://raw.githubusercontent.com/Elsayed1334/riwaq-texts-pd/main/texts/';
const TEXTS2_CDN = 'https://cdn.jsdelivr.net/gh/Elsayed1334/riwaq-texts-2@main/texts/';
const TEXTS2_RAW = 'https://raw.githubusercontent.com/Elsayed1334/riwaq-texts-2/main/texts/';
const PARTS_CDN = 'https://cdn.jsdelivr.net/gh/Elsayed1334/riwaq-texts-2@main/texts/';
const PARTS_RAW = 'https://raw.githubusercontent.com/Elsayed1334/riwaq-texts-2/main/texts/';
async function loadPartJson(file) {
    const name = encodeURIComponent(file) + '.json';
    for (const base of [PARTS_CDN, PARTS_RAW]) {
        try {
            const r = await fetch(base + name, {cache: 'force-cache'});
            if (r.ok) return await r.json();
        } catch (e) {}
    }
    throw new Error('part fetch failed');
}
async function loadTextJson(id, t2) {
    const name = encodeURIComponent(id) + '.json';
    const bases = t2 ? [TEXTS2_CDN, TEXTS2_RAW, TEXTS_CDN, TEXTS_RAW] : [TEXTS_CDN, TEXTS_RAW, TEXTS2_CDN, TEXTS2_RAW];
    for (const base of bases) {
        try {
            const r = await fetch(base + name, {cache: 'force-cache'});
            if (r.ok) return await r.json();
        } catch (e) {}
    }
    const r2 = await fetch('data/texts/' + name);
    return await r2.json();
}
