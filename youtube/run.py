# -*- coding: utf-8 -*-
from engine import render_all
from shots_v3 import SHOTS_V3

FINAL_NAME = "H3实战_三定法_小脸_拖影_武打_中英双语.mp4"

if __name__ == "__main__":
    final, segs = render_all(SHOTS_V3, final_name=FINAL_NAME)
    print("TOTAL SEC", round(sum(s[2] for s in segs), 1), "SHOTS", len(SHOTS_V3))
