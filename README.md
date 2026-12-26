# vbmars/h3 — WorkBuddy 实战经验沉淀（MiniMax H3 视频 / 格斗 / 双语技术分享）

每次重要实战的**问题 → 解法 → 效果**、可复用的 Skill、脚本与品牌资产都沉淀在这里，永久保存、跨会话可查。

## 直接能读的

- [`notes/2026-12-26-H3三定法.md`](notes/2026-12-26-H3三定法.md) —— 本轮核心总结：三定法（定脸 / 定影 / 定势）+ 视频传播与双语字幕工艺 + 踩坑清单

## 完整资料包（压缩归档）

其余文件（Skill 全文、闸门脚本、渲染引擎、品牌资产脚本、脱敏日志）在 `archive/` 里，分卷 base64 存放：

```bash
cat archive/2026-12-26-bundle.tar.xz.b64.part-* | tr -d '\r\n' | base64 -d > bundle.tar.xz
tar -xJf bundle.tar.xz -C ./workbuddy-experience && ls -R workbuddy-experience
```

解压后的目录：

| 路径 | 内容 |
| --- | --- |
| `notes/` | 经验总结（本文档同款） |
| `skills/h3-fight-pipeline/` | H3 格斗/动作视频生产 Skill：`SKILL.md` + 5 篇 references + 6 个闸门/派生脚本 + 提示词模板/判分卡 |
| `brand/` | 「云智慧」品牌徽记默认佩戴规范（`README.md`、`stamp.py`） |
| `youtube/` | 视频渲染引擎 `engine.py`、13 镜分镜 `shots_v3.py`、入口 `run.py` |
| `logs/2026-12-26.md` | 当日工作日志（已脱敏：GPU 服务器地址替换为 `<GPU_HOST>`） |

> 说明：PNG 原徽记（`yunzhihui_logo.png` / `yunzhihui_logo_dark.png`）体积大，未入包；本机永久位置 `~/.workbuddy/assets/brand/`，源文件 `calculus-scripts/publish-kit/云标志_Wz定稿_透明.png`。

## 维护规范（写入长期规范）

1. **每次用户要求「总结」时，必须把总结上传到本仓库**（`notes/YYYY-MM-DD-主题.md` 直接放，或并入压缩包并在 README 索引）。
2. 上传前脱敏：不写服务器域名、IP、密码、token、cookie；主机统一写作 `<GPU_HOST>`。
3. 命名：`notes/YYYY-MM-DD-主题.md`；同日多主题加序号后缀。
4. 大文件/二进制：`tar -cJf` 后 base64 分卷（每卷 4 字符对齐），README 写清一行恢复命令。

## 常用入口

- 写格斗提示词 / 过闸门：`skills/h3-fight-pipeline/SKILL.md`
- 给任意视频加「云智慧」角标：`brand/README.md` + `brand/stamp.py`
- 复刻双语字幕 + 神经 TTS + 逐图高亮：`youtube/engine.py`（`base_canvas` / `draw_spot` / `_tts_one` / `render_all`）
