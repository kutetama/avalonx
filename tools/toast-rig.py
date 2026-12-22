#!/usr/bin/env python3
"""토스트 캐릭터 포즈를 조립해 각 페이지의 표시 영역에 넣는다.

몸통·팔·다리는 대표 포즈 원본(toast-hero.png)에서 관절별로 떼어 낸 이미지(assets/img/toast/*.webp)이고,
눈·입·소품만 여기서 SVG로 그린다. 그래서 어떤 포즈든 원본과 같은 인물로 보인다.

쓰는 법
  python3 tools/toast-rig.py           # 모든 *.html의 <!-- @toast:이름 --> 영역을 다시 채움
  python3 tools/toast-rig.py --check   # 다르면 1로 종료

좌표는 원본 1254px 그림을 똑바로 세운 기준이다. 어깨(오른쪽) 993,688 / 좌우 대칭축 x=606.
바깥 <g transform>은 정지 자세, 안쪽 <g class="j-*">는 CSS·JS가 움직이는 관절이다.
크기는 CSS가 --t(빵 몸통 폭)로 정한다. svg마다 다른 viewBox 폭(--vb)을 나눠 어느 포즈든 몸통이 같은 크기로 나온다.
움직임이 전혀 없어도(모바일, reduced-motion, 스크립트 없음) 정지 자세로 완결된다.
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = "/assets/img/toast/"
OL = "var(--p-ol)"  # 원본 외곽선 색
O = f'stroke="{OL}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"'


def img(name, x0, y0, x1, y1):
    return f'<image id="t-{name}" href="{IMG}{name}.webp" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/>'


def grad(i, a, b, c=None):
    mid = f'<stop offset=".55" stop-color="{b}"/>' if c else ""
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{a}"/>{mid}<stop offset="1" stop-color="{c or b}"/></linearGradient>'


DEFS = "".join([
    img("body", 179, 189, 1031, 997), img("fist", 92, 616, 342, 914), img("arm", 912, 471, 1210, 769),
    img("legl", 298, 952, 564, 1206), img("legr", 672, 895, 1005, 1201),
    grad("g-paper", "var(--p-paper-1)", "var(--p-paper-2)"), grad("g-steel", "var(--p-steel-1)", "var(--p-steel-2)", "var(--p-steel-3)"), grad("g-navy", "var(--p-navy-1)", "var(--p-navy-2)", "var(--p-navy-3)"),
    # 눈: 원본과 같은 알약형 + 흰 점
    '<g id="t-eye"><rect x="-33" y="-61" width="66" height="122" rx="33" fill="#160B07"/><ellipse cx="-7" cy="-38" rx="8" ry="10" fill="#fff"/></g>',
    '<path id="t-eye-happy" d="M-36 14Q0-44 36 14" fill="none" stroke="#160B07" stroke-width="20" stroke-linecap="round"/>',
    '<path id="t-eye-squint" d="M-30-32 26 0-30 32" fill="none" stroke="#160B07" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>',
    '<g id="t-mouth-open"><path d="M604 598Q672 622 742 598Q752 596 750 610C744 672 716 714 676 714C634 714 604 672 597 610Q595 595 604 598Z" fill="#2A0605" stroke="#160B07" stroke-width="9" stroke-linejoin="round"/><path d="M614 676C628 634 722 634 736 676C722 698 702 709 676 709C650 709 628 698 614 676Z" fill="#FF4A4A"/></g>',
    '<path id="t-mouth-smile" d="M622 618Q674 676 726 618" fill="none" stroke="#160B07" stroke-width="17" stroke-linecap="round"/>',
    '<ellipse id="t-mouth-oh" cx="674" cy="644" rx="27" ry="33" fill="#2A0605" stroke="#160B07" stroke-width="9"/>',
    '<path id="t-mouth-hm" d="M632 646Q652 626 674 642T718 636" fill="none" stroke="#160B07" stroke-width="17" stroke-linecap="round"/>',
])


def use(i, extra=""):
    return f'<use href="#{i}"{extra}/>'


def face(eyes="", mouth="open", dx=0, dy=0):
    e = "t-eye" + (f"-{eyes}" if eyes else "")
    flip = " scale(-1 1)" if eyes == "squint" else ""
    look = f' transform="translate({dx} {dy})"' if dx or dy else ""
    return (f'<g{look}><g class="j-eyes"><g transform="translate(530 565)"><g class="j-lid">{use(e)}</g></g>'
            f'<g transform="translate(817 562){flip}"><g class="j-lid">{use(e)}</g></g></g>'
            f'<g class="j-mouth">{use("t-mouth-" + mouth)}</g></g>')


def arm_r(rot=0, cls="j-arm-r"):
    return f'<g transform="rotate({rot} 993 688)"><g class="{cls}">{use("t-arm")}</g></g>'


def arm_l(rot=0, cls="j-arm-l"):
    return f'<g transform="translate(1212 0) scale(-1 1) rotate({rot} 993 688)"><g class="{cls}">{use("t-arm")}</g></g>'


def fist_l(dx=0, dy=0, rot=0, cls="j-fist-l"):
    return f'<g transform="translate({dx} {dy}) rotate({rot} 259 645)"><g class="{cls}">{use("t-fist")}</g></g>'


def fist_r(dx=0, dy=0, rot=0, cls="j-fist-r"):
    return f'<g transform="translate({1212 - dx} {dy}) scale(-1 1) rotate({rot} 259 645)"><g class="{cls}">{use("t-fist")}</g></g>'


STAND = (f'<g transform="translate(-10 -40)"><g class="j-leg-l">{use("t-legl")}</g></g>'
         f'<g transform="translate(1210 -40) scale(-1 1)"><g class="j-leg-r">{use("t-legl")}</g></g>')
WALK = f'<g class="j-leg-l">{use("t-legl")}</g><g class="j-leg-r">{use("t-legr")}</g>'
SHADOW = '<ellipse class="j-shadow" cx="606" cy="1166" rx="330" ry="22" fill="var(--p-ol)" opacity=".16"/>'


def toast(behind="", front="", legs=STAND, tilt=0, f=None, shadow=True):
    t = f' transform="rotate({tilt} 620 600)"' if tilt else ""
    return (f'{SHADOW if shadow else ""}<g class="j-toast">{legs}<g{t}><g class="j-body">{behind}{use("t-body")}{f or face()}{front}</g></g></g>')


def svg(inner, box="30 120 1160 1070", cls=""):
    return f'<svg class="toast {cls}" viewBox="{box}" style="--vb:{box.split()[2]}" aria-hidden="true" focusable="false">{inner}</svg>'


# ── 소품 ────────────────────────────────────────
def server(x, y, w=430, h=330, led=48):
    u = h / 3
    rows = "".join(
        f'<rect x="{x + 22}" y="{y + 20 + i * (u - 6)}" width="{w - 44}" height="{u - 26}" rx="12" fill="var(--p-deep)" stroke="var(--p-dim)" stroke-width="5"/>'
        f'<rect class="led" x="{x + led}" y="{y + 20 + i * (u - 6) + (u - 26) / 2 - 9}" width="{70 if i else 110}" height="18" rx="9" fill="var(--p-yellow)"/>'
        f'<path d="M{x + w - 150} {y + 20 + i * (u - 6) + (u - 26) / 2}h96" stroke="var(--p-dim)" stroke-width="12" stroke-linecap="round" stroke-dasharray="2 22"/>'
        for i in range(3))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="url(#g-navy)" {O}/>{rows}'


def magnifier():
    return (f'<path d="M0 118V250" stroke="{OL}" stroke-width="52" stroke-linecap="round"/><path d="M0 130V248" stroke="var(--p-main)" stroke-width="30" stroke-linecap="round"/>'
            f'<circle r="118" fill="var(--p-light)" fill-opacity=".55" stroke="{OL}" stroke-width="44"/><circle r="118" fill="none" stroke="var(--p-yellow)" stroke-width="23"/>'
            '<path d="M-66-36A76 76 0 0 1-20-74" fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round"/>')


def paper(w=210, h=270):
    c = 54
    lab = '<path d="M32 58h84" stroke="var(--p-text)" stroke-width="13" stroke-linecap="round"/>'
    return (f'<path d="M0 14Q0 0 14 0H{w - c}L{w} {c}V{h - 14}Q{w} {h} {w - 14} {h}H14Q0 {h} 0 {h - 14}Z" fill="url(#g-paper)" {O}/><path d="M{w - c} 0V{c}H{w}" fill="var(--p-fold)" {O}/>{lab}'
            f'<path d="M32 118h{w - 64}M32 156h{w - 64}M32 194h{w - 104}" stroke="var(--p-text)" stroke-width="13" stroke-linecap="round"/>')


def gear(r=62):
    teeth = "".join(f'<rect x="-15" y="{-r - 20}" width="30" height="40" rx="7" transform="rotate({k * 45})"/>' for k in range(8))
    return (f'<g fill="var(--p-main)" stroke="{OL}" stroke-width="22" stroke-linejoin="round">{teeth}<circle r="{r}"/></g><g fill="var(--p-box)">{teeth}<circle r="{r}"/></g>'
            f'<circle r="{r * .4}" fill="var(--p-light)" {O}/>')


WRENCH = f'<path d="M-24 96V-30A58 58 0 0 1-40-122V-74L0-52L40-74V-122A58 58 0 0 1 24-30V96A24 24 0 0 1-24 96Z" fill="url(#g-steel)" {O}/>'
PLUG = (f'<path d="M-28-112v58M28-112v58" stroke="{OL}" stroke-width="30" stroke-linecap="round"/><path d="M-28-110v50M28-110v50" stroke="var(--p-pin)" stroke-width="12" stroke-linecap="round"/>'
        f'<path d="M0 60Q0 120 50 126" fill="none" stroke="{OL}" stroke-width="34" stroke-linecap="round"/><path d="M0 60Q0 120 50 126" fill="none" stroke="var(--p-main)" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="M-62-56H62V-6A62 62 0 0 1-62-6Z" fill="var(--p-yellow)" {O}/>')
CUBE = f'<path d="M0-74 68-38V38L0 74-68 38V-38Z" fill="var(--p-box)" {O}/><path d="M-68-38 0-2 68-38M0-2V74" fill="none" {O}/>'
LOCK = f'<path d="M-32-8V-40A32 32 0 0 1 32-40V-8" fill="none" stroke="var(--p-light)" stroke-width="17"/><rect x="-50" y="-10" width="100" height="78" rx="14" fill="var(--p-light)"/><circle cy="22" r="11" fill="var(--p-main-2)"/><path d="M0 24V44" stroke="var(--p-main-2)" stroke-width="9" stroke-linecap="round"/>'
SHIELD = (f'<path d="M0-190Q80-138 168-136V6C168 112 86 176 0 214C-86 176-168 112-168 6V-136Q-80-138 0-190Z" fill="var(--p-yellow)" {O}/>'
          f'<path d="M0-146Q66-106 128-102V4C128 86 66 134 0 166C-66 134-128 86-128 4V-102Q-66-106 0-146Z" fill="var(--p-main)" stroke="{OL}" stroke-width="7"/><g class="j-lock" transform="translate(0 0)">{LOCK}</g>')

DATABOX = f'<rect x="376" y="730" width="460" height="260" rx="16" fill="var(--p-box)" {O}/><path d="M376 800H836" {O} stroke-width="7"/><path d="M566 730h80v98l-20-14-20 14-20-14-20 14Z" fill="var(--p-rim)" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/><text x="606" y="918" text-anchor="middle" font-family="AX Sans, sans-serif" font-weight="800" font-size="78" fill="{OL}">DATA</text>'
DUMBBELL = (f'<rect x="64" y="800" width="1084" height="46" rx="20" fill="url(#g-steel)" {O}/>'
            + "".join(f'<rect x="{x}" y="{823 - h / 2}" width="{w}" height="{h}" rx="22" fill="url(#g-navy)" {O}/>' for x, w, h in [(118, 62, 270), (66, 52, 180), (1032, 62, 270), (1094, 52, 180)]))
CLIPBOARD = (f'<rect x="418" y="690" width="376" height="330" rx="22" fill="var(--p-main)" {O}/><rect x="446" y="728" width="320" height="266" rx="8" fill="url(#g-paper)"/>'
             + "".join(f'<path class="tick" d="M474 {y}l16 17 30-34" fill="none" stroke="var(--p-main)" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/><path d="M548 {y}h{w}" stroke="var(--p-text)" stroke-width="14" stroke-linecap="round"/>' for y, w in [(786, 180), (858, 140), (930, 166)])
             + f'<rect x="540" y="664" width="132" height="54" rx="16" fill="url(#g-steel)" {O}/>')
BOOK = (f'<path d="M606 762Q500 690 350 720V950Q500 922 606 990Q712 922 862 950V720Q712 690 606 762Z" fill="var(--p-main)" {O}/>'
        f'<path d="M606 756Q506 688 376 706V918Q506 896 606 962Q706 896 836 918V706Q706 688 606 756Z" fill="url(#g-paper)" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/><path d="M606 756V962" stroke="{OL}" stroke-width="8"/>'
        '<path d="M414 758Q500 754 566 792M414 806Q500 802 566 840M414 854Q500 850 566 888M798 758Q712 754 646 792M798 806Q712 802 646 840" fill="none" stroke="var(--p-text)" stroke-width="12" stroke-linecap="round"/>')
LAPTOP = (f'<rect x="356" y="702" width="500" height="286" rx="24" fill="url(#g-navy)" {O}/><rect x="326" y="976" width="560" height="38" rx="18" fill="var(--p-main)" {O}/>'
          '<path d="M556 826Q548 794 580 788Q606 782 632 788Q664 794 656 826V880Q656 892 644 892H568Q556 892 556 880Z" fill="var(--p-yellow)"/><path d="M590 836v14M622 836v14" stroke="var(--p-deep)" stroke-width="9" stroke-linecap="round"/>')
FUNNEL = (f'<g transform="translate(484 628) rotate(-14) scale(.4)">{paper()}</g><g transform="translate(640 606) rotate(12) scale(.4)">{paper()}</g>'
          f'<path d="M396 716H816L668 880V1000L544 1030V880Z" fill="url(#g-steel)" {O}/><rect x="376" y="690" width="460" height="52" rx="26" fill="var(--p-rim)" {O}/>')
GAUGE = (f'<rect x="366" y="700" width="480" height="312" rx="30" fill="url(#g-navy)" {O}/><path d="M446 930A160 160 0 0 1 766 930" fill="none" stroke="var(--p-dim)" stroke-width="34" stroke-linecap="round"/>'
         '<path d="M446 930A160 160 0 0 1 686 792" fill="none" stroke="var(--p-yellow)" stroke-width="34" stroke-linecap="round"/><g class="j-needle"><path d="M606 930 672 826" stroke="var(--p-light)" stroke-width="18" stroke-linecap="round"/></g><circle cx="606" cy="930" r="24" fill="var(--p-light)"/>')
ENVELOPE = f'<rect x="370" y="710" width="472" height="296" rx="20" fill="url(#g-paper)" {O}/><path d="M378 726 606 886 834 726" fill="none" {O}/><path d="M382 992 540 842M830 992 672 842" fill="none" {O} stroke-width="8"/><circle cx="606" cy="876" r="42" fill="var(--p-main)" stroke="{OL}" stroke-width="9"/>'

TOASTER_BACK = f'<rect x="196" y="664" width="820" height="70" rx="26" fill="var(--p-deep)" {O}/>'
TOASTER_FRONT = (f'<rect x="250" y="1106" width="130" height="50" rx="16" fill="var(--p-deep)" {O}/><rect x="832" y="1106" width="130" height="50" rx="16" fill="var(--p-deep)" {O}/>'
                 f'<path d="M150 1064Q132 706 226 706H986Q1080 706 1062 1064Q1058 1122 1000 1122H212Q154 1122 150 1064Z" fill="url(#g-steel)" {O}/>'
                 f'<path d="M206 756Q216 736 246 736H760" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity=".75"/><path d="M152 1040H1060" stroke="{OL}" stroke-width="8" opacity=".35"/>'
                 f'<path d="M960 800V990" stroke="{OL}" stroke-width="22" stroke-linecap="round"/><g class="j-lever"><rect x="918" y="812" width="84" height="46" rx="18" fill="var(--p-yellow)" {O}/></g>')


def held(p, name=""):
    """배 앞에 두 손으로 든 소품"""
    return f'<g class="prop"{f" data-prop={chr(34)}{name}{chr(34)}" if name else ""}><g transform="translate(0 50)">{p}</g></g>'


HANDS = fist_l(72, 112, -14) + fist_r(72, 112, -14)
RAYS = '<g class="j-rays" fill="var(--p-yellow)"><path d="M960 44Q988 28 1016 62L968 172Q948 186 932 164Z"/><path d="M1078 146Q1112 142 1120 186L1028 252Q1004 254 1000 230Z"/><path d="M1138 270Q1158 292 1144 322L1062 316Q1044 304 1050 288Z"/></g>'

POSES = {}
# 1 히어로: 원본 대표 포즈 그대로(몸통 기울기, 흔드는 팔, 내딛는 발)
CRUMBS = '<g class="j-crumbs" fill="var(--p-yellow)">' + "".join(f'<rect class="crumb" x="{x}" y="1150" width="{w}" height="{w}" rx="{w * .32:.0f}"/>' for x, w in [(420, 34), (500, 24), (570, 40), (650, 26), (730, 36), (800, 22)]) + "</g>"
POSES["hero"] = svg(RAYS + CRUMBS + toast(arm_r(), fist_l(), WALK, -11.3, shadow=False), "110 20 1100 1190", "toast-hero")
# 2 소유: 서버를 끌어안는다
POSES["hug"] = svg(toast(front=f'<g class="prop">{server(386, 690)}</g>' + fist_l(112, 60, -26) + fist_r(112, 60, -26), f=face("happy", "smile")), "110 150 1000 1040")


# 3 왜 지금: 바닥 위에는 에이전트(토스트), 아래에는 보이지 않는 기반 4층
LAYERS = ["AI 운영 체계", "AI 데이터", "모델 학습·서빙", "인프라"]


def scene(i):
    if i == 0:  # 할 일이 계속 생긴다: 어깨를 으쓱
        return toast(arm_r(38) + arm_l(38), f=face("", "hm", 0, -8), shadow=False)
    if i == 1:  # 문서를 돋보기로 들여다본다
        pile = [(-190, 892, -7), (10, 900, 5), (985, 900, -5), (1190, 890, 8)]
        docs = "".join(f'<g transform="translate({x} {y}) rotate({r})"><g class="j-doc" style="--i:{k}">{paper()}</g></g>' for k, (x, y, r) in enumerate(pile))
        mag = f'<g class="prop"><g transform="translate(530 560) rotate(16) scale(1.02)">{magnifier()}</g></g>'
        return docs + toast(front=mag + fist_l(180, 90, -40) + fist_r(), f=face("", "hm", 0, 6), shadow=False)
    if i == 2:  # 갖출 도구가 손을 넘친다
        t = [(130, 290, -20, WRENCH), (400, 120, 12, PLUG), (680, 88, 0, CUBE), (950, 150, -8, gear()), (1190, 340, 24, WRENCH)]
        items = "".join(f'<g transform="translate({x} {y}) rotate({r})"><g class="j-tool" style="--i:{k}">{p}</g></g>' for k, (x, y, r, p) in enumerate(t))
        return toast(arm_r(-8) + arm_l(-8), f=face("squint", "oh"), shadow=False) + items
    # 서버를 혼자 들어 올린다
    return toast(front=f'<g class="prop">{server(366, 700, 480, 320)}</g>' + fist_l(92, 90, -20) + fist_r(92, 90, -20), f=face("squint", "oh"), shadow=False)


strata = "".join(
    f'<g class="layer" data-layer="{i}"><rect x="-190" y="{1176 + i * 158}" width="1592" height="146" rx="24" fill="var(--p-layer-{i + 1})"/>'
    f'<text x="606" y="{1176 + i * 158 + 103}" text-anchor="middle" font-family="AX Sans, sans-serif" font-weight="800" font-size="84" fill="var(--p-light)">{n}</text></g>'
    for i, n in reversed(list(enumerate(LAYERS))))
SBOX = "-250 120 1712 1690"
POSES["stage"] = f'<svg class="toast stage-svg" viewBox="{SBOX}" style="--vb:{SBOX.split()[2]}" aria-hidden="true" focusable="false">{strata}<path d="M-240 1163H1452" stroke="var(--p-ol)" stroke-width="22" stroke-linecap="round"/>' + "".join(
    f'<g class="scene" data-scene="{i}">{scene(i)}</g>' for i in range(4)) + "</svg>"
# 4 한 플랫폼: 토스터에서 튀어나온다
POSES["toaster"] = svg(TOASTER_BACK + '<clipPath id="c-pop"><rect x="-400" y="-900" width="2000" height="1980"/></clipPath><g clip-path="url(#c-pop)"><g class="j-pop"><g transform="translate(0 -330)">' + toast(arm_r(-14) + arm_l(-14), legs="", shadow=False) + "</g></g></g>" + TOASTER_FRONT, "-20 -200 1250 1370", "toast-toaster")
# 5 제품: 행마다 드는 물건이 바뀐다
PRODUCTS = [("agent", LAPTOP), ("evaluation", CLIPBOARD), ("monitoring", GAUGE), ("dataset", DATABOX), ("knowledge", BOOK), ("training", DUMBBELL), ("gateway", FUNNEL)]
POSES["products"] = svg(toast(front="".join(held(p, n) for n, p in PRODUCTS) + HANDS), "46 150 1120 1040", "toast-products")
# 6 활용 예: 보고 있는 예시에 맞는 물건을 든다
CARD = (f'<g transform="rotate(-5 606 850)"><rect x="386" y="726" width="440" height="270" rx="30" fill="var(--p-yellow)" {O}/><rect x="386" y="776" width="440" height="50" fill="var(--p-deep)"/>'
        f'<rect x="430" y="862" width="74" height="56" rx="10" fill="var(--p-light)" stroke="{OL}" stroke-width="7"/><path d="M430 956h150" stroke="{OL}" stroke-width="14" stroke-linecap="round"/></g>'
        f'<g transform="translate(730 880) rotate(-28) scale(.62)">{magnifier()}</g>')
RECEIPT = (f'<path d="M424 640H788V1016l-36-26-37 26-36-26-37 26-36-26-37 26-36-26-37 26-36-26-36 26Z" fill="url(#g-paper)" {O}/>'
           '<path d="M464 700h130M464 762h180M464 886h160M464 942h190M712 762h40M712 886h40M700 942h52" stroke="var(--p-text)" stroke-width="15" stroke-linecap="round"/>'
           '<rect x="446" y="794" width="320" height="58" rx="14" fill="var(--p-yellow)"/><path d="M464 823h170M700 823h52" stroke="var(--p-main)" stroke-width="17" stroke-linecap="round"/>')
REPORT = (f'<g transform="translate(410 716) rotate(-12) scale(.94)">{paper()}</g><g transform="translate(536 676) rotate(5) scale(1.14)">{paper()}'
          '<path d="M46 246v-26M82 246v-44M118 246v-34" stroke="var(--p-main)" stroke-width="20"/></g>'
          f'<g transform="translate(742 874) rotate(-28) scale(.66)">{magnifier()}</g>')
CASES = [("fds", CARD), ("research", REPORT), ("budget", RECEIPT), ("asset", DATABOX), ("model", DUMBBELL.replace(OL, "var(--p-ol-dark)")), ("quality", CLIPBOARD)]
POSES["cases"] = svg(toast(front="".join(held(p, n) for n, p in CASES) + HANDS, shadow=False), "46 150 1120 1040", "toast-cases")
# 7 소유: 네 가지 조건 위에 선다
POSES["proud"] = svg(toast(arm_r(6), fist_l(), f=face("happy", "open")), "80 150 1140 1022")
# 8 보안: 서버 앞을 방패로 막는다. 뾰족한 공(BAD)은 움직일 때만 보인다
BAD = "".join(f'<g class="j-bad" style="--i:{i}"><g transform="translate(262 {y})"><path d="' + "M" + "L".join(f"{(78 if k % 2 else 44) * math.cos(k * math.pi / 8):.0f} {(78 if k % 2 else 44) * math.sin(k * math.pi / 8):.0f}" for k in range(16)) + f'Z" fill="var(--p-bad)" stroke="var(--p-light)" stroke-width="9" stroke-linejoin="round"/></g></g>' for i, y in enumerate((800, 900, 760)))
POSES["guard"] = svg(f'<ellipse cx="860" cy="1164" rx="640" ry="24" fill="#000" opacity=".25"/>' + server(860, 300, 520, 850, 200).replace(OL, "var(--p-ol-dark)").replace("var(--p-dim)", "var(--p-ol-dark)")
                     + toast(front=f'<g class="j-shield"><g transform="translate(470 850) scale(1.12)">{SHIELD}</g>' + fist_l(66, 96, -10) + "</g>" + fist_r(), shadow=False, f=face("", "smile")) + BAD, "80 150 1330 1050")
# 9 단계: 걷는다. 손에 든 것이 단계마다 바뀐다(진단 돋보기, 구축 렌치, 운영 계기판)
DIAL = f'<circle r="112" fill="url(#g-navy)" {O}/><path d="M-66 28A72 72 0 0 1 66 28" fill="none" stroke="var(--p-dim)" stroke-width="24" stroke-linecap="round"/><path d="M-66 28A72 72 0 0 1 28-66" fill="none" stroke="var(--p-yellow)" stroke-width="24" stroke-linecap="round"/><path d="M0 34 40-22" stroke="var(--p-light)" stroke-width="18" stroke-linecap="round"/><circle cy="34" r="17" fill="var(--p-light)"/>'
CARRY = "".join(f'<g class="carry" data-carry="{i}"><g transform="translate({x} {y}) rotate({r}) scale({s})">{p}</g></g>' for i, (x, y, r, s, p) in enumerate([
    (1200, 420, 8, .92, magnifier()), (1192, 500, 14, 1.35, WRENCH), (1186, 478, 6, 1.05, DIAL)]))
POSES["walker"] = svg(toast(CARRY + arm_r(30), fist_l(), WALK, -4, shadow=False, f=face("", "smile")), "80 150 1280 1070")
# 10 문의: 편지를 건넨다
POSES["mail"] = svg(toast(front=held(ENVELOPE) + HANDS, shadow=False), "110 150 1000 1030", "toast-mail")

# ── 하위 페이지 ──
# 보안 머리: 밝은 바탕에 서는 방패
POSES["guard-day"] = svg('<ellipse cx="860" cy="1164" rx="640" ry="22" fill="var(--p-ol)" opacity=".16"/>' + server(860, 300, 520, 850, 200).replace(OL, "var(--p-ol-dark)")
                         + toast(front=f'<g class="j-shield"><g transform="translate(470 850) scale(1.12)">{SHIELD}</g>' + fist_l(66, 96, -10) + "</g>" + fist_r(), shadow=False, f=face("", "smile")) + BAD, "80 150 1330 1020")
# 404: 지도를 펴 들고 갈림길 앞에 서 있다
MAP = (f'<path d="M322 716L464 676L606 716L748 676L890 716V990L748 950L606 990L464 950L322 990Z" fill="url(#g-paper)" {O}/><path d="M464 676V950M606 716V990M748 676V950" stroke="{OL}" stroke-width="7" opacity=".45"/>'
       '<path d="M372 900Q430 790 520 850T690 800" fill="none" stroke="var(--p-main)" stroke-width="15" stroke-linecap="round" stroke-dasharray="4 30"/><path d="M746 738l64 64M810 738l-64 64" stroke="var(--p-bad)" stroke-width="19" stroke-linecap="round"/>')
SIGN = (f'<rect x="1272" y="330" width="46" height="836" rx="12" fill="var(--p-box)" {O}/><path d="M1130 380H1410L1478 444L1410 508H1130Z" fill="var(--p-light)" {O}/><path d="M1460 560H1180L1112 624L1180 688H1460Z" fill="var(--p-light)" {O}/>'
        f'<path d="M1190 444h190M1364 414l34 30-34 30M1400 624h-190M1226 594l-34 30 34 30" fill="none" stroke="var(--p-main)" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>')
POSES["lost"] = svg(SIGN + toast(front=held(MAP) + HANDS, f=face("", "hm", 26, -6), shadow=False), "46 150 1460 1020", "toast-lost")
# 모듈 그림: 홈에서 토스트가 드는 물건을 그것만 그린다
for _n, _p in PRODUCTS:
    POSES["m-" + _n] = svg(f'<g transform="translate(606 850) scale(.47) translate(-606 -823)">{_p}</g>' if _n == "training" else _p, "326 620 560 424", "mod")


def render(html):
    html = re.sub(r"<!-- @toast:defs -->.*?<!-- /@toast:defs -->", lambda _: f'<!-- @toast:defs -->\n<svg class="toast-defs" width="0" height="0" aria-hidden="true" focusable="false"><defs>{DEFS}</defs></svg>\n<!-- /@toast:defs -->', html, flags=re.S)
    for name, body in POSES.items():
        html = re.sub(rf"<!-- @toast:{name} -->.*?<!-- /@toast:{name} -->", lambda _: f"<!-- @toast:{name} -->{body}<!-- /@toast:{name} -->", html, flags=re.S)
    return html


if __name__ == "__main__":
    bad = 0
    for p in sorted(ROOT.glob("*.html")):
        old = p.read_text(encoding="utf-8")
        new = render(old)
        if new == old:
            continue
        bad += 1
        if "--check" in sys.argv:
            print(f"[다름] {p.name}")
        else:
            p.write_text(new, encoding="utf-8", newline="\n")
            print(f"갱신: {p.name}")
    if "--check" in sys.argv:
        print("OK: 토스트 그림 일치" if not bad else "→ python3 tools/toast-rig.py 로 맞추세요.")
        sys.exit(bad > 0)
