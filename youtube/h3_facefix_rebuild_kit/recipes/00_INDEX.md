# H3 远景小脸修复 · 可复制配方索引

> 对应视频《远景脸糊了？别重跑整段》 / *Fix Melted Faces in AI Videos*
> 所有数值均来自实测或官方推荐区间；**先数脸高，再选路线**，不要一上来重跑整段。

## 决策卡

| 条件 | 处方 | 配方 |
|---|---|---|
| 脸高 ≥ 110px | 不用修，先查提示词与参考图 | — |
| 24–100px 且人脸集中 | Tela 官方 `--facefix` | [01_official_facefix.md](01_official_facefix.md) |
| 站位 / 构图必须逐帧锁定 | Tela 0.6.1 潜空间两阶段到 2K | [02_tela_latent_2stage.md](02_tela_latent_2stage.md) |
| 构图锁定 + 只求高频清晰 | SeedVR2-7B 事后超分（治纹理不治小脸） | [03_seedvr2_locked.md](03_seedvr2_locked.md) |
| 多人分散 + 锁广角 | 机位层给每人一次中近景（唯一治本） | [04_camera_stage.md](04_camera_stage.md) |
| ComfyUI 0.49 参考图不生效 | 展平键修复 | [05_comfyui_autogrow.md](05_comfyui_autogrow.md) |

## 显存分档（实测）

| 档位 | 配置 | 依据 |
|---|---|---|
| HQ / 锁构图 | Tela 0.6.1 `--latent-upscaler :6+2:size=1920x1088`，51–79 s / 23.76 GiB | 2K 优于 4K，零构图漂移 |
| Low VRAM | 机位层直接出中近景（65 s/张锚图），不做事后放大 | 避开 31.7 GiB 全幅 facefix 与 28 GiB + 21.5 GiB 双模型叠加 |

## 硬约束（先查官方再用）

- `--facefix` 官方推荐 `denoise 0.55–0.75`（示例 0.65）+ `--refmod` + `--spark on` + `:feather=12`；曾测自造 `0.45` 属违规，PSNR 高但五官未变实，不得当推荐值。
- Tela 0.6.1 `--latent-upscaler`（官方 §10b）：`:6+2` 需 `--steps` = 8；与 `--window-frames` / `--facefix` / `--upscaler` / `--denoise<1` 互斥。
- 剪枝版 6 步 `lcm` 与未剪枝版 8 步 `euler` 不可互换；切模前先 `POST /free`。
- 验收一律同帧 1:1 目视，不只看 PSNR / 拉普拉斯。

## 证据图

`../evidence/ev_facefix_1to1.png`、`../evidence/ev_clarity_1to1.png`、`../evidence/ev_lu3s_1to1.png`
