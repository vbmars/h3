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
4. 推送方式：本机 SSH key `~/.ssh/id_ed25519` 已授权 `vbmars`，在仓库工作副本内 `git add -A && git commit && git push` 即可（HTTPS 连接器只有只读权限，写入一律走 SSH）。
5. 命名：`notes/YYYY-MM-DD-主题.md`；同日多主题加序号后缀。
