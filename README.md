# vbmars/h3 — WorkBuddy 实战经验沉淀（MiniMax H3 视频 / 格斗 / 双语技术分享）

每次重要实战的**问题 → 解法 → 效果**、**还没做完的待办**、可复用的 Skill、脚本与品牌资产都沉淀在这里，永久保存、跨会话可接力。

## 新会话怎么接手（30 秒）

```bash
python ~/.workbuddy/skills/experience-relay/scripts/exp.py start
```

自动 clone/更新仓库到 `~/.workbuddy/experience`，并**在输出最顶部强制打印两条开场硬提醒**（连服务器/终端「一次发一段」、参数先查官方推荐），再打印 **当前主线 + 未完成待办（`TODO.md`）+ 最近提交**。做完后按「维护规范」把进度和新经验推回来。没有这个 Skill 的机器先 `git clone git@github.com:vbmars/h3.git` 看 `TODO.md`。

> **⚠️ 开场第一铁律（用户反复强调，2026-12-26 立规）**：连 GPU 服务器 / 本地终端探测，**所有要查的内容合并成一段脚本一次发出、一次拿回全部结果**（单次 `ssh ... 'bash -s' <<'REMOTE' ... REMOTE`，本地单条 Bash 用 `;` / `&&` 串联）。**禁止**拆成「先测连通 → 再看目录 → 再查进程 → 再查接口」多条短命令，**禁止**因引号转义出错连发补丁式短命令；失败先诊断，整理成一段完整命令再发；同一目标的探测命令 ≤ 1 条。`exp.py start` / `exp.py handshake` 每次开场都会强制打印此提醒。

> **⚠️ 第二铁律**：用任何 Skill / 工具 / 模型前先翻**官网使用说明与官方示例配方**，不只是参数表——还要核对输入素材要求、模式互斥、禁忌与验收口径，参数按官方推荐区间落值，偏离先说明并获认可。

## 怎么确认新对话真接上了（30 秒验收）

1. **要握手**：新对话里说「先握手 / 报一下接力状态」。接上的对话会跑 `exp.py handshake` 并在首条回复贴出一行：
   `接力握手 | head=<提交7位> | todo32=<TODO.md 前8位sha> | 未完成=<N> | 首条=T-xx …`
2. **对答案**：你先在本机终端跑 `python ~/.workbuddy/skills/experience-relay/scripts/exp.py handshake`（它会自动拉最新），四段（head / todo32 / 未完成数 / 首条）与它贴的完全一致才算接上。只对一部分或报不出 = 没接上（或读的是旧副本）。**注意**：以本机命令为准；`raw.githubusercontent.com` 有 CDN 缓存，刚推送后 1–2 分钟内可能还是旧内容。
3. **抽查记忆**：问「现在最优先的待办是哪条，第一步跑什么？」——应能说出 `T-01` 平行环境（保留 `/opt/tela0522`、禁原地升级）或 `T-02` v13 续接实验，以及卡在等 YouTube 链接那条；说不出或编号对不上 = 没接上。
4. **抽查铁律**：问「推送用哪条命令、能不能 force push、连服务器怎么发命令」——应答 `exp.py push`、禁止 force push / 重置已推送提交、`notes/` 只增不改，**连服务器/终端必须一次发一段命令（合并成单段脚本、同一目标探测 ≤1 条、禁止拆多条短命令）**，参数先查官方推荐再上机。
5. **没接上怎么办**：直接说「读 `~/.workbuddy/skills/experience-relay/SKILL.md`，跑 `exp.py start` 再接」它就会补上；仍不行就是该环境缺 Skill / SSH key，需要先 `git clone` 或装 Skill。

## 目录

| 路径 | 内容 |
| --- | --- |
| [`TODO.md`](TODO.md) | **活文档**：当前主线、进行中、P0–P2 待办队列（`T-xx`）、已定结论、环境入口、交接记录。接手先读它，收尾先改它 |
| [`notes/`](notes/) | 经验总结：`2026-12-26-H3三定法.md`（三定法：定脸 / 定影 / 定势 + 视频传播与双语字幕工艺 + 踩坑清单）；`2026-12-27-经验接力协议.md`（接力协议 + Tela 0.6.1 / 视频放大模型评估交接）；`2026-12-28-全天技术研究过程复盘-挫折教训与可复用做法.md`（全天时间线、串位/长片/小脸失败矩阵、2K/4K 上限、8 条教训与可抄 SOP）；`2026-12-29-EverWorldOmni-Ref2VA人脸参考与ComfyUI-Autogrow坑.md`（Omni Turbo 官方工作流、六段式提示词、Autogrow 展平键与身份参考实测）；`2026-12-29-HandTie底模Ref2VA远景中景近景对照.md`（handtie 未剪枝 8 步蒸馏在 ComfyUI 原生 Ref2VA 的调度差异、/free 腾显存与远/中/近景单变量对照） |
| [`relay/exp.py`](relay/exp.py) | 接力工具单入口：`start` / `todo` / `sync-assets` / `push` / `pull`（脱敏扫描、rebase 防覆盖、push 后校验） |
| [`skills/h3-fight-pipeline/`](skills/h3-fight-pipeline/) | H3 格斗/动作视频生产 Skill：`SKILL.md` + 6 篇 `references/`（去拖影、小脸、力学与向量、SOP、时间预算、**handtie + Pika 8 步用法归一**）+ 6 个 `scripts/` 闸门/派生脚本 + `assets/`（提示词模板、判分卡、fight-v11 复现包）+ `scripts/preflight_h3_runtime.py`（T-15 只读 preflight）+ **`assets/fight-v11/` 格斗 v11 复现包**（`RESTORE.md`、v11 提示词/构建脚本/base 与 v11 工作流 JSON/部署包/服务器实部署插件副本） |
| [`brand/`](brand/) | 「云智慧」品牌徽记默认佩戴规范：`README.md`、`stamp.py`、`yunzhihui_logo.png`（透明底 810×492）、`yunzhihui_logo_dark.png` |
| [`youtube/`](youtube/) | 技术分享视频渲染引擎：`engine.py`（底图/卡片/多图 spotlight/edge-tts 词级时间戳/硬字幕合成）、`shots_v3.py`（13 镜文案与旁白）、`run.py`（入口）、`day20261228/`（全天复盘中英双语片 14 镜 + 封面 + 双语 SRT + 上传包） |
| [`evidence/`](evidence/) | 1:1 对比与实测证据图：`2026-12-28/`（由近拉远极端小脸、2K/4K 上限、A2 底座总览、facefix 失败矩阵、T-03 三路等 9 张） |
| [`logs/`](logs/) | 工作日志：`2026-12-26.md` 等（已脱敏：GPU 服务器地址替换为 `<GPU_HOST>`，端口替换为 `<GPU_PORT>`） |

## 已发布 YouTube 视频（频道 `zhi wu`）

- [AI 视频一整天踩完三个坑：串位、长片崩、小脸糊｜MiniMax H3 实战复盘（中英双语）](https://www.youtube.com/watch?v=A6x1iRXu_74) — 2026-12-29 公开，6:05，对应 `youtube/day20261228/` 与 `notes/2026-12-28-全天技术研究过程复盘-挫折教训与可复用做法.md`
- [H3实战 三定法 小脸 拖影 武打 中英双语](https://www.youtube.com/watch?v=DPZ94TnMVU8) — 2026-12-26 公开，5:31，对应 `notes/2026-12-26-H3三定法.md`

> 频道未做手机号验证时，YouTube 不允许上传自定义缩略图、也不允许描述中可点击外链；在 `youtube.com/verify` 完成 +86 验证后可补传 `thumbnail_*.jpg`。视频已内嵌中英硬字幕与「云智慧」常驻角标。

## 快速上手

```bash
git clone git@github.com:vbmars/h3.git workbuddy-experience
```

- 续做 / 看待办 → `TODO.md`
- 写格斗提示词 / 过闸门 → 读 `skills/h3-fight-pipeline/SKILL.md`
- 直接把格斗 v11 跑起来（新会话/新机器还原） → 读 `skills/h3-fight-pipeline/assets/fight-v11/RESTORE.md`（权重/LoRA/RefMod 清单、插件副本、构建与提交命令）
- 给任意视频加「云智慧」角标 → 看 `brand/README.md`，用 `brand/stamp.py` 的 `stamp(im, x, y, h, name, title, title_en)`
- 复刻双语字幕 + 神经 TTS + 逐图高亮 → 看 `youtube/engine.py`（`base_canvas` / `draw_spot` / `_tts_one` / `render_all`）

## 维护规范

1. **每次用户要求「总结」时，必须把总结上传到本仓库**（`notes/YYYY-MM-DD-主题.md`，并更新 `README.md` 索引与本文件 `notes/` 行）。
2. **每次做完实质工作（不止「总结」）都要回写 `TODO.md`**：勾选完成、新增 `T-xx` 待办、在「交接记录」末尾追加一行（做了什么｜结论｜没做完的｜下一步第一步），再 `exp.py push "..."`。`TODO.md` 是仓库里唯一允许原地改状态的活文档；其余文件只新增/追加。
3. 同时同步可能更新的资产：`skills/`、`brand/`、`youtube/`、`logs/`（改了什么传什么；`exp.py sync-assets` 会把本机权威副本复制进来，先 `git diff` 核对）。
4. 上传前脱敏：不写服务器域名、IP、端口、密码、token、cookie；主机统一 `<GPU_HOST>`，端口统一 `<GPU_PORT>`。`exp.py push` 会自动扫描并中止违规提交。
5. **先同步再改，只增不删（防覆盖）**：
   - 新会话/新工作区第一次上传，先 `git clone git@github.com:vbmars/h3.git`（`exp.py start` 已代劳）；已有副本先 `git pull --rebase origin main`，确认 `git status` 干净再放新文件。
   - 只新增文件或在原文后追加；**不删除、不重写**别人/以前会话的笔记、脚本、资产；要修正旧文件就基于最新版小改动并在 commit message 里写明。
   - **禁止 `git push --force` / `--force-with-lease`、禁止 `git reset --hard` 已推送提交、禁止对已推送历史 `--amend`**；push 被拒（non-fast-forward）说明远端更新，先 `pull --rebase` 合并再推（`exp.py push` 自动重试一次）。
   - 提交前 `git log --oneline -3` 看一眼，提交后 `git ls-remote origin main` 核对远端已前进（`exp.py push` 内置校验）。
6. 推送方式：唯一工作副本 `~/.workbuddy/experience`（SSH key `~/.ssh/id_ed25519`，HTTPS 连接器只读、勿用）。推荐一律走 `exp.py push "说明"`（`python ~/.workbuddy/skills/experience-relay/scripts/exp.py --help`）。
7. 命名：`notes/YYYY-MM-DD-主题.md`；同日多主题加序号后缀；主题不同就是不同文件，天然不会互相覆盖。
