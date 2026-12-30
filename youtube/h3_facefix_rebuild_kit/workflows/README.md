# 工作流目录 · 解压即可用

所有数值均来自实测或官方推荐区间；**先数脸高，再选路线**，不要一上来重跑整段或堆分辨率。

| 文件 | 用途 | 何时用 |
|---|---|---|
| `00_PREFLIGHT.md` | 上机前机械 gate（官方推荐值 / 模式互斥 / 显存 / 验收） | 每次提交前先过一遍 |
| `dsai_h3_tela_ref2va.json` | ComfyUI H3 Tela Ref2VA 工作流，可直接导入 ComfyUI | ComfyUI 参考图换脸 / 身份迁移 |
| `05_autogrow_api_payload.json` | ComfyUI 0.49 Autogrow 展平键最小连线示例 | 参考图静默丢失（10.5s/步）时对照修复 |
| `01_facefix_official.sh` | Tela 官方 `--facefix`（denoise 0.55–0.75） | 脸高 24–100px 且**人脸集中** |
| `02_latent_2stage.sh` | Tela 0.6.1 `:6+2:size=1920x1088` 潜空间两阶段到 2K | 站位/构图必须逐帧锁定 |
| `03_seedvr2_locked.sh` | SeedVR2-7B 事后超分入口与判定 | 只求发丝/西装/花束质感更锐 |
| `04_camera_stage_tokens.txt` | 机位层三档景别 token 与互斥表 | 多人分散 + 锁广角（唯一治本） |

## 快速开始

```bash
# 1) 先过 gate
cat 00_PREFLIGHT.md

# 2) 按决策卡选路线，填好路径后执行（脚本自带官方参数区间与互斥校验）
bash 02_latent_2stage.sh        # 锁构图示例

# 3) 验收四件套：同帧 1:1 目视 + 帧间差/首末差 + YuNet 脸高分布 + ROI 拉普拉斯/PSNR
```

## 官方参数出处速查
- Tela `--facefix`：`docs/cli.md` 推荐 `denoise 0.55–0.75`（示例 0.65）+ `--refmod` + `--spark on` + `:feather=12`。
- Tela 0.6.1 `--latent-upscaler`：官方 §10b；`:6+2` 需 `--steps=8`，`--spark on --spark-warmup 0`，与 `--window-frames` / `--facefix` / `--upscaler` / `--denoise<1` 互斥。
- ComfyUI 0.49 Autogrow：动态输入写展平键 `ref_images.ref_image_0` / `ref_images.ref_image_1`，嵌套 dict 静默忽略。
- 剪枝版 6 步 `lcm` 与未剪枝版 8 步 `euler` 不可互换；切模前先 `POST /free`。

## 诚实边界
24–39px 极小脸：任何事后方法只能让边缘更实，无法恢复成大脸级五官。这是源像素上限，不是参数问题。
