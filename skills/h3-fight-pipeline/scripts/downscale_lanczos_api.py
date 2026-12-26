#!/usr/bin/env python3
"""downscale_lanczos_api.py — H3 小脸/细节修复第 2 步：生成「2MP 成片 → 逐帧 Lanczos 缩回主线」的 ComfyUI API。

对应 B explains everything 的 Downscale workflow，但按 ComfyUI 0.49 实际 /object_info 校正了接口：
  LoadVideo -> GetVideoComponents(images=0, audio=1)
    -> StartLoop(mode="List", list=images)          # 注意是 "List" 且端口名 list
    -> ResizeImageMaskNode(resize_type="scale dimensions", width, height,
                           crop="disabled", scale_method="lanczos")   # 用 set dimensions 精确落回主线
    -> EndLoop(accumulate=true, output_value=..., next_iteration_value=StartLoop.iter)  # iter 输出索引 4
    -> RebatchImages(batch_size=4096) -> CreateVideo(audio=GC.audio, fps) -> SaveVideo

纯 CPU 逐帧缩放，不加载任何模型。音频必须接回：视频里演示漏接 => 成片静音。
    python downscale_lanczos_api.py --input-video video/xxx_2mp_hires_00001_.mp4 \\
        --width 1344 --height 768 --fps 24 --prefix video/xxx_2mp_downscaled --out downscale.json
"""
import argparse
import json


def build(src_video, width, height, fps, prefix, batch=4096, node_ids=None):
    ids = node_ids or {"LV": "LV", "GC": "GC", "SL": "SL", "RS": "RS", "EL": "EL", "RB": "RB", "CV": "CV", "SV": "SV"}
    n = ids
    return {
        n["LV"]: {"class_type": "LoadVideo", "inputs": {"file": src_video}},
        n["GC"]: {"class_type": "GetVideoComponents", "inputs": {"video": [n["LV"], 0]}},
        n["SL"]: {"class_type": "StartLoop", "inputs": {"mode": "List", "cache_iterations": False, "list": [n["GC"], 0]}},
        n["RS"]: {"class_type": "ResizeImageMaskNode", "inputs": {
            "input": [n["SL"], 4], "resize_type": "scale dimensions", "width": width, "height": height,
            "crop": "disabled", "scale_method": "lanczos"}},
        n["EL"]: {"class_type": "EndLoop", "inputs": {
            "accumulate": True, "output_value": [n["RS"], 0], "next_iteration_value": [n["SL"], 0]}},
        n["RB"]: {"class_type": "RebatchImages", "inputs": {"images": [n["EL"], 0], "batch_size": batch}},
        n["CV"]: {"class_type": "CreateVideo", "inputs": {
            "images": [n["RB"], 0], "audio": [n["GC"], 1], "fps": fps,
            "bit_depth": "auto", "color_space": "sRGB", "chroma_subsampling": "auto", "codec": "none"}},
        n["SV"]: {"class_type": "SaveVideo", "inputs": {
            "video": [n["CV"], 0], "filename_prefix": prefix, "format": "auto", "codec": "auto"}},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-video", required=True, help="ComfyUI input 相对路径，如 video/xxx_2mp_hires_00001_.mp4")
    ap.add_argument("--width", type=int, required=True, help="主线目标宽（1344 横屏 / 768 竖屏）")
    ap.add_argument("--height", type=int, required=True, help="主线目标高（768 横屏 / 1376 竖屏）")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--batch", type=int, default=4096)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    api = build(a.input_video, a.width, a.height, a.fps, a.prefix, a.batch)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(api, f, ensure_ascii=False, indent=2)
    print(f"WROTE {a.out} nodes={len(api)} target={a.width}x{a.height} fps={a.fps} audio=wired")


if __name__ == "__main__":
    main()
