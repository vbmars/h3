---
name: experience-relay
description: 经验接力 / 待办接手 / 总结上传 GitHub。新对话要延续之前的工作（H3 格斗、云智慧视频、三定法、Tela 升级、待办事项）、查看「下一步做什么 / 做到哪了」，或用户说「总结」「沉淀」「上传经验」「传到 github」「交接」时使用。拉起 vbmars/h3 仓库的 TODO.md 与 notes/，结束时把进度与新经验推送回去。
---

# 经验接力（vbmars/h3）

仓库 `git@github.com:vbmars/h3.git`（公开）是跨会话的永久记忆：
- `TODO.md`：**活文档**——当前主线、进行中、P0–P2 待办（`T-xx`）、已定结论、环境入口、交接记录。
- `notes/YYYY-MM-DD-主题.md`：已完成经验（只增不改）。
- `skills/`、`brand/`、`youtube/`、`logs/`：可复用资产与脱敏日志。

工具（唯一入口，自动 clone 到 `~/.workbuddy/experience`）：
```
python ~/.workbuddy/skills/experience-relay/scripts/exp.py start
```

## 开场（每次接手 / 用户提到续做、待办、经验时）

1. 跑 `exp.py start`：会 pull 最新并打印「当前主线 + 未完成待办 + 最近提交」。
2. **首条回复必须贴出握手行**（`exp.py handshake` 输出，形如 `接力握手 | head=xxxxxxx | todo32=xxxxxxxx | 未完成=N | 首条=T-xx …`），让用户一眼核对「真读到了最新仓库」。用户也可在任意终端跑同一命令比对。
3. 按需读 `~/.workbuddy/experience/notes/` 相关笔记与 `skills/`；`skills/h3-fight-pipeline/` 管提示词与四道闸门，`brand/` 管云智慧 logo。
4. 向用户确认要做哪条 `T-xx`（或按其新指令），然后把该条在 `TODO.md` 勾成进行中再开工。

**没接上时的补救**：如果回复里没有握手行、说错当前主线或待办编号，或根本不知道 `~/.workbuddy/experience`、`exp.py`，就是没接上 → 让它读 `~/.workbuddy/skills/experience-relay/SKILL.md` 并重跑 `exp.py start`。

## 收尾（每次做完实质工作 / 用户说「总结」）

1. 新经验写 `notes/YYYY-MM-DD-主题.md`（问题→解法→效果→踩坑；面向没参与过的人）。
2. 更新 `TODO.md`：勾选完成、新增后续待办（继续用 `T-xx` 编号递增）、在「交接记录」末尾追加一行（做了什么｜结论｜没做完的｜下一步第一步）。
3. 若改了本机 `~/.workbuddy/skills/h3-fight-pipeline/`、`~/.workbuddy/assets/brand/`、`research/youtube/{engine,shots_v3,run}.py`，先 `exp.py sync-assets` 再 `git diff` 核对。
4. 推送：`exp.py push "docs: ..."`——脚本自动 pull --rebase、脱敏扫描（命中即中止）、commit、push、ls-remote 校验。

## 铁律

- 只改 `TODO.md` 的状态；`notes/` 等只新增/追加，不删不重写旧内容。
- 禁止 `push --force` / `reset --hard` 已推送提交 / `--amend` 已推送历史；push 被拒就 rebase。
- 仓库公开：**绝不写真实主机名/IP/端口/密码/token/cookie**；主机写 `<GPU_HOST>`、端口 `<GPU_PORT>`。真实连接信息只在本机用户级 `MEMORY.md`。
- 不要把 `docs/` 写成一次性草稿：写进仓库的东西下一会话会当作结论用。
