#!/usr/bin/env python3
"""WorkBuddy 经验接力工具（vbmars/h3 单入口）

用法:
  python exp.py start               # 确保仓库最新 + 打印接手摘要（当前主线 / 未完成待办 / 最近提交）
  python exp.py pull                # 仅拉取（pull --rebase --autostash origin main）
  python exp.py todo                # 只列 TODO.md 里未完成的事项
  python exp.py handshake           # 输出「接力握手」指纹（新对话开场报给你，比对是否读到最新）
  python exp.py sync-assets         # 把本机权威资产复制进仓库（skill / 品牌 / youtube 脚本）
  python exp.py push "提交说明"     # 脱敏扫描 → pull --rebase → commit → push → 校验远端

约定:
  - 唯一工作副本：~/.workbuddy/experience（本机；新机器由本脚本自动 clone）
  - 只有 TODO.md 是可改状态的「活文档」；notes/ 等一律只新增/追加，不删不重写
  - 禁止 force push / reset --hard 已推送提交 / --amend 已推送历史；push 被拒就 rebase 后再推
  - 仓库公开：不得出现真实主机名/IP/端口/密码/token
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO_URL = "git@github.com:vbmars/h3.git"
HOME = os.path.expanduser("~")
REPO = os.environ.get("EXP_REPO", os.path.join(HOME, ".workbuddy", "experience"))
KEY = os.path.join(HOME, ".ssh", "id_ed25519")
WORKSPACE_YOUTUBE = os.environ.get(
    "EXP_YOUTUBE", "C:/Users/Administrator/WorkBuddy/2026-12-23-08-21-13/research/youtube"
)
ENV = dict(
    os.environ,
    GIT_SSH_COMMAND=f'ssh -i "{KEY}" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no -o BatchMode=yes',
)

# 每次新对话开场必须看到的两条硬性操作纪律（用户 2026-12-26 / 12-28 明确要求）
HARD_REMINDER = """【开场硬提醒 · HARD · 每次新对话必读】
  1) 连服务器 / 终端命令必须「一次发一段」：把该次要查的全部内容合并成一段脚本
     一次发出、一次拿回全部结果（如 ssh ... 'bash -s' <<'REMOTE' ... REMOTE；
     本地单条 Bash 用 ; / && 串联）。禁止「先测连通→再看目录→再查进程→再查接口」
     拆成多条短命令；禁止因引号/转义报错连发补丁式短命令；失败先诊断，整理成
     一段完整命令再发。同一目标（如同一台远程机）的探测命令 ≤ 1 条。
  2) 用任何 Skill / 工具 / 模型前先翻官网使用说明与官方示例配方（含输入素材要求、
     模式互斥与禁忌），参数按官方推荐区间落值；偏离官方区间须先说明并获认可。
  3) 凡生产/渲染视频默认左上角常驻「云智慧」品牌署名（见 brand/README.md）。"""
HARD_REMINDER_SHORT = "【硬提醒】连服务器/终端一次发一段命令（合并成一段脚本，同一目标探测 ≤1 条）；用工具前先翻官网使用说明、参数按官方推荐再上机。"

# 公开仓库脱敏扫描：命中任何一条即中止 push
SECRET_PATTERNS = [
    (r"root@[\w.-]+", "远程登录串"),
    (r"de566|chenyu|gz13\.", "GPU 主机标识"),
    (r"\b25505\b", "GPU SSH 端口"),
    (r"password\s*[:=]\s*\S+", "password"),
    (r"(?:api[_-]?key|token)\s*[:=]\s*[\w-]{12,}", "token/key"),
    (r"sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}", "密钥前缀"),
]
SCAN_SKIP = {"relay/exp.py"}  # 规则文本本身含示例关键字
TEXT_EXT = {".md", ".py", ".txt", ".json", ".sh", ".srt", ".ass", ".yml", ".yaml", ".toml"}


def git(*args, check=True, capture=True):
    p = subprocess.run(
        ["git", "-C", REPO, *args],
        env=ENV,
        capture_output=capture,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and p.returncode != 0:
        sys.stderr.write((p.stderr or p.stdout or "").strip() + "\n")
        raise SystemExit(f"git {' '.join(args)} 失败（exit {p.returncode}）")
    return p


def ensure():
    if not os.path.isdir(os.path.join(REPO, ".git")):
        os.makedirs(os.path.dirname(REPO), exist_ok=True)
        print(f"[clone] {REPO_URL} -> {REPO}")
        p = subprocess.run(
            ["git", "clone", "-q", REPO_URL, REPO], env=ENV, text=True, encoding="utf-8", errors="replace"
        )
        if p.returncode != 0:
            raise SystemExit("clone 失败：检查 ~/.ssh/id_ed25519 是否已加入 GitHub（ssh -T git@github.com）")


def pull():
    ensure()
    # 不传显式 origin main：PortableGit 下 git pull --rebase origin main 会解析成 rebase 多个分支
    p = git("pull", "--rebase", "--autostash", check=False)
    if p.returncode != 0:
        sys.stderr.write((p.stderr or p.stdout or "").strip() + "\n")
        raise SystemExit("pull --rebase 失败：可能有冲突，手工解决后 `git rebase --continue`，不要 reset --hard")


def read_todo():
    path = os.path.join(REPO, "TODO.md")
    if not os.path.isfile(path):
        return ""
    return open(path, encoding="utf-8").read()


def print_todo(only_open=True):
    txt = read_todo()
    if not txt:
        print("(仓库里还没有 TODO.md)")
        return 0
    open_cnt = 0
    in_done = False
    for line in txt.splitlines():
        if line.startswith("## "):
            in_done = ("已完成" in line) or ("归档" in line)
            if not only_open or not in_done:
                print(line)
            continue
        if line.strip().startswith("- [ ]"):
            open_cnt += 1
            print(line)
        elif (not only_open) or (not in_done and line.strip() and not line.startswith(">")):
            print(line)
    return open_cnt


def cmd_start():
    pull()
    print("=" * 68)
    print(HARD_REMINDER)
    print("-" * 68)
    print(f"仓库: {REPO}   分支: main")
    print("最近提交:")
    print(git("log", "--oneline", "-5").stdout.rstrip())
    print("-" * 68)
    print("【接手摘要】TODO.md：")
    print_todo(only_open=True)
    print("-" * 68)
    print("相关经验在 notes/ 与 skills/；收尾时务必：更新 TODO.md 状态/交接记录 → 新增 notes → exp.py push \"...\"")


def cmd_handshake():
    pull()
    raw = open(os.path.join(REPO, "TODO.md"), "rb").read()
    txt = raw.decode("utf-8", "replace")
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    digest = hashlib.sha256(raw).hexdigest()[:8]
    opens = [ln.strip() for ln in txt.splitlines() if ln.strip().startswith("- [ ]")]
    first = ""
    if opens:
        m = re.search(r"T-\d+", opens[0])
        first = (m.group(0) if m else "") + " " + re.sub(r"\s+", " ", opens[0].lstrip("- [ ] "))[:34]
    print(f"接力握手 | head={head} | todo32={digest} | 未完成={len(opens)} | 首条={first}")
    print(HARD_REMINDER_SHORT)


def cmd_todo():
    ensure()
    print_todo(only_open=True)


def cmd_sync_assets():
    ensure()
    pairs = []
    for skill_name in ("h3-fight-pipeline", "h3-long-video"):
        src_skill = os.path.join(HOME, ".workbuddy", "skills", skill_name)
        if os.path.isdir(src_skill):
            pairs.append((src_skill, os.path.join(REPO, "skills", skill_name)))
    src_brand = os.path.join(HOME, ".workbuddy", "assets", "brand")
    for f in ["README.md", "stamp.py", "yunzhihui_logo.png", "yunzhihui_logo_dark.png"]:
        pairs.append((os.path.join(src_brand, f), os.path.join(REPO, "brand", f)))
    for f in ["engine.py", "shots_v3.py", "run.py"]:
        pairs.append((os.path.join(WORKSPACE_YOUTUBE, f), os.path.join(REPO, "youtube", f)))
    expanded = []
    for src, dst in pairs:
        if os.path.isdir(src):
            for dp, dn, fn in os.walk(src):
                dn[:] = [d for d in dn if d != "__pycache__"]
                for f in fn:
                    fp = os.path.join(dp, f)
                    expanded.append((fp, os.path.join(dst, os.path.relpath(fp, src))))
        else:
            expanded.append((src, dst))
    pairs = expanded
    n = 0
    for src, dst in pairs:
        if not os.path.isfile(src):
            print(f"[skip] 本机不存在: {src}")
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        same = os.path.isfile(dst) and open(src, "rb").read() == open(dst, "rb").read()
        if not same:
            shutil.copy2(src, dst)
            print(f"[copy] {os.path.relpath(dst, REPO)}")
            n += 1
    # 清理 skill 目录里的缓存
    for dp, dn, _ in os.walk(os.path.join(REPO, "skills")):
        for d in list(dn):
            if d == "__pycache__":
                shutil.rmtree(os.path.join(dp, d), ignore_errors=True)
                dn.remove(d)
    print(f"资产同步完成，更新 {n} 个文件（请检查 git diff 后再 push）")


def scan_secrets():
    names = git("diff", "--cached", "--name-only", "--diff-filter=ACMR").stdout.splitlines()
    hits = []
    for name in names:
        rel = name.replace("\\", "/").strip()
        if not rel or rel in SCAN_SKIP:
            continue
        if os.path.splitext(rel)[1].lower() not in TEXT_EXT:
            continue
        fp = os.path.join(REPO, rel)
        if not os.path.isfile(fp):
            continue
        for i, line in enumerate(open(fp, encoding="utf-8", errors="ignore"), 1):
            for pat, label in SECRET_PATTERNS:
                if re.search(pat, line, re.I):
                    hits.append((rel, i, label, line.strip()[:100]))
    if hits:
        print("!! 脱敏扫描命中，已中止 push：")
        for rel, i, label, snippet in hits:
            print(f"  {rel}:{i} [{label}] {snippet}")
        return False
    return True


def cmd_push(msg):
    ensure()
    pull()
    git("add", "-A")
    if not scan_secrets():
        git("reset", check=False)  # 仅取消暂存，不改工作区
        raise SystemExit(2)
    staged = git("diff", "--cached", "--quiet", check=False)
    if staged.returncode == 0:
        print("没有需要提交的改动。")
    else:
        msg = msg or f"chore: 经验接力 {time.strftime('%Y-%m-%d %H:%M')}"
        git("commit", "-q", "-m", msg)
        print("commit:", git("log", "--oneline", "-1").stdout.strip())
    p = git("push", "origin", "main", check=False)
    if p.returncode != 0:
        print("[retry] push 被拒（远端有新提交）→ pull --rebase 后重推")
        pull()
        p = git("push", "origin", "main", check=False)
        if p.returncode != 0:
            sys.stderr.write((p.stderr or p.stdout or "").strip() + "\n")
            raise SystemExit("push 失败：请手工检查 git status / git log")
    local = git("rev-parse", "HEAD").stdout.strip()
    remote = git("ls-remote", "origin", "main").stdout.split()
    ok = bool(remote) and remote[0] == local
    print(f"push {'成功' if ok else '未确认'}  本地={local[:7]}  远端={remote[0][:7] if remote else '?'}")
    if not ok:
        raise SystemExit("远端 HEAD 与本地不一致，请检查")


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, rest = args[0], args[1:]
    if cmd == "start":
        cmd_start()
    elif cmd == "pull":
        pull()
        print("pull 完成:", git("log", "--oneline", "-1").stdout.strip())
    elif cmd == "todo":
        cmd_todo()
    elif cmd == "handshake":
        cmd_handshake()
    elif cmd == "sync-assets":
        cmd_sync_assets()
    elif cmd == "push":
        cmd_push(" ".join(rest).strip())
    else:
        raise SystemExit(f"未知命令 {cmd}，见 --help")


if __name__ == "__main__":
    main()
