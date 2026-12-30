# 2026-12-31 NVIDIA nano-code2video 官方调研与对 H3 生视频的助益边界

## 问题
用户问「英伟达开源 code2video 对 h3 生视频有助益吗」。中文报道把「code2video」当成独立的一键出片模型来传，容易误判成 H3 的替代或升级；按【HARD 参数/用法先查官方】纪律，先核对 GitHub 官方仓库、skill 文档、harness QUICKSTART/LIMITATIONS 与 arXiv 链接，再判断是否可并入现有 H3 工作流。

## 结论（面向没参与过的人）
**有工程方法学助益，没有模型层助益；不能替代 H3，也不该用来做写实人物打斗。**

准确名称不是单独的「code2video」，而是 **NVlabs/nanolize**（2026-12-04 建，2026-12-25 开源视频部分，Apache-2.0，技术报告 arXiv:2612.10354；2026-12-30 API 快照 4,630 stars / 377 forks / 27 open issues）中的 **Nano Code2Video**，含两条路径：
- `nano-code2video/skill`：单智能体技能，复制到 Claude Code / Codex / Gemini-Antigravity / Cursor 的 skills 目录即可用，无需守护进程。
- `nano-code2video/harness`：v0.1.0 research preview 多智能体 Slurm 集群管线，搭 Blender 场景、提镜头/比镜头/评审、Cycles 渲染。

路线本质：**编码智能体写可执行渲染代码（Python 2D / moderngl+GLSL / Blender bpy / Three.js·Canvas / C++17+ffmpeg / numpy·scipy 过程化音频），由渲染器出画面**，不预测像素。H3 是像素级全模态视频生成模型。二者不在同一层：H3 负责「逼真人物与动作素材」，nano-code2video 负责「可编辑、可 diff、可复现的程序化场景与镜头」。

## 官方推荐配方与硬约束（出处：skill/SKILL.md）
- 把 `W, H, FPS, DUR`（有音频时 `SR = 44100`）硬编码为模块级常量，`N_FRAMES = int(round(DUR*FPS))`、`N_SAMPLES = int(round(DUR*SR))`；镜头/机位/调色/字幕/音频提示写成一张 `SHOTS` 元组表；交付扁平 `1–4` 文件、目录深度 `<= 1`；24–60s 单栈软校准 150–600 行（不得为压行数删简报要素）。
- 默认禁止外层脚手架：无 CLI 参数、环境变量开关、配置层、额外文档或辅助脚本；引擎从已装环境直接 import，不 vendoring；临时预演只放 `/tmp` 且结束清空。
- 确定性：固定 PRNG 种子（`np.random.default_rng(7)`）与抽签顺序，禁用墙钟与集合顺序。
- 工作流（为压低 `turns × context_size`）：**一次 shell 调用完成环境探测** → 只加载所用渲染栈的 `references/<stack>.md` → 直接套骨架 → **渲染 6–8 个关键帧拼成一张联络表（3×2 或 4×2、约 1440px 宽）一次目视检查**，最多 1–2 轮 → 从干净目录**一次完整 `bash render.sh`**、长间隔（90–120s）轮询 → **一次 `ffprobe` + 一张终检联络表**验收分辨率/FPS/帧数/音画时长/非静音。
- 硬性安全底线：音频写入裁在 `[0, N_SAMPLES)`、音画流严格等长、无 NaN/Inf/削波/静音；`render.sh` 保留 `set -euo pipefail`，着色器编译与子进程错误必须炸出。

## 官方成本与门槛（出处：README 成本表、QUICKSTART §1/§6、LIMITATIONS）
- harness 仅支持 **Linux x86-64 + Slurm + bubblewrap(bwrap) + Blender 4.5.17 LTS(Cycles CUDA) + FFmpeg + Git subtree + Python 3.8+**，官方测试 GPU 为 H100 80GB HBM3；**不支持 Windows / macOS**。默认还要求已登录的付费 Codex CLI 与 Claude Code 会话（开源权重模型未测）。
- 官方示例成本（含支持会话与人工编辑，模型费按历史价估、不含 GPU）：40s《Rally in the Rain》515 会话 / 62.81 亿 token / **$4,518.60 / 731.30 GPU 小时**；232s《Apollo 11》14,271 会话 / $14,660.39 / 500.43 GPU 小时；最小 4s《The Marble》真实会话档也要 1 节点 4 GPU、80–105 分钟、5–8 分配 GPU 小时、**1.2–1.6 亿作者输入 token**（CPU 冒烟测试 24 核/48GB/约 11 分钟、无需模型登录）。
- 官方自测：23 组过程式视频并排对比，使用 skill 后平均代码 −51.4%、会话 token −68.7%、模型成本 −53.2%（项目方自测口径，不含 GPU）。

## 官方 LIMITATIONS（与 H3 打斗失效模式高度同构，别把自动评审当验收）
- 「Research Preview」：同设置结果可能差异很大、**不保证照片级写实**（中文二手报道称 126 张盲审无一被第一眼当成真实照片，属二手口径，未核对原文）。
- 画面：lead 一次性定机位/主体姿态/布局，后期阶段改正范围很有限；**「手掌接触可能通过评审但抓握明显错误」**；`medium` 评审只用粗运动条 + 单一评审；运动数据可能在评审看到前锁定，`DATA FIXED` 标记仍可能未修复。
- 评审：`proof.json` 通过只覆盖返回 verdict 的检查，`PROOF.md` 里可能仍有 `not checked` / `NO VERDICT`；评审无共享缺陷标定集、会互相矛盾，超时或收到相同图也可能丢弃整轮修复。
- 无参考图时 reference check 报 `not checked`；传递反馈给替换 lead 限 1,200 字符；混合 judge 需 Codex + Claude 双家族；bwrap 隐藏 `/home`，需显式列 `box.hide`。

## 对 H3 生视频的可借鉴清单（按优先级）
1. **关键帧联络表先审再全量**：H3 先出 6–8 个关键时间点/短试片拼表目视，过闸后再烧 15s 全片；对应我们已有的「动作时间预算 + 四道 gate + 出片抽帧判分卡」，可直接把「一次联络表、不多轮单帧查看」写进批处理 SOP。
2. **确定性可复现载体**：代码侧的固定种子 + 模块级常量 + 单张镜头表，等价到 H3 侧是固定种子 + 结构化提示词/四要素动作向量 + 首尾帧/RefMod 存档 + 逐人座位表，保证站位与身份可 diff、可回滚。
3. **一次探测 + 一次验收 + 长间隔轮询**：与【HARD 一次发一段】同向，可继续作为远程机/批处理工程纪律；减少往返与重复轮询。
4. **多候选「提镜头—比镜头—评审—修复」与花费上限**：对应 H3 多候选 A/B（如 T-03 三路、T-17 handtie/pika 单变量）+ 账号花费上限 + CPU 冒烟先行；但**最终验收必须人工目视**，不能只信自动 `proof.json` 类摘要。
5. **可参数化场景**：nano-code2video 改天气/机位只改参数；H3 侧对应把镜头/光线/动作写成结构化模板逐变量替换，不做「一句话出大片」。

## 明确不借鉴 / 禁忌
- 不用代码渲染替代 H3 的写实人物表演、多人近身打斗或远景小脸；两者题材基本不重叠，且「手掌接触误判」正是 H3 接触点糊/手道具变形的同类坑。
- 不为这套管线在 Windows 本机部署 Slurm/harness：平台不支持、成本远高于现有 H3 出片；单智能体 skill 也需本地装齐 Blender/OpenGL/Three.js 等栈，仅适合程序化片头/动态图形/技术示意，与当前修脸、定影、定势、动作戏主线无关。
- 不把官方 −51.4%/−68.7% 的效率数字套到 H3 像素生成上（那是代码 token 口径，不是视频抽卡成功率）。

## 效果 / 交付与下一步
未安装任何包、未克隆 nanolize、未下载权重、未动 GPU 或渲染环境，现有三定法/四道闸 SOP 不变。新增本笔记并在 TODO.md 追加交接记录。下一步第一步：若用户要把「关键帧联络表 + 一次终检 + 预算上限」固化进 `skills/h3-fight-pipeline` 批处理 SOP，再单独立项；否则仅作方法论参考，不擅自扩线。

## 一手来源
- https://github.com/NVlabs/nanolize （README、成本表、Quick Start、Example 数据、Apache-2.0）
- https://raw.githubusercontent.com/NVlabs/nanolize/main/nano-code2video/README.md
- https://raw.githubusercontent.com/NVlabs/nanolize/main/nano-code2video/skill/SKILL.md
- https://raw.githubusercontent.com/NVlabs/nanolize/main/nano-code2video/harness/docs/QUICKSTART.md
- https://raw.githubusercontent.com/NVlabs/nanolize/main/nano-code2video/harness/docs/LIMITATIONS.md
- https://arxiv.org/abs/2612.10354 （技术报告链接；本轮未读全文，报告细节仅按二手口径标注）
