// Native anchors and :target do the navigation, including with JS disabled.
const choices = [...document.querySelectorAll('.type-tabs a[href^="#"]')];
function syncChoice() {
  const active = choices.find(link => link.hash === location.hash) || choices[0];
  for (const link of choices) {
    if (link === active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}
syncChoice();
window.addEventListener('hashchange', syncChoice);
window.addEventListener('pageshow', syncChoice);

const feedback = document.querySelector('.feedback-box');
if (feedback) {
  feedback.hidden = false;
  feedback.addEventListener('click', event => {
    const button = event.target.closest('button[data-feedback]');
    if (!button || feedback.classList.contains('fb-done')) return;
    const message = feedback.querySelector('.fb-thanks');
    message.textContent = 'ご回答ありがとうございます。';
    if (button.dataset.feedback !== 'solved') {
      message.append(document.createElement('br'));
      for (const [name, url] of [['別の言葉で探す', '/#site-search-input'], ['掛川市の公式サイトを見る', 'https://www.city.kakegawa.shizuoka.jp/']]) {
        const link = document.createElement('a');
        link.textContent = name;
        link.href = url;
        message.append(link, ' ');
      }
    }
    feedback.classList.add('fb-done');
    message.focus({preventScroll:true});
  });
}
