(() => {
  const choose = document.querySelector('#kc-district');
  const button = document.querySelector('#kc-open');
  const note = document.querySelector('#kc-choice-note');
  const key = 'kc-district-kakegawa';
  const city = button.href;
  const japan = new Intl.DateTimeFormat('sv-SE', { timeZone:'Asia/Tokyo', year:'numeric', month:'2-digit', day:'2-digit' });
  const date = () => japan.format(new Date());
  try {
    const saved = localStorage.getItem(key);
    if ([...choose.options].some(o => o.value === saved)) choose.value = saved;
    else if (saved && saved.endsWith('/9373.html')) choose.value = 'daito-osuka';
  } catch {}
  function sync(save) {
    const option = choose.selectedOptions[0];
    const direct = option.dataset.pdf && date() < '2027-04-01';
    button.href = direct ? option.dataset.pdf : city;
    button.textContent = direct ? option.textContent + 'のごみ収集表を開く（PDF）' : '市の全区域・多言語版を開く';
    note.textContent = direct ? option.dataset.note : '市のページで年度と区域を選び、地区名・品目ごとの日程をご確認ください。';
    if (save) {
      try {
        if (choose.value) localStorage.setItem(key, choose.value);
        else localStorage.removeItem(key);
        note.textContent += choose.value ? ' この端末に区域を保存しました。' : ' 保存を解除しました。';
      } catch { note.textContent += ' このブラウザーでは区域を保存できません。'; }
    }
  }
  choose.addEventListener('change', () => sync(true));
  document.querySelector('#kc-choice').hidden = false;
  const days = [...document.querySelectorAll('.kc-dl')];
  const past = document.querySelector('#kc-ended');
  const list = document.querySelector('.kc-dls');
  let last = '';
  function refresh() {
    const now = date();
    if (now === last) return;
    last = now;
    sync(false);
    const today = Date.parse(now);
    const day = new Intl.DateTimeFormat('ja-JP', { timeZone:'Asia/Tokyo', month:'long', day:'numeric', weekday:'short' }).format(new Date());
    document.querySelector('#kc-today').textContent = '今日の掛川　' + day + '（日本時間）';
    let first = true;
    for (const li of days) {
      const n = (Date.parse(li.dataset.date) - today) / 86400000;
      const label = li.querySelector('.kc-left');
      const time = li.dataset.kind === 'day';
      label.textContent = n < 0 ? (time ? '日程終了' : '受付期間終了') : n === 0 ? (time ? '今日です' : '本日が期限です。受付時間をご確認ください') : 'あと' + n + '日';
      li.classList.toggle('kc-next', n >= 0 && first);
      (n < 0 ? past.querySelector('ol') : list).append(li);
      if (n >= 0) first = false;
    }
    past.hidden = !past.querySelector('li');
    document.querySelector('#kc-none').hidden = !first;
  }
  refresh();
  window.addEventListener('pageshow', () => { last=''; refresh(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
  setInterval(refresh, 60000);
})();
