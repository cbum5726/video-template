"""장면 디자인(HTML/CSS). 색·폰트·크기는 THEME 에서 바꾼다.

텍스트 마크업:  [단어] -> 빨간 강조,  **단어** -> 노란 형광펜,  \\n -> 줄바꿈
"""
import html as _h
import re

THEME = {
    "bg": "#F3EFE7", "navy": "#1B2440", "red": "#C2412B", "gray": "#8C919B",
    "text": "#232838", "sub": "#6B7280", "card": "#FFFFFF", "soft": "#FBF8F1",
    "soft_red": "#FCEFEA", "line": "#ECE6DA", "yellow": "#FFD43B",
    "font": "'Pretendard', 'Noto Sans CJK KR', 'Noto Sans KR', sans-serif",
}


def md(s):
    s = _h.escape(str(s))
    s = re.sub(r"\*\*(.+?)\*\*", r'<span class="mk">\1</span>', s)
    s = re.sub(r"\[(.+?)\]", r'<span class="r">\1</span>', s)
    return s.replace("\\n", "<br>").replace("\n", "<br>")


def base_css(t=THEME):
    return f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
html,body {{ width:1920px; height:1080px; overflow:hidden; font-family:{t['font']};
  color:{t['text']}; -webkit-font-smoothing:antialiased; letter-spacing:-0.02em; }}
.r {{ color:{t['red']}; }}
.mk {{ background:linear-gradient(transparent 52%, {t['yellow']} 52%, {t['yellow']} 92%, transparent 92%); }}
.hide {{ visibility:hidden; }}
"""


# ====================================================================== A. 자료화면 라벨
def footage_labels_html(labels, shown):
    t = THEME
    boxes = "".join(
        f'<div class="lb{"" if i < shown else " hide"}">{md(l)}</div>' for i, l in enumerate(labels))
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{base_css()}
html,body {{ background:transparent; }}
.wrap {{ position:absolute; left:96px; top:385px; display:flex; flex-direction:column;
  align-items:flex-start; gap:18px; }}
.lb {{ background:rgba(255,255,255,.94); color:#1d1d1f; font-size:58px; font-weight:700;
  padding:18px 40px 22px; line-height:1.25; box-shadow:0 4px 18px rgba(0,0,0,.12); }}
</style></head><body><div class="wrap">{boxes}</div></body></html>"""


def placeholder_html(text):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{base_css()}
body {{ background:linear-gradient(135deg,#3a4256,#1c2130); display:flex; align-items:center;
  justify-content:center; }}
.p {{ color:rgba(255,255,255,.55); font-size:44px; border:4px dashed rgba(255,255,255,.3);
  padding:40px 70px; border-radius:20px; text-align:center; line-height:1.6; }}
</style></head><body><div class="p">📷 자료화면 자리<br><b>{_h.escape(text)}</b></div></body></html>"""


# ====================================================================== B. 인포그래픽
def info_html(sc, shown):
    t = THEME
    rows_html, idx = [], 0
    for row in sc["rows"]:
        cells = []
        for it in row:
            cls = "" if idx < shown else " hide"
            w = it.get("w", 1)
            cells.append(f'<div class="cell{cls}" style="flex:{w}">{COMPONENTS[it["type"]](it)}</div>')
            idx += 1
        rows_html.append(f'<div class="row">{"".join(cells)}</div>')
    kicker = " ".join(sc.get("kicker", ""))
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{base_css()}{COMP_CSS}
body {{ background:{t['bg']}; }}
.kicker {{ position:absolute; left:110px; top:58px; font-size:28px; font-weight:700;
  color:{t['gray']}; letter-spacing:.32em; }}
.title {{ position:absolute; left:108px; top:108px; font-size:70px; font-weight:700;
  color:{t['navy']}; letter-spacing:-0.03em; white-space:nowrap; }}
.panel {{ position:absolute; left:58px; right:58px; top:248px; bottom:100px; background:{t['card']};
  border-radius:26px; box-shadow:0 6px 30px rgba(60,50,30,.07); padding:40px 56px;
  overflow:hidden; }}
.inner {{ display:flex; flex-direction:column; gap:30px; }}
.row {{ display:flex; gap:56px; align-items:stretch; }}
.cell {{ display:flex; min-width:0; }}
.cell > * {{ flex:1; }}
</style></head><body>
<div class="kicker">{_h.escape(kicker)}</div>
<div class="title">{md(sc.get("title", ""))}</div>
<div class="panel"><div class="inner">{"".join(rows_html)}</div></div>
<script>
(()=>{{const p=document.querySelector('.panel'), n=document.querySelector('.inner');
const cs=getComputedStyle(p), avH=p.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom);
const avW=p.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);
const k=Math.min(1, avH/n.scrollHeight);
if(k<1){{ n.style.width=(avW/k)+'px'; n.style.transform='scale('+k+')'; n.style.transformOrigin='top left';
  const k2=Math.min(1, avH/n.scrollHeight); n.style.transform='scale('+k2+')'; }}
}})();
</script></body></html>"""


T = THEME
COMP_CSS = f"""
.card {{ background:#fff; border-radius:18px; box-shadow:0 4px 22px rgba(30,30,50,.10); padding:34px 42px; }}
.h {{ font-size:34px; font-weight:700; color:{T['sub']}; }}
.b {{ font-size:40px; font-weight:700; color:{T['text']}; line-height:1.45; }}
/* 남색 아이콘 카드 */
.dark {{ background:{T['navy']}; border-radius:18px; color:#fff; padding:40px 48px; display:flex;
  flex-direction:column; justify-content:space-between; min-height:310px; }}
.dark .ic {{ font-size:120px; line-height:1; }}
.dark .cap {{ font-size:36px; font-weight:700; text-align:center; }}
.dark .tx {{ font-size:32px; color:#C9CEDB; text-align:center; margin-top:8px; }}
/* 도넛 */
.donut {{ display:flex; align-items:center; gap:56px; }}
.donut .ring {{ position:relative; width:250px; height:250px; flex:none; }}
.donut .ring b {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center;
  font-size:52px; color:{T['red']}; }}
.donut .tx > div {{ margin:10px 0; }}
.donut .ac {{ font-size:38px; font-weight:700; color:{T['red']}; }}
/* 인용 */
.quote {{ background:{T['soft']}; border-radius:14px; border-left:14px solid {T['red']};
  box-shadow:0 4px 18px rgba(30,30,50,.08); padding:34px 50px 26px 52px; position:relative; }}
.quote .qm {{ position:absolute; left:46px; top:22px; font-size:90px; font-weight:700; color:{T['red']}; font-family:serif; }}
.quote .qt {{ margin-left:76px; font-size:40px; font-weight:700; line-height:1.55; }}
.quote .src {{ text-align:right; font-size:34px; font-weight:700; color:{T['sub']}; margin-top:6px; }}
/* 차트 */
.chart {{ display:flex; gap:40px; align-items:center; padding:28px 42px; }}
.chart .ct {{ font-size:34px; font-weight:700; color:{T['sub']}; margin-bottom:6px; }}
.chart svg text {{ font-family:{T['font']}; font-weight:700; }}
.callout {{ background:{T['soft_red']}; border-radius:14px; padding:30px 46px; text-align:center;
  box-shadow:0 4px 18px rgba(30,30,50,.08); flex:none; }}
.callout .a {{ font-size:36px; font-weight:700; }}
.callout .c {{ font-size:36px; font-weight:700; color:{T['red']}; margin-top:12px; }}
/* 큰 숫자 */
.big {{ text-align:center; display:flex; flex-direction:column; justify-content:center; }}
.big .v {{ font-size:110px; font-weight:700; color:{T['red']}; line-height:1.1; }}
.big .l {{ font-size:36px; font-weight:700; margin-top:10px; }}
.big .s {{ font-size:30px; color:{T['sub']}; margin-top:8px; }}
/* 비교 */
.cmp {{ display:flex; align-items:center; justify-content:space-around; }}
.cmp .side {{ text-align:center; }}
.cmp .side .l {{ font-size:34px; font-weight:700; color:{T['sub']}; }}
.cmp .side .v {{ font-size:90px; font-weight:700; color:{T['navy']}; }}
.cmp .side.after .v {{ color:{T['red']}; }}
.cmp .arrow {{ font-size:80px; color:{T['gray']}; }}
/* 목록 */
.list .it {{ display:flex; gap:26px; align-items:center; font-size:40px; font-weight:700; padding:16px 0;
  border-bottom:2px solid {T['line']}; }}
.list .it:last-child {{ border:none; }}
.list .n {{ flex:none; width:58px; height:58px; border-radius:50%; background:{T['navy']}; color:#fff;
  display:flex; align-items:center; justify-content:center; font-size:32px; }}
/* 타임라인 */
.tl {{ display:flex; justify-content:space-between; position:relative; padding:40px 30px 30px; }}
.tl:before {{ content:''; position:absolute; left:60px; right:60px; top:72px; height:6px; background:{T['line']}; }}
.tl .ev {{ position:relative; text-align:center; flex:1; }}
.tl .dot {{ width:30px; height:30px; border-radius:50%; background:{T['navy']}; margin:2px auto 20px; }}
.tl .ev.on .dot {{ background:{T['red']}; box-shadow:0 0 0 10px rgba(194,65,43,.18); }}
.tl .d {{ font-size:32px; font-weight:700; color:{T['sub']}; }}
.tl .e {{ font-size:36px; font-weight:700; margin-top:6px; }}
"""


def c_dark(it):
    return (f'<div class="dark"><div class="ic">{_h.escape(it.get("icon", "🌙"))}</div>'
            f'<div><div class="cap">{md(it.get("caption", ""))}</div>'
            + (f'<div class="tx">{md(it["text"])}</div>' if it.get("text") else "") + "</div></div>")


def c_donut(it):
    v = float(it.get("value", 0))
    r, cw = 105, 32
    circ = 2 * 3.14159 * r
    dash = max(circ * v / 100, 6)
    svg = (f'<svg width="250" height="250" viewBox="0 0 250 250"><circle cx="125" cy="125" r="{r}" fill="none" '
           f'stroke="{T["line"]}" stroke-width="{cw}"/><circle cx="125" cy="125" r="{r}" fill="none" stroke="{T["red"]}" '
           f'stroke-width="{cw}" stroke-dasharray="{dash} {circ}" transform="rotate(-90 125 125)"/></svg>')
    center = it.get("center", f"{v:g}%")
    lines = "".join(f"<div class='{'ac' if i == len(it.get('lines', [])) - 1 and it.get('accent_last', True) else 'b'}'>{md(x)}</div>"
                    for i, x in enumerate(it.get("lines", [])))
    return (f'<div class="card donut"><div class="ring">{svg}<b>{md(center)}</b></div>'
            f'<div class="tx"><div class="h">{md(it.get("label", ""))}</div>{lines}</div></div>')


def c_quote(it):
    return (f'<div class="quote"><div class="qm">“</div><div class="qt">{md(it["text"])}</div>'
            f'<div class="src">{md(it.get("source", ""))}</div></div>')


def _line_svg(it, W=1080, H=330):
    vals = [float(x) for x in it["values"]]
    labels = it.get("labels", [""] * len(vals))
    unit = it.get("unit", "")
    inv = it.get("invert", False)          # 순위처럼 작을수록 위
    ticks = it.get("yticks") or [min(vals), (min(vals) + max(vals)) / 2, max(vals)]
    lo, hi = min(ticks + vals), max(ticks + vals)
    L, R, Tp, B = 150, 60, 30, 70
    def X(i): return L + (W - L - R) * i / max(len(vals) - 1, 1)
    def Y(v):
        f = (v - lo) / ((hi - lo) or 1)
        return Tp + (f if inv else 1 - f) * (H - Tp - B)
    g = []
    for tv in ticks:
        y = Y(tv)
        g.append(f'<line x1="{L}" x2="{W-R}" y1="{y}" y2="{y}" stroke="{T["line"]}" stroke-width="3"/>'
                 f'<text x="{L-28}" y="{y+12}" font-size="34" text-anchor="end" fill="{T["sub"]}">{tv:g}{unit}</text>')
    pts = " ".join(f"{X(i)},{Y(v)}" for i, v in enumerate(vals))
    g.append(f'<polyline points="{pts}" fill="none" stroke="{T["red"]}" stroke-width="6" stroke-linejoin="round"/>')
    for i, lab in enumerate(labels):
        if lab:
            g.append(f'<text x="{X(i)}" y="{H-12}" font-size="34" text-anchor="middle" fill="{T["sub"]}">{_h.escape(str(lab))}</text>')
    g.append(f'<circle cx="{X(0)}" cy="{Y(vals[0])}" r="16" fill="{T["navy"]}"/>')
    hl = it.get("highlight")
    if hl is not None:
        x, y = X(hl), Y(vals[hl])
        g.append(f'<circle cx="{x}" cy="{y}" r="20" fill="{T["red"]}"/>'
                 f'<text x="{x+34}" y="{y+16}" font-size="48" fill="{T["red"]}">{vals[hl]:g}{unit}</text>')
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(g)}</svg>'


def _bar_svg(it, W=1080, H=330):
    vals = [float(x) for x in it["values"]]
    labels = it.get("labels", [""] * len(vals)); unit = it.get("unit", "")
    hl = it.get("highlight", len(vals) - 1)
    mx = max(vals) or 1; n = len(vals)
    Tp, B = 60, 60; slot = W / n; bw = min(slot * 0.55, 150)
    g = [f'<line x1="0" x2="{W}" y1="{H-B}" y2="{H-B}" stroke="{T["line"]}" stroke-width="3"/>']
    for i, v in enumerate(vals):
        h = (H - Tp - B) * v / mx; x = slot * i + (slot - bw) / 2; c = T["red"] if i == hl else "#C9CEDA"
        tc = T["red"] if i == hl else T["sub"]
        g.append(f'<rect x="{x}" y="{H-B-h}" width="{bw}" height="{h}" rx="8" fill="{c}"/>'
                 f'<text x="{x+bw/2}" y="{H-B-h-16}" font-size="36" text-anchor="middle" fill="{tc}">{v:g}{unit}</text>'
                 f'<text x="{x+bw/2}" y="{H-12}" font-size="32" text-anchor="middle" fill="{T["sub"]}">{_h.escape(str(labels[i]))}</text>')
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(g)}</svg>'


def _chart(it, svg):
    co = it.get("callout")
    side = (f'<div class="callout"><div class="a">{md(co.get("title",""))}</div>'
            f'<div class="c">{md(co.get("text",""))}</div></div>') if co else ""
    W = 1080 if co else 1650
    return (f'<div class="card chart"><div><div class="ct">{md(it.get("title",""))}</div>'
            f'{svg(it, W)}</div>{side}</div>')


def c_line(it): return _chart(it, _line_svg)
def c_bar(it): return _chart(it, _bar_svg)


def c_callout(it):
    return (f'<div class="callout" style="display:flex;flex-direction:column;justify-content:center">'
            f'<div class="a">{md(it.get("title",""))}</div><div class="c">{md(it.get("text",""))}</div></div>')


def c_big(it):
    return (f'<div class="card big"><div class="v">{md(it["value"])}</div><div class="l">{md(it.get("label",""))}</div>'
            + (f'<div class="s">{md(it["sub"])}</div>' if it.get("sub") else "") + "</div>")


def c_compare(it):
    a, b = it["before"], it["after"]
    return (f'<div class="card cmp"><div class="side"><div class="l">{md(a.get("label",""))}</div><div class="v">{md(a["value"])}</div></div>'
            f'<div class="arrow">➜</div><div class="side after"><div class="l">{md(b.get("label",""))}</div><div class="v">{md(b["value"])}</div></div></div>')


def c_list(it):
    rows = "".join(f'<div class="it"><div class="n">{i+1}</div><div>{md(x)}</div></div>' for i, x in enumerate(it["items"]))
    return f'<div class="card list">{rows}</div>'


def c_timeline(it):
    hl = it.get("highlight", len(it["events"]) - 1)
    evs = "".join(f'<div class="ev{" on" if i == hl else ""}"><div class="dot"></div><div class="d">{md(e[0])}</div>'
                  f'<div class="e">{md(e[1])}</div></div>' for i, e in enumerate(it["events"]))
    return f'<div class="card tl">{evs}</div>'


def c_text(it):
    return f'<div class="card"><div class="h">{md(it.get("label",""))}</div><div class="b">{md(it["text"])}</div></div>'


COMPONENTS = {"dark": c_dark, "donut": c_donut, "quote": c_quote, "line": c_line, "bar": c_bar,
              "callout": c_callout, "big": c_big, "compare": c_compare, "list": c_list,
              "timeline": c_timeline, "text": c_text}
