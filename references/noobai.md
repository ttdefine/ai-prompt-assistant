# NoobAI-XL（NAI-XL）提示词编写规范（精简速查）

## 1. 核心特性与格式纪律
- **纯 Danbooru / e621 标签驱动**：不要写自然语言长段落（无法用标签表达的精细交互才用极短英文短语补充）；**不要混用 Pony 的 `score_9 / score_8_up` 体系**。
- **空格与转义**：推荐用**空格替代下划线**（如 `long hair` 而非 `long_hair`，调用 `prompt_hub.py` 时加 `--space`）；标签内若含括号需在部分 UI 中转义（如 `ganyu \(genshin impact\)`）。

## 2. 正向标签推荐顺序（权重前置）
1. **质量 / 审美 / 年代前缀**：`masterpiece, best quality, very awa, newest, absurdres`（可按需加 `year 2024` / `year 2025`）
2. **人数**：`1girl, solo` / `2girls` / `1girl, 1boy`
3. **角色名**（原创角色省略）
4. **作品名 / 版权**（原创省略）
5. **画师串 / 媒介风格**（按需，如 `watercolor (medium)`）
6. **主体细节**：发色发型/瞳色/体型 → 表情/视线 → 服饰/配饰 → 动作/体位 → 构图/视角 → 背景/场景 → 光影/氛围
7. **分级词（按需）**：`general` / `sensitive` / `nsfw` / `explicit`

## 3. 年代与时期标签（控制画风时代感）
- 精确年份：`year 2024`、`year 2025`（也可指定更早年份）
- 时期标签：`newest`（2021–2024+）、`recent`（2018–2020）、`mid`（2014–2017）、`early`（2011–2014）、`old` / `oldest`（2010 及以前）

## 4. 标准负向提示词模板
```text
worst aesthetic, lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality, normal quality, jpeg artifacts, signature, watermark, username, blurry
```
- 生成 SFW 时可按需追加 `nsfw`；不想要兽人/毛茸茸元素时可追加 `furry, anthro, mammal`。

## 5. V-Pred 与 EPS 版本参数差异
- **V-Pred（v-prediction）**：光影对比与提示词遵循度更强；推荐 `Euler`（或适配的 `Euler a`）、**低 CFG `4.0–5.0`**（过高易过饱和/烧焦）、步数 `28–35`。
- **EPS（epsilon-prediction）**：更接近传统 SDXL；推荐 CFG `5.0–7.0`（动漫常取 `5.5` 左右）、步数 `28–35`。
- **常用原生分辨率**：`1024×1024`、`832×1216`（竖幅）、`1216×832`（横幅）。
