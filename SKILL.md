---
name: ai-prompt-assistant
description: >-
  统一 AI 绘画/视频提示词助手（合并 LoRA 匹配、Danbooru 规则标签、MiniMax-H3、Wan 2.2 与 Qwen-Image 规范）。支持 Krea2/MOSS/Qwen/Z-Image/MiniMax-H3/Wan2.2 的 91 个 LoRA 及触发词检索、
  11,420 个 Danbooru 标签（通用/作品/角色/衍生词/NSFW）组合，以及 H3（T2VA/I2VA/FL2VA/L2VA/Ref2VA）、Wan 2.2（T2V/I2V/TI2V/Animate）与 Qwen-Image（T2I/Edit）提示词生成。
  Use when asked to 写生图提示词、写生视频提示词、匹配 LoRA、查触发词、查 Danbooru tag、写 MiniMax-H3 提示词或根据自然语言组合提示词时使用。
---

# AI 提示词统一助手（LoRA + Danbooru + H3 + Wan 2.2 + Qwen-Image + 自然语言）

> **省 Token 铁律**：严禁通读 `references/` 下任何大文件（`loras.json` / `tags_db.json` / `h3-*.txt` / `wan22.md` / `qwen-*.md` / `moss.md` / `noobai.md` / `scene-protocols.md` / `symptoms.md`）。**单次调用 `scripts/prompt_hub.py --assist` 完成检索、模板与疑难场景协议匹配**。

## 执行流程

### 1. 前置确认（未说明时必问）
收到编写提示词需求时，若用户尚未说明，**先用一句话简短询问**：
- **工作流**：生图 / 改图修图 / 生视频（`MiniMax-H3` 顺带确认 `T2VA/I2VA/FL2VA/L2VA/Ref2VA` 与 `4–15s`；`Wan 2.2` 顺带确认 `T2V/I2V/TI2V/Animate`）
- **底模**：`Krea2` / `MOSS` / `Qwen` / `Z-Image` / `MiniMax-H3` / `Wan 2.2` / `NoobAI-XL` / `Illustrious` / `Pony` / `SDXL` / `Flux`
（若用户已在对话中指明，直接进入第 2 步，不重复提问。）

### 2. 单次脚本联合检索
一次运行同时获取 **匹配 LoRA + 触发词 + Danbooru 标准标签**（MiniMax-H3 加上 `--h3 <模式>`）：

```powershell
python "scripts/prompt_hub.py" --assist --task <image|video|edit|all> --base <模型或all> --q "<需求>" --tags "<逗号分隔视觉要素>" [--h3 <模式>] [--wan <模式>] [--qwen <T2I|Edit>] [--moss <Caption|Layout>] [--noobai <VPred|EPS>]
```

按需补充：`--franchise "鸣潮"`（查作品/角色/衍生词）、`--genatomy "<部位/行为>"`（查 `z##` 词）、`--explain "tag1,tag2"`（完整 Wiki）、`--symptoms "<出图问题>"`（返图单句诊断）、`--space`（空格分隔）。（`--assist` 会自动按 `--q`/`--tags` 关键词命中并输出 `P1–P9` 疑难场景协议。）

### 3. 混合组装规则
0. **严禁元叙述前缀（直接开写画面）**：**绝对禁止**在正向提示词开头或正文中写入任务说明、用途或参考元叙述（如“一幅参考指定构图与服饰的……插画”、“用于图像生成3D模型的全身正视图角色立绘”、“这张图展示了……”、`The image is a...`、`This is a...`、`referencing...`）。这类要求只留在提示词外部说明；提示词正文**直接从固定触发词 + 画面主体、姿态、服饰、构图与光影开写**。
1. **固定触发词必嵌**：LoRA 含固定激活词（如 `vifilm`、`Next Scene:`、`n5fw`+`z##`、`bl0wj0b` 等）时，**原样写入正向提示词**。
2. **Danbooru + 自然语言融合**：
   - 角色、作品及衍生特征（如 `wuthering_waves`、`tacet_mark_(wuthering_waves)`）、外貌、服饰、构图、NSFW 动作优先使用 Danbooru 标准标签；
   - **无法通过 Danbooru 完全转译的要求**（时序动作、物理动态反馈、细腻光影叙事、修图保留/修改指令），**直接编写为连贯自然语言**与标签融合。
   - 侧重：`NoobAI-XL/Illustrious/Pony/SDXL` 以 Danbooru 标签为主；`Krea2/MOSS/Qwen/Z-Image/Wan2.2` 以触发词 + 自然语言为主、关键 Danbooru 特征词点缀。
   - **画面构建（自然语言生图/视频通用）**：按「瞬间（未完成动作/痕迹）→ 明度结构（暗/中/亮比例）→ 光（方向与衰减）→ 空间机位 → 色彩（点缀 ≤10%）→ 材质可见行为」组织；主动打掉 AI 默认病（居中对称、均光无向、全图同锐度、平均脸），非质量词底模禁用 `cinematic/masterpiece` 等空转词。
3. **MOSS-Image 专属规范**（仅 `--base moss` 时适用）：
   - 普通场景默认纯文本 Caption（600–800 词标准，单 `character` 块 200–320 词防放大）；仅落字海报/多格分镜/严格互锁用 Layout JSON，并在提示词外标明 `width × height`。
   - 纪律：零文字（除非点名要字）、零质量词、零画师串、只给正向、颗粒前置；**首轮严禁写 `no halo`**（防反向激活，自然写发丝与头顶背景即可）；光源禁名词（`lamp/bulb`），只写落点与衰减；小道具用去名尺或同深度水平对位句控大小。
4. **MiniMax-H3 专属结构**（仅 `--base minimax` 时适用）：
   - 严格按 `--h3` 输出的字段顺序书写（英文主体，台词 `<d>[Lang] ...</d>` 与画面文字保留原语言；画外音固定 `says in an off-screen voiceover: <d>...</d> while his/her lips remain closed.`）。
   - 分镜用 `[Shot 1]`、`[Shot 2] At MM:SS.mmm, ...`，运镜写明 `Motion Type + Amplitude + Speed`，总时长严格对齐 `4–15s`；参考图/主体标签（`<Picture 1>` / `<Subject 1>`）全程一致。
5. **Wan 2.2 专属规范**（仅 `--base wan` 时适用）：
   - **T2V**：`Subject + Scene + Motion + Camera + Aesthetic(2–6 anchors)`，重点前置、控制在 **25–80 词**，不写模型名/分辨率/时长；**I2V/TI2V**：首帧已锚定外观，**禁止复述静态画面**，只写 `Motion(方向/速度/背景微动) + Camera(pan/tilt/dolly/orbit/crane)`。
6. **Qwen-Image 专属规范**（仅 `--base qwen` 时适用）：
   - **T2I**：纯英文观察者长段落（禁用 `8K/masterpiece/highly detailed` 等虚词，画面文字用 `""` 保留原语言，比例只放参数不写进正文）。
   - **Edit**：正文随用户语言；单图称 `图像`/`the image`，多图强制 `<image1>/<image2>`；只改指定属性，其余保持不变；`wh_ratio` 与 `ratio_follow` 互斥。
7. **特殊参数提醒**：`4STEPS/Lightning/8-Steps` 提醒步数；滑块 LoRA 说明正负权重；`GenatomyFixer` 必加 `n5fw` + `one woman/one man` 且建议 `0.2~0.5` 低权重；`Wan 2.2` 需 `HIGH/LOW` 成对加载。
8. **真人写实 NSFW 皮肤与私处真实性铁律**：生成真人写实风格的 NSFW 图像时，**必须**显式增强人物皮肤与私处的真实物理质感（自然毛孔、微细皮肤纹理与绒毛、局部肤色微差与自然红晕、哑光至微缎面肤质、真实解剖褶皱与天然色素分布），**严禁**出现塑料感、蜡像感、全身过度油亮湿滑、过度磨皮平滑等非真实感；支持负向词的底模附带 `plastic skin, waxy, overly glossy, wet oily sheen, airbrushed, overly smooth`（仅正向底模则通过正向微纹理、自然毛孔与光影衰减描述压制）。
9. **NoobAI-XL 专属规范**（仅 `--base noobai` 时适用）：
   - 纯 Danbooru/e621 标签（加 `--space` 用空格替代下划线，不写长段自然语言，不混用 Pony `score_9` 体系）。
   - 推荐顺序：`masterpiece, best quality, very awa, newest, absurdres`（可选 `year 2024/2025`）→ 人数 → 角色 → 作品 → 画师/媒介 → 外貌/服饰/动作/构图/背景/光影。
   - 负向附带：`worst aesthetic, lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality, normal quality, jpeg artifacts, signature, watermark, username, blurry`。
   - 参数提醒：`V-Pred` 推荐 `Euler` + 低 CFG `4.0–5.0`；`EPS` 推荐 CFG `5.0–7.0`（约 `5.5`）；步数 `28–35`。

### 4. 极简交付格式（严格按此顺序输出）
1. **推荐使用的 LoRA**：置顶列出（路径 + 建议权重 + 必加触发词；若无需/无匹配 LoRA 则写“无”）。
2. **可直接复制的正向提示词（中英文双版）**：紧随 LoRA 之后，分别提供 **英文版** 与 **中文版** 两个代码块（固定触发词在两版中均原样保留；若模型官方要求英文主体如 H3/Qwen T2I，英文版直接用于生成，中文版作对等意译/微调参考）。
3. **关键参数 / 负向提醒**：仅在有特殊步数、CFG、比例或负向词要求时附注。

> **返图微调原则**：若用户贴回出图反馈不对，**不要重写整份提示词**，运行 `python "scripts/prompt_hub.py" --symptoms "<症状>"` 定位问题后，仅修改对应的那一句。
