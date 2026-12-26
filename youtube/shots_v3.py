# -*- coding: utf-8 -*-
"""v3 script: hook -> problem -> fix -> result -> copy-the-workflow (3-act structure for a cold YouTube audience)."""
from engine import *


def spot(**kw):
    kw["kind"] = "spot"
    kw["narr"] = "".join(s["say"] for s in kw["stages"])
    kw["narr_en"] = " ".join(s["say_en"] for s in kw["stages"])
    return kw


def _vram_card(im, d):
    def panel(x0, x1, col, fill, head, big, lines):
        d.rounded_rectangle([x0, 204, x1, 828], radius=16, fill=fill, outline=col, width=3)
        d.text((x0 + 34, 222), head, font=F(34, bold=True), fill=col)
        d.text((x0 + 34, 296), big, font=F(64, bold=True), fill=WHITE)
        d.text((x0 + 36, 380), "第二步隐空间标记 · pass-2 tokens", font=F(22), fill=EN_C)
        yy = 438
        for ln in lines:
            d.text((x0 + 34, yy), ln, font=F(30), fill=WHITE)
            yy += 56

    panel(100, 920, RED, (36, 21, 27), "×  整片 10 秒硬跑（243 帧）", "178,476 tokens",
          ["15 个块里 9 个要 4× 展开", "工作帧 583", "第二步采样：显存溢出", "稀疏、稠密注意力都试过，都爆"])
    d.text((930, 470), "→", font=F(56, bold=True), fill=WHITE)
    panel(980, W - 100, GREEN, (14, 36, 32), "√  切 73 帧窗口（0.875–3.917s）", "53,956 tokens",
          ["工作帧 175（原 583）", "2.5 分钟跑完", "尺寸、帧数、音轨全不变", "只修运动最猛的那一段"])
    draw_footer_note(d, "预算线：第二步 tokens ≈ 306 × 工作帧数；32G 卡超过 6 万就危险",
                     "Budget line: pass-2 tokens ≈ 306 × working frames; above 60K is dangerous on 32 GB.", CYAN)


SHOTS_V3 = [
    # ------------------------------------------------------------------ 00 HOOK
    spot(ch=("00", "Hook", "开场"), title="AI 视频三大翻车：糊脸 · 重影 · 假摔",
         title_en="Three ways AI video fails: melted faces, ghost trails, fake knockdowns",
         accent=CYAN, min_dur=6,
         tiles=[
             dict(img=str(A / "wedding_1mp_faces_hands.jpg"), lab="① 小脸糊", lab_en="Face melt", col=RED,
                  cap="七个人同框，人没动，脸先糊了", cap_en="Seven in one frame — nobody moves, the faces already melt"),
             dict(img=str(A / "smear_v1_frame.png"), lab="② 一动就重影", lab_en="Temporal smear", col=ORANGE,
                  cap="人一走，整个人糊成一片重影", cap_en="One step, and the whole frame smears into ghost edges"),
             dict(img=str(A / "v9_fall_sheet.jpg"), lab="③ 倒地像杂技", lab_en="Fake knockdown", col=VIOLET,
                  cap="吃了重击，却自己头朝地翻过去", cap_en="He eats a hit, then flips head-first all by himself"),
         ],
         sum_cn="三个毛病，一套「三定法」：定脸 · 定影 · 定势",
         sum_en="Three problems, one recipe: lock the face, lock the motion, lock the impact",
         stages=[
             dict(focus=None,
                  say="这三段画面，都是同一个 AI 视频模型直接生成的：MiniMax H3。给图、给一句话，直接出带声音的短片。",
                  say_en="All three clips were generated directly by the same AI video model, MiniMax H3. Give it images and one line of text, and it outputs a clip with sound."),
             dict(focus=0,
                  say="但你看：七个人同框，人根本没动，脸已经糊了。",
                  say_en="But look: seven people in one frame, nobody moves, and the faces are already mushy."),
             dict(focus=1,
                  say="宾客一走，整个人糊成一片重影。",
                  say_en="A guest takes one step, and the whole body smears into ghost edges."),
             dict(focus=2,
                  say="一打架，倒地还变成了杂技——头朝地翻过去。",
                  say_en="And in a fight, the fall turns into acrobatics — head down, legs over."),
             dict(focus=None,
                  say="三个毛病我全踩过，也全修好了，顺手总结成一套「三定法」：定脸、定影、定势。不想听原理的，拉到片尾，整套工作流直接抄。",
                  say_en="I hit all three, fixed all three, and boiled it down to one recipe: lock face, lock motion, lock impact. If you don't care about the why, skip to the end — the whole workflow is yours to copy."),
         ]),

    # ------------------------------------------------------------------ 01 PROBLEM
    spot(ch=("01", "Problem", "问题"), title="问题：三个病，其实分属三个科室",
         title_en="The problem: three symptoms, three different diseases",
         accent=ORANGE, min_dur=6,
         tiles=[
             dict(img=str(A / "wedding_1mp_faces_hands.jpg"), lab="病 1 · 小脸糊", lab_en="Face melt", col=RED,
                  cap="不是压缩：生成时一张脸只有几十像素宽",
                  cap_en="Not compression — the face is only tens of pixels wide at generation time"),
             dict(img=str(A / "smear_v1_frame.png"), lab="病 2 · 拖影", lab_en="Temporal smear", col=ORANGE,
                  cap="静止帧清楚，人一动就花：时间轴被压了 4 倍",
                  cap_en="Sharp on stills, smears only in motion — the time axis is compressed 4×"),
             dict(img=str(A / "v9_fall_sheet.jpg"), lab="病 3 · 假摔", lab_en="Fake knockdown", col=VIOLET,
                  cap="提示词写了 backflip，模型就真去翻跟头",
                  cap_en="The prompt said backflip, so the model staged a somersault"),
         ],
         sum_cn="三个病 = 三个科室：用错药，白花钱",
         sum_en="Three symptoms, three diseases — the wrong pill just wastes money",
         stages=[
             dict(focus=0,
                  say="先说问题。脸糊不是导出压缩压坏的，是生成的时候一张脸就几十像素宽，五官根本不够画。",
                  say_en="Start with the problem. The blur is not export compression — at generation time a face is only tens of pixels wide, not enough to draw features."),
             dict(focus=1,
                  say="拖影是另一回事：静止帧清清楚楚，人一动就糊成重影。根子在时间维被压了四倍。",
                  say_en="Smear is a different disease: still frames are sharp, but any motion smears into ghosts. The root cause is the time axis, compressed four times."),
             dict(focus=2,
                  say="假摔最冤：我提示词里写了 backflip，模型就字面执行，真让他翻跟头。",
                  say_en="The fake fall is the silliest: I wrote the word backflip in the prompt, and the model took it literally."),
             dict(focus=None,
                  say="三个病看着都是糊，其实分属三个科室，用错药就白花钱——我就先吃错过：分辨率翻倍到 2MP，拖影一点没少。",
                  say_en="All three look like blur, but they belong to three different departments, and the wrong pill just burns money. I got it wrong first: I doubled resolution to 2MP, and the smear did not shrink at all."),
         ]),

    # ------------------------------------------------------------------ wrong prescription evidence
    dict(kind="image", ch=("01", "Problem", "问题"), title="吃错药现场：分辨率翻倍，重影一模一样",
         title_en="The wrong prescription: doubled resolution, identical ghosting", accent=RED, min_dur=6,
         media=str(A / "evidence_arm_zoom.png"),
         note="左：1MP 基线 / 右：2MP 原生重渲；上排 t=1.5s / 下排 t=2.5s —— 同一提示词、seed 42、10 步、无 LoRA，只改分辨率",
         note_en="Left: 1MP baseline / right: native 2MP; top t=1.5s, bottom t=2.5s — same prompt, seed 42, 10 steps, no LoRA; only resolution changed.",
         narr="这是我的吃错药现场。左边 1MP 基线，右边 2MP 原生重渲；上排一点五秒，下排二点五秒。手臂交叠处的半透明重影、粘在一起的手指，左右一模一样。结论很反直觉：加分辨率，治不了拖影。",
         narr_en="Here is my wrong prescription in person. Left: 1MP baseline. Right: native 2MP re-render. Top row at 1.5 seconds, bottom at 2.5 seconds. The translucent ghosting where arms overlap, and the fingers stuck together, are identical on both sides. The conclusion is counter-intuitive: more resolution does not fix smear."),

    # ------------------------------------------------------------------ 02 FIX: 定脸
    spot(ch=("02", "Fix", "解法"), title="第一步 定脸：不是拼命加分辨率",
         title_en="Fix 1 — lock the face: it is not about cranking resolution",
         accent=GREEN, min_dur=6,
         tiles=[
             dict(img=str(A / "wedding_baseline_scorecard.png"), lab="1MP 基线", lab_en="1MP baseline", col=CYAN,
                  cap="1344×768 · 十步欧拉 · seed 42 · 关 Turbo",
                  cap_en="1344×768 · 10 Euler steps · seed 42 · Turbo off"),
             dict(img=str(A / "wedding_2mp_vs_baseline.png"), lab="2MP 原生重渲", lab_en="Native 2MP re-render", col=GREEN,
                  cap="1888×1088 重渲再 Lanczos 缩回：袖口、手指、眉眼更利落",
                  cap_en="Re-rendered at 1888×1088 then Lanczos-scaled back: cuffs, fingers, brows all cleaner"),
             dict(img=str(A / "v9_faces_2x.jpg"), lab="竖屏 768×1376", lab_en="Portrait 768×1376", col=GREEN,
                  cap="脸只有 60–80 像素宽，照样不糊：别瞎拉分辨率",
                  cap_en="Faces just 60–80 px wide, still readable — don't blindly raise resolution"),
         ],
         sum_cn="定脸 = 原生健康分辨率 + 关 Turbo + 锁身份",
         sum_en="Lock face = native healthy resolution + Turbo off + lock identity",
         stages=[
             dict(focus=0,
                  say="第一步，定脸。基线是 1MP：一千三百四十四乘七百六十八，十步欧拉，种子四十二。",
                  say_en="Step one: lock the face. The baseline is 1MP — 1344 by 768, ten Euler steps, seed 42."),
             dict(focus=1,
                  say="把分辨率抬到 2MP 原生重渲，再缩回原尺寸。袖口、手指、眉眼确实更利落；但说实话，脸只是小幅改善。",
                  say_en="Raise resolution to a native 2MP re-render, then scale back. Cuffs, fingers and brows are clearly crisper — but honestly, faces improve only a little."),
             dict(focus=2,
                  say="因为定脸的真招不是拼分辨率，是：原生健康分辨率、关掉 Turbo、锁死身份。看这张竖屏格斗，七百六十八宽，脸只有六七十像素，照样不糊。",
                  say_en="Because the real trick is not resolution: native healthy resolution, Turbo off, identity locked. Look at this portrait fight — 768 wide, faces only 60 to 70 pixels, and still not melting."),
             dict(focus=None,
                  say="三个字记住：别贪高、关 Turbo、锁身份。",
                  say_en="Three words: don't chase megapixels, turn Turbo off, lock identity."),
         ]),

    # ------------------------------------------------------------------ 02 FIX: 定影 (prompt)
    dict(kind="code", ch=("02", "Fix", "解法"), title="第二步 定影：改提示词，零成本",
         title_en="Fix 2 — lock the motion: edit the prompt, it costs nothing", accent=ORANGE, min_dur=6,
         lines=[
             ("BAD    cinematic · motion blur · soft focus · dreamy    ← 这些词会主动把快动作写糊", RED),
             ("GOOD   SHARPNESS: crisp fast limbs / no ghosting / no double edge", GREEN),
             ("COST   low kick 0.40s · high sweep 0.55s · breathe 1.20s   ← 一拍一件事，超时就加长窗口", CYAN),
             ("BASE   euler 10 · CFG 1.0 · seed 42 · Turbo OFF · 3 个折叠 LoRA 0.65 / 0.5 / 0.25", WHITE),
         ],
         lh=68, sz=31,
         bullets=[
             ("为什么", "这些词会主动把快动作写糊；反过来，SHARPNESS 一行才是真正要求清晰度",
              "These words actively blur motion; the SHARPNESS line is what actually asks for crispness", ORANGE),
             ("怎么排", "一拍只做一件事；超窗先砍动作，再加长窗口，别让模型赶时间",
              "One action per beat; over budget, cut the action first, then lengthen the window", CYAN),
             ("别动基线", "步数、CFG、种子固定；Turbo 关掉，别中途换 LoRA 或加步数",
              "Steps, CFG and seed stay fixed; Turbo off; don't swap LoRAs or add steps mid-run", GREEN),
         ],
         note="定影 = 基线锁死 + 提示词黑名单 + 一行 SHARPNESS + 按物理耗时排每一拍",
         note_en="Lock motion = locked baseline + banned-word list + one SHARPNESS line + one window per beat from action cost.",
         narr="第二步，定影，零成本。第一，提示词里别写电影感、运动模糊、柔焦这类词——它们会主动把快动作写糊，反过来必须硬写一行 SHARPNESS。第二，按动作的物理耗时给每一拍排时间窗：低踢零点四秒、高扫零点五五秒、喘息一点二秒，一拍只做一件事。不够就加长窗口，别让模型赶。",
         narr_en="Step two: lock the motion, and it costs nothing. First, never write cinematic, motion blur, soft focus or dreamy into the prompt; those words actively blur fast motion. Instead, hard-write one SHARPNESS line. Second, give every beat a window sized to its physical action cost: low kick 0.40 seconds, high roundhouse 0.55, a breath 1.20 — one beat, one action. If it doesn't fit, lengthen the window; don't make the model rush."),

    # ------------------------------------------------------------------ 02 FIX: 定影 result v9
    dict(kind="video", ch=("02", "Fix", "解法"), title="定影之后：拖影没了，可武打还是假",
         title_en="After locking motion: no smear left — but the fight still looks fake",
         accent=CYAN, min_dur=10, media=str(A / "v9_fight_10s.mp4"), portrait=True,
         bullets=[
             ("画质", "拉丝、双影都没了：定影配方直出", "No streaking, no double edges: straight out of the recipe", GREEN),
             ("但 · 1", "吃高扫时头反而往前低：受力不向后", "On the high kick his head drops forward: no backward drive", RED),
             ("但 · 2", "3.5 秒倒地：头朝地、腿翻上去", "Fall at 3.5 s: head to the floor, legs flipping over", RED),
             ("诊断", "提示词里的 backflip 被字面执行", "The word “backflip” was executed literally", ORANGE),
         ],
         note="v9 直出 · 768×1376 / 243 帧 / 10.125s / euler 10 / seed 42 / 3 折叠 LoRA / 带声音",
         note_en="v9 direct output · 768×1376 / 243 frames / 10.125 s / euler 10 / seed 42 / 3 folded LoRAs / generated audio.",
         narr="这是定影配方直出的格斗 v9：七百六十八乘一千三百七十六，十秒，二百四十三帧，一次过。画面确实干净，没有拉丝，没有双影。但是两个新毛病：高扫踢中，他头反而往前低；三点五秒这一倒，头朝地翻过去了。拖影是没了，武打还是假的。",
         narr_en="Here is fight v9 straight out of the motion-lock recipe: 768 by 1376, ten seconds, 243 frames, one take. The image is clean — no streaking, no double edges. But two new problems: on the high kick, his head drops forward; and at 3.5 seconds the fall goes head-first. The smear is gone; the fight is still fake."),

    # ------------------------------------------------------------------ 02 FIX: V2 Desmear
    dict(kind="image", ch=("02", "Fix", "解法"), title="已经糊了？V2 去拖影：三四条重影 → 一条轮廓",
         title_en="Already smeared? V2 Desmear: three or four ghosts collapse into one contour",
         accent=GREEN, min_dur=6, media=str(A / "v9_desmear_zoom.jpg"),
         note="左：原片窗口 / 右：V2 Desmear（1.5× 放大）；4× 展开落在 2.2s 这一记旋踢",
         note_en="Left: original window / right: V2 Desmear (1.5× zoom); the 4× expansion lands on the 2.2 s roundhouse.",
         narr="那已经出片、已经糊了的怎么办？上 V2 去拖影。左边原片，右边修完：两秒二那个旋踢，原片手臂和裙摆能数出三四条半透明重影，修完收成一条干净的轮廓。它不改尺寸、不改帧数、不改音轨，只把鬼影抹掉。",
         narr_en="What about clips already finished and already smeared? Run V2 Desmear. Left: original. Right: after. On the roundhouse at 2.2 seconds, the arm and skirt show three or four translucent ghost edges in the original; afterwards they collapse into one clean contour. It changes no size, no frame count, no audio — it only erases the ghosts."),

    # ------------------------------------------------------------------ 02 FIX: window budget
    dict(kind="card", ch=("02", "Fix", "解法"), title="但它吃显存：整片爆掉 → 切 73 帧窗，2 分半跑完",
         title_en="But it eats VRAM: full clip OOMs → a 73-frame window finishes in 2.5 minutes",
         accent=CYAN, min_dur=6, build=_vram_card,
         narr="代价是显存。第一次整片十秒硬跑，三十二 G 卡直接爆：十五个块里九个要四倍展开，工作帧五百八十三，标记十七万八千个，第二步采样显存溢出。解法很土：别整片跑，按合法帧格切七十三帧小窗，只修运动最猛的那两秒。工作帧降到一百七十五、标记五万四，两分半跑完。",
         narr_en="The price is VRAM. The first full ten-second run blew up a 32 GB card: nine of fifteen blocks planned a 4× expansion, 583 working frames, 178 thousand tokens — out of memory at the second sampler. The fix is blunt: never run the whole clip. Cut a 73-frame window on the legal frame grid, covering the two hardest seconds. Working frames drop to 175, tokens to 54 thousand, and it finishes in two and a half minutes."),

    # ------------------------------------------------------------------ 02 FIX: 定势
    spot(ch=("02", "Fix", "解法"), title="第三步 定势：把倒地从「翻跟头」改成「一屁股坐倒」",
         title_en="Fix 3 — lock the impact: turn a head-over-heels flip into a real sit-down",
         accent=VIOLET, min_dur=6,
         tiles=[
             dict(img=str(A / "v9_fall_sheet.jpg"), lab="v9 原片：假摔", lab_en="v9 original: fake fall", col=RED,
                  cap="写了 backflip → 头朝地、腿朝天翻过去",
                  cap_en="The word backflip → head to the floor, legs flipping over the top"),
             dict(img=str(A / "v11_after_fall.png"), lab="v11 修正后：真坐倒", lab_en="v11 fixed: real collapse", col=GREEN,
                  cap="低扫踢掉支撑 → 向后坐倒 → 背砸地、腿弹起",
                  cap_en="Low sweep takes his base → sits down backward → back slams, legs kick up"),
         ],
         sum_cn="定势 = 每记受力向后 + 禁翻滚词 + 唯一坐倒路径",
         sum_en="Lock impact = every hit drives backward + no flip words + one fall path only",
         stages=[
             dict(focus=0,
                  say="第三步，定势。先看反面教材：提示词写了 backflip，模型就真让他头朝地翻过去，假就假在这。",
                  say_en="Step three: lock the impact. First the bad example: the prompt said backflip, so the model flipped him head-first onto the floor. That is exactly what looks fake."),
             dict(focus=None,
                  say="修法三条：每一记都把受力的人往后打，头肩背离对手，绝不前折；删光所有空翻、翻滚的词；全片只许一种倒地——",
                  say_en="Three fixes. Every hit drives the receiver backward, head and shoulders away from the attacker, never folding forward. Delete every somersault, flip and roll word. Allow exactly one kind of fall:"),
             dict(focus=1,
                  say="低扫踢掉支撑脚，重心直落后坐倒，屁股先着地、背砸木板。这是 v11 的结果：没有空翻，全片只倒这一次。",
                  say_en="a low sweep takes out the supporting foot, the hips drop straight back, the seat lands first, then the back slams the boards. This is v11's result — no somersault, and exactly one fall in the whole clip."),
         ]),

    # ------------------------------------------------------------------ 02 FIX: 定势 final video
    dict(kind="video", ch=("02", "Fix", "解法"), title="最终成片：v11 第一轮 0–4.5s，四下受力全往后",
         title_en="The final cut — v11's first round, 0–4.5 s: all four impacts travel backward",
         accent=GREEN, min_dur=10, media=str(A / "v11_round_hold.mp4"), portrait=True,
         bullets=[
             ("0.3–0.8s", "低踢被提膝挡 → 重心后收", "Low kick checked by his knee → weight rocks back", CYAN),
             ("1.4–2.1s", "高扫踢胸 → 架臂、甩头、退步", "High kick to the chest → arms up, head snaps back, steps away", CYAN),
             ("2.1–2.9s", "双掌前推 → 女方被推后仰", "Double-palm shove → she is driven backward", CYAN),
             ("3.0–4.1s", "低扫踢掉支撑 → 坐倒 → 背砸地", "Low sweep takes his base → sits down → back slams the floor", GREEN),
             ("4.5s", "定格：仰面躺地，全片只倒这一次", "Frozen: flat on his back — the only fall in the clip", ORANGE),
         ],
         note="v11 0–4.5s（108 帧）单轮 · 768×1376 / 243 帧 / 10.125s / euler 10 / seed 42 / 3 折叠 LoRA / 带声音",
         note_en="v11 0–4.5 s (108 frames), single round · 768×1376 / 243 frames / 10.125 s / euler 10 / seed 42 / 3 folded LoRAs.",
         narr="这是最终成片，v11 的第一轮，零到四点五秒。低踢被提膝挡住，他重心往后；高扫踢胸，双臂架起、头往后甩；双掌推出去，女方被推得后仰；然后低扫踢掉支撑，他坐倒、背砸地。四下受力，全往后走；一次倒地，是真坐倒。这条片改了三版，翻车过程马上讲。",
         narr_en="This is the final cut — v11's first round, zero to 4.5 seconds. The low kick is checked by his knee and his weight goes back; the high kick lands on his chest, arms come up, his head snaps back; his double-palm shove drives her backward; then the low sweep takes his base and he sits down, back slamming the floor. Four impacts, all travelling backward; one fall, and it is a real sit-down. It took three versions — the failures are next."),

    # ------------------------------------------------------------------ 02 FIX: outtakes
    dict(kind="card", ch=("02", "Behind", "幕后"), title="翻车实录：三版才落地",
         title_en="The outtakes: it took three versions to land",
         accent=VIOLET, min_dur=6,
         build=lambda im, d: draw_bullets(d, [
             ("v10", "双窗 141+141：前 4 拍修对了，5 秒后模型自己站起来又打一轮",
              "Two windows 141+141: first four beats fixed, then at 5 s the model stood up and fought a second round", ORANGE),
             ("v11", "第 5 拍改纯收尾：前 4.5 秒最干净；但第二窗仍重开 → 成片取 0–4.5s 定格",
              "Beat 5 became pure aftermath: cleanest 4.5 s; window two still restarted → ship 0–4.5 s frozen", GREEN),
             ("v12", "改单窗 243 帧：不重开了，可受力和倒地都变软 → 弃用",
              "One 243-frame window: no restart, but impacts and fall went soft → dropped", RED),
             ("教训", "双窗长片，第二窗必重开动作编排；单窗能管住，但要按单窗重写提示词",
              "A long clip on two windows always restarts its choreography; one window holds, but the prompt must be rewritten for it", VIOLET),
         ], y=232, sz=39, sz_en=25, gap=64),
         narr="翻车实录。v10：前四拍修对了，可五秒后模型自己又站起来打了一轮。v11：把第五拍改成纯收尾，前四点五秒最干净，但一过五秒，第二窗还是重开——所以成片取前四点五秒定格。v12：改成单窗二百四十三帧，不重开了，但力道变软，弃用。教训就一句：双窗长片，第二窗一定会重开；单窗能管住，但要按单窗重写提示词。",
         narr_en="The outtakes. v10 fixed the first four beats, then at five seconds the model stood up and ran a second round by itself. v11 made beat five pure aftermath — the cleanest 4.5 seconds — but past five seconds the second window restarted anyway, so the final cut freezes at 4.5. v12 switched to one 243-frame window: no restart, but the force went soft, so it was dropped. One lesson: a long clip on two windows always restarts in window two; one window holds, but you must rewrite the prompt for it."),

    # ------------------------------------------------------------------ 03 RESULT
    spot(ch=("03", "Result", "效果"), title="效果总览：三个病，三张前后对比",
         title_en="The results: three problems, three before-and-after comparisons",
         accent=GREEN, min_dur=6,
         tiles=[
             dict(img=str(A / "wedding_2mp_faces_hands.jpg"), lab="① 小脸：2MP 原生", lab_en="Face: native 2MP", col=GREEN,
                  cap="脸与手更干净，但只是小幅改善——1MP 本来就在健康档",
                  cap_en="Faces and hands cleaner, but only a small gain — 1MP was already in the healthy zone"),
             dict(img=str(A / "v9_desmear_zoom.jpg"), lab="② 拖影：V2 Desmear", lab_en="Smear: V2 Desmear", col=GREEN,
                  cap="三四条重影 → 一条轮廓；时长、帧数、音轨全不变",
                  cap_en="Three or four ghosts → one contour; duration, frame count and audio untouched"),
             dict(img=str(A / "v11_after_fall.png"), lab="③ 假摔：向后坐倒", lab_en="Fake fall: real sit-down", col=GREEN,
                  cap="头朝地翻跟头 → 低扫踢掉支撑、后坐倒、背砸地",
                  cap_en="Head-first flip → base swept, sits back, back slams the boards"),
         ],
         sum_cn="能修：脸 / 拖影 / 假摔；不能修：原生细节软、32G 硬跑整片",
         sum_en="Fixed: face, smear, fake fall. Not fixed: soft native detail, a full clip on 32 GB.",
         stages=[
             dict(focus=None,
                  say="三套药，效果摆一屏。",
                  say_en="Three prescriptions, results on one screen."),
             dict(focus=0,
                  say="脸：2MP 原生重渲，袖口、手指、眉眼更利落；脸只是小幅改善——它本来就不在糊的那档。",
                  say_en="Face: a native 2MP re-render makes cuffs, fingers and brows crisper; the face gains only a little, because it was never in the blurry zone."),
             dict(focus=1,
                  say="拖影：V2 去拖影，三四条重影收成一条轮廓，时长、帧数、音轨一个没动。",
                  say_en="Smear: V2 Desmear collapses three or four ghosts into one contour, with duration, frame count and audio untouched."),
             dict(focus=2,
                  say="武打：倒地从头朝地翻跟头，变成向后坐倒、背砸地。",
                  say_en="Fight: the fall goes from a head-first flip to a backward sit-down with the back slamming the floor."),
             dict(focus=None,
                  say="也有治不了的：去拖影救不了原生细节软；三十二 G 卡也跑不了整片，必须切窗。",
                  say_en="And what it cannot fix: desmear will not rescue soft native detail, and a 32 GB card still cannot run a whole clip — you must window it."),
         ]),

    # ------------------------------------------------------------------ 04 WORKFLOW + CTA
    dict(kind="card", ch=("04", "Workflow", "抄作业"), title="不想听原理？照这张表抄，今晚就能跑",
         title_en="Don't want the theory? Copy this table and run it tonight",
         accent=CYAN, min_dur=6,
         build=lambda im, d: (
             draw_table(d, ["处方 Pill", "关键设置 Settings", "验收 Check", "记住 Remember"], [
                 [("① 定脸", "Lock face"),
                  ("原生健康分辨率；要细节就 2MP 重渲再 Lanczos 缩回；关 Turbo", "Native healthy resolution; for detail, 2MP re-render then Lanczos back; Turbo off"),
                  ("euler 10 / CFG 1.0 / seed 42；身份锁死（RefPack / 首帧）", "euler 10 / CFG 1.0 / seed 42; lock identity (RefPack / first frame)"),
                  ("同帧 1:1 裁切：眉眼、手指、身份", "Same-frame 1:1 crop: eyes, fingers, identity")],
                 [("② 定影", "Lock motion"),
                  ("禁 cinematic / motion blur / soft focus / dreamy；硬写一行 SHARPNESS", "Ban cinematic / motion blur / soft focus / dreamy; hard-write one SHARPNESS line"),
                  ("按动作耗时排窗；还糊就切 73 帧窗跑 V2 Desmear，标记 ≤ 6 万", "Beats sized to action cost; still smears → 73-frame window + V2 Desmear, ≤ 60K tokens"),
                  ("日志 dilations > 1；1:1 数鬼影", "Log shows dilations > 1; count ghosts at 1:1")],
                 [("③ 定势", "Lock impact"),
                  ("每记受力向后；禁 somersault / flip / roll；只许坐倒", "Every hit drives backward; no somersault / flip / roll; only a sit-down fall"),
                  ("一拍一件事、窗 ≤ 3 秒；四道自动检查脚本全过", "One action per beat, window ≤ 3 s; four automated gate scripts pass"),
                  ("逐拍抽帧：位移方向、倒地成因、只倒一次", "Frame by frame: travel direction, fall cause, exactly one fall")],
             ], colw=[210, 550, 540, 420], sz=26, sz_en=19, hdr=56, pad=18, hmin=150),
             draw_footer_note(d, "四道检查脚本 + 提示词 + 工作流 JSON 已打包，链接放简介；下期拆 H3 长片怎么不崩",
                              "Four gate scripts, prompts and workflow JSON are packed — link in the description. Next: keeping long H3 clips from falling apart.", CYAN)
         ),
         narr="最后，不想听原理、只想出片的，直接抄这张表。定脸：原生健康分辨率，两兆像素原生重渲再缩回，关 Turbo，十步欧拉、种子四十二，身份锁死。定影：提示词黑名单加一行 SHARPNESS，按动作耗时排窗；还糊就切七十三帧小窗跑去拖影，标记压在六万以内。定势：每一下往后打，不写翻滚词，只许坐倒。四道自动检查脚本、提示词、工作流我都打包好了，链接放简介。如果这期帮你少通宵一晚，点个赞；下期拆 H3 长片怎么不崩。",
         narr_en="Finally, if you just want output and not theory — copy this table. Lock face: native healthy resolution, 2MP re-render then downscale, Turbo off, ten Euler steps, seed 42, identity locked. Lock motion: a banned-word list plus one SHARPNESS line, beats sized to action cost; still smears, run desmear on a 73-frame window and stay under sixty thousand tokens. Lock impact: drive every hit backward, no flip words, only a sit-down. The four gate scripts, prompts and workflows are packed — link in the description. If this saved you a sleepless night, hit like; next time, how to keep H3 long clips from falling apart."),
]
