# TODO — 当前进度与待办（活文档）

> **给新会话**：先跑 `python ~/.workbuddy/skills/experience-relay/scripts/exp.py start`（自动 clone/拉取并打印本文件摘要），再读你需要的 `notes/` / `skills/`。
> **收尾时必做**：① 改本文件的勾选状态、补「交接记录」；② 新经验写 `notes/YYYY-MM-DD-主题.md`；③ `exp.py push "..."`。
> 本文件是仓库里**唯一允许原地改状态**的活文档；其余文件只新增/追加，不删不重写（防覆盖）。
> 更新日期：2026-12-28

## 今日开工状态（每日覆写，只有这一节允许原地改）
- **日期**：2026-12-28 16:47
- **上一节点做到哪**：全天技术研究过程复盘文档、9 张证据图、基于该记录的中英双语 YouTube 技术分享片（6 分钟 / 14 镜 / 封面 / 双语 SRT / 上传包）已产出并开源在仓库；T-13 三组 3s 对照与 2K/4K 上限压测全部闭环。用户已确认可以关 GPU 服务器，当前无远端任务。
- **当前主线**：复盘与视频交付收尾（GitHub 回传 + 本地交付）；下一步等用户定长片 latent 接法或机位层小脸取舍，不擅自扩线。
- **禁区 / 别碰**：不回退或原地升级 `/opt/tela0522`；不再跑全幅 facefix、2MP 原生重渲、未通过目视的 facefix 交付；不挂 pika LoRA（今天全程 handtie + 无 LoRA）；**参数先查官方推荐**，**远程/终端命令一次发一段**。；重跑格斗或重启 ComfyUI 前先查 `TELA_EXECUTABLE` 与插件 `.runtime/`（2026-12-28 核查：ComfyUI 进程无该环境变量且 `.runtime/` 存在，勿擅自停服，见 T-15）
- **开工第一个动作**：读本节 → 读 `notes/2026-12-28-社区口碑提示词与A路线最后一杯重做.md` §5/§6 → 按用户指定目标动手，不擅自扩线。

## 当前主线

1. 《H3 实战 · 三定法》技术分享成片已渲染完成（1920×1080 / 5:30 / 中英双语），**等用户手动上传 YouTube 后回填链接并归档**。
2. Tela 0.6.1 + ComfyUI-Mie-Tela 0.28.0 已评估，**尚未动任何环境**；下一步是平行环境 + 「定势」（latent 续接）实验。

## 进行中 / 等待用户

- [ ] **YouTube 上传收尾**（等用户给视频链接）：链接回填 `README.md`；把成片 mp4、封面 `thumbnail_三定法_1280x720.jpg`、3 个 SRT、`upload_pack.md` 复制进仓库 `youtube/` 归档。素材在本工作区 `research/youtube/upload_kit/`（成片 `research/youtube/H3实战_三定法_小脸_拖影_武打_中英双语.mp4`，17.2MB）。备注：+86 手机号可在 youtube.com/verify 验证后启用自定义缩略图。

## 待办队列（按优先级；做前先读对应 notes / 引用）

### P0 — 定势：验证能否突破 4.5s 定格
- [ ] **T-01 平行环境**：新 ComfyUI 副本端口安装 ComfyUI-Mie-Tela 0.28.0 + Tela 0.6.1；保留 `/opt/tela0522` 回退；先查 GPU 架构（驱动支持的 sm 版本）与 host 内存、确认 ≥45.84 GiB 还是 32 GB。**严禁原地 `git pull` 旧插件/覆盖 `/opt/tela0522`**（旧环境有 57 项定制补丁 + 窗口/续写参数）。先小样跑通再上全片。
- [ ] **T-02 v13 续接实验（定势）**：同一 v11 提示词 + 潜空间续接（`Load Latent From Output` + `Prepare Continuation` + `Join H3 Segments`）+ `Prefix Noise ≈0.05`；目标是第二段不再「重启动作编排 / 打完再站起来打第二轮」，拿到连续 10s 一轮完整武打而不是截 0–4.5s 定格。过四道闸（hit_reality / impact / desmear / time_budget）后抽帧对比第 5–10 秒。**开工前先读 `notes/2026-12-28-latent-extend长篇技能沉淀.md` 与 Skill `h3-long-video`；在 T-02 出结论前，连续长镜头一律走已实测的 0.5.22 整镜一次窗口化路线。**

### P1 — 定脸 / 定影放大器 A/B（结论待重测）
- [ ] **T-03 定脸 A/B（①③ 已实测，② 未测）**：同一婚礼 7 人 1MP 基线三路对比：① 2MP 原生重渲 + Lanczos 0.5×（现 SOP）② 1MP + RelayVSR×2（官方 73 帧 736×1312→1472×2624 ≈3s，本机缺专用权重）③ 1MP + SeedVR2-7B。2026-12-28 穿行 s1 三路 1:1 判读：**③ SeedVR2-7B `resolution=1088` + `blocks_to_swap=12` + Lanczos 缩回胜出**（285s，构图/站位与 1MP 逐帧一致、细节明显更锐）；① 2MP 原生虽略锐但构图/人物间距漂移，不适合站位锁定段。详见 `notes/2026-12-28-婚礼7人穿行清晰度T03三路实测.md`。待补 RelayVSR×2 与 8s 加长档验证后再改写定脸 SOP。

  - **2MP 终判（11:55）**：补做「2MP 原生首帧 + 2MP 生成」公平单点对照，远处 30–50px 小脸仍糊、且相机推轨/站位偏移达 34–52px（2.5s 平移 +150px）→ 2MP 不救远处小脸；远处小脸一律靠锚图机位拉近 + SeedVR2 事后超分，不再做 2MP 测试。见 `notes/2026-12-28-2MP单点对照终判.md` 与 `evidence/`。
- [ ] **T-04 定影 A/B**：v9/v11 的 V2 Desmear 结果上再加 RelayVSR，确认只是提清、不重新生出鬼影；否则定影流程不动。原则：V2 Desmear 治时序拖影，不是空间放大。
- [ ] **T-05 备选放大器**：TaoMate RefVSR（Ref2VA 链式）、Native Upscale（Pika 4+2，Stage 2 Spark 预热）——仅在改走 Ref2VA 链路时评估。
- [ ] **T-13 远处小脸（2026-12-28 三组 3s 单变量已闭环，长片接法待用户定）**：补充「由近拉远」极端小脸压力测试（`try_latent_up3s_dollyout.sh`，一镜物理后拉， YuNet 脸高 f00 54–123px → f72 24–39px，帧差首末 57.28）：latent `:6+2` 路 79s/23.76GiB，身份/站位/桌椅稳定、无第 8 人无傻笑无闪脸，末段人脸带拉普拉斯 119.04→252.04，但 24–39px 小脸肉眼仅「略更实」，无法恢复大脸级五官（源像素上限）。详见 `notes/2026-12-28-社区口碑提示词与A路线最后一杯重做.md` §5.2。原始描述：7 人分散 + 锁定广角下，全幅 facefix / 后排局部 2K / 官方 0.65 配方 / SeedVR2 事后超分均被用户判「提升不明显」。**0.6.1 原生 `--latent-upscaler minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors:6+2:size=1920x1088` 按官方 §10b 配方（`--steps 8` + `--spark on --spark-warmup 0` + `--prompt @file`）在 73 帧/3s 单变量对照中胜出**：后排 2/4 号小脸明显补实、全帧更锐、构图/站位/桌椅零漂移、无第 8 人无笑，51s / 23.76GiB，ROI 拉普拉斯方差 56.88→106.67。详见 `notes/2026-12-28-社区口碑提示词与A路线最后一杯重做.md` §5。未完：split 禁窗口化，长片如何接（分段 3s / `:denoise=` refine / `none:denoise=` 同尺寸精修）待用户确认后再测。

### P1 — 多人身份串位（2026-12-28 新增，详见 `notes/2026-12-28-多人场景参考人物串位方案.md`）
- [x] **T-12 多人串位专项（2026-12-28 实测闭环，见 `notes/2026-12-28-婚礼7人首帧锚RefMod实测.md`）**：三组单变量对照（A 无首帧+7RefMod / B2 首帧+零RefMod / B 首帧+7RefMod）全部身份闸 7/7 通过；主因确认为旧提示词 `<Character 3..7>` 语义塌缩 + 首帧从未接进视频段，而非 RefPack 注入竞争为主。交付基线 B：`DsaiH3TelaSampler` FL2VA + 7 人 tela RefMod（新烘焙 v4/1550 tokens 每人）+ 逐人座位表 + L0 基线，140s 出片 1344×768/73f/带音轨。原待办内容：先做提示词单变量 A/B——给 `<Character 3..7>` 补个体发型/服装主色/站位逐字锚句（婚礼原提示词 3–7 号共用一句 "friends and family" 导致语义塌缩），看缺人/服装重复是否消失；若仍串位，再测 Tela `--refmod` 逐人烘焙 vs ComfyUI-MiniMaxH3Mod RefMods 8 槽分槽注入（`retention=1.0`、`copies` 调 token 权重、`<Subject N>` 自动映射无 token 冲突）；兜底为同屏 ≤3–4 人拆镜 + 首帧锚 + Character Swap V1.5 局部替换。补「身份闸」判分卡（首帧逐人 7/7 + 视频段 1:1 脸部 crop）。FL2VA 不接受 RefMod；官方 V2 API 首帧模式与 reference 模式互斥。**2026-12-28 补充（今日实验优先项）**：核对旧资产证实婚礼首帧只作核对图、视频段从未接首帧（仍是 11 节点纯 T2V + 7 槽 RefPack），所以先验证「首帧真正作为 I2V/FL2VA 输入 + 零角色参考注入 + 人数/座位/房间全不变」的 B 组，再谈 RefMods；详见 `notes/2026-12-28-首帧全景合照锁身份实验方案.md`。

### P2 — 效率 / 素材
- [ ] **T-06 Plato Key 小编码器**：仅无台词动作镜头试（省 ~22GB 编码器、冷编码 8–9.7s→2–2.3s）；**有对白/要读准词一律保留 32B**；试前先用 `calibrate_plato_key.py` 用自己的语料校准。注意：仅 0.6.1+32GB 实机未验证。
- [ ] **T-07 Ideogram 4.6**：只考虑做封面底图 / 角色设定图（再进 RefMod 锁定）；字幕/文字/logo 仍走 Pillow；核对 Dev 权重 non-commercial 许可。
- [ ] **T-08 RefMod 存档**：把同一角色/场景压成 latent 存档（200–550KB `.safetensors`）替换 RefPack 的长期方向；`FL2VA` 不接受 RefMod；旋转手机源要重做。
- [ ] **T-09 Viggle Remake**：把通过的 v11 动作当「表演模板」换人/换景的备选（720p 级，独立 CLI 不常驻）。

### P2 — 归档 / 工具
- [ ] **T-10 验证接力协议**：下一次新对话开场按 `exp.py start` 流程走 + 贴 `exp.py handshake` 握手行；用户用同命令对 head/todo32/未完成数/首条四段一致即通过（验收标准见 `README.md`「怎么确认新对话真接上了」）。
- [ ] **T-11 旧副本处理**：`research/../github_sync/workbuddy-experience/`（工作区旧 clone）只作备份，不再作为工作副本；确认无人在用后可删除或保留。
- [x] **T-14 格斗 v11 一键复现包（2026-12-28 完成）**：把格斗 v11 的实跑资产收进 `skills/h3-fight-pipeline/assets/fight-v11/`（`RESTORE.md` + `prompt_v11.txt` + `build_v11.py` + `wf_to_api.py` + base/v11 工作流 JSON + `deploy_source_v11_bundle.sh` + **服务器实部署插件副本** `plugin_comfyui-h3-Tela/`，md5 backend `55566f19`/nodes `7c3d36fd`）。RESTORE.md 写清权重/LoRA/RefMod 清单与路径、还原步骤、验收与坑，并注明本机 `research/comfyui-h3-Tela` 是旧草稿（= `bak_20261223_g`）以包内为准。核查发现服务器重启后 ComfyUI（PID 6964）环境变量里无 `TELA_EXECUTABLE` 且插件 `.runtime/` 存在，已在 RESTORE §6 标注，重跑格斗前需按 SOP §1 恢复。
- [ ] **T-15 恢复 ComfyUI 的 Tela 0.5.22 环境（2026-12-28 记录，待用户同意停服再做）**：新端口核查发现 ComfyUI（PID 6964，`python3 main.py --listen 0.0.0.0 --disable-pinned-memory`）环境变量里**无 `TELA_EXECUTABLE`**，且 `custom_nodes/comfyui-h3-Tela/.runtime/` 存在 → 重启后插件可能已回落到 `.runtime` 自下载版本（SOP §1 老坑）。修法：停 ComfyUI → 删 `.runtime/` → 注入 `TELA_EXECUTABLE=/opt/tela0522/bin/tela` 重启 → 用 `/proc/<pid>/environ` 确认 → 重跑格斗 v11（`skills/h3-fight-pipeline/assets/fight-v11/RESTORE.md` §3.1）验证。用户 16:27 说明先把问题记文档、暂不动服务器。

## 已定结论（不要重复讨论）

- 三定法：**定脸**=2MP 原生重渲 + 关 Turbo/减 LoRA/提步数 + RefPack 锁人 + Lanczos 降回，放大器不能替代；**定影**=禁模糊词 + `SHARPNESS` + 锁机位，已糊走 V2 Desmear + 73 帧窗口；**定势**=受力→后仰→失衡→坐倒→余波因果链，禁止空翻转体，四道闸门卡关。
- 双窗 141+141 长片第二窗会重启动作编排；单窗 243 帧不重启但力学变软（v12 未采用）。所以当前成片取 v11 0–4.5s 定格。
- **长片路线**：H3 原生 `17k+5` 帧格；0.5.22 已实测首选「整镜一次窗口化」`141/39/warmup:2:5/local`（1195f/49.8s、736f/30.67s，边界帧差 0.59–1.12×）；禁止 10s 分段外部拼接（接缝 10–13×）与跨真实硬切窗口化。`--extend` 是增量 mask-bridge 续接、`:head` 才是往后续写，与 `--canvas` 互斥；57 项补丁不得 `git pull` 覆盖。详见 Skill `h3-long-video` 与 `notes/2026-12-28-latent-extend长篇技能沉淀.md`。
- 32GB vGPU 预算线：Pass-2 tokens ≈ 306 × working_frames，> ~60K（≈175 帧）必 OOM → 73 帧窗口。
- 品牌：所有视频左上角默认佩戴「云智慧」logo（`brand/`，高 34px @1080p，0.96 透明）。
- **【HARD 纪律】参数先查官方推荐**：任何 tela / ComfyUI / 模型参数上机前必须先读官方 CLI help、官方文档或 release notes 的推荐区间与示例配方（如 `--facefix` 官方 0.55–0.75、示例 0.65 + `feather=12` + `--spark on`）；脚本/笔记标注出处，偏离官方区间须先说明并获用户认可。禁止凭经验自造数值。用户 2026-12-28 明确要求写入纪律，同步在本机用户级 `MEMORY.md`。
- 经验仓库公开：只写 `<GPU_HOST>` / `<GPU_PORT>`，真实连接信息只在本机用户级 `MEMORY.md` 与历史会话里；新机器接手请直接问用户。

## 环境入口（本机）

- 唯一工作副本：`C:/Users/Administrator/.workbuddy/experience`（= `vbmars/h3`，SSH key `~/.ssh/id_ed25519`）
- 接力工具：`~/.workbuddy/skills/experience-relay/scripts/exp.py`（用法 `exp.py --help`）
- Skill：`~/.workbuddy/skills/h3-fight-pipeline/`；品牌：`~/.workbuddy/assets/brand/`；YouTube 工程：`C:/Users/Administrator/WorkBuddy/2026-12-23-08-21-13/research/youtube/`
- 本轮 Tela 评估原文：`notes/2026-12-27-经验接力协议.md` 里有 Tela 0.6.1 要点表；详细追查见历史会话日志 `logs/2026-12-26.md`

## 交接记录（只追加，最新在下）

- **2026-12-27**：搭好经验接力体系——新增 `TODO.md`（本文件）、`relay/exp.py`、用户级 Skill `experience-relay`、笔记 `notes/2026-12-27-经验接力协议.md`；工作副本统一到 `~/.workbuddy/experience`。未动 GPU 服务器与生成环境。
- **2026-12-27**：新增「接力握手」验收——`exp.py handshake` 输出 `head / todo32 / 未完成 / 首条`；Skill 与 README 规定新对话首条回复必须贴握手行，用户本机跑同命令四段比对即可判定是否真接上（验收项 T-10）。
- **2026-12-28**：接手仓库并研究「多人场景参考人物串位」——新增 `notes/2026-12-28-多人场景参考人物串位方案.md`（定位到提示词 3–7 号语义塌缩 + RefPack 注入竞争 + 时序漂移三层根因；给出提示词/构图硬约束、RefMods 8 槽分槽注入、首帧锚、Character Swap 兜底与身份闸验收）；`TODO.md` 新增 T-12。未提交任何 GPU 任务、未改环境或 skill 正式 SOP。下一步第一步：按 T-12 先跑婚礼 7 人「补个体特征」单变量 A/B。
- **2026-12-28**：用户给定外部 UP 主提法「先画一张全景合照当第一帧：两组六条，人数、座位、房间全都不变」，拟今日实验。核对旧资产发现决定性事实：首帧 7/7 全对但**从未接进视频段**（视频段为纯 T2V + 7 槽 RefPack），故新增 `notes/2026-12-28-首帧全景合照锁身份实验方案.md`（座位表 + A/B/C 单变量对照 + 身份闸判分卡）并更新 T-12。未提交 GPU。下一步第一步：确认「两组六条」的具体人数/排布，产出 B 组首帧 I2V API。
- **2026-12-28**：实跑婚礼 7 人多人串位实验并闭环 T-12——用 `tela refmod` 从 7 张定妆照补齐 7 个 v4 RefMod（1550 tokens/人），在 `DsaiH3TelaSampler` 单节点同时接 `首帧`（FL2VA）+ `refmod列表`（7 个）+ 逐人座位表提示词，补齐 `CreateVideo→SaveVideo`（修 400 `prompt_no_outputs`），140s 出片；A/B2/B 三组对照均 7/7 通过，B 组构图与服装细节最贴首帧。新增 `notes/2026-12-28-婚礼7人首帧锚RefMod实测.md`。未完：>8 人拆镜与 ComfyUI RefMods 8 槽未测；下一步第一步：把主因修正同步进 `skills/h3-fight-pipeline/references/h3-face-melt-resolution.md` §7–8。
- **2026-12-28**：已完成上条「下一步第一步」——修订 `skills/h3-fight-pipeline/references/h3-face-melt-resolution.md` §7 第 2 条、§8 硬边界 2（含 A/B2/B 三组单变量表）并同步对齐 §9 F5/F6 判分与处置分支，明确「逐人座位表 + 首帧真锚为主因、RefMod/RefPack 为冗余保险」；同步本机权威 skill 副本，顺带把旧文中裸种子号脱敏后 `exp.py push` 成功（`0c9a19b`）。未完：>8 人拆镜与 ComfyUI RefMods 8 槽未测；下一步第一步：按 T-12 边界在更大人数或更快动作镜头验证首帧锚 + RefMod 的稳定性，或按主线推进 T-01/T-02 定势续接。
- **2026-12-28**：T-12 加压扩展实测闭环——按 `guiji-wedding-mv` 写法出 7 人追逐打闹分镜脚本（124 帧 5.167s 单窗 / 192 帧 8.00s 自动分窗），从 B 组底盘派生（字面 diff 仅提示词/时长/文件名），两档均身份 7/7、围巾交接与最快一拍无明显手脚拖影（230s / 380s）。再测「7 人分散大厅 + 摄影机穿行多视角」：用同一 7 人 RefPack 的 H3 Image 生成 4 张机位锚图（入口广角 / 左前贴近 / 中轴穿行 / 右侧回望，逐张 7/7），再以 3 段 73 帧 FL2VA 首尾帧接力 + 7 RefMod 穿行，拼成 219 帧 / 9.167s，全程 7/7 不崩、站位服装房间一致。新增 `notes/2026-12-28-婚礼7人打闹与大厅穿行扩展实测.md`；结论：大跨度运镜须拆短位移首尾帧接力并前置锚图身份闸。未完：>8 人、剧烈冲撞与迎面近景未测；下一步第一步：视主线推进 T-01/T-02 定势续接或 T-08 RefMod 存档。
- **2026-12-28**：用户反馈穿行成片「站位没问题、清晰度不够」，按 T-03 预案跑三路同帧 1:1 A/B/C（A=1MP 基线 / B=1888×1088 原生重渲+Lanczos 缩回 / C=1MP+SeedVR2-7B fp8+Lanczos 缩回）。结论：**C 胜出**——站位/人物间距与 A 逐帧对齐、身份动作零变化，发丝/西装/酒杯/花束显著更锐；B 细节略好但构图漂移，不适用于站位锁定段。显存梯度：SeedVR2 7B `resolution=1536` OOM，降 `1088` + `blocks_to_swap=12` + VAE `decode_tiled` + `batch_size=5` 成功（285s）。踩坑：0.49 `LoadVideo.file` 只认 input 目录裸文件名、`StartLoop`/`ResizeImageMaskNode` 动态端口变化，下采样改用 `ffmpeg scale=1344:768:flags=lanczos -c:a copy` 等效完成；stdin 喂脚本时 ffmpeg 必须 `-nostdin`。新增 `notes/2026-12-28-婚礼7人穿行清晰度T03三路实测.md`，C 方案已批量升级穿行三段并交付高清成片。未完：RelayVSR×2 权重缺失未测、8s 追逐档未升；下一步第一步：把「站位锁定优先事后超分」补进 `h3-face-melt-resolution.md` 定脸 SOP，或按需升级 8s 追逐档。
- **2026-12-28**：用户指出高清穿行成片第 9 秒多生成第 8 人（新娘与新郎间多一个灰衣人）、尾帧不自然、远处小脸待解决。逐帧诊断根因为原 s3 单段 p2→p3 位移+转向过大（2.30→2.50s 硬跳切、尾帧强行对齐挤出路人），且 7 RefMod 不阻止未登记路人、Sampler 无负向端口。v2 修复：新增 2 张锚图 p14（50mm 中近景覆盖远处 2/4 号）、p25（p2→p3 过渡机位），3 段拆 5 段短位移接力 `p0→p1→p14→p2→p25→p3`，正向提示词加 `EXACTLY SEVEN PEOPLE ... NO EIGHTH PERSON / NO BYSTANDERS`；1MP 12 帧验收全程 7/7、无第 8 人、末段平滑自然，再叠 SeedVR2-7B+缩回交付。新增 `notes/2026-12-28-婚礼穿行尾段多人修复与远处小脸覆盖.md`。踩坑：`LoadImage.image` 与 `LoadVideo.file` 均只认 input 目录裸文件名。未完：8s 追逐档人数闸未补；下一步第一步：视需把「短位移拆段+过渡锚图+正向人数闸」固化进多人穿行 SOP。
- **2026-12-28**：用户指出「尽是莫名傻笑」「最后一秒还是第 8 人」，复检发现**真正病根在六张机位锚图自身**：旧锚图由 `laughing and waving` 生成且 `p3` 锚图本来就含第 8 人（后排灰衣两位），FL2VA 尾端把画面硬拉回锚图，仅改视频提示词无效。按 `guiji-wedding-mv` + `emotion-performance` 重写 15 秒克制叙事《最后一杯》（新郎敬最后一杯酒 + 七人各自收好桌边小东西；禁 laugh/smile/wave/clap 与 warm laughter 音轨），重生成全部 6 张锚图并写死 `NO SECOND PERSON IN A LIGHT GREY TOP`，末段 p3→p3 静止收尾；365 帧/15.25s 全段 7/7、无第 8 人、无傻笑。同步调研小脸：历史 2MP 局部重渲/机位层覆盖/事后超分边界；官方 Tela 0.5.26 新增 `--facefix`（mask 局部高细节重渲 + RefMod 锁身份）、`--latent-upscaler`、原生 `--upscaler relayvsr/seedvr2-7b`。本机 Tela 0.5.22 已支持 `--facefix`/`--upscaler`，权重齐全，但 ComfyUI 常驻占 31.98/32GiB，用户明确「不要」停服，未执行该路径。新增 `notes/2026-12-28-婚礼15秒故事叙事重写与小脸方案调研.md`。下一步第一步（不动进程）：ComfyUI 内试 `H3RelayLatentUpscale`/`MinimaxH3LatentUpscaler3D` 单段补小脸，或再补一次后排中近景机位。
- **2026-12-28 11:55**：完成 2MP 原生首帧公平单点对照并定案，新增 `notes/2026-12-28-2MP单点对照终判.md` 与 2 张实证图（`evidence/`），T-03 补终判；远处小脸统一走锚图拉近 + 事后超分，不再测 2MP。
- **2026-12-28 12:20**：用户指出新对话对「latent extend 做长篇」掌握为 0。查明 `h3-long-video` 技能此前只在 `~/.dsh/skills/`、未进用户级 Skill 目录也未上传本仓库，且 12-23 的 57 项补丁与 `--extend` 方向坑只在本地脚本/日志。已将 `h3-long-video`（SKILL.md + `references/extend-vs-windowing.md`）落到 `~/.workbuddy/skills/` 并同步进仓库 `skills/h3-long-video/`，`h3-fight-pipeline/SKILL.md` 资源索引加指针；新增 `notes/2026-12-28-latent-extend长篇技能沉淀.md`，TODO 已定结论补长片路线、T-02 加前置阅读要求，接力工具 `sync-assets` 纳入该 Skill。未动 GPU 环境。下一步第一步：T-01/T-02 平行环境验证 0.6.1 latent 续接；在那之前长镜头一律走 A 路线。
- **2026-12-28 12:20**：用户授权停掉 ComfyUI（PID 6799，显存 31.98→0.46GiB）后实跑官方 `--facefix`：YuNet ONNX 逐帧白椭圆人脸 mask（阈值 0.60、外扩 1.8w/2.1h、`:feather=8`），denoise 0.45/0.55/0.65 单变量 + 7 RefMod 对照，胜出为 **HandTie L0 底盘 + euler10 + denoise0.45**（27×34 最小脸不脑补笑、五官更实、PSNR 39.12dB、42s/段、22.83GiB；RefMod 对表情漂移无效）；已完成 15 秒故事 5 段 facefix 拼接，但底座未修桌椅故不交付。用户指出约 10s 椅子飞走、桌子多次自动出现、连接不如之前，逐 0.5s 扫描定位 s3 尾→s4，归因：**旧长片既没用 `--extend`、更没用仓库首选的 A 整镜一次窗口化，而是用了明令禁止的 5 段独立生成 + 首尾帧图片锚 + 外部拼接**（主因），提示词反复写 `table/chair` 操作（放大器）。实测本机 0.5.22 `--extend prev.mp4:39:at=-39 --frames 90 --audio generate` 零重叠续接两段，接缝机位/站位/桌椅完全一致，验证潜空间继承可消除家具漂移。按 `h3-long-video` 纠偏：最终重做走 A 路线（430 帧一次窗口化 141/39/warmup:2:5/local + 干净首帧锚 + 桌椅固定锚句，裁回 365 帧）再叠胜出 facefix。新增 `notes/2026-12-28-facefix小脸修复与latent-extend长片归因.md`。下一步第一步：按 A 路线重做 15 秒《最后一杯》并按 §6 QC 验接缝。
- **2026-12-28 16:00（叫停收尾）**：A 路线《最后一杯》重做完成两版——A1 家具通过但中段丢人/机位漂移；A2 补 `[CAMERA LOCK]` 逐字复用广角锚后 **24 帧总览 7/7、桌椅/站位全程固定、无第 8 人、无傻笑、边界帧差 0.38/1.56/0.74×**（`/appdata/output/video/story15_a2_365.mp4`，430f 484.7s / 23.78GiB 裁回 365f）。小脸线按用户要求单攻：读官方 `docs/cli.md` 补齐 `--facefix` 推荐配方（0.55–0.75、示例 0.65 + `feather=12` + `--spark on` + `--refmod`），实测「全幅 2K 退化」→「后排固定矩形带 crop 1312×352，250s」→「官方 0.65 配方全片 257s / 23.37GiB」，并平行装 `/opt/tela061`（0.6.1，确认有原生 `--latent-upscaler` 与本机 SelfLift 权重，但单段命令漏传 `--prompt` 未验证）。用户终判小脸「提升了个p」，连续叫停；远端全部渲染已停止、显存仅 328MiB。新增/追加 `notes/2026-12-28-社区口碑提示词与A路线最后一杯重做.md`，TODO 加 T-13、已定结论新增 **【HARD 纪律】参数先查官方推荐**，同步用户级 `MEMORY.md`。未完/不再交付：本次 facefix 版本不交付；下一步第一步（须用户确认）：按 T-13 补全 `--prompt` 验 0.6.1 latent-upscaler，或改走机位层给小脸中近景。
- **2026-12-28 16:05（T-13 3 秒实验有效）**：用户要求「实验 `--latent-upscaler`，只测 3 秒长度」。先按官方 `docs/cli.md` §10b 核对推荐配方并 `--dry-run --explain` 校验两路，修正 `--prompt @file` 传参（`printf %q` 变量重展开报 `unexpected One`），用 0.6.1 平行环境 `/opt/tela061/bin/tela` 跑 73 帧单变量对照：base 960×544（30s/23.00GiB）vs `--latent-upscaler ...conv_v1_fp16.safetensors:6+2:size=1920x1088`（51s/23.76GiB，steps=8、spark on warmup0、handtie 底模、A2 首帧锚 + 单拍锁定提示词）。结果：**首次真正补实远处小脸五官**（4 号灰衣眼鼻唇、2 号金发五官边缘）、全帧发丝/礼服/花束/酒杯更锐，7 人站位/服装/桌椅/机位零漂移、无第 8 人无笑；ROI 拉普拉斯方差 56.88→106.67（+87.5%），PSNR 27.83dB（细节增多正常）。证据 `lu3s_faces_1to1.png`、`lu3s_full_check.png`，成片 `/appdata/output/video/lu3s_up2k.mp4`（1920×1088/73f）。结论：锁定广角下的远处小脸治本办法是 0.6.1 原生 latent 两阶段放大，不是 facefix/SeedVR2；注意 split 与窗口化/facefix/denoise<1 互斥，长片接法待用户定。更新 `notes/2026-12-28-社区口碑提示词与A路线最后一杯重做.md` §5 与 T-13，push 成功。
- **2026-12-28 16:15（T-13 动态复核 + 补每日开工状态）**：用户指出静止 3s「人都没动」（帧差中位 0.42/0.45），要求按追逐打闹那组补动态对照。取原脚本前 3 拍（0.00–2.70s 含最快一拍）+ `wedding_chase_firstframe_00001_.png` + 7 个 `--refmod`，handtie 无 LoRA，同参数 base vs `:6+2:size=1920x1088`：base 56s/23.00GiB、latent 85s/23.76GiB；帧差中位 8.943/9.414（静止版 20 倍），7 人身份站位动作一致、无第 8 人/拖影/闪脸串脸，latent 路更锐、人脸 ROI 拉普拉斯 42.11→90.39（PSNR 24.39dB）。边界：追逐为腰上中景（脸较大）、split 轨迹非逐像素同源，结论收敛为「动态下稳定且更锐」，真小脸+明显运动待复核。同步审计确认今天全程 **未加 pika LoRA、生成底盘无额外分散注意力节点**（单采样节点 / 单条 `tela render`），并新增 TODO 顶部「今日开工状态（每日覆写）」小节补上此前缺失的每日开工说明。证据 `chase3s_full_1to1.png`、`chase3s_faces_1to1.png`。
- **2026-12-28 16:29（T-13 极端小脸压力测试收口）**：用户指出追逐段「脸不算极端小」，要求换「镜头由近拉远」提示词。新写 `try_latent_up3s_dollyout.sh`：无首帧锚、纯 `[CAMERA DOLLY-OUT]` 一镜物理后拉，起点新娘新郎中近景→3 秒后撤到 7 人分散全景，7/7 RefMod 固定底盘，handtie 无 LoRA，两路仅差 `:6+2:size=1920x1088`（官方 §10b，dry-run RC=0）。base 52s/22.99GiB vs latent 79s/23.76GiB；YuNet 脸高 f00 54–123px → f72 24–39px、帧差中位 10.54/11.40、首末差 57.28/59.85；7 人/桌椅/花束全程稳定、无第 8 人无傻笑无闪脸串脸，末段人脸带拉普拉斯 119.04→252.04（PSNR 23.07dB）。**诚实结论**：极大拉远 + 真 24–39px 小脸下 latent 两阶段不崩且略更实，但无法把极小脸恢复成大脸级五官（像素上限）；要真看清小脸仍须机位层给近景真实像素。交付贴标成片 `婚礼7人_由近拉远3s_latent2stage_云智慧.mp4`，证据 `dolly3s_full_1to1.png`、`dolly3s_faces_1to1.png`。追加 note §5.2、更新 T-13 与今日开工状态。下一步第一步：等用户定长片接法或机位层取舍，不擅自扩线。
- **2026-12-28 16:35（3 秒段清晰度上限压测）**：用户问「机器能做到最好清晰度多大，2K？4K？」。用同一段由近拉远 3s 提示词 + 7/7 RefMod + handtie + `:6+2` 从高到低压测：`x2` 1920×1088 = 79s/23.76GiB；`x4` 3840×2176 = **240s / 30.62 GiB**（官方示例只到 2K，4K 为自行压测；仅余 ~1.4GiB、已触发 5/50 DiT 块流式，再高必 OOM，故 4K 即这台 32GB 卡硬件上限）。缩回 1344×768 后末段小脸 ROI 拉普拉斯 BASE 119.04 / 2K **252.04** / 4K 188.64，目视 4K 与 2K 相近且局部略软（stage-2 仅 2 步、4× 轨迹更平滑、源像素信息未增加）。**结论：能出上限 4K，值得用上限 2K**；4K 仅适合大尺寸素材/裁切，不换小脸五官。交付贴标 `婚礼7人_由近拉远3s_4K_云智慧.mp4`，证据 `dolly3s_maxres_faces_1to1.png`，追加 note §5.3。
- **2026-12-28 16:47（全天复盘文档 + YouTube 技术分享片）**：用户要求「根据今天对话写技术研究过程文档，记录挫折/教训/经验，把做法发 GitHub，然后基于这个记录做一个 YouTube 视频」。① 新增 `notes/2026-12-28-全天技术研究过程复盘-挫折教训与可复用做法.md`（时间线、串位归因修正、A 路线长片结构性归因、小脸完整失败矩阵与三组单变量对照、2K/4K 上限、8 条挫折教训、可抄 SOP、边界与待办）；② 9 张关键证据图压缩打包进 `evidence/2026-12-28/`（约 2MB）；③ 复用 `youtube/engine.py` 在 `youtube/day20261228/` 生成 1920×1080 / 364s / 14 镜中英双语技术分享片 `H3实战_全天复盘_串位_长片_小脸_上限_中英双语.mp4`（含常驻云智慧角标、99 条双语字幕、封面、CN/EN SRT、上传包）。目视验收修掉表格英文槽位误放中文导致的方块字与顶栏过长。用户确认可关 GPU 服务器（远端无活跃进程）。下一步第一步：GitHub 回传与交付后，等用户定长片接法或机位层取舍。
- **2026-12-28 16:25（T-14 格斗 v11 复现包）**：用户问「当前能跑格斗视频的工作流，新会话能直接还原吗」——盘点发现仓库只有方法/规范，实跑资产（v11 提示词、build_v11.py、source_v11 工作流 JSON、部署包、插件）只在本地 `research/` 与服务器。按用户确认做成 `skills/h3-fight-pipeline/assets/fight-v11/`（RESTORE.md + prompt_v11.txt + build_v11.py + wf_to_api.py + base/v11 JSON + deploy 包 + **服务器实部署插件副本**插件 md5 backend `55566f19`/nodes `7c3d36fd`），SKILL.md / README.md 补指针；本机 `research/comfyui-h3-Tela` 经 md5 比对是旧草稿（`bak_20261223_g`）不入包。核查到服务器换端口后在线（vGPU-32GB 空闲、`/opt/tela0522` 0.5.22 与 `/opt/tela061` 0.6.1 均在、权重/LoRA/RefMod/格斗历史产物齐全），但 ComfyUI PID 6964 环境变量无 `TELA_EXECUTABLE` 且插件 `.runtime/` 存在（老坑），已在 RESTORE §6 标注。新增 `notes/2026-12-28-格斗v11复现包.md`、TODO 加 T-14。未完：`TELA_EXECUTABLE` 是否需停服修复待用户定；格斗未在 0.6.1 验证。下一步第一步：用户确认后可停 ComfyUI 按 SOP §1 恢复 0.5.22 环境并重跑 v11 验证复现包。
