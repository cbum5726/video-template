#!/usr/bin/env python3
"""장면 구성표(scenes.yaml) -> 뉴스 해설형 영상(mp4).

사용법:  python3 make_video.py projects/샘플/scenes.yaml
  - 자료 파일(사진/영상)은 scenes.yaml 과 같은 폴더의 media/ 에 둔다.
  - 결과물: 같은 폴더의 output.mp4
"""
import argparse, json, os, re, shutil, subprocess, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

import yaml
import templates as tpl

ROOT = Path(__file__).resolve().parent

# .env (git 제외) 에서 API 키 읽기:  export NAME=value
if (ROOT / ".env").exists():
    for ln in (ROOT / ".env").read_text().splitlines():
        m = re.match(r"\s*(?:export\s+)?(\w+)=(.*)", ln)
        if m: os.environ.setdefault(m[1], m[2].strip().strip('"\''))


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"[명령 실패] {' '.join(map(str, cmd))[:500]}\n{r.stderr[-2500:]}")
    return r.stdout


def duration(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


# ------------------------------------------------------------------ 텍스트
def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def chunks(sentence, n):
    """자막 한 화면 단위로 쪼갬 (어절 기준, 최대 n글자)."""
    if len(sentence) <= n + 3:          # 약간 넘치는 건 한 줄로
        return [sentence]
    m = -(-len(sentence) // n)          # 필요한 조각 수
    target = len(sentence) / m          # 고르게 나눔
    out, cur = [], ""
    for w in sentence.split():
        if cur and len(cur) + 1 + len(w) > target + 2 and len(out) < m - 1:
            out.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    out.append(cur)
    return out


def tts_text(s, cfg):
    for k, v in (cfg.get("pronounce") or {}).items():
        s = s.replace(k, v)
    return s


# ------------------------------------------------------------------ TTS
def tts(text, out, cfg):
    p = cfg["tts"]["provider"]
    if p == "typecast":
        c = cfg["tts"]["typecast"]
        key = os.environ.get(c["api_key_env"])
        if not key:
            sys.exit(f"환경변수 {c['api_key_env']} 에 타입캐스트 API 키가 없습니다.")
        body = {"voice_id": c["voice_id"], "text": text, "model": c["model"], "language": c["language"],
                "prompt": {"emotion_preset": c["emotion"], "emotion_intensity": 1.0},
                "output": {"audio_format": "wav", "audio_tempo": c["tempo"]}}
        req = urllib.request.Request("https://api.typecast.ai/v1/text-to-speech", method="POST",
                                     data=json.dumps(body).encode(),
                                     headers={"X-API-KEY": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = out.with_suffix(".raw.wav"); raw.write_bytes(r.read())
        except urllib.error.HTTPError as e:
            sys.exit(f"타입캐스트 오류 {e.code}: {e.read().decode(errors='ignore')[:300]}")
        run(["ffmpeg", "-y", "-i", raw, "-ar", "44100", "-ac", "2", out])
    elif p == "silent":
        sec = max(1.0, len(text) * cfg["tts"]["silent"]["sec_per_char"])
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{sec:.2f}", out])
    else:
        sys.exit(f"알 수 없는 TTS provider: {p}")


def make_scene_audio(sc, i, cfg, work):
    """문장별 TTS -> 이어붙임. 문장 시작 시각과 자막 이벤트를 계산."""
    gap = cfg["video"]["sentence_gap"]
    sents = sentences(sc["narration"])
    parts, starts, subs, t = [], [], [], 0.0
    sil = work / "gap.wav"
    if not sil.exists():
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{gap}", sil])
    for j, s in enumerate(sents):
        f = work / f"v{i:03d}_{j:02d}.wav"
        tts(tts_text(s, cfg), f, cfg)
        d = duration(f)
        starts.append(t)
        cs = chunks(s, cfg["subtitle"]["max_chars"])
        tot = sum(len(c) for c in cs)
        tt = t
        for c in cs:
            cd = d * len(c) / tot
            subs.append((tt, tt + cd, c)); tt += cd
        parts += [f, sil]; t += d + gap
    lst = work / f"a{i:03d}.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
    audio = work / f"a{i:03d}.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", audio])
    return audio, t + cfg["video"]["scene_padding"], starts, subs


# ------------------------------------------------------------------ HTML 렌더
def render_html(jobs, work):
    jf = work / "jobs.json"
    jf.write_text(json.dumps(jobs, ensure_ascii=False))
    run(["node", ROOT / "render.js", jf])


def reveal_times(n, starts, dur, sc, first_at):
    """카드 k가 나타나는 시각. at: 문장번호(0부터) 지정 가능, 없으면 문장 시작에 순서대로."""
    rv = sc.get("reveal") or []
    if not rv and n > len(starts):      # 문장보다 카드가 많으면 장면 앞 70%에 고르게
        span = max(dur * 0.7 - first_at, 0.5)
        return [min(first_at + span * k / max(n - 1, 1), dur - 0.5) for k in range(n)]
    times, prev = [], 0.0
    for k in range(n):
        at = rv[k] if k < len(rv) and rv[k] is not None else k
        t = max(starts[min(at, len(starts) - 1)], first_at, prev + 0.45)
        t = min(t, dur - 0.5)
        times.append(t); prev = t
    return times


# ------------------------------------------------------------------ 장면 렌더
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30"]


def scene_info(sc, i, audio, dur, starts, cfg, work):
    n = sum(len(r) for r in sc["rows"])
    jobs = []
    for k in range(n + 1):
        h = work / f"s{i:03d}_{k}.html"; h.write_text(tpl.info_html(sc, k), encoding="utf-8")
        jobs.append({"html": str(h), "out": str(work / f"s{i:03d}_{k}.png")})
    render_html(jobs, work)
    # 상태0(제목만) 0초 -> 카드 k 등장
    T = [0.0] + reveal_times(n, starts, dur, sc, 0.5)
    F = 0.3
    ins, filt = [], []
    for k in range(n + 1):
        end = T[k + 1] if k < n else dur
        ln = end - T[k] + (F if k < n else 0)
        ins += ["-loop", "1", "-t", f"{max(ln, F + 0.05):.3f}", "-i", work / f"s{i:03d}_{k}.png"]
    prev = "0:v"
    for k in range(1, n + 1):
        o = f"x{k}"
        filt.append(f"[{prev}][{k}:v]xfade=transition=fade:duration={F}:offset={T[k]:.3f}[{o}]")
        prev = o
    fc = ";".join(filt) + f";[{prev}]format=yuv420p[v]" if filt else "[0:v]format=yuv420p[v]"
    out = work / f"c{i:03d}.mp4"
    run(["ffmpeg", "-y", *ins, "-i", audio, "-filter_complex", fc, "-map", "[v]", "-map", f"{n+1}:a",
         "-t", f"{dur:.3f}", *ENC, "-c:a", "aac", "-ar", "44100", out])
    return out


USED_PX = set()


def pixabay(query, media_dir, pick=0, vid=None):
    """픽사베이에서 무료(상업 이용 가능·출처 표기 불필요) 영상 1개 다운로드."""
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return None
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
        {"key": key, "id": vid} if vid else
        {"key": key, "q": query, "per_page": 30, "safesearch": "true", "order": "popular"})
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        hits = json.load(urllib.request.urlopen(req, timeout=60)).get("hits", [])
    except Exception as e:
        print(f"  ! 픽사베이 검색 실패: {e}"); return None
    hits = [h for h in hits if h["id"] not in USED_PX and h["duration"] >= 6] or hits
    if not hits:
        print(f"  ! 픽사베이 결과 없음: {query}"); return None
    h = hits[min(pick, len(hits) - 1)]; USED_PX.add(h["id"])
    v = h["videos"]
    f = next((v[k] for k in ("large", "medium") if v.get(k, {}).get("url") and v[k]["width"] >= 1280), v["medium"])
    media_dir.mkdir(exist_ok=True)
    out = media_dir / f"pixabay_{h['id']}.mp4"
    if not out.exists():
        print(f"  ↓ 픽사베이 {h['id']} ({f['width']}x{f['height']}): {query}")
        req = urllib.request.Request(f["url"], headers={"User-Agent": "Mozilla/5.0"})
        out.write_bytes(urllib.request.urlopen(req, timeout=300).read())
    return out


def scene_footage(sc, i, audio, dur, starts, cfg, work, media_dir):
    W, H = 1920, 1080
    src = media_dir / sc["media"] if sc.get("media") else None
    if not (src and src.exists()) and sc.get("search"):
        src = pixabay(sc["search"], media_dir, sc.get("pick", 0), sc.get("pixabay_id"))
    if not (src and src.exists()):
        print(f"  ! 자료 없음: {sc.get('media')} -> 자리표시 화면")
        h = work / f"ph{i:03d}.html"; h.write_text(tpl.placeholder_html(sc.get("media") or sc.get("search", "")), encoding="utf-8")
        render_html([{"html": str(h), "out": str(work / f"ph{i:03d}.png")}], work)
        src = work / f"ph{i:03d}.png"
    is_video = src.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv")
    hd = sc.get("headline")
    labels = ([1] + ([2] if hd.get("sub") else [])) if hd else sc.get("labels", [])
    jobs = []
    for k in range(1, len(labels) + 1):
        h = work / f"l{i:03d}_{k}.html"
        h.write_text(tpl.footage_headline_html(hd, k) if hd else tpl.footage_labels_html(labels, k), encoding="utf-8")
        jobs.append({"html": str(h), "out": str(work / f"l{i:03d}_{k}.png"), "transparent": True})
    if jobs:
        render_html(jobs, work)

    if is_video:
        ins = ["-stream_loop", "-1", "-i", src]
        base = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30[bg]"
    else:
        fr = int(dur * 30) + 1; z = cfg["video"]["zoom"]
        ze = f"1+({z}-1)*on/{fr}" if i % 2 == 0 else f"{z}-({z}-1)*on/{fr}"
        ins = ["-loop", "1", "-i", src]
        base = (f"[0:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                f"zoompan=z='{ze}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s={W}x{H}:fps=30[bg]")
    filt, prev = [base], "bg"
    step = sc.get("label_step", 0.7)
    if hd and len(starts) > 1:          # 부제는 두 번째 문장에 맞춰
        step = max(starts[1] - 0.3, 0.7)
    for k in range(1, len(labels) + 1):
        ins += ["-loop", "1", "-t", f"{dur:.3f}", "-i", work / f"l{i:03d}_{k}.png"]
        st = 0.3 + (k - 1) * step
        filt.append(f"[{k}:v]format=rgba,fade=t=in:st={st:.2f}:d=0.25:alpha=1[o{k}];"
                    f"[{prev}][o{k}]overlay=0:0:enable='gte(t,{st:.2f})'[b{k}]")
        prev = f"b{k}"
    filt.append(f"[{prev}]format=yuv420p[v]")
    out = work / f"c{i:03d}.mp4"
    ai = len(labels) + 1
    run(["ffmpeg", "-y", *ins, "-i", audio, "-filter_complex", ";".join(filt), "-map", "[v]", "-map", f"{ai}:a",
         "-t", f"{dur:.3f}", *ENC, "-c:a", "aac", "-ar", "44100", out])
    return out


# ------------------------------------------------------------------ 자막
def ts(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"


def write_ass(events, cfg, path):
    s = cfg["subtitle"]
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{s['font']},{s['size']},&H00FFFFFF,&H000000FF,{s['box_color']},&H00000000,1,0,0,0,100,100,0,0,3,{s['box_padding']},0,2,60,60,{s['margin_bottom']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{t}" for a, b, t in events]
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes"); ap.add_argument("-o", "--output")
    ap.add_argument("-c", "--config", default=str(ROOT / "config.yaml"))
    ap.add_argument("--only", help="특정 장면만 미리보기 (예: 1,3)")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    proj = Path(a.scenes).resolve().parent
    doc = yaml.safe_load(open(a.scenes, encoding="utf-8"))
    cfg.setdefault("pronounce", {}); cfg["pronounce"].update(doc.get("pronounce") or {})
    scenes = doc["scenes"]
    if a.only:
        keep = {int(x) - 1 for x in a.only.split(",")}
        scenes = [s for k, s in enumerate(scenes) if k in keep]
    work = proj / "work"
    shutil.rmtree(work, ignore_errors=True); work.mkdir()

    clips, events, t0 = [], [], 0.0
    for i, sc in enumerate(scenes):
        print(f"[{i+1}/{len(scenes)}] {sc['type']}: {sc.get('title') or sc.get('labels') or ''}")
        audio, dur, starts, subs = make_scene_audio(sc, i, cfg, work)
        if sc["type"] == "info":
            clips.append(scene_info(sc, i, audio, dur, starts, cfg, work))
        elif sc["type"] == "footage":
            clips.append(scene_footage(sc, i, audio, dur, starts, cfg, work, proj / "media"))
        else:
            sys.exit(f"알 수 없는 장면 type: {sc['type']}")
        dur = duration(clips[-1])
        events += [(t0 + x, t0 + y, txt) for x, y, txt in subs]
        t0 += dur

    (work / "clips.txt").write_text("".join(f"file '{c.name}'\n" for c in clips))
    joined = work / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", work / "clips.txt", "-c", "copy", joined])
    ass = work / "subs.ass"; write_ass(events, cfg, ass)
    out = Path(a.output) if a.output else proj / "output.mp4"
    vf = f"ass={ass}:fontsdir=/usr/share/fonts/opentype/noto"
    bgm = doc.get("bgm") or cfg["bgm"]["file"]
    bgm = (proj / "media" / bgm) if bgm else None
    if bgm and bgm.exists():
        run(["ffmpeg", "-y", "-i", joined, "-stream_loop", "-1", "-i", bgm, "-filter_complex",
             f"[0:v]{vf}[v];[1:a]volume={cfg['bgm']['volume']}[b];[0:a][b]amix=inputs=2:duration=first:normalize=0[a]",
             "-map", "[v]", "-map", "[a]", *ENC, "-c:a", "aac", out])
    else:
        run(["ffmpeg", "-y", "-i", joined, "-vf", vf, *ENC, "-c:a", "copy", out])
    print(f"완료: {out} ({duration(out):.1f}초)")


if __name__ == "__main__":
    main()
