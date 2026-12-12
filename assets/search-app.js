import { searchTopics } from '/assets/search-core.mjs?v=20261212b';

const input = document.getElementById('site-search-input');
const results = document.getElementById('search-results');
let indexPromise;
let revision = 0;
let timer;

function index() {
  if (!indexPromise) {
    indexPromise = fetch('/search-index.json?v=20261212b')
      .then(response => {
        if (!response.ok) throw new Error('index unavailable');
        return response.json();
      }).then(items => {
        if (!Array.isArray(items)) throw new Error('invalid index');
        return items;
      }).catch(error => {
        indexPromise = null;
        throw error;
      });
  }
  return indexPromise;
}
function tag(name, text, cls) {
  const el = document.createElement(name);
  if (text) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}
function action(label, handler) {
  const button = tag('button', label);
  button.type = 'button';
  button.addEventListener('click', handler);
  return button;
}
function clear() {
  revision++;
  clearTimeout(timer);
  results.replaceChildren();
  results.removeAttribute('aria-busy');
  input.value = '';
  input.focus();
}
function fallback(error) {
  const p = tag('p', error ? '検索用データを読み込めませんでした。' : '一致する記事がありません。短い言葉でもう一度探すか、');
  const a = tag('a', '暮らしの手続き一覧');
  a.href = '#category-links';
  p.append(a, 'からお選びください。');
  results.append(p);
  if (error) results.append(action('検索をやり直す', () => run(true)));
}
async function run(submit = false) {
  const request = ++revision;
  const q = input.value.trim().slice(0,80);
  results.replaceChildren();
  if (!q) {
    results.removeAttribute('aria-busy');
    if (submit) input.focus();
    return;
  }
  results.setAttribute('aria-busy','true');
  results.append(tag('p','記事を探しています…'));
  try {
    const items = await index();
    if (request !== revision) return;
    const matches = searchTopics(items,q).filter(p => /^\/(?!\/)/.test(p.href));
    results.replaceChildren(tag('h2','「'+q+'」の検索結果'));
    if (!matches.length) fallback(false);
    else {
      const list = tag('ul');
      for (const page of matches) {
        const li = tag('li');
        const a = tag('a', '', 'search-hit');
        a.href = page.href;
        const icon = tag('span', page.icon, 'result-ic');
        icon.setAttribute('aria-hidden','true');
        const text = tag('span');
        text.append(tag('strong',page.title), tag('span',page.category));
        a.append(icon,text);
        li.append(a);
        list.append(li);
      }
      results.append(list);
    }
  } catch {
    if (request !== revision) return;
    results.replaceChildren();
    fallback(true);
  }
  results.append(action('検索をクリア',clear));
  results.removeAttribute('aria-busy');
  if (submit) {
    results.focus({ preventScroll:true });
    results.scrollIntoView({ block:'start' });
  }
}
if (input && results) {
  input.form.addEventListener('submit', e => {
    e.preventDefault();
    clearTimeout(timer);
    run(true);
  });
  function schedule() {
    revision++;
    clearTimeout(timer);
    if (!input.value.trim()) { results.replaceChildren(); results.removeAttribute('aria-busy'); return; }
    timer = setTimeout(() => run(), 120);
  }
  input.addEventListener('input', e => { if (!e.isComposing) schedule(); });
  input.addEventListener('compositionend', schedule);
  input.addEventListener('keydown', e => { if (e.key === 'Escape' && !e.isComposing) clear(); });
  const initial = new URLSearchParams(location.search).get('q');
  if (initial) {
    input.value = initial.slice(0,80);
    run(true);
  } else if (input.value) run();
}
