#!/usr/bin/env python3
import io, re, sys

P = '/downloads/riwaq-site/app.js'
s = io.open(P, encoding='utf-8').read()

# ---------------- 1. TTS engine + full library + podcast, appended before parse() ----------------
BLOCK = r'''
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
const cat = { manifest: null, lang: '', items: [], q: '', limit: 60, loading: false, progress: '' };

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

function catFiltered() {
    const term = cat.q.trim().toLowerCase();
    if (!term) return cat.items;
    return cat.items.filter((r) => String(r[1]).toLowerCase().includes(term) || String(r[2]).toLowerCase().includes(term));
}

function catRow(r) {
    const [gid, title, author, lang, year, died, chunk, idx] = r;
    return `<a class="catrow" href="#/g/${encodeURIComponent(lang)}/${chunk}/${idx}">
        <span class="catrow-title">${esc(title)}</span>
        <span class="catrow-meta">${esc(author || t('مؤلف غير معروف', 'Unknown author'))}${year ? ' · ' + year : ''} · ${t('جوتنبرج', 'Gutenberg')} #${gid}</span>
    </a>`;
}

function catListHTML() {
    if (cat.loading) return `<p class="loading">${esc(cat.progress || t('جارٍ التحميل…', 'Loading…'))}</p>`;
    const list = catFiltered();
    if (!list.length) return `<p class="empty">${t('لا عناوين مطابقة.', 'No matching titles.')}</p>`;
    const shown = list.slice(0, cat.limit);
    return `<p class="count">${nf(list.length)} ${t('عنوان', 'titles')}${cat.q ? ' · ' + t('بحث', 'search') : ''}</p>
    <div class="list">${shown.map(catRow).join('')}</div>
    ${list.length > cat.limit ? `<button type="button" class="more" id="catmore">${t('اعرض المزيد', 'Show more')}</button>` : ''}`;
}

function viewAll() {
    const m = cat.manifest;
    const langs = m ? m.langs : [];
    const chips = langs.slice(0, 14);
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${t('المكتبة الكاملة', 'Full library')}</span></nav>
    <h1 class="h1">${t('المكتبة الكاملة', 'The full library')}</h1>
    <p class="lead">${m
        ? t(
              'فهرس مشروع جوتنبرج كامل: ' + nf(m.total) + ' عنوان في ' + nf(langs.length) + ' لغة، كلها في الملكية العامة، مع رابط القراءة الكاملة على جوتنبرج. اختر لغة ثم ابحث بالعربية أو بلغة الكتاب.',
              'The complete Project Gutenberg catalogue: ' + nf(m.total) + ' titles in ' + nf(langs.length) + ' languages, all public domain, each linking to the full text at Gutenberg. Pick a language, then search by title or author.',
          )
        : t('جارٍ تحميل الفهرس…', 'Loading the catalogue…')}</p>
    <div class="chips" id="langchips">${chips
        .map((l) => `<button type="button" class="chip ${cat.lang === l.code ? 'is-on' : ''}" data-lang="${l.code}">${esc(t(l.ar, l.en))} · ${nf(l.count)}</button>`)
        .join('')}</div>
    <div class="search"><input id="cq" type="search" value="${esc(cat.q)}" placeholder="${t('ابحث باسم كتاب أو مؤلف', 'Search by title or author')}" aria-label="${t('بحث', 'Search')}" /></div>
    <div id="catbody">${cat.lang ? catListHTML() : `<p class="loading">${t('اختر لغة لتحميل فهرسها.', 'Pick a language to load its catalogue.')}</p>`}</div>`;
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
            <div><dt>${t('اللغة', 'Language')}</dt><dd>${esc(lang)}</dd></div>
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
        <p class="src"><a href="${gurl}" target="_blank" rel="noreferrer">${t('صفحة الكتاب على جوتنبرج', 'Book page at Gutenberg')} #${gid}</a></p>`;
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

function viewPodcast() {
    const eps = pod.eps || [];
    const totalSecs = eps.reduce((a, e) => a + (e.secs || 0), 0);
    const cur = eps[pod.i];
    return `<nav class="crumbs"><a href="#/">${t('رواق', 'Riwaq')}</a><span>/</span><span>${t('بودكاست رواق', 'Riwaq podcast')}</span></nav>
    <h1 class="h1">${t('بودكاست رواق', 'Riwaq podcast')}</h1>
    <p class="lead">${t(
        'حلقات عن الكتب والروايات والقصص: تعريف بالعمل ثم قراءة من نصه. ' + nf(eps.length) + ' حلقة، حوالي ' + nf(Math.round(totalSecs / 60)) + ' دقيقة، تُقرأ بصوت جهازك مباشرة.',
        'Episodes on books, novels and stories: an introduction to the work, then a reading from its text. ' + nf(eps.length) + ' episodes, about ' + nf(Math.round(totalSecs / 60)) + ' minutes, spoken by your device.',
    )}</p>
    ${cur
        ? `<div class="player" id="player">
            <p class="player-label">${t('الآن', 'Now playing')}</p>
            <h2 class="player-title">${esc(epTitle(cur))}</h2>
            <p class="player-desc">${esc(epDesc(cur))}</p>
            <div class="player-controls">
                <button type="button" class="btn" id="podplay">${pod.on ? t('إيقاف', 'Stop') : t('استمع', 'Play')}</button>
                <button type="button" class="btn btn-ghost" id="podprev" ${pod.i === 0 ? 'disabled' : ''}>${t('السابق', 'Previous')}</button>
                <button type="button" class="btn btn-ghost" id="podnext" ${pod.i >= eps.length - 1 ? 'disabled' : ''}>${t('التالي', 'Next')}</button>
            </div>
            <p class="ttsnote" id="podnote">${esc(ttsStatusText())}</p>
            <details class="podscript"><summary>${t('نص الحلقة', 'Episode script')}</summary><p>${esc(epScript(cur)).replace(/\n/g, '<br>')}</p></details>
        </div>`
        : `<p class="loading">${t('جارٍ تحميل الحلقات…', 'Loading episodes…')}</p>`}
    <section class="block"><h2 class="block-title">${t('كل الحلقات', 'All episodes')}</h2>
    <div class="podlist">${eps.map(podRow).join('')}</div></section>`;
}

function podPlay(i) {
    pod.i = i;
    pod.on = true;
    const eps = pod.eps || [];
    const e = eps[i];
    if (!e) return;
    const ok = ttsSpeak(epScript(e), () => { pod.on = false; renderPodcast(); });
    if (!ok) pod.on = false;
    renderPodcast();
    if (ok && ttsAvailable()) window.speechSynthesis.resume();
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
    const play = document.getElementById('podplay');
    if (play) play.addEventListener('click', () => {
        if (pod.on) { ttsStop(); pod.on = false; renderPodcast(); return; }
        podPlay(pod.i);
    });
    const prev = document.getElementById('podprev');
    if (prev) prev.addEventListener('click', () => { ttsStop(); podPlay(Math.max(0, pod.i - 1)); });
    const next = document.getElementById('podnext');
    if (next) next.addEventListener('click', () => { ttsStop(); podPlay(Math.min((pod.eps || []).length - 1, pod.i + 1)); });
    document.querySelectorAll('.podrow').forEach((row) => row.addEventListener('click', () => {
        const i = Number(row.getAttribute('data-ep'));
        ttsStop();
        podPlay(i);
        window.scrollTo(0, 0);
    }));
}
'''

anchor = 'function parse() {'
assert anchor in s
s = s.replace(anchor, BLOCK + '\n' + anchor, 1)

# ---------------- 2. route() dispatch ----------------
old = """    let html = '';
    if (parts.length === 0) html = viewHome();
    else if (parts[0] === 'about') html = viewAbout();"""
new = """    let html = '';
    if (parts.length === 0) html = viewHome();
    else if (parts[0] === 'all') html = viewAll();
    else if (parts[0] === 'g') html = viewCatBook(parts);
    else if (parts[0] === 'podcast') html = viewPodcast();
    else if (parts[0] === 'about') html = viewAbout();"""
assert old in s
s = s.replace(old, new, 1)

old = """    app.innerHTML = html;
    wire(parts, null);
}"""
new = """    app.innerHTML = html;
    wire(parts, null);
    if (parts[0] === 'all') {
        catManifest().then(() => {
            if (!cat.lang) { catLoad('en').then(() => renderAll()); return; }
            renderAll();
        });
    }
    if (parts[0] === 'g') fillCatBook(parts);
    if (parts[0] === 'podcast') podEps().then(() => { if (!pod.eps.length) return; renderPodcast(); });
}"""
assert old in s
s = s.replace(old, new, 1)

# ---------------- 3. viewHome: stats + entry cards ----------------
old = """        <div class="stats">
            <div><b>${nf(state.books.length)}</b><span>${t('عنوان في الفهرس', 'titles in the catalogue')}</span></div>
            <div><b>${nf(textBooks().length)}</b><span>${t('كتاب بنص كامل', 'books in full')}</span></div>
            <div><b>${nf(words())}</b><span>${t('كلمة للقراءة', 'words to read')}</span></div>
        </div>"""
new = """        <div class="stats">
            <div><b>${nf(state.books.length)}</b><span>${t('عنوان في الفهرس', 'titles in the catalogue')}</span></div>
            <div><b>${nf(textBooks().length)}</b><span>${t('كتاب بنص كامل', 'books in full')}</span></div>
            <div><b>${nf(words())}</b><span>${t('كلمة للقراءة', 'words to read')}</span></div>
        </div>
        <div class="quick">
            <a class="quick-card" href="#/all"><b>${t('المكتبة الكاملة', 'Full library')}</b><span>${catTotalLabel()}</span></a>
            <a class="quick-card" href="#/podcast"><b>${t('بودكاست رواق', 'Riwaq podcast')}</b><span>${t('حلقات عن الكتب والروايات', 'Episodes on books and novels')}</span></a>
        </div>"""
assert old in s
s = s.replace(old, new, 1)

# helper for the catalogue label
s = s.replace("function viewHome() {", """function catTotalLabel() {
    const m = cat.manifest;
    if (!m) return t('فهرس جوتنبرج كامل', 'The whole Gutenberg catalogue');
    return nf(m.total) + t(' عنوان في ', ' titles in ') + nf(m.langs.length) + t(' لغة', ' languages');
}

function viewHome() {""", 1)

# ---------------- 4. reader: audio controls ----------------
old = """            <div class="tool-group" aria-label="${t('وضع القراءة', 'Reading mode')}">
                ${['day', 'sepia', 'night']
                    .map((x) => `<button type="button" class="rtheme ${rtheme === x ? 'is-on' : ''}" data-rtheme="${x}">${t(THEME_LABEL[x][0], THEME_LABEL[x][1])}</button>`)
                    .join('')}
            </div>
        </div>"""
new = """            <div class="tool-group" aria-label="${t('وضع القراءة', 'Reading mode')}">
                ${['day', 'sepia', 'night']
                    .map((x) => `<button type="button" class="rtheme ${rtheme === x ? 'is-on' : ''}" data-rtheme="${x}">${t(THEME_LABEL[x][0], THEME_LABEL[x][1])}</button>`)
                    .join('')}
            </div>
            <div class="tool-group" aria-label="${t('القراءة الصوتية', 'Listen')}">
                <button type="button" id="tts" class="${tts.on ? 'is-on' : ''}">${tts.on ? t('إيقاف الصوت', 'Stop audio') : t('استمع للصفحة', 'Listen')}</button>
                <select id="ttsspeed" aria-label="${t('سرعة القراءة', 'Speed')}">
                    ${[0.8, 1, 1.25, 1.5]
                        .map((r) => `<option value="${r}" ${String(tts.rate) === String(r) ? 'selected' : ''}>${r}×</option>`)
                        .join('')}
                </select>
            </div>
        </div>
        <p class="ttsnote" id="ttsnote">${esc(ttsStatusText())}</p>"""
assert old in s
s = s.replace(old, new, 1)

# ---------------- 5. wire(): reader audio, catalogue controls ----------------
old = """        document.querySelectorAll('.rtheme').forEach((btn) => btn.addEventListener('click', () => {
            store.set('riwaq.readerTheme', btn.getAttribute('data-rtheme'));
            document.getElementById('app').innerHTML = viewReader(readerBook);
            wire(parts, readerBook);
        }));"""
new = """        document.querySelectorAll('.rtheme').forEach((btn) => btn.addEventListener('click', () => {
            store.set('riwaq.readerTheme', btn.getAttribute('data-rtheme'));
            document.getElementById('app').innerHTML = viewReader(readerBook);
            wire(parts, readerBook);
        }));
        const ttsBtn = document.getElementById('tts');
        if (ttsBtn) ttsBtn.addEventListener('click', () => {
            if (tts.on) { ttsStop(); document.getElementById('app').innerHTML = viewReader(readerBook); wire(parts, readerBook); return; }
            const pages = paginate(state.text.chapters);
            const page = pages[Math.min(Math.max(state.page, 0), pages.length - 1)];
            const text = page.paras.join('\\n');
            const started = ttsSpeak(text, () => {
                const pp = paginate(state.text.chapters);
                if (state.page < pp.length - 1) { go(1); const btn = document.getElementById('tts'); if (btn) btn.click(); }
            });
            if (started) { document.getElementById('app').innerHTML = viewReader(readerBook); wire(parts, readerBook); }
        });
        const sp = document.getElementById('ttsspeed');
        if (sp) sp.addEventListener('change', () => { tts.rate = Number(sp.value) || 1; });"""
assert old in s
s = s.replace(old, new, 1)

old = """    const themeBtn = document.getElementById('themebtn');"""
new = """    if (parts[0] === 'all') {
        const cq = document.getElementById('cq');
        if (cq) cq.addEventListener('input', () => {
            cat.q = cq.value;
            cat.limit = 60;
            renderAllBody();
        });
        document.querySelectorAll('#langchips .chip').forEach((chip) => chip.addEventListener('click', () => {
            const code = chip.getAttribute('data-lang');
            cat.q = '';
            catLoad(code).then(() => renderAll());
        }));
    }
    const themeBtn = document.getElementById('themebtn');"""
assert old in s
s = s.replace(old, new, 1)

# ---------------- 6. catalogue render helpers ----------------
s = s.replace("function parse() {", """function renderAllBody() {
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

function parse() {""", 1)

# ---------------- 7. applyLang: sitebar links ----------------
old = """    document.title = t('رواق — عالم من الكتب بين يديك', 'Riwaq — a world of books in your hands');
    applyTheme();"""
new = """    document.title = t('رواق — عالم من الكتب بين يديك', 'Riwaq — a world of books in your hands');
    const navAll = document.getElementById('navall');
    if (navAll) navAll.textContent = t('المكتبة الكاملة', 'Library');
    const navPod = document.getElementById('navpod');
    if (navPod) navPod.textContent = t('بودكاست', 'Podcast');
    applyTheme();"""
assert old in s
s = s.replace(old, new, 1)

# ---------------- 8. boot: prefetch manifest ----------------
old = """    state.books = books;"""
new = """    catManifest().catch(() => {});
    state.books = books;"""
assert old in s
s = s.replace(old, new, 1)

io.open(P, 'w', encoding='utf-8').write(s)
print('patched app.js', len(s))
