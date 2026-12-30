# H3 远景小脸修复 · 交付包（2026-12-30）

> 对应视频：《H3 远景小脸糊了怎么修？4 条路线实测，别再重跑整段》 / *Fix Melted Far Faces in MiniMax H3 — 4 Methods Tested, 1 Real Fix*
> 面向没参与过的人：**先数脸高，再选路线**；不要一上来就重跑整段或堆分辨率。

## 零、一键下载（无需 git clone）

- **直接下载整包 zip**：[h3_facefix_workflow_kit_v4.zip](https://raw.githubusercontent.com/vbmars/h3/main/youtube/h3_facefix_rebuild_kit/h3_facefix_workflow_kit_v4.zip)
- **在线逐文件浏览**：[github.com/vbmars/h3/tree/main/youtube/h3_facefix_rebuild_kit](https://github.com/vbmars/h3/tree/main/youtube/h3_facefix_rebuild_kit)
- 解压后先看 `workflows/README.md` 与 `workflows/00_PREFLIGHT.md`，再按决策卡选对应脚本；`workflows/dsai_h3_tela_ref2va.json` 可直接导入 ComfyUI。

## 一、决策卡（按脸高与构图约束）

| 条件 | 处方 | 判定依据 |
|---|---|---|
| 脸高 ≥ 110px | 不用修脸，先查提示词与参考图 | 五官像素已够 |
| 24–100px 且人脸集中 | Tela 官方 `--facefix`：denoise **0.55–0.75**（示例 0.65）+ `--refmod` + `--spark on` + `:feather=12` | 局部小块高细节；分散多人会失去局部性 |
| 站位 / 构图必须逐帧锁定 | Tela 0.6.1 `--latent-upscaler minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors:6+2:size=1920x1088` | 51–79 s / 23.76 GiB；ROI 拉普拉斯 119.04 → 252.04（+112%）；2K 优于 4K |
| 多人分散 + 锁广角 | **事后修脸无解**，只能在机位编排中给每人一次中近景（脸宽 100px+） | 源像素上限，24–39px 极小脸无法重建大脸五官 |

## 二、四条路线实测矩阵（同一 7 人婚礼场景）

| 路线 | 做法 | 耗时 / 显存 | 结果 | 判定 |
|---|---|---|---|---|
| 1 | 全幅 `--facefix` | 31.7 GiB，23 分钟未落盘 | 7 人分散时跨帧 mask 并集铺满全幅，退化为 `1920×1088` 全幅重渲 | ❌ |
| 2 | 2MP 原生重渲（1888×1088 → Lanczos 缩回） | — | 30–50px 小脸仍不长五官；相机推轨与人物间距漂移，破坏首尾帧锚定 | ❌ |
| 3 | SeedVR2-7B 事后超分 | 285 s | 发丝/西装/花束/酒杯明显更锐、站位零漂移；但 1:1 里远处小脸三路同样软 | ❌ 治小脸 |
| 4 | Tela 0.6.1 `--latent-upscaler :6+2:size=1920x1088` | 51–79 s / 23.76 GiB | 后排小脸边缘明显更实、7 人身份/站位/桌椅零漂移、无第 8 人无傻笑；2K > 4K | ✅ 有边界 |
| 治本 | 机位层给中近景拿真实像素 | 65 s/张锚图 | 7/7 身份清晰、脸宽 100px+ 可验收 | ✅ 根本解 |

## 三、官方参数出处与硬约束

- **Tela `--facefix`**：`docs/cli.md` 官方推荐 `denoise 0.55–0.75`（示例 0.65）+ `--refmod` 锁身份 + `--spark on` + `:feather=12`。
  - 曾测 `denoise 0.45` 低于官方区间、属自造参，PSNR 39.12 dB 很漂亮但五官几乎没变实，**不得当推荐值**。
  - 机制是「跨帧 mask 像素并集 bbox + padding 后按 `--size` 重绘」，多人分散必然撑爆 crop；必须收紧成固定矩形小带（如 `crop 1312×352`）。
- **Tela 0.6.1 `--latent-upscaler`**（官方 §10b，0.5.24–0.5.26 引入）：
  - `:6+2` 要求 `--steps` = S1+S2 = 8；`--spark on --spark-warmup 0`；`--prompt` 必填（长文本用 `@file`）。
  - split 与 `--window-frames` / `--facefix` / `--upscaler` / `--denoise<1` 互斥，故只做 ≤73 帧单窗。
  - 最佳画质档 2K（`1920×1088`）；4K 能出但缩回同尺寸后锐度反低于 2K（2K vs 4K PSNR 24.02 dB）。
- **ComfyUI 0.49 Autogrow**：API 动态输入写展平键 `ref_images.ref_image_0` / `ref_images.ref_image_1`；嵌套 dict 静默判空、不报错。判据：10.5 s/步 = 参考被丢弃，14.4 s/步 = 参考生效。
- **剪枝 / 未剪枝调度不可混用**：EverWorld Omni 1.0 剪枝版 6 步 `lcm` + `Use Base schedule=off`；HandTie 未剪枝 8 步 `BasicScheduler(simple, 8, 1.0) + euler + BasicGuider`。切模前先 `POST /free`。

## 四、目录内容

| 文件 | 说明 |
|---|---|
| `h3_facefix_workflow_kit_v4.zip` | **一键下载整包**（含全部工作流脚本、配方、证据与封面） |
| `workflows/` | **可直接运行/导入的工作流**：`00_PREFLIGHT.md` 上机 gate、`dsai_h3_tela_ref2va.json` ComfyUI 工作流、`01`–`04` 四条路线脚本/token、`05_autogrow_api_payload.json` 展平键示例 |
| `thumbnail_v4_1280x720.jpg` | **v4 动效滑块版封面**（同帧 BEFORE｜AFTER，泛痛点大字） |
| `dsai_h3_tela_ref2va.json` | ComfyUI H3 Tela Ref2VA 工作流示例（根目录副本） |
| `thumbnail_H3_face_fix_v3_1280x720.jpg` | **v3 封面**：同镜同帧 BEFORE / AFTER（泛痛点大字，无 GiB 数字） |
| `hook_same_frame.png` | **v3 第一屏**：同帧 1:1 原片 vs Tela 0.6.1 潜空间两阶段 2K（滑块对比） |
| `thumbnail_H3_face_fix_1280x720.jpg` | v2 封面：12px 远景脸 ↔ 200px+ 近景脸 跨景别对比 |
| `hook_compare.png` | v2 跨景别 12px ↔ 200px+ 对比 |
| `recipes/00_INDEX.md` | **可复制配方索引**：决策卡 + HQ / Low VRAM 分档 + 官方参数出处 |
| `recipes/01_official_facefix.md` … `05_comfyui_autogrow.md` | 四条路线 + Autogrow 展平键的可复制命令与失效边界 |
| `evidence/ev_facefix_1to1.png` | 路线 1：BASE / REFACE 0.55 / OFFICIAL 0.65+spark 放大 1:1 |
| `evidence/ev_clarity_1to1.png` | 路线 2–3：A 基线 / B 2MP 原生 / C SeedVR2-7B 放大 1:1 |
| `evidence/ev_lu3s_1to1.png` | 路线 4：BASE / LATENT :6+2 → 2K 放大 1:1 |
| `evidence/{facefix_4way,clarity_abc,lu3s_faces,maxres_2k_vs_4k,dolly_faces}.jpg` | 原始证据条带 |

## 五、诚实边界

- 24–39px 极小脸：任何事后方法（facefix / latent 两阶段 / SeedVR2）只能让边缘更实，**无法恢复成大脸级五官**；这是源像素上限，不是参数问题。
- 动态场景：`--latent-upscaler :6+2` 在追逐中景与由近拉远 3 秒下稳定不崩、不闪不串不拖影，但「真·24–39px 极小脸 + 大幅运动」的组合未做穷尽验证。
- 验收四件套固定：同帧 1:1 目视 + 帧间差/首末差 + YuNet 脸高分布 + ROI 拉普拉斯/PSNR；结论写明边界，不外推。

## 六、关联笔记

- `notes/2026-12-28-社区口碑提示词与A路线最后一杯重做.md`
- `notes/2026-12-28-全天技术研究过程复盘-挫折教训与可复用做法.md`
- `notes/2026-12-28-2MP单点对照终判.md`
- `notes/2026-12-28-facefix小脸修复与latent-extend长片归因.md`
- `notes/2026-12-29-HandTie底模Ref2VA远景中景近景对照.md`
