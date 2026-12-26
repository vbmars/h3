# vbmars/h3 — WorkBuddy 实战经验沉淀（MiniMax H3 视频 / 格斗 / 双语技术分享）

每次重要实战的**问题 → 解法 → 效果**、可复用的 Skill、脚本与品牌资产都沉淀在这里，永久保存、跨会话可查。

## 目录

| 路径 | 内容 |
| --- | --- |
| [`notes/`](notes/) | 经验总结：`2026-12-26-H3三定法.md`（三定法：定脸 / 定影 / 定势 + 视频传播与双语字幕工艺 + 踩坑清单） |
| [`skills/h3-fight-pipeline/`](skills/h3-fight-pipeline/) | H3 格斗/动作视频生产 Skill：`SKILL.md` + 5 篇 `references/`（去拖影、小脸、力学与向量、SOP、时间预算）+ 6 个 `scripts/` 闸门/派生脚本 + `assets/`（提示词模板、判分卡） |
| [`brand/`](brand/) | 「云智慧」品牌徽记默认佩戴规范：`README.md`、`stamp.py`、`yunzhihui_logo.png`（透明底 810×492）、`yunzhihui_logo_dark.png` |
| [`youtube/`](youtube/) | 技术分享视频渲染引擎：`engine.py`（底图/卡片/多图 spotlight/edge-tts 词级时间戳/硬字幕合成）、`shots_v3.py`（13 镜文案与旁白）、`run.py`（入口） |
| [`logs/`](logs/) | 工作日志：`2026-12-26.md`（已脱敏：GPU 服务器地址替换为 `<GPU_HOST>`，端口替换为 `<GPU_PORT>`） |

## 快速上手

```bash
git clone git@github.com:vbmars/h3.git workbuddy-experience
```

- 写格斗提示词 / 过闸门 → 读 `skills/h3-fight-pipeline/SKILL.md`
- 给任意视频加「云智慧」角标 → 看 `brand/README.md`，用 `brand/stamp.py` 的 `stamp(im, x, y, h, name, title, title_en)`
- 复刻双语字幕 + 神经 TTS + 逐图高亮 → 看 `youtube/engine.py`（`base_canvas` / `draw_spot` / `_tts_one` / `render_all`）

## 维护规范

1. **每次用户要求「总结」时，必须把总结上传到本仓库**（`notes/YYYY-MM-DD-主题.md`，并在本 README 的 `notes/` 索引中补一行）。
2. 同时同步可能更新的资产：`skills/`、`brand/`、`youtube/`、`logs/`（改了什么传什么）。
3. 上传前脱敏：不写服务器域名、IP、端口、密码、token、cookie；主机统一 `<GPU_HOST>`，端口统一 `<GPU_PORT>`。
4. **先同步再改，只增不删（防覆盖）**：
   - 新会话/新工作区第一次上传，先 `git clone git@github.com:vbmars/h3.git` 得到最新副本；已有副本先 `git pull --rebase origin main`（或 `git fetch && git rebase origin/main`），确认 `git status` 干净再放新文件。
   - 只新增文件或在原文后追加；**不删除、不重写**别人/以前会话的笔记、脚本、资产；要修正旧文件就基于最新版小改动并在 commit message 里写明。
   - **禁止 `git push --force` / `--force-with-lease`、禁止 `git reset --hard` 已推送提交、禁止对已推送历史 `--amend`**；push 被拒（non-fast-forward）说明远端更新，先 `pull --rebase` 合并再推。
   - 提交前 `git log --oneline -3` 看一眼，提交后 `git ls-remote origin main` 核对远端已前进。
5. 推送方式：本机 SSH key `~/.ssh/id_ed25519` 已授权 `vbmars`，在仓库工作副本内 `git add -A && git commit && git push` 即可（HTTPS 连接器只有只读权限，写入一律走 SSH）。
6. 命名：`notes/YYYY-MM-DD-主题.md`；同日多主题加序号后缀；主题不同就是不同文件，天然不会互相覆盖。
