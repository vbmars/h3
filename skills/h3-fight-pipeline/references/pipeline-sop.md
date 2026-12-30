# ComfyUI H3/Tela 画布工程 SOP 与批处理纪律

## 1. L0 基线（每次开机必查，一次批处理完成）

把以下检查合并成**单次 SSH 批处理**，一次拿回全部结果；**已脚本化为 `scripts/preflight_h3_runtime.py`**（`--host <GPU_HOST> --port <GPU_PORT> [--workflow <画布JSON>] [--json]`，只读三态 PASS/WARN/BLOCK，BLOCK 时不得提交）。人工核查项如下：

- ComfyUI 进程 PID 与 `/proc/<PID>/environ` 中的 `TELA_EXECUTABLE`
- 插件目录是否有 `.runtime/` 误下载目录
- `/opt/tela0522/bin/tela --version`（应为 `sfumato tela 0.5.22 (abi v5)`）
- 8188 `/queue` 的 running / pending
- `/root/ComfyUI/output/video/` 最新文件

**重启后 `TELA_EXECUTABLE` 曾丢失**，插件会下载 0.5.26 导致行为不一致。恢复方式：停 ComfyUI → 删 `.runtime` → 注入 `TELA_EXECUTABLE=/opt/tela0522/bin/tela` 重启。**不要 `git pull` 插件目录**，会覆盖 57 项补丁控件（窗口化、refmod、视频 VAE 解码、12/3 偏移、续写方向）。

## 2. 已验证 G 版基线参数

handtie 基底（需 `minimax_h3_handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors` 软链，因为 `nodes.py:466` 只收文件名含 `h3`/`minimax` 的权重）、768×1376、euler 10 步、CFG 1.0、seed 42、`--shift 12/3`、dense + cuda_graph ON、fp16 编码 + int8_convrot 解码、refmod×2（`woman_qipao_1mp, man_suit_1mp`）、3 个 fold 格斗 LoRA（0.65/0.5/0.25）、生成声音、24fps、帧数 `17k+5`。

长片窗口化：`--window-frames 141 / overlap 39 / warmup:2:5`（49.8 秒实测无跳切）；`--extend` 方向默认 `:head`（向后续写锚点放开头）。

## 3. 画布工作流与 API 一致性

- **前端优先读 `widgets_values_named`，API 只读 `widgets_values`** → 所有新工作流必须删除 `widgets_values_named`，否则画布显示与执行参数错位。
- 用 `wf_to_api.py` 直接从画布工作流 + `/object_info` 导出 API，不手写 API JSON。
- 首帧锚点断链（除非明确要做续写）；画布上遗留的孤立 `LoadVideo` / `LoadAudio` 节点不参与执行，别误判为用了参考视频。
- 构建脚本内做断言：57 控件、`named_leftovers == 0`、首帧 link 为 None、两道以上 gate 通过。

## 4. 批处理纪律（用户硬性要求）

- **所有远程/本地多步操作合并为一段命令一次发出**，禁止「先测连通 → 再看目录 → 再查进程」连续多条。
- 服务器操作统一：本地生成 base64 部署包 → 单次 `ssh ... 'bash -s' < bundle.sh`。
- **提交与等待分离**：单次短连接提交立刻返回 `prompt_id`；等待用短连接轮询 history / 输出文件；禁止长 SSH 等待循环（~5 分钟被远端断开，会产生误导性失败通知）。
- 轮询判完成直接核对 `/root/ComfyUI/output/video/` 文件与 queue 长度，不要只依赖 `status.status == "success"` 字段。

## 5. 耗时基线（243 帧 / 768×1376）

| 帧数 / 时长 | 实测耗时 |
|---|---|
| 124 帧 / 5.167s | 187–202s（均 191.7s） |
| 192 帧 / 8.0s | 406–410s（均 408s） |
| 243 帧 / 10.125s | 430–438s |

超过 141 帧要切 2 窗 + 39 帧重叠，超线性；两版一起提交是排队串行，实际单版执行时间不变。

## 6. 出片抽帧checklist

用 ffmpeg 每 0.2–0.3s 抽关键帧，xstack/hstack 拼联系表，逐项目视：

1. 首帧格斗站架与拳击步（不是舞蹈步）
2. 每记击打接触瞬间（部位→目标，是否真接触）
3. 受击反应（形变+失衡+整步位移+地面反馈）
4. 倒地力学链（腰腹只折叠；只有踢脚跟才后翻）
5. 快速运动边缘（拖影/双影一票否决，见 `h3-desmear.md`）
6. 轴线、身份、服装、运镜连续性
7. 收尾停手喘息、dolly 缓停、无音乐

## 7. 拖影先后排查顺序

1. 先核对是否跑偏 L0 基线（历史曾把手册示例命令误当 G 版，导致大面积拖影脸崩；换回 G 版后无拖影）。
2. 再过 `desmear_gate.py`：禁 `natural motion blur / cinematic / high detail / soft focus / dreamy`，强制 `SHARPNESS` 槽位。
3. 出片抽帧判分卡一票否决；若确为引擎固有拖影，走 `references/h3-desmear.md` 第 4 节：轻量二采（治标）或 ComfyUI HyRo34 V2 Desmear 串联（治本，tela 出片 → ComfyUI V2 Desmear，不可合并）。
