// 토스트의 움직임. <html class="rich">일 때만 돈다(마우스 + 모션 허용, head에서 판정. 창 폭은 상관없다).
// 스크롤을 가로채지 않고, 스크롤 위치를 읽어 transform만 바꾼다. 이 파일이 없어도 정지 화면으로 완결된다.
(() => {
  const root = document.documentElement;
  const mq = matchMedia('(hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)');
  mq.addEventListener('change', () => location.reload()); // 모션 설정이 바뀌면 맞는 구도로 다시 그린다
  window.toastReady = true; // 이 표시가 없으면 head의 스크립트가 rich를 풀어 정지 화면으로 돌린다
  if (!root.classList.contains('rich')) return;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const wide = matchMedia('(min-width:901px)'); // 그림과 목록이 나란한 구도
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const OUT = 'cubic-bezier(.2,.6,.4,1)';
  const IN = 'cubic-bezier(.6,0,.8,.4)';

  // ── 화면에 들어올 때 ──
  // 큰 제목은 줄마다, 목록은 항목마다 차례로 나온다
  $$('h2.display').forEach(h => {
    const lines = [[]];
    [...h.childNodes].forEach(n => {
      if (n.nodeName === 'BR' && getComputedStyle(n).display !== 'none') lines.push([]);
      else if (n.nodeName !== 'BR') lines[lines.length - 1].push(n);
    });
    h.replaceChildren(...lines.map((nodes, i) => {
      const ln = document.createElement('span');
      const inner = document.createElement('span');
      ln.className = 'ln';
      ln.style.setProperty('--i', i);
      inner.append(...nodes);
      ln.append(inner);
      return ln;
    }));
    h.classList.add('rise');
  });
  const deals = $$('.flow, .terms');
  deals.forEach(l => { l.classList.add('deal'); [...l.children].forEach((c, i) => c.style.setProperty('--i', i)); });
  const watch = (els, again, opt) => {
    const io = new IntersectionObserver(list => {
      for (const e of list) {
        if (e.isIntersecting && e.intersectionRatio >= opt.at) { e.target.classList.replace('wait', 'in'); if (!again) io.unobserve(e.target); }
        else if (!e.isIntersecting) e.target.classList.replace('in', 'wait'); // 완전히 나가면 처음 자세로
      }
    }, { threshold: [0, opt.at] });
    els.forEach(el => { el.classList.add('wait'); io.observe(el); });
  };
  watch($$('.enter'), true, { at: 0.5 });
  watch([...$$('.rise'), ...deals], false, { at: 0.3 });

  // ── 뛰기 ──
  // 회전은 몸 가운데(발에서 560 위)를 축으로 돈다
  const at = (y, deg, scale) => `translateY(${y - 560}px) rotate(${deg}deg) translateY(560px) scale(${scale})`;
  const jump = (svg, h = 260, spin = 0, y0 = 0) => $('.j-toast', svg).animate([
    { transform: at(y0, 0, '1,1'), easing: 'ease-out' },
    { transform: at(y0, 0, '1.14,.8'), offset: 0.16, easing: OUT },
    { transform: at(y0 - h, spin / 2, '.95,1.07'), offset: 0.5, easing: IN },
    { transform: at(y0, spin, '1.16,.8'), offset: 0.8 },
    { transform: at(y0, spin, '.97,1.04'), offset: 0.91 },
    { transform: at(y0, spin, '1,1') },
  ], { duration: 520 + h * 0.8 }).finished.catch(() => {});

  // ── 히어로 ──
  const hero = $('.hero');
  const heroSvg = $('.toast-hero');
  if (hero && heroSvg) {
    const pose = $('.hero-pose');
    const body = $('.j-toast', heroSvg);
    const arm = $('.j-arm-r', heroSvg);
    const rays = $('.j-rays', heroSvg);
    const eyes = $('.j-eyes', heroSvg);
    const words = $$('.giant span', hero);
    // 단어마다 설 자리: x는 'AI' 위 기준 글자 크기 배수, y는 그림 좌표(소문자는 키가 낮다). 값은 toast.css의 제목 서체 묶음에 있다
    const css = getComputedStyle(root);
    const num = k => parseFloat(css.getPropertyValue(k));
    const spots = [{ x: num('--step-own'), y: 0 }, { x: num('--step-your'), y: num('--step-your-y') }, { x: 0, y: 0 }];
    let x = 0;
    let y = 0;
    let spot = 2; // 지금 선 단어
    let want = 2; // 마우스가 가리키는 단어. 없으면 'AI'
    let busy = true;
    let seen = true;
    let left = 0; // 남은 혼자 놀기 횟수. 계속 돌지 않게 정해 둔다

    const crumbs = () => $$('.crumb', heroSvg).forEach((c, i) => {
      const d = (i - 2.5) * 95;
      c.animate([
        { transform: `translateY(${y}px)`, opacity: 1, easing: OUT },
        { transform: `translate(${d * 0.6}px, ${y - 190 - (i % 3) * 60}px) rotate(${d}deg)`, opacity: 1, offset: 0.45, easing: IN },
        { transform: `translate(${d}px, ${y + 30}px) rotate(${d * 2}deg)`, opacity: 0 },
      ], { duration: 620 });
      c.parentNode.animate([{ opacity: 1 }, { opacity: 1 }], { duration: 620 });
    });
    const press = w => w && w.animate([
      { transform: 'none' }, { transform: 'scale(1.05,.76)', offset: 0.28 }, { transform: 'scale(.98,1.07)', offset: 0.62 }, { transform: 'none' },
    ], { duration: 460, easing: 'ease-out' });
    // k번째 단어로 뛰어간다
    const hop = async (k, { ms = 600, h = 340, from } = {}) => {
      const to = spots[k];
      spot = k;
      const a = from || { x, y };
      const w = wide.matches ? words[k] : words[2];
      setTimeout(() => { press(w); crumbs(); }, ms * 0.76);
      pose.style.transform = `translateX(${to.x}em)`;
      body.style.transform = `translateY(${to.y}px)`;
      pose.animate([
        { transform: `translateX(${a.x}em)` }, { transform: `translateX(${a.x}em)`, offset: 0.14 },
        { transform: `translateX(${to.x}em)`, offset: 0.76 }, { transform: `translateX(${to.x}em)` },
      ], { duration: ms });
      x = to.x;
      const lean = Math.sign(to.x - a.x) * 9;
      const top = Math.min(a.y, to.y) - h;
      y = to.y;
      await body.animate([
        { transform: `translateY(${a.y}px)`, easing: 'ease-out' },
        { transform: `translateY(${a.y}px) scale(1.14,.8)`, offset: 0.14, easing: OUT },
        { transform: `translateY(${top}px) rotate(${lean}deg) scale(.95,1.07)`, offset: 0.46, easing: IN },
        { transform: `translateY(${to.y + 95}px) scale(1.18,.78)`, offset: 0.79, easing: OUT },
        { transform: `translateY(${to.y - 14}px) scale(.96,1.05)`, offset: 0.91 },
        { transform: `translateY(${to.y}px)` },
      ], { duration: ms }).finished.catch(() => {});
    };
    const wave = async () => {
      rays.animate([{ transform: 'scale(.2)', opacity: 0 }, { transform: 'scale(1.25)', opacity: 1, offset: 0.4 }, { transform: 'none' }], { duration: 520, easing: 'ease-out' });
      body.animate([0, -5, 5, -5, 4, 0].map(r => ({ transform: `translateY(${y}px) rotate(${r}deg)` })), { duration: 1300, easing: 'ease-in-out' });
      await arm.animate([0, -32, 24, -32, 24, -20, 0].map(r => ({ transform: `rotate(${r}deg)` })), { duration: 1300, easing: 'ease-in-out' }).finished.catch(() => {});
    };
    const flip = async () => {
      setTimeout(() => { press(words[spot]); crumbs(); }, 640);
      await jump(heroSvg, 420, 360, y);
    };
    const trip = async () => {
      if (!wide.matches) return flip();
      await hop(spot === 1 ? 2 : 1);
      await sleep(260); // 뒤이어 act가 제자리로 돌려보낸다
    };
    const act = async f => { if (busy) return; busy = true; try { if (f) await f(); while (wide.matches && spot !== want) await hop(want, { h: 400 }); } finally { busy = false; } };

    const enter = async () => {
      hero.classList.add('on');
      words.forEach((w, i) => w.animate([
        { transform: 'translateY(-5.2em) rotate(-7deg)', easing: IN },
        { transform: 'translateY(.05em) scale(1.06,.8)', offset: 0.62, easing: OUT },
        { transform: 'translateY(-.1em) scale(.98,1.05)', offset: 0.8 },
        { transform: 'none' },
      ], { duration: 640, delay: i * 130, fill: 'backwards' }));
      const late = [$('.hero-desc'), $('.hero-foot')];
      late.forEach((el, i) => el.animate([{ transform: 'translateY(40px)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 600, delay: (wide.matches ? 1900 : 900) + i * 160, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' }));
      pose.style.visibility = 'hidden';
      await sleep(620);
      pose.style.visibility = '';
      if (wide.matches) {
        // 화면 왼쪽 밖에서 뛰어 들어온다. 넓은 화면은 내용이 가운데라 그만큼 더 멀리서 시작한다
        const off = -(heroSvg.getBoundingClientRect().right + 40) / parseFloat(getComputedStyle(pose).fontSize);
        await hop(0, { ms: 640, h: 200, from: { x: Math.min(-9.5, off), y: -200 } });
        await hop(1, { ms: 580 });
        await hop(2, { ms: 640, h: 430 });
      } else await hop(2, { ms: 760, h: 60, from: { x: 3, y: -900 } });
      await wave();
      busy = false;
      left = 4;
    };
    // 탭이 보이고 서체와 몸통 그림이 준비된 뒤에 시작한다. 늦어도 1.5초 뒤에는 시작한다
    const visible = new Promise(r => {
      if (!document.hidden) return r();
      document.addEventListener('visibilitychange', function f() { if (!document.hidden) { document.removeEventListener('visibilitychange', f); r(); } });
    });
    const img = new Image();
    img.src = '/assets/img/toast/body.webp';
    visible.then(() => Promise.race([Promise.all([document.fonts.load(`${num('--type-weight')} 1em ${css.getPropertyValue('--type-font')}`, 'Own your AI.').catch(() => {}), document.fonts.ready, img.decode().catch(() => {})]), sleep(1500)])).then(() => sleep(150)).then(enter);

    // 첫 화면을 보고 있는 동안 이따금 논다: 옆 단어로 뛰어갔다 오기, 공중제비, 손 흔들기
    const plays = [trip, flip, wave, trip];
    let n = 0;
    setInterval(() => {
      if (busy || !seen || document.hidden || left <= 0) return;
      left -= 1;
      act(plays[n++ % plays.length]);
    }, 3200);
    new IntersectionObserver(([e]) => {
      const now = e.intersectionRatio > 0.35;
      if (now && !seen) { left = 4; act(wave); } // 첫 화면으로 돌아오면 다시 반긴다
      seen = now;
    }, { threshold: [0, 0.35, 0.36] }).observe(hero);

    // 마우스: 눈이 따라가고, 토스트를 누르면 공중제비, 단어에 올리면 그 위로 뛰어간다
    let queued = false;
    hero.addEventListener('pointermove', e => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => {
        queued = false;
        const r = heroSvg.getBoundingClientRect();
        const dx = e.clientX - (r.left + r.width * 0.5);
        const dy = e.clientY - (r.top + r.height * 0.45);
        const d = Math.hypot(dx, dy) || 1;
        const k = Math.min(1, d / 220) * 30;
        eyes.style.transform = `translate(${(dx / d * k).toFixed(1)}px, ${(dy / d * k).toFixed(1)}px)`;
      });
    });
    pose.addEventListener('click', () => act(flip));
    [1, 2].forEach(k => words[k].addEventListener('pointerenter', () => { want = k; act(); }));
    $('.hero-floor').addEventListener('pointerleave', () => { want = 2; act(); });
    const blink = () => {
      if (seen && !document.hidden) { heroSvg.classList.add('blink'); setTimeout(() => heroSvg.classList.remove('blink'), 110); }
      setTimeout(blink, 2600 + Math.random() * 2600);
    };
    setTimeout(blink, 4200);
  }

  // ── 문의 버튼에 손이 가면 편지를 든 토스트가 뛴다 ──
  const mail = $('.toast-mail');
  const go = $('.go');
  if (mail && go) for (const ev of ['pointerenter', 'focus']) go.addEventListener(ev, () => jump(mail, 300));

  // ── 스크롤 위치에 따라 바뀌는 것들 ──
  const stage = $('.stage');
  const probs = $$('.prob');
  // 목록을 지나가면 그 항목에 맞는 물건을 드는 두 곳: 제품, 활용 예
  const holders = [['.products', '.toast-products'], ['.cases', '.toast-cases']].map(([sec, svg]) => ({ rows: $$(`${sec} .row`), svg: $(svg), hovering: false }));
  const track = $('.track');
  const walker = $('.walker');
  const steps = $$('.step');
  const walkSvg = walker && $('svg', walker);
  const legL = walker && $('.j-leg-l', walker);
  const legR = walker && $('.j-leg-r', walker);
  const bodyG = walker && $('.j-body', walker);

  const nearest = (els, y) => {
    let best = 0, min = Infinity;
    els.forEach((el, i) => { const r = el.getBoundingClientRect(); const d = Math.abs(r.top + r.height / 2 - y); if (d < min) { min = d; best = i; } });
    return best;
  };
  const dig = i => { if (stage.dataset.step !== String(i)) { stage.dataset.step = i; stage.classList.add('moved'); } };
  const hold = (h, i) => {
    if (!h.svg || h.rows[i].classList.contains('now')) return;
    const first = !h.rows.some(r => r.classList.contains('now'));
    h.rows.forEach((r, k) => r.classList.toggle('now', k === i));
    $$('.prop', h.svg).forEach(p => p.classList.toggle('show', p.dataset.prop === h.rows[i].dataset.product));
    if (!first) jump(h.svg, 130);
  };
  holders.forEach(h => {
    if (h.rows.length) hold(h, 0);
    h.rows.forEach((r, i) => {
      for (const ev of ['pointerenter', 'focus']) r.addEventListener(ev, () => { h.hovering = true; hold(h, i); });
      for (const ev of ['pointerleave', 'blur']) r.addEventListener(ev, () => { h.hovering = false; });
    });
  });
  // 좁은 창: 그림과 목록이 위아래로 떨어지므로, 그림이 보일 때 한 바퀴를 차례로 보여 준다
  const reel = (el, count, ms, show) => {
    if (!el) return;
    let timer = 0;
    new IntersectionObserver(([e]) => {
      if (wide.matches) return;
      if (!e.isIntersecting) { clearInterval(timer); timer = 0; show(0); return; }
      if (e.intersectionRatio < 0.6 || timer) return;
      let i = 0;
      timer = setInterval(() => { i += 1; if (i >= count) clearInterval(timer); else show(i); }, ms);
    }, { threshold: [0, 0.6] }).observe(el);
  };
  reel(stage, 4, 1100, dig);
  holders.forEach(h => reel(h.svg, h.rows.length, 1000, i => hold(h, i)));

  let stepNow = -1;
  let shown = 0; // 지금 걷고 있는 자리
  let goal = 0;
  let walking = false;
  const walk = () => {
    const span = track.clientWidth - walker.offsetWidth;
    const gap = goal - shown;
    const done = Math.abs(gap) < 0.6;
    shown = done ? goal : shown + Math.sign(gap) * Math.min(Math.abs(gap) * 0.14, 15);
    walker.style.setProperty('--x', `${shown.toFixed(1)}px`);
    const swing = done ? 0 : Math.sin(shown / 26);
    legL.style.transform = `rotate(${(swing * 26).toFixed(1)}deg)`;
    legR.style.transform = `rotate(${(-swing * 26).toFixed(1)}deg)`;
    bodyG.style.transform = `translateY(${(-Math.abs(swing) * 42).toFixed(1)}px) rotate(${(swing * 5).toFixed(1)}deg)`;
    let now = 0;
    steps.forEach((s, k) => {
      const passed = wide.matches ? shown + walker.offsetWidth * 0.55 >= s.offsetLeft - track.offsetLeft : shown >= span * k * 0.45;
      s.classList.toggle('passed', passed);
      if (passed) now = k;
    });
    if (now !== stepNow) {
      if (stepNow !== -1) { walker.dataset.step = now; walker.classList.add('back'); }
      stepNow = now;
    }
    if (done) { walking = false; if (shown > 0 && shown >= span - 1) jump(walkSvg, 260); } else requestAnimationFrame(walk);
  };

  let ticking = false;
  const update = () => {
    ticking = false;
    const vh = innerHeight;
    if (wide.matches) {
      if (stage && probs.length) {
        // 그림이 다 보이면 시작해, 그림이 위로 나가기 전에 네 층을 차례로 켠다
        const r = stage.getBoundingClientRect();
        const every = Math.max(60, Math.min(160, (vh - r.height) * 0.3));
        const i = Math.max(0, Math.min(probs.length - 1, Math.floor((vh - r.bottom) / every)));
        dig(i);
        probs.forEach((p, k) => p.classList.toggle('on', k === i));
      }
      for (const h of holders) if (h.rows.length && !h.hovering) hold(h, nearest(h.rows, vh / 2));
    }
    if (track && walker) {
      const p = Math.min(1, Math.max(0, (vh * 0.86 - track.getBoundingClientRect().bottom) / (vh * 0.4)));
      goal = p * (track.clientWidth - walker.offsetWidth);
      if (!walking && (goal !== shown || stepNow === -1)) { walking = true; requestAnimationFrame(walk); }
    }
  };
  const ask = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  update();
})();
