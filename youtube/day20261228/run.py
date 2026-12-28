# -*- coding: utf-8 -*-
from shots import SHOTS, E, HERE
from engine import render_all

E.ROOT = HERE

FINAL_NAME = "H3实战_全天复盘_串位_长片_小脸_上限_中英双语.mp4"

if __name__ == "__main__":
    # render_all 默认写到 engine.OUT（已在 shots.py 中覆写为 day20261228/tech_video）
    final, segs = render_all(SHOTS, final_name=FINAL_NAME)
    print("TOTAL SEC", round(sum(s[2] for s in segs), 1), "SHOTS", len(SHOTS))
