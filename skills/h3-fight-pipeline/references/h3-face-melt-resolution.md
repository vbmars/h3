# H3 小脸融化 / 画面发糊：原生高分辨率重渲染 + Lanczos 下采样

> 来源：B explains everything《MiniMax H3 Face Melt Solved - From Body Horror to Dream Come True in 2_31 Minutes》（14:14，2026-12-26 用户指定为「要测的那个不模糊工作流」）；2026-12-26 婚礼 7 人多人场景实战复盘补充了 RefPack 锁身份、~110px 小脸阈值与音频接线。
> 原视频：`C:/Users/Administrator/Videos/MiniMax H3 Face Melt Solved - From Body Horror to Dream Come True in 2_31 Minutes.mp4`。
> 本文件是 `h3-desmear.md` 的**并列处方**，处理的是不同病因，不要混用。

## 0. 一句话结论

**H3 的 face melt / 小脸糊 / 皮肤油腻伪影，正解不是事后 upscale、也不是 desmear 节点，而是「原生高分辨率重渲染 + 逐帧 Lanczos 下采样」**：把问题镜头的原生生成分辨率拉到 1–2 MP、关掉 Turbo/LoRA，再把高分辨率成片逐帧 Lanczos 缩回目标分辨率；只对出问题的镜头局部重渲，不要整片拉高。

**定位（2026-12-26 复核后钉死）**：可作为「**多人/小脸细节修复**」的可靠方案，但**不是 H3 全部「糊」问题的通解**：
- ✅ 治：小脸五官软、手指/边缘糊、低分辨率 Face Melt（原生 1→2 MP，关 Turbo/LoRA，Lanczos 缩回）。
- ❌ 不治：时间维拖影/双影（走 `h3-desmear.md`）；多人长片身份串位（走首帧 I2V 或拆 ≤3–4 人分镜，RefPack 只保证参考与首帧）。
- 必须配 1:1 脸部 crop 验收，不能用缩小播放的观感代替。
- **站位/构图必须逐帧锁定的镜头（如多人分散站位、首尾帧接力穿行），优先「事后视频超分 + Lanczos 缩回」而不是 2MP 原生重渲（2026-12-28 T-03 实测）**：SeedVR2-7B 事后超分与 1MP 基线逐帧构图/站位/人物间距完全对齐，细节明显更锐；2MP 原生重渲虽略锐，但改变原生分辨率与首帧 resize 会带来可见构图与人物间距漂移，破坏锚点衔接。详见 `notes/2026-12-28-婚礼7人穿行清晰度T03三路实测.md`。

## 1. 先分清两种「不清晰」

| 症状 | 病因 | 正解 | 反例（无效） |
|---|---|---|---|
| **Face Melt**：小脸/多人脸五官融化、眼睛嘴部扭曲、皮肤油腻，静止段也糊；放大看细节发虚 | 原生生成分辨率太低（0.1–0.45 MP）+ Turbo/LoRA 牺牲细节；H3 对小尺度细节建模弱 | **原生提分辨率（1→2 MP）+ 关 Turbo/LoRA + 高分辨率渲染后 Lanczos 下采样**（本文件） | 事后 upscaler 从糊图「重invent」五官，耗时且更不可控；加 SHARPNESS 文本治不了脸融 |
| **快速运动拖影 / 双影**：静止清晰，只有出拳/抬腿/转身边缘半透明拖尾、双影 | 3D VAE 时间维 4× 压缩 + 配置跑偏（`Cinematic`/手持/稀疏注意力/步数过低） | L0 基线 + 动作速度安全区 + 正向 SHARPNESS；真需要修复走 V2 Desmear 串联（`h3-desmear.md`） | 单纯提分辨率对时间维拖影无效（婚礼 2MP 试错已证） |

**两者可叠加，不可互替**：先按 `h3-desmear.md` 排除时间维拖影，再按本文件处理小脸/细节糊；若一个镜头同时有双影和脸融，先解决时间维拖影，再做高分辨率重渲。

## 2. 原视频的对照实验（可直接复现）

基础：普通 Ref2VA 工作流，单张参考图（10 人唱诗班，画面里脸很小），2.0s，16:9，1408×768（官方 768p 档），无特殊节点。

| 版本 | 原生分辨率 | LoRA | 目视结果 |
|---|---|---|---|
| A | **0.45 MP**（约 896×512，aspect 16:9） | 开启 Turbo LoRA | 严重 face melt，脸与原图完全不像，五官变形、有明显糊感 |
| B | **1.0 MP**（1280×720 附近） | **关闭 Turbo LoRA** | 明显改善，轮廓接近原图，但仍有个别眼部/嘴部伪影、轻微油光 |
| C | **2.0 MP**（约 1888×1088） | 关闭 | 细节最多，但极高倍放大下仍有 H3 固有小伪影；**关键在下一步下采样** |
| D = C 后处理 | 2.0 MP 原生渲染 → 逐帧 **Lanczos 0.50×** 缩回 1.0 MP | 同上 | 伪影大幅减少，清晰度高于直接 1 MP 渲染；只剩轻微油光与 H3 残留 |

**控制变量要点**：视频里把「提分辨率」和「关 Turbo LoRA」同时做了，归因是两者共同作用，不是纯分辨率。原话：*"just need to increase your resolution and not use any Loras"*。

## 3. 为什么是「高分辨率渲染 + 下采样」而不是「低分辨率 + 放大」

- 事后放大要从模糊像素里猜回五官，人脸一致性跨镜头不可控，还会引入锐化/油漆感；长片里几百个镜头没法靠猜。
- 原生 2 MP 渲染让 H3 在 latent 里对五官、手指、边缘给出更多 token，小尺度伪影被推到更高频；随后 Lanczos 0.5× 下采样相当于对伪影做高质量抗锯齿平均，保留结构细节、抹掉高频毛刺。
- **只对问题镜头局部重渲**：整片 1 MP、个别小脸/多人镜头切 2 MP 重渲再缩回 1 MP，成本只增加问题镜头那一段；作者已把「每镜头一个开关」做进自己的长片工作流。

## 4. 下采样工作流（ComfyUI 节点与参数）

原视频 10:00–12:47 的「Downscale workflow」全链路，无需任何模型加载：

```
LoadVideo (2MP 成片, 关闭声音)
  └─ Get Video Components ── images (list) ──┐
                                              ▼
                                     Start Loop (mode = list)
                                       ├─ iteration_index ──→ End Loop.next_iteration_value
                                       └─ list_item ──→ Resize Image/Mask.input
                                                          ├─ upscale_by = 0.50   (scale by multiplier)
                                                          └─ lanczos_method = lanczos
                                                          └─ result ──→ End Loop.output_value
                                                                          └─ outputs (list)
                                                                             └─ Rebatch Images (batch_size = 4096)
                                                                                └─ Create Video (fps = 24, format = sRGB)
                                                                                   └─ Save Video (video/H264, audio=auto)
```

- `Start Loop` 的 `mode` 必须改成 `list`；`iteration_index` 接 `End Loop.next_iteration_value`，**不要接 `output_value`**（视频里演示过接错导致空输出）。
- `Resize Image/Mask` 选 `scale by multiplier`、`multiplier = 0.50`、`lanczos_method = lanczos`。
- 纯 CPU 逐帧缩放，2s 短片约 30s，不需要再次跑模型。
- 若服务器 ComfyUI 0.49 的节点类型名与上述不同，以 `/object_info` 实际返回为准（如 `LoopStart` / `LoopEnd`、`ImageScaleBy`、`GetVideoComponents`、`RebatchImages`、`CreateVideo`），不要凭视频界面硬写 API type。

## 5. 落到我们格斗管线的执行处方

当前 G 版 L0 基线：`768×1376 ≈ 1.06 MP`、24fps、euler 10 步、CFG 1.0、seed 42、`--shift 12/3`、`dense` + `cuda_graph`、fp16 编码 + int8_convrot 解码、refmod×2、3 个格斗 LoRA。

1. **φ = 1.06 MP 已经在视频的「1 MP 明显改善」档**，所以我们的格斗片不像 0.45 MP 那样脸全融；但 3 个格斗 LoRA 与视频「关掉 LoRA」相反，是待验证的清晰度变量。
2. **Face Melt 发作镜头（双人近景、快速转身、侧脸、多人）做局部高分辨率重渲**：按 1.0→2.0 MP 放大边长约 ×1.414，竖屏为 `1088×1946` 左右（需满足 H3 的 32 倍数网格，取 `1088×1952` ≈ 2.12 MP）；保持其余 L0 参数不变，**一次只改分辨率**。
3. **A/B 对照顺序**（每次只动一个变量，避免像视频那样分辨率与 LoRA 同时改导致归因不清）：
   - A：原 768×1376 + 3 格斗 LoRA（已有成片作基线）
   - B：1088×1952 + 3 格斗 LoRA（纯分辨率变量）
   - C：1088×1952 + 减/关 LoRA（LoRA 变量，若动作风格可接受才采用）
4. **B/C 成片逐帧 Lanczos 缩回 768×1376**（multiplier = 768/1088 ≈ 0.7059，或直接按目标尺寸 `set_size` Lanczos），与 A 同分辨率同码率抽帧对比脸、手、腿轮廓。
5. **验收**：按 `assets/scorecard.md` 逐帧看五官、手指、快速运动边缘；同时跑 `h3-desmear.md` §5 判分卡。任一帧出现双影/长拖尾仍判失败，转 V2 Desmear。

## 6. 不要重复的历史错误

- **婚礼 2MP 试错之所以无效**：那次是「已有糊片/纯 T2V + 4 步 + `Cinematic` + 手持」下把分辨率拉到 1888×1088，属于配置跑偏 + 时间维拖影，不是本文件的「原生 2 MP 无诱导词 10 步渲染 + Lanczos 下采样」。别拿那次结果否定本方法，也别拿本方法去否定 `h3-desmear.md`。
- **不要把 `SHARPNESS` 当去脸融**：正向反拖影槽位只压时间维拖尾，治不了低分辨率造成的五官融化。
- **不要事后 upscale 修脸融**：与本方法方向相反，耗时且一致性差。

## 7. 多人场景叠加规则（2026-12-26 婚礼 7 人实战补充）

1. **像素阈值经验**：单张脸在成片里缩到约 **110 px 以下**时，H3 分到的 token 不足，五官开始融化。选分辨率时按「最远那排人的脸 ≥110 px」反推，不是只看总 MP。
2. **首帧真锚 + 逐人座位表是前置条件，不是清晰度方案（2026-12-28 主因修正）**：多人先写「逐人座位表」——`<Character N>` 各自唯一发型、唯一服装主色、屏幕左→右固定站位与房间锚句，禁止把 3–N 号合并成一句 "are their friends and family"（语义塌缩是历史串位的主因之一）；再把全员同框合照**真正接进视频段首帧输入**（`LoadImage → DsaiH3TelaSampler.首帧` / I2V / FL2VA），核对每张脸都对才放行。RefPack / Tela RefMod 只是**冗余身份保险**，不能替代首帧真锚（早期「先用 H3 Image 锁首帧、核对完丢掉，视频段仍纯 T2V + RefPack」正是 7 人婚礼缺 2 人 + 2 套服装重复的来源）。身份方案与原生高分辨率方案**叠加**，不能互替。
3. **下采样必须接回音频**：原视频的下采样演示 `Get Video Components.audio` 未接，正式片要把 `audio` 接回 `Create Video.audio`，否则成片静音。
4. **尺寸对齐与 0.49 API 精确写法**：视频用 1888×1088 (2 MP) → Lanczos 0.5× → 944×544 (1 MP)。若主线是 `1344×768`（1.03 MP），不能简单乘 0.5，改用 `ResizeImageMaskNode` 的 `resize_type="scale dimensions"`、`width=1344, height=768, crop="disabled", scale_method="lanczos"` 精确落回主线。ComfyUI 0.49 实测 API 端口：`StartLoop.inputs = {"mode":"List","cache_iterations":false,"list":["GC",0]}`（**是 `"List"` 大写、端口名 `list`，不是 `initial_iteration_value`**）；`StartLoop` 输出的 `list_item` 是索引 **4**；`EndLoop.inputs = {"accumulate":true,"output_value":["RS",0],"next_iteration_value":["SL",0]}`（**accumulate 必须 true 才会累积全部帧**）；`GetVideoComponents` 输出 `images=0, audio=1`。可复用 `research/facemelt/wedding_2mp_downscale_api.json`。
5. **不要把「提示词层压制拖影」当成 Face Melt 已解决**：婚礼最终清晰版 = 去 `Cinematic` + `locked-off` + 10 步 + 正向 SHARPNESS + 1.03 MP 原生 + RefPack，属「拖影压进安全区 + 1 MP 档避脸融」；**「2 MP 无 LoRA 重渲 → Lanczos 缩回主线」已在 2026-12-26 实测**（1888×1088 原生 73 帧 → Lanczos 缩回，详见第 8 节），但结论是「有改善、有边界」，不是万灵药。若换更远/更多人镜头，仍须按第 5 节做局部 2 MP A/B。

## 8. 多人实测结论与可靠性边界（2026-12-26 复核；2026-12-28 身份归因修正）

**已实测（7 人婚礼追逐，同一正确 L0 基线 + 同一提示词 + seed42）**：
- 2MP 原生（1888×1088）vs 1MP（1344×768）：`t=0.5/1.5/2.5s` 三行对照中，1MP 基线袖口与伸手处有半透明叠加/糊条，2MP 原生与 Lanczos 0.5 降回版**手指、袖口、7 张脸边缘都更干净**；该低冲突段 6 帧判分卡通过（仅小脸/手指/袖口细节项，**不含拖影项**）。
- 结论：**「原生提分辨率 + 关 Turbo/LoRA + 问题镜头局部 2MP 重渲 + Lanczos 缩回」作为多人小脸/细节软方案成立，可以写进 skill 作为默认处方**。
- 但收益幅度有限：我们的格斗竖屏 768×1376 基线已在 1MP 档，不是 0.1–0.45 MP 的 Face Melt 区；另一次独立 A/B（只改 1344×768→1888×1088）显示小脸/手指略改善、**手臂拉丝完全未变**，因此 2MP **不能替 V2 Desmear**。

**硬边界（写进 skill 前必须一起带上的免责/限制）**：
1. **不治时间维拖影**：2MP 提升清晰度，但快动作双影/拉丝仍在（`h3-desmear.md` 的 V2 Desmear 才治）。
2. **不治多人身份串位，但「7 人注入竞争」是已被修正的旧归因**：2026-12-26 婚礼 7 人「首帧 7/7 全对、视频段缺 2 人 + 2 套服装重复」的**真正主因是提示词语义塌缩（`<Character 3..7> are their friends and family`，五人无个体锚）+ 首帧从未接进视频段（纯 T2V + 7 槽 RefPack 重新起画）**，不是分辨率不足，也不是 RefPack 槽位竞争。2026-12-28 三组单变量实测（同一 L0 基线 1344×768 / 73 帧 / euler 10 步 / seed42 / 逐人座位表，t=0.5/1.5/2.5s 1:1 脸部 crop）：

   | 组 | 首帧真锚 | 7 人 Tela RefMod | 身份 7/7 | 构图/房间/服装与首帧一致 | 耗时 |
   |---|---|---|---|---|---|
   | A 纯 T2V + 7 RefMod | ✗ | ✓ | ✓（不缺人不串脸） | ✗ 餐桌酒杯出现、粉衣款式漂移 | 120s |
   | B2 首帧锚 + 零 RefMod | ✓ | ✗ | ✓ | ✓ | 80s |
   | **B 首帧锚 + 7 RefMod（推荐）** | ✓ | ✓ | ✓ | ✓ 最佳 | 140s |

   **结论**：补上逐人座位表后，RefMod / RefPack 不再是必要条件；**首帧真锚才负责锁住房间、站位、服装细节的连续性**，7 个 RefMod 是零副作用冗余保险（`tela refmod --ref <单人定妆照>:max --concept identity --retention 1.0`，~1s/人，`refmod列表` 逗号分隔、`copies=1` 起步，`DsaiH3TelaSampler` 单节点可同时吃 `首帧` + `refmod列表`；注意官方 V2 API 首帧模式与 reference 模式互斥，而本地 ComfyUI `DsaiH3TelaSampler` 不受此限，可同时吃首帧与 RefMods）。**仍成立的边界**：首帧未接入 / 座位表无个体锚 / 同屏 >8 人（RefMods 8 槽上限）时仍会串位或漂移，此时拆成同屏 ≤3–4 人短分镜；作者 RefPack README 亦自述不保证逐 seed 身份。详见 `notes/2026-12-28-婚礼7人首帧锚RefMod实测.md`。
3. **仅对「问题镜头局部重渲」**：整片拉高成本与不稳定性高；主片保持 1MP，仅小脸/多人镜头 2MP 重渲再缩回，并精确对齐主线尺寸（`set_size` Lanczos，不要写死 0.5× 造成尺寸不匹配）。
4. **下采样必须接回音频**：作者演示链路 `Get Video Components.audio` 悬空，照抄会静音；正式片要 `audio → Create Video.audio`。
5. **验收必须 1:1 脸部 crop**：不能用播放器缩小后的观感；连续 ≥6 帧 1:1/2× 放大看眼、牙、手指，出现融/双影仍判失败。
6. **110 px 不是绝对悬崖**：实测格斗竖屏 768×1376 双人全身上半身，脸宽仅 ~65–75 px（低于 110 px）仍不融——因为只有 2 张脸、相对画面占比高（脸宽约占画面 9%，7 人婚礼每脸约 4%），且未开 Turbo LoRA；阈值应按「脸占画面比例 + 同屏人脸数 + LoRA + 动作幅度」综合判断。

## 9. 完整执行步骤（端到端 SOP，2026-12-26 实测闭环固化）

> 目标：**对出现小脸/五官软/手指糊的镜头做局部修复**。全程只改一个变量、每步都有机械判据。
> 配套脚本：`scripts/hires_face_api.py`（F2 派生 2MP）、`scripts/downscale_lanczos_api.py`（F4 缩回）。
> 实测参考产物：`research/facemelt/`（`wedding_chase_2mp_hires_api.json`、`wedding_2mp_downscale_api.json`、`run_2mp_25505.sh`、`run_desmear_bundle.sh`）。

### F0 · 先判定病因（不是 Face Melt 就别走这条）

| 检查 | 判据 | 结论 |
|---|---|---|
| 冻结在静止/慢速帧逐帧看 | 静止也糊、眼/嘴/牙融成一团、皮肤油腻 → **Face Melt** | 走本文件 |
| 只有快速运动边缘 | 出拳/抬腿/转身才有半透明拖尾、双影，静止帧干净 → **时间维拖影** | 走 `h3-desmear.md`，本条无效 |
| 核对 L0 基线 | handtie 基底、**无 Turbo LoRA**、euler 10 步、CFG 1.0、seed42、**空 negative**、prompt 内无 `Cinematic / motion blur / handheld / natural motion blur`、正向有 `SHARPNESS` 槽位 | 任何一条不符先修基线，再谈提分辨率 |

同时先算「脸宽 ≥110 px？同屏几张脸？脸占画面比例？」——只在人多/脸小/脸占比低的镜头才值得进入 F1。

### F1 · 选镜头、定目标分辨率

1. **只重渲问题镜头**（通常 2–4s / 73 帧一段），主线仍 1 MP；整片拉 2 MP 成本高、不稳定。
2. 目标 2 MP 档，**必须 32 倍数**：
   - 横屏 16:9：`1888×1088`（2.05 MP）
   - 竖屏 9:16：`1088×1952`（2.12 MP）
   - 主线对照：横屏 `1344×768`、竖屏 `768×1376`。
3. **变量顺序**：第一轮只改分辨率（A=1MP 基线 / B=2MP）；若 B 仍不够、且怀疑 LoRA，再开第二轮单变量 C=2MP+减/关 LoRA。**不要学和视频里同时提分辨率又关 LoRA，否则归因不清。**

### F2 · 从锁定基线派生 2MP API（不要手搭画布）

```bash
SK=~/.workbuddy/skills/h3-fight-pipeline/scripts
python $SK/hires_face_api.py <baseline_api.json> \
  --width 1888 --height 1088 \
  --prefix video/<name>_2mp_hires \
  --object-info /tmp/oi.json \
  --out <name>_2mp_hires_api.json
```

脚本硬校验并打印**字面 diff**，应恰好只有三行：`width`、`height`、`filename_prefix`；其余（节点数、模型、10 步、seed、prompt、negative、RefPack、LoRA）一字未改；`OBJECT_INFO_CHECK bad=[]` 才许提交。分辨率非 32 倍数、MP 比不在 [1.15, 2.7] 会直接拒绝。

### F3 · 单次 SSH 批处理提交（按 `pipeline-sop.md` 纪律）

一次性把「探测 → 写 API → 提交 → 轮询 → 抽帧回传」打包成**一条** bash 脚本走 `ssh ... 'bash -s' < bundle.sh`（LF 换行、勿 CRLF）。要点：

- 提交体必须包一层：`{"prompt": api}`，不是直接 POST `api`（否则 `No prompt provided`）。
- 提交前 `/free {"unload_models":true,"free_memory":true}` 清旧缓存显存（实测卡上 26GB 常是挂了几天的旧缓存，不是任务）。
- 提交前看 `/queue` 确认无残留任务；提交后每 10s 轮询 `history/<prompt_id>`，最多 9 分钟；以「history 出现 outputs」或「文件可 ffprobe」为完成判据。
- 延时基线：73 帧 / 2MP / 10 步 / 双 VAEDecode（视频+音频）在 32GB vGPU 上约 6–8 分钟。
- 输出落 `--output-directory` 对应目录，路径用 `ls -t .../video` 取最新，别写死文件名（ComfyUI 会追加 `_00001_`）。

### F4 · 逐帧 Lanczos 缩回主线（纯 CPU，~30s）

```bash
python $SK/downscale_lanczos_api.py \
  --input-video video/<name>_2mp_hires_00001_.mp4 \
  --width 1344 --height 768 --fps 24 \
  --prefix video/<name>_2mp_downscaled \
  --out <name>_downscale_api.json
```

生成 8 节点图，仍是同一个 `{"prompt": api}` 提交。**已实测的 0.49 接口细节（错一个就静音/空输出）**：

- `StartLoop.mode="List"`（大写 L）、入参端口名 `list`（不是 `initial_iteration_value`）；`StartLoop` 的 `list_item` 输出索引是 **4**。
- `EndLoop.accumulate=true`（否则只回一帧）、`next_iteration_value` 接 `StartLoop.iter`（输出索引 0）。
- `ResizeImageMaskNode`：`resize_type="scale dimensions"`、`width/height`=主线目标尺寸、`crop="disabled"`、`scale_method="lanczos"`（**用目标尺寸精确落回主线，不要写死 0.5×**，否则 1344×768 主线会错位）。
- `CreateVideo.audio` 必须接 `GetVideoComponents.audio`（视频演示漏接 → 成片静音）。
- **ComfyUI 0.49 降级路径（实测）**：`LoadVideo.file` 为 COMBO 下拉，只认 `<ComfyUI>/input/` 下的裸文件名（绝对路径与 `video/xxx.mp4` 均报 `Invalid video file`）；`StartLoop.mode` / `ResizeImageMaskNode.resize_type` 已改为 `COMFY_DYNAMICCOMBO_V3` 动态端口，旧 8 节点 API 报 `required_input_missing`。下采样本质是逐帧 Lanczos + 音轨保留，可直接用 `ffmpeg -nostdin -y -i <2mp.mp4> -vf "scale=<W>:<H>:flags=lanczos" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart <out.mp4>` 等效完成（纯 CPU、数十秒、音轨不丢）。经 `ssh ... 'bash -s'` 从 stdin 喂脚本时，ffmpeg 必须带 `-nostdin` 以免吞掉后续命令。

### F5 · 三版同帧对照验收（唯一 oracle，必须 1:1 crop）

三版并列：**A = 1MP 基线 / B = 2MP 直出 / C = 2MP + Lanczos 缩回**。在问题时刻（±0.5s）取同帧，裁脸/手/袖口区域 1:1 或 2× Lanczos 放大（**只放大不加锐化**）拼一行对比：

| 指标 | 通过判据 | 实测结论（婚礼 7 人 / t=0.5,1.5,2.5s） |
|---|---|---|
| 小脸五官 | 眼、牙、嘴角边缘可辨，无融、无移位 | A 偏软 → B/C 边缘更利落；幅度「改善」非质变（A 已在 1 MP 档） |
| 手指 / 袖口 | 指节分离感改善 | A 袖口半透明糊条 → B/C 干净，**改善最明显的一项** |
| 时间维拖影 | 快动作边缘无拉丝/双影 | ❌ 三版仍有：**2 MP 不治拖影 → 转 V2 Desmear** |
| 音轨 | 输出有音轨且非静音 | 必查（曾漏接） |
| 身份 | 人数不缺、服装不串、与首帧座位一致 | 2026-12-26 旧路径 ❌（首帧未接视频段 + 提示词塌缩）；2026-12-28 修正后 ✅ 首帧真锚 + 逐人座位表（±7 人 RefMod）7/7 全过；分辨率本身无解，按 §8 硬边界 2 处置 |
| 尺寸/帧数 | 与主线一致、ffprobe 可读 | C 应为 `1344×768`、73 帧、24fps |

判分结论写成表记入当日日志；**没有 1:1 crop 就不许写「已解决」**。

### F6 · 结果处置分支

| 验收暴露 | 处置 |
|---|---|
| 小脸/手指改善但仍有拖影 | 保留 2 MP 重渲，另做 V2 Desmear（`h3-desmear.md` §6、`run_desmear_bundle.sh`），或收紧动作压进安全区 |
| 脸仍融 + 怀疑 LoRA | 第二轮单变量：同 2MP 下减/关 LoRA 重渲再对比（对应 C 版） |
| 脸仍融且无 LoRA 因素 | 升档已到顶，则拆镜头（减少同屏人脸数、拉近景让脸占比 ≥110 px） |
| 缺人/串脸/服装漂移 | ① 先补逐人座位表（唯一发型/服装主色/站位 + 房间锚句，消除语义塌缩）→ ② 把合照**真接进**视频段首帧（FL2VA/I2V，不是只当核对图）→ ③ 叠 7 人 Tela RefMod 冗余保险 → ④ 同屏 >8 人或仍失败才拆 ≤3–4 人短分镜 |
| 站位/构图/人物间距必须逐帧不变，但画面整体偏软 | 不要走 2MP 原生重渲（会漂移）；走 SeedVR2-7B 事后视频超分再 Lanczos 缩回主线（`resolution=1088`、7B fp8、`blocks_to_swap=12`、VAE `decode_tiled=true`、`batch_size=5`、`temporal_overlap=2`，73 帧约 285s；`resolution=1536` 在 32GB 卡 OOM） |
| 分辨率对但静音 | 检查 F4 的 `CreateVideo.audio` 是否接 `GetVideoComponents.audio` |

### F7 · 成本与纪律

- 算力账：73 帧 2MP ≈ 2× latent token，耗时约为 1MP 的 1.6–2 倍；只对问题镜头重渲，单段即可。
- 只改一个变量、每个提交都留 `*_api.json` 与判分图，命名带分辨率后缀作证。
- 服务器操作一律单次 SSH 批处理；长任务后台跑 + 单次轮询；不要 `sleep` 长轮询或拆成多轮 SSH。

