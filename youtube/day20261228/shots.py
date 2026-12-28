# -*- coding: utf-8 -*-
"""2026-12-28 全天技术研究复盘：挫折、教训与可复用做法（中英双语 YouTube 技术分享）。"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import engine as E

E.A = HERE / "assets"
E.OUT = HERE / "tech_video"
E.OUT.mkdir(parents=True, exist_ok=True)
E.LOGO_PNG = E.A / "logo_yunzhihui.png"
E._LOGO_CACHE.clear()
E.BRAND_CN = "MiniMax H3 实战  ·  多人 / 长片 / 小脸"
E.BRAND_EN = "  ·  MiniMax H3 in Practice"

F, A = E.F, E.A
CYAN, ORANGE, GREEN, RED, WHITE, MUTED, VIOLET = E.CYAN, E.ORANGE, E.GREEN, E.RED, E.WHITE, E.MUTED, E.VIOLET


def spot(**kw):
    kw["kind"] = "spot"
    kw["narr"] = "".join(s["say"] for s in kw["stages"])
    kw["narr_en"] = " ".join(s["say_en"] for s in kw["stages"])
    return kw


def _discipline_card(im, d):
    E.draw_bullets(d, [
        ("1", "参数先查官方推荐值，再上机；偏离区间须先说明并获认可",
         "Look up official recommended values before running; justify any deviation first", RED),
        ("2", "远程与终端探测合并成一段脚本，一次发出、一次拿回全部结果",
         "Batch all remote/shell checks into one script — one send, one complete result", ORANGE),
        ("3", "验收固定四件套：同帧 1:1、帧差、YuNet 脸高、ROI 拉普拉斯",
         "Fixed QC quartet: 1:1 crop, frame delta, YuNet face height, ROI Laplacian", CYAN),
        ("4", "GitHub 顶部每日开工状态 + 每次实验先审计底盘与唯一变量",
         "Daily start-of-day snapshot on GitHub + baseline & single-variable audit", GREEN),
    ], y=224, sz=34, sz_en=22, gap=66)


def _upper_bound_card(im, d):
    E.draw_table(d, ["档位 Tier", "耗时 / 峰值显存", "小脸 ROI 锐度", "结论 Verdict"], [
        [("BASE", "960×544"), ("52s / 22.99 GiB", ""), ("119.04", ""), ("基线", "Baseline")],
        [("2K :x2", "1920×1088"), ("79s / 23.76 GiB", ""), ("252.04", "", GREEN),
         ("画质最优", "Best quality", GREEN)],
        [("4K :x4", "3840×2176"), ("240s / 30.62 GiB", ""), ("188.64", "", RED),
         ("硬件上限，非最优", "Hardware ceiling, not best", ORANGE)],
    ], colw=[340, 460, 340, 540], sz=28, sz_en=20, hdr=56, pad=18, hmin=118)
    E.draw_footer_note(d, "stage-2 只有 2 步：4K 只是把同样的信息铺到 4 倍像素，缩回后反而更软",
                       "Stage-2 has only 2 steps: 4K spreads the same information over 4× pixels, and softens after downscaling.",
                       CYAN)


SHOTS = [
    # 00 HOOK
    spot(ch=("00", "Hook", "开场"), title="一天踩完三个坑：串位 · 长片崩 · 小脸糊",
         title_en="One day, three traps: identity swaps, falling-apart long clips, blurry small faces",
         accent=CYAN, min_dur=6,
         tiles=[
             dict(img=str(A / "a2_overview.jpg"), lab="① 七人身份串位", lab_en="Identity swaps", col=RED,
                  cap="人数、座位、房间越到后面越乱", cap_en="Count, seats and room drift as the clip goes on"),
             dict(img=str(A / "dolly_faces.jpg"), lab="② 远处小脸糊", lab_en="Small faces melt", col=ORANGE,
                  cap="镜头一拉远，24–39px 的脸先糊", cap_en="Pull the camera back and 24–39 px faces go first"),
             dict(img=str(A / "maxres_2k_vs_4k.jpg"), lab="③ 4K 也救不了", lab_en="Even 4K cannot fix it", col=VIOLET,
                  cap="拉到 4K，缩回来锐度反而不如 2K", cap_en="Upscale to 4K, downscale back — sharper at 2K"),
         ],
         sum_cn="这不是模型不够强，是归因和方法一步步走偏",
         sum_en="This is not a weak model — it is one wrong diagnosis after another",
         stages=[
             dict(focus=None,
                  say="这是一整天的技术复盘：同一个模型、同一张底模，从早上到下午，我们连着踩了三个坑。",
                  say_en="This is a full-day technical post-mortem. Same model, same checkpoint — and three traps in a row."),
             dict(focus=0,
                  say="第一个：七个人同框，脸和座位会互相串。",
                  say_en="First: seven people in one frame, and faces and seats start swapping."),
             dict(focus=1,
                  say="第二个：拉远之后，远处那几张小脸糊成一团。",
                  say_en="Second: pull back, and the distant small faces turn to mush."),
             dict(focus=2,
                  say="第三个最打脸：我们把分辨率拉到四 K，缩回来一看，锐度反而不如二 K。",
                  say_en="Third, and most humbling: we pushed to 4K, scaled back, and it was less sharp than 2K."),
             dict(focus=None,
                  say="今天真正值钱的不是最后的配方，是中间那些被推翻的判断和两条硬纪律。",
                  say_en="What is valuable today is not the final recipe — it is the overturned diagnoses and two hard rules."),
         ]),

    # 01 BASELINE
    dict(kind="card", ch=("01", "Baseline", "底盘"), title="先把底盘钉死：全程 handtie，没换过",
         title_en="Pin the baseline first: handtie throughout, never swapped", accent=CYAN, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("底模", "handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed · 全程唯一",
              "One checkpoint for the entire day: handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed", CYAN),
             ("无附加", "没有 pika LoRA；生成链路单采样节点，无 ControlNet、无叠加参考",
              "No pika LoRA; a single sampler node, no ControlNet, no extra reference nodes", GREEN),
             ("环境", "32GB vGPU；0.5.22 与平行安装的 0.6.1 共存，未原地升级",
              "32 GB vGPU; 0.5.22 and a parallel 0.6.1 install coexisted, no in-place upgrade", ORANGE),
             ("目标", "七人婚礼：人数、座位、房间、桌椅、服装、表情全程固定",
              "Seven-person wedding: count, seats, room, furniture, wardrobe and expressions locked", VIOLET),
         ], y=224, sz=34, sz_en=22, gap=66),
         note="先审计底盘再谈变量：否则你根本不知道是哪一项改动起了作用",
         note_en="Audit the baseline before discussing variables, or you cannot tell what actually changed.",
         narr="开始之前先把底盘钉死。全天底模只有一个，叫 handtie；没有挂 pika LoRA，生成链路就一个采样节点，没有 ControlNet 或额外参考节点。三十二 G 显卡上，零五二二和后来平行装的零六一共存，没有原地升级。目标很硬：七个人，人数、座位、房间、桌椅、服装、表情，全程不许变。",
         narr_en="First, pin the baseline. One checkpoint all day: handtie. No pika LoRA; a single sampler node, no ControlNet or extra reference nodes. On a 32 GB card, 0.5.22 and a later parallel 0.6.1 install coexisted — no in-place upgrade. The target is strict: seven people, with count, seats, room, furniture, wardrobe and expressions locked throughout."),

    # 02 IDENTITY ROOT CAUSE
    dict(kind="card", ch=("02", "Identity", "串位"), title="串位不是 RefMod 打架：我们一开始归错了因",
         title_en="Identity swaps were not RefMods fighting — our first diagnosis was wrong", accent=RED, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("原判断", "7 个 RefPack / RefMod 一起挂，互相竞争导致换脸",
              "Initial guess: seven RefPacks / RefMods compete and swap faces", RED),
             ("真主因", "提示词语义塌缩：3–7 号被笼统写成 friends and family",
              "Real cause: semantic collapse — characters 3–7 were lumped as 'friends and family'", ORANGE),
             ("次因", "全景合照没有真正接进视频段，座位只靠文字想象",
              "Secondary: the group photo was not fed into the video segment; seats existed only in text", CYAN),
             ("A/B2/B", "三组单变量证明：首帧真锚锁构图，RefMod 只是冗余保险，身份闸 7/7",
              "Three-way A/B2/B: the first-frame anchor locks layout; RefMod is redundancy, 7/7 identity gate", GREEN),
         ], y=224, sz=33, sz_en=21, gap=66),
         note="修正已同步进 h3-face-melt-resolution.md §7–9：站位锁定优先，身份参考是保险",
         note_en="Corrected in h3-face-melt-resolution.md §7–9: lock positions first; identity refs are backup.",
         narr="第一个坑，串位。我们一开始怪七个 RefMod 互相打架，做了 A、B2、B 三组单变量才推翻自己：真正的主因是提示词语义塌缩，三到七号被一句 friends and family 糊过去，模型当然互换面孔。第二个原因是那张全景合照根本没接进视频段。首帧真锚加逐人座位表才是主解，RefMod 只是冗余保险，三组身份闸全部七比七。",
         narr_en="Trap one: identity swaps. We first blamed seven competing RefMods. Three single-variable runs, A, B2 and B, proved us wrong. The real cause was prompt semantic collapse: characters three through seven were lumped into 'friends and family', so of course faces swapped. Second, the group photo was never actually fed into the video. A true first-frame anchor plus a per-person seat table is the main fix; RefMod is just redundancy. All three runs passed a 7/7 identity gate."),

    # 03 IDENTITY METHOD
    dict(kind="image", ch=("02", "Identity", "定人"), title="定人做法：首帧全景真锚 + 逐人座位表",
         title_en="Lock identity: true first-frame anchor + per-person seat table", accent=GREEN, min_dur=6,
         media=str(A / "a2_overview.jpg"),
         note="A2 底座 24 帧总览：7/7 站位与服装固定 · 无第 8 人 · 无傻笑 · 桌椅全程不动",
         note_en="A2 base, 24-frame overview: 7/7 fixed seats and outfits, no 8th person, no silly grins, furniture static.",
         narr="做法就三件事：先画一张干净的全景合照钉住人数、座位和房间；提示词从左到右给每个人写死发型、衣服和站位，每一拍逐字复用；最后加正向人数闸，exact seven people、no eighth person——因为采样器没有负向端口，靠 negative prompt 没用。这张总览是后面 A2 底座的二十四帧，全程七比七。",
         narr_en="Three steps. First, generate one clean group photo that pins count, seats and room. Second, write a left-to-right seat table with each person's hair, outfit and fixed spot, repeated verbatim in every beat. Third, add a positive count gate — EXACTLY SEVEN PEOPLE, NO EIGHTH PERSON — because the sampler has no negative prompt port. This is the 24-frame overview of the A2 base: 7/7 all the way."),

    # 04 LONGFILM ROOT CAUSE
    dict(kind="card", ch=("03", "Long film", "长片"), title="椅子飞走、桌子自己出现：路线选错，不是提示词",
         title_en="Flying chairs and phantom tables: wrong pipeline, not a prompt typo", accent=ORANGE, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("旧做法", "5 段独立生成 + 首尾图片锚 + 外部拼接，latent 完全断开",
              "Five independent segments, first/last image anchors, external concat — latent fully broken", RED),
             ("后果", "段尾硬拉向下一段锚图 → 补出长桌、椅子移位，接缝帧差为段内 10–13×",
              "Tail forced toward the next anchor → phantom tables, flying chairs, 10–13× seam jump", RED),
             ("正解 A", "整镜一次窗口化：141 帧窗 / 39 重叠 / warmup:2:5 / local",
              "Single render with internal windows: 141 / 39 / warmup:2:5 / local", GREEN),
             ("实测", "接缝帧差 0.38–1.56×；--extend 两段续接也验证桌椅不动",
              "Seam delta 0.38–1.56×; a two-clip --extend test also kept furniture static", GREEN),
         ], y=224, sz=32, sz_en=21, gap=66),
         note="提示词反复写 table / chair 不是根因，只是放大器；旧片既没用 --extend，也没走 A 路线",
         note_en="Repeating table/chair in the prompt is an amplifier, not the cause; the old clip used neither --extend nor route A.",
         narr="第二个坑，长片里椅子飞走、桌子反复自己冒出来。用户问是技术偏差还是提示词问题，答案是路线选错：旧片用五段独立生成，靠首尾两张静态图拉齐，段与段之间潜空间完全断开，段尾被硬拉向下一段锚图，模型就补出一张长桌。接缝帧差是段内正常的十到十三倍。换成 A 路线，一次渲染内部窗口化，接缝降到零点几倍，桌椅全程稳定。",
         narr_en="Trap two: chairs flying away and tables appearing out of nowhere. The user asked whether it was a technical deviation or a prompt problem. It was the wrong pipeline. The old clip used five independent segments tied together by two still images, with latent state completely broken between them; the tail was pulled toward the next anchor, so the model invented a long table. Seam delta was ten to thirteen times normal. Route A — one render with internal windowing — brought seams down below 1.5× and kept furniture static."),

    # 05 A1 FAILURE
    dict(kind="image", ch=("03", "Long film", "翻车"), title="A 路线第一版也不过：漏锁了机位和景别",
         title_en="Route A v1 still failed: camera and framing were not locked", accent=RED, min_dur=6,
         media=str(A / "story15_a_ff_overview.jpg"),
         note="A1 实测：家具稳、无第 8 人，但约 10s 丢 2/4 号只剩 5 人，机位暗中推近再拉远",
         note_en="A1: furniture stable and no 8th person, but around 10 s characters 2 and 4 vanish and the camera creeps in.",
         narr="但 A 路线第一版也没过。我只锁了人数、道具和表情，没锁机位和景别。结果家具是稳了，第十秒左右却丢了二号、四号，只剩五个人，末段二号又贴回新娘身边，机位还悄悄推近再拉远。这一版直接判不通过，不拿去交差。",
         narr_en="But route A v1 did not pass either. I locked count, props and expressions, but forgot camera and framing. Furniture held steady, yet around ten seconds characters two and four vanished, leaving five people; later character two drifted back beside the bride, and the camera crept in and back out. Rejected — not shipped."),

    # 06 A2 FIX CODE
    dict(kind="code", ch=("03", "Long film", "修正"), title="A2 修正：社区口碑写法，锚句逐拍逐字复用",
         title_en="A2 fix: community-proven anchor lines repeated verbatim in every beat", accent=GREEN, min_dur=6,
         lines=[
             ("[CAMERA LOCK]   LOCKED WIDE SHOT from hall entrance; 35mm; level horizon", GREEN),
             ("                no dolly / no push-in / no pull-back / no zoom / no cut", GREEN),
             ("[CONSISTENCY LOCK]  EXACTLY SEVEN PEOPLE + per-person seat table", CYAN),
             ("[PROPS LOCK]    every table / chair / centerpiece stays at exact position", CYAN),
             ("[BEHAVIOUR LOCK] calm closed-lip faces; no laugh / grin / smile / wave", ORANGE),
             ("ROOT CAUSE OF GRINS: old anchor images were generated with 'laughing and waving'", RED),
         ], lh=64, sz=26,
         note="24 帧总览 7/7 · 桌椅站位全程固定 · 无第 8 人无傻笑 · 边界帧差 0.38 / 1.56 / 0.74×",
         note_en="24-frame overview 7/7 · fixed seats & furniture · no 8th person or grin · seam ratios 0.38 / 1.56 / 0.74×.",
         narr="查了社区评价好的写法，补了四条锁：机位锁、人物锁、道具锁、行为锁，而且每一拍逐字复用，不许临场改写。还有一条最容易漏：之前满屏莫名的傻笑，病根根本不在提示词，而在旧锚图本身就是用 laughing and waving 生成的，尾帧会硬把它拉回来。重做干净锚图加禁笑词表，A2 才彻底过了。",
         narr_en="Community-praised practice gave four locks: camera, consistency, props, behaviour — repeated verbatim in every beat, never improvised. And the easiest thing to miss: the silly grins were not in the video prompt. The old anchor images themselves were generated with 'laughing and waving', and the tail anchor pulled them right back. Regenerating clean anchors plus a banned-word list finally made A2 pass."),

    # 07 FACE FAILURE MATRIX
    dict(kind="card", ch=("04", "Small faces", "小脸"), title="最曲折的一天：小脸修复的连续失败",
         title_en="The hardest track: a chain of failed small-face fixes", accent=RED, min_dur=6,
         build=lambda im, d: E.draw_table(d, ["方法 Method", "实测设置", "结果 Result", "判定"], [
             [("facefix 0.45", ""), ("HandTie · euler10", ""), ("PSNR 39.12dB，但五官几乎没变实", ""), ("失败", "No visible gain", RED)],
             [("全幅 2K", "facefix"), ("跨帧 mask 并集撑满 1920×1088", ""), ("23 分钟未落盘、31.7GiB", ""), ("停掉", "Killed", RED)],
             [("后排固定带", "1312×352"), ("denoise 0.55 · 250s", ""), ("略清楚，零副作用", ""), ("不足", "Not enough", ORANGE)],
             [("官方 0.65", "Official recipe"), ("feather12 + spark + refmod", ""), ("局部更清，全片仍被判无提升", ""), ("叫停", "Stopped", RED)],
             [("SeedVR2", "Post upscale"), ("1088 + block swap", ""), ("发丝礼服更锐，小脸依旧软", ""), ("只锐化", "Sharpen only", ORANGE)],
         ], colw=[320, 430, 610, 320], sz=23, sz_en=17, hdr=50, pad=12, hmin=96),
         narr="接下来是今天耗时最多的一条线：远处小脸。我们试了低去噪的 facefix，试了把 mask 收窄成后排固定带，试了官方文档里零点六五加羽化十二加 spark 加 RefMod 的全套配方，试了 SeedVR2 事后超分，也试过二兆像素原生重渲。结果要么几乎没变化，要么脑补出笑意，要么把整幅画面拖进二十三分钟还没出片。用户最后一句：提升了个屁，都停下来。",
         narr_en="Next came the longest track: distant small faces. We tried low-denoise facefix, a narrow rear-row mask strip, the full official recipe with 0.65 denoise, feather 12, spark and RefMod, SeedVR2 post upscaling, and native 2MP re-render. Either nothing visibly changed, or faces were hallucinated into grins, or a full-frame rerender ran 23 minutes without finishing. The user's verdict: stop it all."),

    # 08 HARD RULES
    dict(kind="card", ch=("04", "Lesson", "纪律"), title="被叫停之后，立下两条硬纪律",
         title_en="After the stop-order: two hard rules written into memory", accent=ORANGE, min_dur=6,
         build=_discipline_card,
         note="任何参数上机前先读官方 CLI help / docs / release notes 推荐区间，脚本标注出处",
         note_en="Read official CLI help / docs / release notes before choosing any parameter, and cite the source in the script.",
         narr="复盘下来，最该挨骂的不是模型，是我自己。第一，facefix 我自造了零点四五的去噪，官方推荐是零点五五到零点七五，低于区间当然几乎不改五官；零六一第一次还漏传了 prompt 直接报错。从现在起，任何参数先查官方推荐再上机。第二，远程探测别一条一条挤牙膏，合成一段脚本一次发、一次拿回全部结果。两条都写进了长期记忆和 GitHub 规范。",
         narr_en="The fault was not the model — it was me. First, I invented a 0.45 facefix denoise when the official recommendation is 0.55 to 0.75; below the range, of course it barely changed anything. My first 0.6.1 run also omitted --prompt and failed outright. From now on, check official recommended values before running anything. Second, stop dribbling out one remote check at a time — batch them into one script. Both are now hard rules in long-term memory and on GitHub."),

    # 09 OFFICIAL RECIPE
    dict(kind="code", ch=("05", "Breakthrough", "转机"), title="转机：平行装 0.6.1，按官方 §10b 做潜空间两阶段",
         title_en="Turning point: parallel 0.6.1 + official §10b two-stage latent upscaler", accent=GREEN, min_dur=6,
         lines=[
             ("--checkpoint handtie...int8_minmaxxed.safetensors --quant dit=int8 --quant text=int8", WHITE),
             ("--spark on --spark-warmup 0 --size 960x544 --frames 73 --steps 8", CYAN),
             ("--prompt @prompt.txt        # 必填；@file 避免长文本 shell 转义报 unexpected One", ORANGE),
             ("--latent-upscaler minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors", GREEN),
             ("                  :6+2:size=1920x1088", GREEN),
             ("# 硬约束：:6+2 要求 steps=8；与窗口化 / facefix / denoise<1 互斥", RED),
         ], lh=60, sz=24,
         note="先读官方 docs/cli.md §10b → 再 dry-run --explain → 最后实跑；0.5.22 无此 flag，不动原环境",
         note_en="Read official docs/cli.md §10b → dry-run --explain → then render; 0.5.22 lacks this flag, left untouched.",
         narr="转机来自老老实实读文档。查到最新正式版是零六一，没有专门修小脸的新功能，但零点五二四起引入了原生 latent upscaler 两阶段潜空间放大，本机零五二二没有这个参数。于是平行装了零六一，不动原环境，严格照官方第十 b 节：六加二拆分要求八步、开 spark 零预热、prompt 必须用 @file，并且和窗口化互斥。先用 dry-run 校验，再实跑。",
         narr_en="The turnaround came from actually reading the docs. The latest release, 0.6.1, adds no face-specific feature, but 0.5.24 introduced a native two-stage latent upscaler that 0.5.22 lacks. So we installed 0.6.1 in parallel, leaving the original environment untouched, and followed official section 10b strictly: 6+2 split requires 8 steps, spark on with zero warmup, --prompt via @file, and no windowing. Dry-run first, then render."),

    # 10 TWO CONTROLS
    spot(ch=("05", "Controls", "对照"), title="两次质疑，逼出真正的压力测试",
         title_en="Two challenges forced the real stress test", accent=ORANGE, min_dur=6,
         tiles=[
             dict(img=str(A / "lu3s_faces.jpg"), lab="① 静止版：人都没动", lab_en="Still: nobody moves", col=RED,
                  cap="帧差仅 0.42 / 0.45，只是高分辨率静帧精修", cap_en="Frame delta 0.42/0.45 — just high-res still refinement"),
             dict(img=str(A / "chase_faces.jpg"), lab="② 追逐版：脸不够小", lab_en="Chase: faces not small", col=ORANGE,
                  cap="帧差 8.94，可腰上中景脸本来就大", cap_en="Delta 8.94, but waist-up medium shot has large faces"),
         ],
         sum_cn="第一次补了动态，第二次补了极端小脸——缺一不可",
         sum_en="First added motion, then added extreme small faces — both were necessary",
         stages=[
             dict(focus=0,
                  say="第一次三秒对照，小脸确实补实了，拉普拉斯涨了百分之八十七。可用户一眼看穿：人都没动，帧差只有零点四二，这等于高分辨率静帧精修。",
                  say_en="The first three-second test did sharpen small faces, up 87% in Laplacian. But the user saw through it: nobody moved, frame delta was just 0.42 — essentially high-resolution still refinement."),
             dict(focus=1,
                  say="于是照追逐打闹那组补动态，帧差涨了二十倍，不拖影不闪脸。用户又指出：那是腰上中景，脸不算极端小。",
                  say_en="So we reran the chase segment with real motion — twenty times the delta, no smear or flicker. Then the user pointed out: that is a waist-up shot, the faces are not extremely small."),
             dict(focus=None,
                  say="两次质疑都成立。于是换提示词：一镜到底，镜头由近拉远，让同一条片里脸从大变小。",
                  say_en="Both challenges were valid. So we changed the prompt: one continuous physical dolly-out, so faces shrink from large to tiny inside the same shot."),
         ]),

    # 11 DOLLY OUT VIDEO
    dict(kind="video", ch=("05", "Stress test", "终判"), title="由近拉远 3 秒：YuNet 实测脸高 123px → 24px",
         title_en="3-second dolly-out: YuNet face height 123 px → 24 px", accent=CYAN, min_dur=10,
         media=str(A / "dollyout_2k.mp4"),
         note="YuNet 脸高 54–123 → 24–39px · 帧差中位 10.54 · 首末差 57.28 · 7/7 桌椅不动",
         note_en="YuNet face height 54–123 → 24–39 px · median delta 10.54 · first-last 57.28 · 7/7 static furniture.",
         narr="这就是第三次对照：一镜物理后拉，起点只有新郎新娘中近景，三秒退到七人分散全景。Yunet 逐帧量出来，脸高从五十四到一百二十三像素，缩到二十四到三十九像素，首末帧差五十七， motion 是真的。两阶段放大这一路全程不崩，身份、站位、桌椅都不动，末段人脸带锐度翻倍。但说实话，二十四像素的脸，肉眼只是略清楚一点，恢复不了大脸级的五官。",
         narr_en="Here is the third test: one continuous physical dolly-out, starting on a bride-and-groom medium two-shot and pulling back in three seconds to a wide shot of all seven. YuNet measured face heights shrinking from 54–123 px down to 24–39 px, with a first-to-last frame delta of 57 — real motion. The two-stage latent path stays stable: identity, seats and furniture hold, and face-band sharpness doubles. But honestly, a 24-pixel face only looks slightly crisper; it does not recover large-face features."),

    # 12 UPPER BOUND
    dict(kind="card", ch=("06", "Ceiling", "上限"), title="这台 32GB 机器，3 秒能到多大？4K 能出，2K 最优",
         title_en="On this 32 GB machine, how far can 3 s go? 4K renders, 2K wins", accent=VIOLET, min_dur=6,
         build=_upper_bound_card,
         narr="最后把清晰度上限也压出来了。同一段三秒，二 K 是七十九秒、二十三点七六 G，小脸锐度二百五十二；四 K 真能出片，但已经吃掉三十点六二 G，只剩约一点四 G 余量，耗时四分钟，缩回同尺寸后锐度反而掉到一百八十八。原因很简单：第二阶段只有两步，四倍潜空间重绘更平滑，而小脸原本的信息量根本没增加。所以能出的上限是四 K，值得用的上限是二 K。",
         narr_en="Finally we pushed the resolution ceiling. On the same three seconds, 2K took 79 seconds and 23.76 GB, scoring 252 in small-face sharpness. 4K did render, but ate 30.62 GB with only about 1.4 GB left, took four minutes, and after downscaling scored just 188. Simple reason: stage two has only two steps, a 4× latent redraw is smoother, and the small face never gained source information. So the hardware ceiling is 4K; the quality ceiling is 2K."),

    # 13 TAKEAWAYS
    dict(kind="card", ch=("07", "Takeaway", "抄作业"), title="今天留下的四句话：照抄，别再重犯",
         title_en="Four lines to take away — copy them, do not repeat our mistakes", accent=GREEN, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("定人", "首帧全景真锚 + 逐人座位表 + 正向人数闸；RefMod 只是保险",
              "True first-frame group anchor + per-person seat table + positive count gate; RefMod is backup", GREEN),
             ("定片", "连续长镜走 A 整镜窗口化；禁 5 段独立拼接；机位景别逐拍逐字复用",
              "Long shots use route A internal windowing, never external concat; repeat camera lock verbatim", CYAN),
             ("定脸", "2K latent 两阶段能更锐且零副作用；24–39px 五官上限在机位层，不在放大器",
              "2K latent two-stage sharpens with zero side effects; 24–39 px features need close camera coverage", ORANGE),
             ("纪律", "参数先查官方推荐 · 命令一次发一段 · 验收量化四件套 · 不外推结论",
              "Official values first · batch shell probes · four-part quantified QC · never overclaim", VIOLET),
         ], y=222, sz=32, sz_en=21, gap=68),
         note="完整复盘、失败矩阵、可执行配方与证据图已全部开源在 GitHub；下期拆长片 latent 接法",
         note_en="Full post-mortem, failure matrix, runnable recipes and evidence images are open source on GitHub. Next: latent handoff for long clips.",
         narr="最后留四句话。定人：首帧真锚加逐人座位表，人数闸写正向。定片：长镜走整镜窗口化，别搞五段拼接，机位景别逐字复用。定脸：二 K 潜空间两阶段能更锐、零副作用，但二十四像素的五官得靠机位给真实近景，放大器救不了。纪律：参数先查官方、命令一次发一段、验收量化四件套、结论不许外推。完整复盘、失败矩阵和证据图都在 GitHub，下期拆长片的潜空间接法。",
         narr_en="Four lines to take away. Lock people: true first-frame anchor, per-person seat table, positive count gate. Lock the clip: single render with internal windows, never external concat, repeat the camera lock verbatim. Lock faces: 2K two-stage latent sharpens with zero side effects, but 24-pixel features need a closer camera, not an upscaler. Discipline: official values first, batch shell probes, four-part quantified QC, never overclaim. The full post-mortem, failure matrix and evidence images are on GitHub. Next time: latent handoff for long clips."),
]
