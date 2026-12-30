# 配方 01 · Tela 官方 `--facefix`（24–100px 集中人脸）

## 官方参数出处
Tela `docs/cli.md` 推荐：`denoise 0.55–0.75`（示例 **0.65**）+ `--refmod` 锁身份 + `--spark on` + `:feather=12`。
**不要自造 0.45**：低于官方区间，实测 PSNR 39.12 dB 很漂亮但五官几乎没变实，不得作为推荐值。

## 命令模板（按官方区间落值）
```bash
tela generate \
  --model <tela_h3_checkpoint> \
  --prompt @prompt.txt \
  --facefix "denoise=0.65:feather=12" \
  --refmod <ref_face.jpg> \
  --spark on \
  --input <start_frame.png> --output <out_dir>
```
> 具体 flag 拼写以你本机 `tela --help` 与 `docs/cli.md` 为准；此处仅锁定官方推荐的数值区间与组合。

## 失效边界（实测）
7 人分散婚礼场景中，`--facefix` 机制是「跨帧 mask 像素并集 bbox + padding 后按 `--size` 重绘」。人脸一分散，并集铺满全幅 → crop 退化成 `1920×1088` 全幅重绘，峰值 **31.7 GiB**，**23 分钟未落盘**。

- 人群集中时可收紧为固定矩形小带（如 `crop 1312×352`），保持局部性；
- 多人分散不要硬套全幅 facefix，转 [02](02_tela_latent_2stage.md) 或 [04](04_camera_stage.md)。

## 1:1 验收
`../evidence/ev_facefix_1to1.png`：BASE / REFACE 0.55 / OFFICIAL 0.65+spark 同坐标放大。
