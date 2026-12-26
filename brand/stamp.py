# -*- coding: utf-8 -*-
"""「云智慧」品牌徽记角标：W/z 云形定稿 + 白粗「云智慧」+ 灰色主题行。
用法:
    from stamp import logo_stamp, stamp
    stamp(im, x=80, y=27, h=34, name="云智慧", title=" · MiniMax H3 实战", title_en="  ·  MiniMax H3 in Practice")
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO_PNG = os.path.join(HERE, "yunzhihui_logo.png")
_CACHE = {}
F_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
F_EN = "C:/Windows/Fonts/segoeui.ttf"

WHITE = (241, 245, 249)
MUTED = (148, 163, 184)
EN_DIM = (120, 137, 165)


def logo_stamp(h=34, opacity=0.96):
    """透明底 W/z 云形徽记，按高度等比缩放并预乘 alpha（缓存）。"""
    key = (int(h), round(float(opacity), 3))
    if key not in _CACHE:
        im = Image.open(LOGO_PNG).convert("RGBA")
        w = max(1, int(round(im.width * h / im.height)))
        im = im.resize((w, int(h)), Image.LANCZOS)
        if opacity < 1:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * opacity)))
        _CACHE[key] = im
    return _CACHE[key]


def stamp(im, x=80, y=27, h=34, opacity=0.96, name="云智慧",
          title="", title_en="", name_font=F_BOLD, name_size=25,
          title_color=MUTED, name_color=WHITE, gap=10):
    """在 RGB/RGBA 画面左上角贴品牌角标；返回绘制后的 x 末端。"""
    lg = logo_stamp(h, opacity)
    if im.mode == "RGBA":
        im.alpha_composite(lg, (int(x), int(y)))
    else:
        im.paste(lg, (int(x), int(y)), lg)
    d = ImageDraw.Draw(im)
    fn = ImageFont.truetype(name_font, name_size)
    fb = ImageFont.truetype(F_BOLD, name_size)
    cx = int(x) + lg.width + gap
    ty = int(y) + max(0, (h - name_size) // 2) + 2
    if name:
        d.text((cx, ty), name, font=fn, fill=name_color)
        cx += int(round(d.textlength(name, font=fn)))
    if title:
        d.text((cx, ty), title, font=fb, fill=title_color)
        cx += int(round(d.textlength(title, font=fb)))
    if title_en:
        fe = ImageFont.truetype(F_EN, max(12, int(name_size * 0.76)))
        d.text((cx, ty + 6), title_en, font=fe, fill=EN_DIM)
        cx += int(round(d.textlength(title_en, font=fe)))
    return cx
