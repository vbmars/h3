# 2026-12-28 Tela `--facefix` 小脸修复 + `--extend` 长片桌椅异常归因

## 背景

《最后一杯》15 秒故事（5 段首尾帧锚图接力）完成后用户反馈两点：① 远处小脸仍明显；② 约 10 秒处椅子飞走、桌子自动出现多次、段间连接不如之前穿行 v2。用户明确允许停掉 ComfyUI 试官方 facefix，并追问是否没用 latent extend。

## 一、停服与显存

- 用户授权后 kill ComfyUI 主进程（`python3 main.py --listen 0.0.0.0 --disable-pinned-memory`，PID 6799），显存从 31.98/32 GiB 降至 460 MiB，`tela doctor` 显示 RTX 4080 SUPER 31.3 GiB 空闲、7 checkpoints 可见。之前 Tela 原生超分 OOM 的根因就是 ComfyUI 常驻占满显存且 `/free` 报 500。

## 二、官方 `--facefix` 实测（小脸）

### Mask 生成（YuNet，不依赖 ComfyUI 节点）

- 权重：`/root/ComfyUI/custom_nodes/ComfyUI-PlagueKind-Nodes/ComfyUI-H3-Video-Upsampler/models/face_detection_yunet_2023mar.onnx`
- `cv2.FaceDetectorYN.create(onnx, "", (1344,768), 0.60, 0.3, 5000)`，逐帧检测（阈值 0.60 滤掉 0.31 的误检重复框），白椭圆覆盖人脸并外扩到 `1.8×宽 / 2.1×高`（含发际、下巴、脖子上缘），黑底，FFV1 中间 → libx264 `-crf 0 -pix_fmt yuv444p` MP4；CLI 侧加 `:feather=8`。
- s1 73 帧全检出（0 低检出帧），原始脸高 min/med/max = 27 / 48 / 105 px，典型小脸场景。

### 参数单变量扫描与底盘选择

| 组 | checkpoint / 采样 | denoise | 表情保持 | PSNR | 耗时 |
|---|---|---|---|---|---|
| A 基线 | 原片 | — | 克制 | — | — |
| R2VA .65 | `minimax_h3_ref2va_pruned_int8_convrot` 默认 6 步 | 0.65 | ❌ 最小脸/低头脸脑补出笑 | 36.77 dB | 45s |
| R2VA .55 | 同上 | 0.55 | ❌ 仍有笑意 | 37.80 dB | 33s |
| R2VA .45 | 同上 | 0.45 | 部分恢复，最小脸仍微微笑 | 38.64 dB | 34s |
| R2VA .45 + 7 RefMod | 同上 + 7 个 wedding_ch* | 0.45 | ❌ RefMod 不压表情，仅多耗 15s | 38.57 dB | 50s |
| **HandTie .45（胜出）** | `handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed` + euler 10 / cfg1.0 / shift12/3 | **0.45** | ✅ 27×34 最小脸、低头侧脸全保持克制；五官/眼睫/唇线更实，肤色接近原片 | **39.12 dB** | **42s**（DiT 14.2s，峰值 22.83 GiB） |

- 结论：**denoise ≤ 0.45 + L0 已验证底盘**是关键；RefMod 锁身份 latent，不锁表情/嘴形，对「小脸被脑补成笑脸」无效；2MP 原生重渲/潜空间放大已排除。
- 批量应用在《最后一杯》5 段（42–52s/段、0 低检出帧），拼成 `story15_facefix_merged.mp4`（365 帧 / 15.23s）。但底座仍是旧拼接版，只修脸不修桌椅，故不作为最终成片交付。

## 三、椅子飞走 / 桌子自动出现：归因与实证

### 归因

1. **技术偏差（主因）**：此前长片**从未使用 latent extend**。
   - 8 秒档：ComfyUI `DsaiH3TelaSampler` 传 192 帧走自动分窗混合，每段独立噪声去噪 + 窗口 blending。
   - 15 秒档：5 段 73 帧各自独立生成，只用首尾帧**图片**锚定（p0→p14→p2→p25→p3）再 ffmpeg concat；**段间 latent 完全不继承**，只靠首末两张静态图把画面拉齐。相邻机位锚图里的桌椅布局本就不同，段尾被强行拉向下一段锚图时就会「补出」带花束的长桌或挪走椅子。逐 0.5 秒扫描定位：约 8–11.5 秒（s3 尾 → s4）前景拉进长桌、椅子移位；8 秒追逐档全程无此现象，证明不是「长片必崩」，而是多机位图片锚接力的结构性缺口。
2. **提示词（放大器）**：s3 写了 `coat draped over the back of a white chair`，s1/s2/s4 反复写 `sets it back on the table` / `places it back flat on the table`，连续几段主动要求模型操作桌椅；房间锚句只锁光线与 `white chair covers`，没锁「桌椅位置固定、不得新增家具」。超长「EXACTLY SEVEN PEOPLE / NO EIGHTH PERSON」前缀稀释了道具约束。

### 官方 `--extend` 在本机 Tela 0.5.22 的准确用法

- 文档（main 分支）Recipe 8 示例含新版 `:head`/`:tail` 与 `tela decode`，**本机 0.5.22 不支持**：`:tail` 报 `no such extend`，`tela decode` 非子命令。
- 0.5.22 合法语法：`--extend <path>[:<frames>][:at=<idx>][:no-audio][:soft]`。
  - `--extend s1.mp4:39 --frames 90`：anchor 前 39 帧锁在输出帧 0，输出含 39 帧重叠 + 51 帧新内容。
  - **零重叠纯续接：`--extend prev.mp4:39:at=-39 --frames 90`**（anchor 结束于输出起点之前）。`:at=72` 配 73 帧会报 `frame_index 72 with 90 frames exceeds target 73`（`:at` 是 anchor 在输出中的起始帧索引）。
  - `--extend` 与 `--audio forced` 互斥，报 `--extend with audio cannot be combined with --audio forced`；用 `--audio generate` 或 `:no-audio`。
- 提示词加固：把 `All tables, chairs, white chair covers, floral centerpieces, napkins, glasses and phones STAY AT THEIR EXACT POSITIONS from the anchor clip; NO furniture appears, moves, flies, vanishes or changes shape; NO new table enters the frame` 写进锚句，删除所有「把杯子/手机放回桌上」及「整理椅背外套」动作，只留原位小动作。

### 实测结果

- seg1=`story15b_s1_00001_.mp4`（73 帧）→ `--extend :39 --frames 90` 得 `extend_test_1.mp4`（90 帧，87.2s）：8 帧扫描全程桌椅/花束/白椅套位置固定，7/7 身份稳定，无傻笑，无桌子新增。
- seg2=`extend_test_1.mp4` → `--extend :39:at=-39 --frames 90` 得 `extend_test_2b.mp4`（90 帧，85.0s）：SEG1 末帧 vs SEG2 首帧拼图目视**机位、7 人站位、桌椅花束完全一致，无跳切**，验证了零重叠链式续接可行。

## 四、路线纠偏（接上仓库 `h3-long-video` 技能）

同日 commit `38d9bad` 已把 `skills/h3-long-video/` 落地仓库，明确长片三路线：

- **A 整镜一次窗口化（首选，已实测 1195f/49.8s/12 窗与 736f/30.67s/7 窗）**：一次 `tela render` 内 `--window-frames 141 --window-overlap 39 --window-blend warmup:2:5 --window-rope local`，边界帧差 0.59–1.12×。
- **B `--extend` 增量续接**（本笔记实测的路线）：已有成片往后/往前接一段，未作长片全片交付；0.5.22 里 `:head` 才是往后续写（本机的 `:tail` 不存在，用 `:at=-39` 达成零重叠）。
- **C 0.6.1 latent 续接**（T-01/T-02 待平行环境验证）。

我们旧 15 秒《最后一杯》用的「5 段独立生成 + 首尾帧图片锚 + ffmpeg concat」正是 `h3-long-video` §7 **明令禁止**的「10 秒分段外部拼接」（硬接缝帧差为段内 10–13×，xfade 只抹亮度不接语义）。因此椅子飞走、桌子自动出现、连接生硬是路线选错的结构性后果，不是模型偶发抽风。`--extend` 验证只是证明「潜空间继承能消除家具漂移」，**最终重做应按首选 A 路线**：365 帧向上取 `17k+5` → 430 帧（17.92s）一次窗口化生成，`--first-frame story15_p0_00001_.png`（独立生成的干净帧，禁止链式回喂上一段结果），`||` 分拍提示词保留桌椅固定锚句与克制叙事，成片裁回 365 帧，再叠 `--facefix`（HandTie .45 + YuNet mask）修小脸。

## 五、下一步

按 A 路线重做 15 秒 + facefix，并按 `h3-long-video` §6 QC 核窗口边界帧差与每 60 帧总览。未测：>8 人、剧烈冲撞、迎面近景脸占画面 >30%。
