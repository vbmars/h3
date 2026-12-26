# -*- coding: utf-8 -*-
"""Engine v3 (bilingual CN/EN): cards, neural TTS (edge-tts), ffmpeg segments, bilingual ASS subtitles."""
import os, json, asyncio, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A = ROOT / "assets"
OUT = ROOT / "tech_video"
OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1920, 1080, 24

F_CN_BD = "C:/Windows/Fonts/msyhbd.ttc"
F_CN = "C:/Windows/Fonts/msyh.ttc"
F_EN_BD = "C:/Windows/Fonts/segoeuib.ttf"
F_EN = "C:/Windows/Fonts/segoeui.ttf"
F_MONO = "C:/Windows/Fonts/consola.ttf"

VOICE = "zh-CN-YunyangNeural"
RATE = "+12%"

BG1, BG2 = (10, 15, 30), (19, 28, 52)
CYAN, ORANGE, GREEN, RED, WHITE, MUTED = (56, 189, 248), (251, 146, 60), (52, 211, 153), (248, 113, 113), (241, 245, 249), (148, 163, 184)
CARD = (23, 33, 58)
VIOLET = (167, 139, 250)
EN_C = (158, 176, 204)
EN_DIM = (120, 137, 165)

BRAND_CN = "MiniMax H3 实战  ·  小脸 / 拖影 / V2 去拖影 / 武打力学"
BRAND_EN = "  ·  MiniMax H3 in Practice"


def F(sz, bold=False, mono=False, en=False):
    from PIL import ImageFont
    if mono:
        p = F_MONO
    elif en:
        p = F_EN_BD if bold else F_EN
    else:
        p = F_CN_BD if bold else F_CN
    return ImageFont.truetype(p, sz)


def tw(d, txt, font):
    return d.textlength(txt, font=font)


def _cn_tokens(txt):
    out, cur = [], ""
    for ch in txt:
        if ord(ch) < 128 and (ch.isalnum() or ch in "._-+/"):
            cur += ch
        else:
            if cur:
                out.append(cur); cur = ""
            out.append(ch)
    if cur:
        out.append(cur)
    return out


def wrap_cn(d, txt, font, maxw):
    lines, cur = [], ""
    for tok in _cn_tokens(txt):
        if tw(d, cur + tok, font) > maxw and cur:
            lines.append(cur.rstrip())
            cur = "" if tok == " " else tok
        else:
            cur += tok
    if cur.strip():
        lines.append(cur.rstrip())
    return lines


def wrap_en(d, txt, font, maxw):
    words = txt.split(" ")
    lines, cur = [], ""
    for w in words:
        t = w if not cur else cur + " " + w
        if tw(d, t, font) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


LOGO_PNG = A / "logo_yunzhihui.png"
_LOGO_CACHE = {}


def logo_stamp(h=34, opacity=0.96):
    """「云智慧」W/z 混排云形定稿徽记：按高度等比缩放，可调透明度（缓存）。"""
    from PIL import Image
    key = (h, round(opacity, 3))
    if key not in _LOGO_CACHE:
        im = Image.open(LOGO_PNG).convert("RGBA")
        w = max(1, int(round(im.width * h / im.height)))
        im = im.resize((w, h), Image.LANCZOS)
        if opacity < 1:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * opacity)))
        _LOGO_CACHE[key] = im
    return _LOGO_CACHE[key]


def base_canvas(ch, title, title_en, accent=CYAN):
    """ch = (no, en, cn) e.g. ('07', 'Fixes', '修正')"""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), BG1)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(BG1[i] * (1 - t) + BG2[i] * t) for i in range(3)))
    for x in range(0, W, 96):
        d.line([(x, 0), (x, H)], fill=(28, 39, 66), width=1)
    for y in range(0, H, 96):
        d.line([(0, y), (W, y)], fill=(28, 39, 66), width=1)
    d.rectangle([0, 0, W, 10], fill=accent)
    lg = logo_stamp(34, 0.96)
    im.paste(lg, (80, 27), lg)
    d = ImageDraw.Draw(im)
    fb = F(25, bold=True)
    x = 80 + lg.width + 10
    d.text((x, 30), "云智慧", font=fb, fill=WHITE)
    x += tw(d, "云智慧", fb)
    d.text((x, 30), "  ·  ", font=fb, fill=EN_DIM)
    x += tw(d, "  ·  ", fb)
    d.text((x, 30), BRAND_CN, font=fb, fill=MUTED)
    x += tw(d, BRAND_CN, fb)
    d.text((x, 36), BRAND_EN, font=F(19, en=True), fill=EN_DIM)
    ch_txt = "%s / %s  %s" % (ch[0], ch[1], ch[2])
    fc = F(27, bold=True)
    d.text((W - 80 - tw(d, ch_txt, fc), 34), ch_txt, font=fc, fill=accent)
    d.text((80, 68), title, font=F(46, bold=True), fill=WHITE)
    d.text((82, 130), title_en, font=F(26, en=True), fill=(170, 188, 214))
    d.line([(80, 180), (W - 80, 180)], fill=(55, 70, 105), width=2)
    return im, d


def draw_footer_note(d, cn, en, accent=CYAN):
    d.rounded_rectangle([80, 894, W - 80, 976], radius=12, fill=(16, 24, 44), outline=accent, width=2)
    d.text((108, 901), cn, font=F(23, bold=True), fill=accent)
    if en:
        d.text((108, 940), en, font=F(18, en=True), fill=EN_C)


def draw_bullets(d, items, x=100, y=212, maxw=None, gap=20, sz=30, sz_en=20):
    """items: (label, cn, en, color)"""
    if maxw is None:
        maxw = W - x - 80
    for label, cn, en, color in items:
        d.rounded_rectangle([x, y + 3, x + 10, y + sz + 11], radius=5, fill=color)
        tx = x + 30
        cx = tx
        if label:
            fl = F(sz - 2, bold=True)
            d.text((tx, y), label, font=fl, fill=color)
            cx = tx + tw(d, label, fl) + 16
        cw = max(x + maxw - cx, 300)
        cn_lines = wrap_cn(d, cn, F(sz), cw) if cn else []
        en_lines = wrap_en(d, en, F(sz_en, en=True), cw) if en else []
        yy = y
        for ln in cn_lines:
            d.text((cx, yy), ln, font=F(sz), fill=WHITE)
            yy += sz + 9
        yy += 1
        for ln in en_lines:
            d.text((cx, yy), ln, font=F(sz_en, en=True), fill=EN_C)
            yy += sz_en + 8
        y = yy + gap
    return y


def draw_mixed(d, x, ytop, s, sz, col):
    fm = F(sz, mono=True)
    fz = F(int(sz * 0.93))
    yb = ytop + int(sz * 1.02)
    runs, cur, flag = [], "", None
    for ch in s:
        a = ord(ch) < 128
        if flag is None or a == flag:
            cur += ch
        else:
            runs.append((cur, flag)); cur = ch
        flag = a
    if cur:
        runs.append((cur, flag))
    cx = x
    for txt, a in runs:
        f = fm if a else fz
        d.text((cx, yb), txt, font=f, fill=col, anchor="ls")
        cx += d.textlength(txt, font=f)
    return cx


def code_panel(im, d, lines, x=110, y=210, w=None, lh=46, sz=27):
    if w is None:
        w = W - 220
    h = lh * len(lines) + 40
    d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=(9, 13, 24), outline=(60, 78, 118), width=2)
    for i, (ln, col) in enumerate(lines):
        draw_mixed(d, x + 30, y + 18 + i * lh, ln, sz, col)
    return y + h


def draw_table(d, headers, rows, x=100, y=208, colw=None, sz=23, sz_en=18, hdr=44, pad=9, hmin=0):
    """headers: list[str]; rows: list[list[(cn, en) | (cn, en, color)]]"""
    colw = colw or [int((W - 2 * x) / len(headers))] * len(headers)
    xs = [x]
    for w in colw:
        xs.append(xs[-1] + w)
    # header (wraps if long)
    fh = F(sz, bold=True)
    hlines = [wrap_cn(d, h, fh, colw[i] - 2 * pad) for i, h in enumerate(headers)]
    hh = max(hdr, max(len(hl) for hl in hlines) * (sz + 6) + 16)
    d.rounded_rectangle([x, y, xs[-1], y + hh], radius=8, fill=(30, 43, 74))
    for i, hl in enumerate(hlines):
        for k, ln in enumerate(hl):
            d.text((xs[i] + pad + 4, y + 8 + k * (sz + 6)), ln, font=fh, fill=CYAN)
    y += hh + 6
    for ri, row in enumerate(rows):
        bg = CARD if ri % 2 == 0 else (19, 28, 50)
        cells = []
        cellh = 0
        for ci, cell in enumerate(row):
            if isinstance(cell, str):
                cell = (cell, "")
            color = cell[2] if len(cell) > 2 else (WHITE if ci > 0 else (226, 234, 246))
            cn, en = cell[0], cell[1]
            f_cn = F(sz, bold=(ci == 0))
            f_en = F(sz_en, en=True)
            w_av = colw[ci] - 2 * pad
            cl = wrap_cn(d, cn, f_cn, w_av) if cn else []
            el = wrap_en(d, en, f_en, w_av) if en else []
            cells.append((cl, el, color))
            cellh = max(cellh, len(cl) * (sz + 6) + len(el) * (sz_en + 6))
        rowh = max(cellh + 2 * pad, hmin)
        d.rounded_rectangle([x, y, xs[-1], y + rowh], radius=8, fill=bg)
        for ci, (cl, el, color) in enumerate(cells):
            yy = y + pad
            for ln in cl:
                d.text((xs[ci] + pad + 4, yy), ln, font=F(sz, bold=(ci == 0)), fill=color)
                yy += sz + 6
            for ln in el:
                d.text((xs[ci] + pad + 4, yy), ln, font=F(sz_en, en=True), fill=EN_C)
                yy += sz_en + 6
        y += rowh + 6
    return y


def pair_box(d, x, y, w, cn, en, color, fill, h=88, pad=16, sz=28, sz_en=19):
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=fill, outline=color, width=2)
    d.text((x + pad + 4, y + pad - 6), cn, font=F(sz, bold=True), fill=WHITE)
    d.text((x + pad + 4, y + pad + sz + 2), en, font=F(sz_en, en=True), fill=EN_C)


def draw_panel(d, box, head, items, color, fill, sz=30, sz_en=21, step=86, head_y=20):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=fill, outline=color, width=3)
    d.text((x0 + 30, y0 + head_y), head, font=F(32, bold=True), fill=color)
    y = y0 + head_y + 64
    for cn, en in items:
        d.text((x0 + 30, y), "· " + cn, font=F(sz), fill=WHITE)
        d.text((x0 + 46, y + sz + 6), en, font=F(sz_en, en=True), fill=EN_C)
        y += step


def paste_contain(im, src_path, box):
    from PIL import Image
    x0, y0, x1, y1 = box
    img = Image.open(src_path).convert("RGB")
    bw, bh = x1 - x0, y1 - y0
    s = min(bw / img.width, bh / img.height)
    nw, nh = max(1, int(img.width * s)), max(1, int(img.height * s))
    img = img.resize((nw, nh), Image.LANCZOS)
    im.paste(img, (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))


def paste_dim(im, src_path, box, dim=0.0):
    """Paste contained; dim>0 desaturates/darkens so a non-focused tile recedes."""
    from PIL import Image, ImageEnhance
    x0, y0, x1, y1 = box
    img = Image.open(src_path).convert("RGB")
    bw, bh = x1 - x0, y1 - y0
    s = min(bw / img.width, bh / img.height)
    nw, nh = max(1, int(img.width * s)), max(1, int(img.height * s))
    img = img.resize((nw, nh), Image.LANCZOS)
    if dim > 0:
        img = ImageEnhance.Color(img).enhance(1.0 - 0.82 * dim)
        img = ImageEnhance.Brightness(img).enhance(1.0 - 0.55 * dim)
        veil = Image.new("RGB", img.size, (9, 14, 28))
        img = Image.blend(img, veil, 0.30 * dim)
    im.paste(img, (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))


def draw_spot(im, d, sh, focus=None):
    """Multi-image tile page; the tile being talked about is bright, others are dimmed."""
    tiles = sh["tiles"]
    n = len(tiles)
    accent = sh.get("accent", CYAN)
    x0, x1 = 104, W - 104
    gap = 28
    tw_ = (x1 - x0 - gap * (n - 1)) // n
    y0, y1 = 200, 614
    for i, t in enumerate(tiles):
        xa = x0 + i * (tw_ + gap)
        col = t.get("col", accent)
        on = (focus is None) or (focus == i)
        d.rounded_rectangle([xa, y0, xa + tw_, y1], radius=14, fill=(12, 18, 34),
                            outline=(col if on else (48, 60, 88)), width=(4 if focus == i else 2))
        paste_dim(im, t["img"], (xa + 8, y0 + 8, xa + tw_ - 8, y1 - 8), dim=0.0 if on else 0.78)
        d.text((xa + 4, y1 + 14), t["lab"], font=F(30, bold=True), fill=(col if on else (100, 114, 140)))
        if t.get("lab_en"):
            d.text((xa + 4, y1 + 56), t["lab_en"], font=F(20, en=True), fill=(EN_C if on else (96, 110, 136)))
    by0, by1 = 716, 876
    if focus is not None:
        t = tiles[focus]
        col, cn, en = t.get("col", accent), t.get("cap", ""), t.get("cap_en", "")
    else:
        col, cn, en = accent, sh.get("sum_cn", ""), sh.get("sum_en", "")
    if cn or en:
        d.rounded_rectangle([x0, by0, x1, by1], radius=14, fill=(15, 23, 44), outline=col, width=3)
        d.text((x0 + 32, by0 + 14), cn, font=F(36, bold=True), fill=WHITE)
        d.text((x0 + 32, by0 + 72), en, font=F(23, en=True), fill=EN_C)

async def _tts_one(i, text, out):
    """Synthesize one narration clip and record edge-tts WordBoundary timings -> narr_XX.json."""
    import edge_tts
    last = None
    for attempt in range(4):
        try:
            c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
            audio, words = bytearray(), []
            async for ch in c.stream():
                if ch["type"] == "audio":
                    audio += ch["data"]
                elif ch["type"] == "WordBoundary":
                    words.append([round(ch["offset"] / 1e7, 3), round(ch["duration"] / 1e7, 3), ch["text"]])
            if len(audio) > 2000 and words:
                open(out, "wb").write(audio)
                jp = str(out)[:-4] + ".json"
                with open(jp, "w", encoding="utf-8") as f:
                    json.dump({"voice": VOICE, "rate": RATE, "words": words}, f, ensure_ascii=False)
                return
            last = "empty audio/words"
        except Exception as e:  # noqa
            last = e
            await asyncio.sleep(1.5)
    raise RuntimeError("tts failed %s: %s" % (i, last))


async def _tts_all_async(shots):
    sem = asyncio.Semaphore(3)

    async def run(i, text, out):
        async with sem:
            await _tts_one(i, text, out)

    await asyncio.gather(*[run(i, s["narr"], OUT / ("narr_%02d.mp3" % i)) for i, s in enumerate(shots)])


def tts_all(shots):
    asyncio.run(_tts_all_async(shots))
    print("TTS:", VOICE, RATE, len(shots), "clips")


def _load_words(i):
    p = OUT / ("narr_%02d.json" % i)
    if not os.path.exists(p):
        return None
    try:
        return json.load(open(p, encoding="utf-8")).get("words") or None
    except Exception:
        return None


def _word_positions(narr, words):
    """[(char_pos_in_narr, len, t_start_sec, dur_sec)] for each spoken word, in order."""
    out, ptr = [], 0
    for w in words:
        t, d, tx = float(w[0]), float(w[1]), w[2]
        p = narr.find(tx, ptr)
        if p < 0:
            continue
        out.append((p, len(tx), t, d))
        ptr = p + len(tx)
    return out


def _time_at_char(wpos, c, default):
    """Time when the narration reaches char index c (from word-level boundaries)."""
    if not wpos:
        return default
    for p, ln, t, d in wpos:
        if p <= c < p + ln:
            return t + d * (c - p) / max(1, ln)
        if p >= c:
            return max(0.0, t - 0.03)
    return wpos[-1][2] + wpos[-1][3]


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
                         capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except Exception:
        return 0.0


def ts(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def run_ff(cmd, timeout=600):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print("FFMPEG ERR:", " ".join(cmd)[:500])
        print(r.stderr[-800:])
        raise SystemExit(1)


def _ass_escape(s):
    return s.replace("\\", "＼").replace("{", "｛").replace("}", "｝")


def split_cn_cues(txt, minlen=22):
    """Sentence-final punctuation always cuts (so subtitles flip with the beat); commas cut only when long enough."""
    cues, cur = [], ""
    for ch in txt:
        cur += ch
        if ch in "。！？":
            cues.append(cur.strip()); cur = ""
        elif len(cur) >= minlen and ch in "，；：、":
            cues.append(cur.strip()); cur = ""
    if cur.strip():
        cues.append(cur.strip())
    return cues


def en_chunks(en, weights):
    n = len(weights)
    if not en:
        return [""] * n
    tot = float(sum(weights)) or 1.0
    cands = [k + 1 for k, ch in enumerate(en) if ch in ",.;:?!" and k + 1 < len(en) and en[k + 1] == " "]
    bounds = [0]
    acc = 0
    for w in weights[:-1]:
        acc += w
        idx = int(round(acc / tot * len(en)))
        nxt = [c for c in cands if c > bounds[-1] + 8]
        if nxt:
            c = min(nxt, key=lambda x: abs(x - idx))
            if abs(c - idx) <= max(24, int(0.18 * len(en))):
                bounds.append(c)
                continue
        sp = en.find(" ", idx)
        bounds.append(len(en) if sp == -1 else sp)
    bounds.append(len(en))
    for k in range(1, len(bounds)):
        bounds[k] = max(bounds[k], bounds[k - 1])
    return [en[bounds[k]:bounds[k + 1]].strip() for k in range(n)]


def render_all(shots, final_name="H3实战_小脸_拖影_V2去拖影_武打力学_技术分享_中英双语.mp4", skip_tts=False, only=None):
    if not skip_tts:
        tts_all(shots)
    segments = []
    for i, sh in enumerate(shots):
        kind = sh["kind"]
        wav = str(OUT / ("narr_%02d.mp3" % i))
        ad = dur(wav) if os.path.exists(wav) else 0.0
        d_sec = max(sh.get("min_dur", 4.0), ad + 0.5)
        seg = str(OUT / ("seg_%02d.mp4" % i))
        if only is not None and i not in only:
            segments.append((seg, wav, d_sec, ad))
            continue
        base = str(OUT / ("base_%02d.png" % i))
        accent = sh.get("accent", CYAN)
        im, dr = base_canvas(sh["ch"], sh["title"], sh["title_en"], accent)

        if kind == "card":
            sh["build"](im, dr)
            im.save(base)
            cmd = ["ffmpeg", "-v", "error", "-loop", "1", "-i", base, "-i", wav,
                   "-t", "%.3f" % d_sec, "-r", str(FPS), "-vf", "scale=1920:1080,format=yuv420p",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", "-y", seg]
            run_ff(cmd)

        elif kind == "image":
            paste_contain(im, sh["media"], (100, 204, W - 100, 882))
            if sh.get("note"):
                draw_footer_note(dr, sh["note"], sh.get("note_en", ""), accent)
            im.save(base)
            cmd = ["ffmpeg", "-v", "error", "-loop", "1", "-i", base, "-i", wav,
                   "-t", "%.3f" % d_sec, "-r", str(FPS), "-vf", "scale=1920:1080,format=yuv420p",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", "-y", seg]
            run_ff(cmd)

        elif kind == "code":
            yend = code_panel(im, dr, sh["lines"], y=208, lh=sh.get("lh", 46), sz=sh.get("sz", 27))
            if sh.get("bullets"):
                draw_bullets(dr, sh["bullets"], x=110, y=yend + 24, maxw=W - 220, gap=16, sz=28, sz_en=20)
            if sh.get("note"):
                draw_footer_note(dr, sh["note"], sh.get("note_en", ""), accent)
            im.save(base)
            cmd = ["ffmpeg", "-v", "error", "-loop", "1", "-i", base, "-i", wav,
                   "-t", "%.3f" % d_sec, "-r", str(FPS), "-vf", "scale=1920:1080,format=yuv420p",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", "-y", seg]
            run_ff(cmd)

        elif kind == "spot":
            stages = sh["stages"]
            total_f = max(1, int(round(d_sec * FPS)))
            narr_f = max(1, int(round(min(ad, d_sec) * FPS))) if ad > 0 else total_f
            wts = [max(1, len(s["say"])) for s in stages]
            twt = float(sum(wts))
            wpos = _word_positions(sh["narr"], _load_words(i) or [])
            bnds, acc = [], 0
            if wpos:
                cp = 0
                for s in stages:
                    tt = _time_at_char(wpos, cp, None)
                    bnds.append(max(0, min(total_f, int(round(tt * FPS)))))
                    cp += len(s["say"])
            else:
                for w in wts:
                    acc += w
                    bnds.append(int(round(acc / twt * narr_f)))
            bnds[-1] = total_f
            for k in range(1, len(bnds)):
                bnds[k] = max(bnds[k], bnds[k - 1])
            prevf, parts = 0, []
            for k, s in enumerate(stages):
                nf = bnds[k] - prevf
                prevf = bnds[k]
                if nf <= 0:
                    continue
                im2, dr2 = base_canvas(sh["ch"], sh["title"], sh["title_en"], accent)
                draw_spot(im2, dr2, sh, s.get("focus"))
                if sh.get("note"):
                    draw_footer_note(dr2, sh["note"], sh.get("note_en", ""), accent)
                png = str(OUT / ("spot_%02d_%d.png" % (i, k)))
                im2.save(png)
                pk = str(OUT / ("spot_%02d_%d.mp4" % (i, k)))
                run_ff(["ffmpeg", "-v", "error", "-loop", "1", "-i", png, "-t", "%.4f" % (nf / FPS),
                        "-r", str(FPS), "-vf", "scale=1920:1080,format=yuv420p",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", "-y", pk])
                parts.append(pk)
            vcat = str(OUT / ("spot_%02d_cat.txt" % i))
            with open(vcat, "w", encoding="utf-8") as f:
                for p in parts:
                    f.write("file '%s'\n" % p.replace("\\", "/"))
            sil = str(OUT / ("spot_%02d_silent.mp4" % i))
            run_ff(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", vcat, "-c", "copy", "-y", sil])
            run_ff(["ffmpeg", "-v", "error", "-i", sil, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-t", "%.3f" % d_sec, "-y", seg])

        elif kind == "video":
            portrait = sh.get("portrait", False)
            if portrait:
                vx, vy, vw, vh = 128, 198, 384, 688
                if sh.get("bullets"):
                    draw_bullets(dr, sh["bullets"], x=572, y=236, maxw=W - 572 - 70, gap=26, sz=30, sz_en=20)
            else:
                vx, vy, vw, vh = 320, 200, 1280, 684
            dr.rounded_rectangle([vx - 6, vy - 6, vx + vw + 6, vy + vh + 6], radius=10, fill=(22, 32, 58), outline=accent, width=2)
            if sh.get("note"):
                draw_footer_note(dr, sh["note"], sh.get("note_en", ""), accent)
            im.save(base)
            vf = ("[1:v]scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=0x0b0f1e,setpts=PTS-STARTPTS[v];"
                  "[0:v][v]overlay=%d:%d:shortest=1,format=yuv420p[out]" % (vw, vh, vw, vh, vx, vy))
            cmd = ["ffmpeg", "-v", "error", "-loop", "1", "-i", base, "-stream_loop", "-1", "-i", sh["media"], "-i", wav,
                   "-t", "%.3f" % d_sec, "-r", str(FPS), "-filter_complex", vf, "-map", "[out]", "-map", "2:a:0",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", "-y", seg]
            run_ff(cmd)

        else:
            raise ValueError("unknown kind " + kind)

        segments.append((seg, wav, d_sec, ad))
        print("SEG %02d %-6s dur=%.2f narr=%.2f  %s" % (i, kind, d_sec, ad, sh["title"]), flush=True)

    lst = str(OUT / "concat.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for seg, _, _, _ in segments:
            f.write("file '%s'\n" % seg.replace("\\", "/"))
    joined = str(OUT / "joined.mp4")
    run_ff(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-y", joined])

    # ---- bilingual subtitles ----
    ass = str(OUT / "subs.ass")
    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             "Style: Default,Microsoft YaHei,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,2.2,1,2,70,70,10,1", "",
             "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    t0 = 0.0
    ncue = 0
    for i, (seg, wav, d_sec, ad) in enumerate(segments):
        sh = shots[i]
        segd = dur(seg) or d_sec   # real on-disk length: -shortest trims some kinds to narration length
        cn_cues = split_cn_cues(sh["narr"])
        weights = [max(1, len(c)) for c in cn_cues]
        en_cues = en_chunks(sh.get("narr_en", ""), weights)
        span = ad if ad > 0 else d_sec
        tot = float(sum(weights))
        # ---- cue start times: from edge-tts WordBoundary when available, else char-proportional ----
        wpos = _word_positions(sh["narr"], _load_words(i) or [])
        cpos, ptr, acc = [], 0, 0.0
        for cc in cn_cues:
            p = sh["narr"].find(cc, ptr)
            p = ptr if p < 0 else p
            cpos.append((p, acc))
            ptr = p + len(cc)
            acc += len(cc)
        starts = []
        for p, a in cpos:
            rel = _time_at_char(wpos, p, span * a / tot) if wpos else span * a / tot
            starts.append(max(0.0, min(rel, span - 0.2)))
        for k in range(1, len(starts)):
            starts[k] = max(starts[k], starts[k - 1] + 0.2)
        starts.append(span)
        for j, cc in enumerate(cn_cues):
            st = t0 + starts[j]
            en_ = t0 + starts[j + 1]
            ec = _ass_escape(en_cues[j]) if j < len(en_cues) else ""
            txt = _ass_escape(cc)
            if ec:
                txt += "\\N{\\fs25\\c&H00F0DCCD&\\b0}" + ec
            lines.append("Dialogue: 0,%s,%s,Default,,0,0,0,,%s" % (ts(st), ts(en_), txt))
            ncue += 1
        t0 += segd
    with open(ass, "w", encoding="utf-8-sig") as f:
        f.write("\n".join(lines))
    print("SUBS cues:", ncue)

    final = str(ROOT / final_name)
    run_ff(["ffmpeg", "-v", "error", "-i", joined,
            "-vf", "ass='%s'" % ass.replace("\\", "/").replace(":", "\\:"),
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-y", final], timeout=1800)
    print("FINAL", final, os.path.getsize(final), "DURATION", round(dur(final), 2))
    return final, segments
