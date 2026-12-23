#!/usr/bin/env python3
"""모든 페이지의 공통 영역(head 자산, 헤더, 푸터)을 이 파일의 원본으로 맞춘다.

왜: 빌드 없이 정적 HTML로 두되, 헤더·푸터가 페이지마다 달라지는 사고를 막는다.

쓰는 법
  python3 tools/sync-layout.py          # 각 *.html의 표시 영역을 원본으로 교체
  python3 tools/sync-layout.py --check  # 다른 페이지가 있으면 1로 종료 (배포 전)

페이지 안의 표시
  <!-- @assets -->...<!-- /@assets -->   <head> 안 공통 자산
  <!-- @header -->...<!-- /@header -->   헤더
  <!-- @footer -->...<!-- /@footer -->   푸터
  <body data-page="toaster">            현재 메뉴 표시(aria-current)에 쓰임
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "20261223h"  # CSS·JS·서체를 바꾸면 올린다 (캐시 갱신. toast.css의 서체 URL에도 반영된다)

GTAG = """<script async src="https://www.googletagmanager.com/gtag/js?id=G-0PF8YSG744"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-0PF8YSG744');</script>"""


def assets(page: str) -> str:
    css = "toast-home.css" if page == "home" else "toast-page.css"
    # js: 좁은 화면의 메뉴를 처음부터 접어 그린다. main.js가 실행되지 않으면 풀어서 메뉴를 펼쳐 둔다
    # rich: 마우스 + 모션 허용일 때만 움직인다. toast.js가 4초 안에 안 뜨면 정지 화면으로 돌린다
    return f"""<link rel="icon" href="/assets/brand/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/ax-sans.woff2?v={VERSION}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/ax-heading-800.woff2?v={VERSION}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/img/toast/body.webp" as="image" type="image/webp">
<link rel="stylesheet" href="/css/toast.css?v={VERSION}">
<link rel="stylesheet" href="/css/{css}?v={VERSION}">
<script>(function(d){{d.classList.add('js');function check(){{if(!window.menuReady)d.classList.remove('js')}}document.addEventListener('DOMContentLoaded',check);setTimeout(check,4000)}})(document.documentElement);if(matchMedia('(hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)').matches){{document.documentElement.classList.add('rich');setTimeout(function(){{if(!window.toastReady)document.documentElement.classList.remove('rich')}},4000)}}</script>
<script src="/js/main.js?v={VERSION}" defer></script>
<script src="/js/toast.js?v={VERSION}" defer></script>
""" + GTAG


NAV = [("business", "/business", "사업 영역"), ("toaster", "/toaster", "Toaster"), ("security", "/security", "보안·구축"), ("about", "/about", "회사")]
# (앵커, 이름). 앵커는 밖에서 걸린 링크가 있어 옛 이름 그대로 둔다
PRODUCTS = [("agent", "TOASTER AGENT"), ("evaluation-center", "TOASTER EVALUATION"), ("ai-monitoring", "TOASTER MONITORING"), ("ai-gateway", "TOASTER GATEWAY"), ("data-studio", "TOASTER DATASET"), ("knowledge", "TOASTER KNOWLEDGE"), ("training-center", "TOASTER TRAINING")]

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15m-6-6 6 6-6 6"/></svg>'
NE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'


def header(page: str) -> str:
    cur = ' aria-current="page"'
    links = "\n".join(
        f'    <a href="{href}"{cur if key == page else ""}>{label}</a>' for key, href, label in NAV
    )
    contact_cur = cur if page == "contact" else ""
    return f"""<a class="skip-link" href="#main">본문 바로가기</a>
<header class="site-header">
  <a class="brand" href="/" aria-label="AvalonX 홈"><img src="/assets/brand/avalonx-wordmark-on-dark.svg" width="224" height="32" alt="AvalonX"></a>
  <button class="menu-toggle" type="button" aria-label="메뉴 열기" aria-expanded="false" aria-controls="site-menu" hidden>메뉴 <span class="dot" aria-hidden="true"></span></button>
  <nav id="site-menu" class="site-nav" aria-label="주 메뉴">
{links}
    <a href="/contact" class="nav-contact"{contact_cur}>도입 문의</a>
  </nav>
</header>"""


def _footer(products) -> str:
    prods = "".join(f'<li><a href="/toaster#{k}">{n}</a></li>' for k, n in products)
    return f"""<footer class="site-footer">
  <div class="footer-top">
    <img class="footer-mark" src="/assets/brand/avalonx-wordmark-on-dark.svg" width="681" height="98" alt="AvalonX">
    <div class="footer-cols">
      <div><h2>AvalonX</h2><ul><li><a href="/about">아발론엑스</a></li><li><a href="mailto:homepage@avalonx.kr">homepage@avalonx.kr</a></li><li><address>서울특별시 강남구 언주로 535 11층</address></li></ul></div>
      <div><h2>메뉴</h2><ul><li><a href="/business">사업 영역</a></li><li><a href="/toaster">Toaster</a></li><li><a href="/security">보안·구축</a></li><li><a href="/about">회사</a></li><li><a href="/contact">도입 문의</a></li></ul></div>
      <div><h2>Toaster</h2><ul>{prods}</ul></div>
    </div>
  </div>
  <div class="footer-bottom"><span>© 2026 AvalonX · 아발론엑스</span><a href="#main">맨 위로 ↑</a></div>
</footer>"""


FOOTER = _footer(PRODUCTS)


def region(html: str, name: str, body: str) -> str:
    pat = re.compile(rf"<!-- @{name} -->.*?<!-- /@{name} -->", re.S)
    if not pat.search(html):
        raise SystemExit(f"표시 영역 @{name} 없음")
    return pat.sub(lambda _: f"<!-- @{name} -->\n{body}\n<!-- /@{name} -->", html, count=1)


def render(path: Path) -> str:
    html = path.read_text(encoding="utf-8")
    m = re.search(r'<body[^>]*data-page="([^"]+)"', html)
    page = m.group(1) if m else ""
    html = region(html, "assets", assets(page))
    html = region(html, "header", header(page))
    html = region(html, "footer", FOOTER)
    return html


def sync_css_fonts(check: bool) -> int:
    """toast.css의 서체 URL 버전(?v=)을 VERSION에 맞춘다. preload URL과 같아야 두 번 받지 않는다."""
    css = ROOT / "css" / "toast.css"
    old = css.read_text(encoding="utf-8")
    new = re.sub(r"(/assets/fonts/ax-[a-z0-9-]+\.woff2)(\?v=\w+)?", rf"\1?v={VERSION}", old)
    if new == old:
        return 0
    if check:
        print("[다름] css/toast.css 서체 버전")
        return 1
    css.write_text(new, encoding="utf-8", newline="\n")
    print("갱신: css/toast.css 서체 버전")
    return 0


def main() -> int:
    check = "--check" in sys.argv
    bad = sync_css_fonts(check)
    for path in sorted(ROOT.glob("*.html")):
        new = render(path)
        if new != path.read_text(encoding="utf-8"):
            if check:
                print(f"[다름] {path.name}")
                bad += 1
            else:
                path.write_text(new, encoding="utf-8", newline="\n")
                print(f"갱신: {path.name}")
    if check:
        print("OK: 공통 영역 일치" if not bad else "→ python3 tools/sync-layout.py 로 맞추세요.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
