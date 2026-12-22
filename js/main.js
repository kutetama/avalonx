// 메뉴·문의 보조 기능.
// 스크립트가 없어도 모든 내용과 링크는 그대로 보이고 쓸 수 있다(점진적 향상).
(() => {
  const toggle = document.querySelector('.menu-toggle');
  const menu = document.querySelector('.site-nav');
  if (!toggle || !menu) return;
  toggle.hidden = false;
  document.documentElement.classList.add('js');
  const small = matchMedia('(max-width: 1023px)');
  const setMenu = (open, restoreFocus = false) => {
    menu.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
    document.body.classList.toggle('menu-open', open && small.matches); // 전체 화면 메뉴일 때만 스크롤 잠금
    if (restoreFocus) toggle.focus();
  };
  toggle.addEventListener('click', () => setMenu(toggle.getAttribute('aria-expanded') !== 'true'));
  menu.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('is-open')) setMenu(false, true); });
  small.addEventListener('change', () => setMenu(false));
})();

(() => {
  const ADDRESS = 'homepage@avalonx.kr';
  // 제품 페이지에서 ?product=evaluation-center 처럼 들어오면 메일 제목에 모듈 이름을 미리 넣는다(옛 값 studio·forge·judge·index도 받음)
  const compose = document.querySelector('#compose-email');
  if (compose) {
    const products = {
      'data-studio': 'TOASTER DATASET', 'training-center': 'TOASTER TRAINING', 'evaluation-center': 'TOASTER EVALUATION', knowledge: 'TOASTER KNOWLEDGE', agent: 'TOASTER AGENT',
      'ai-gateway': 'TOASTER GATEWAY', 'ai-monitoring': 'TOASTER MONITORING',
      studio: 'TOASTER DATASET', forge: 'TOASTER TRAINING', judge: 'TOASTER EVALUATION', index: 'TOASTER KNOWLEDGE',
    };
    const product = products[new URLSearchParams(location.search).get('product')];
    const subject = product ? `[AvalonX] ${product} 도입 문의` : '[AvalonX] 도입 문의';
    compose.href = `mailto:${ADDRESS}?subject=${encodeURIComponent(subject)}`;
  }
  // 주소 복사: 클립보드가 안 되면 주소를 선택해 직접 복사하게 한다
  const copyButton = document.querySelector('#copy-email');
  const status = document.querySelector('.copy-status');
  if (!copyButton || !status) return;
  copyButton.hidden = false;
  copyButton.addEventListener('click', async () => {
    try {
      if (!navigator.clipboard?.writeText) throw new Error('clipboard unavailable');
      await navigator.clipboard.writeText(ADDRESS);
      status.textContent = '이메일 주소를 복사했습니다.';
    } catch {
      const address = document.querySelector('.mail-big');
      const selection = getSelection();
      if (address && selection) {
        const range = document.createRange();
        range.selectNodeContents(address);
        selection.removeAllRanges();
        selection.addRange(range);
      }
      status.textContent = '주소를 선택했습니다. 복사 단축키로 복사해 주세요.';
    }
  });
})();
