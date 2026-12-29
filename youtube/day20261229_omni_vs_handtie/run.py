# -*- coding: utf-8 -*-
from shots import SHOTS, HERE
from engine import render_all

FINAL_NAME = str(HERE / "EverWorld_Omni_vs_HandTie_双模型Ref2VA比对_中英双语.mp4")

if __name__ == "__main__":
    final, segs = render_all(SHOTS, final_name=FINAL_NAME)
    print("TOTAL SEC", round(sum(s[2] for s in segs), 1), "SHOTS", len(SHOTS))
