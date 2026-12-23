# avalonx.kr

AvalonX 회사 홈페이지. 빌드 없는 정적 HTML이며 Cloudflare Pages가 `master`를 배포한다(브랜치를 push하면 `<브랜치>.avalonx.pages.dev` 미리보기가 생긴다).

| 페이지 | 파일 |
| --- | --- |
| / | index.html |
| /business | business.html |
| /toaster | toaster.html |
| /security | security.html |
| /about | about.html |
| /contact | contact.html |
| (없는 주소) | 404.html |

디자인 값(색·서체·간격)은 `css/toast.css` 맨 위에 있다. 제목 서체의 굵기·자간·행간·크기는 "제목 서체 묶음" 변수에서만 바꾼다.

## 문구·페이지를 고친 뒤 (배포 전)

```sh
python3 tools/sync-layout.py            # 헤더·푸터·공통 head를 모든 페이지에 맞춤
python3 tools/toast-rig.py              # 토스트 그림을 모든 페이지의 표시 영역에 채움
python3 tools/subset-fonts.py --check   # 새 글자가 서체에 빠졌는지 검사
```

`--check`가 빠진 글자를 보고하면 브랜드 시스템의 원본 서체로 서브셋을 다시 만든다.

```sh
pip install fonttools brotli
python3 tools/subset-fonts.py --src <원본 서체 폴더>
```

CSS·JS·서체를 바꾸면 `tools/sync-layout.py`의 `VERSION`을 올리고 다시 실행한다. HTML의 자산 링크와 `toast.css`의 서체 URL이 같은 버전으로 바뀐다(캐시 갱신).

## 토스트 디자인

- `css/toast.css`: 토큰·헤더·푸터·공통 부품. `css/toast-home.css`: 홈 전용. `css/toast-page.css`: 나머지 페이지. `js/toast.js`: 데스크톱 모션.
- 색은 회사 디자인 시스템의 토큰 값이고 `css/toast.css` 맨 위 묶음에만 적는다. 첫 화면·페이지 머리·어두운 섹션은 남색, 단추와 강조 면은 노랑(면적 10~15%), 링크는 파랑이다. 소품 그림의 색(`--p-*`)도 같은 묶음에서 바뀐다.
- 최대 폭은 `css/toast.css`의 `--wide`(1600px) 하나로 정한다. 폭에 비례하는 값은 `vw` 대신 `var(--u)`로 적어야 최대 폭에서 함께 멈춘다.
- 전체 모션은 마우스를 쓰는 화면에서만 나온다. 터치 화면에서는 첫 화면과 페이지 머리의 토스트가 한 번 들어오고(CSS), 섹션의 토스트가 처음 보일 때 한 번 움직인다(`js/toast.js`의 `TAPS`). 움직임 줄이기에서는 처음부터 완성된 그림만 보인다.
- 토스트 포즈는 `python3 tools/toast-rig.py`가 각 HTML의 `<!-- @toast:이름 -->` 영역에 넣는다. HTML 안의 그림을 직접 고치지 말고 이 파일을 고친다.
- 공유 이미지는 `assets/og-v4.png`다. 그림을 바꿀 때는 파일 이름도 바꾼다(메신저가 옛 그림을 기억한다).

## 그 밖의 파일

- `_redirects`: 옛 주소(/technology, /use-cases) 이동
- `_headers`: 미리보기 주소 검색 제외, 서체 캐시
- `assets/fonts/LICENSE.md`: 서체 라이선스(SIL OFL 1.1)
