# 疑难场景专项写作协议（P1–P9 精简速查）

## [P1] 先验解绑（Anti-Prior De-Coupling）
- **触发关键词**: 光环, halo, 翅膀, 羽翼, 饮品, 杯子, 白裙, 头纱, 铠甲, 兽耳, 尾巴, 解绑
- **核心解法（语义降级 + 物理占位 + 引擎负向）**：
  1. **语义降级**：不用高阶诱发词（禁 `angel/seraph` 改 `white feathered wings`；禁 `bride/wedding` 改 `white summer dress`）。
  2. **物理占位**：给头顶/双手安排具体实物。首轮防光环**严禁写 `no halo`**，改为写发丝与头顶背景实物（树枝/天花板/天空）的自然衔接；防拿杯写 `hands swing freely at her sides, leaving the cup untouched on the table`。
  3. **引擎负向**：仅在 NAI/Anima 等支持负向的引擎加 `{halo}, {head halo}, {floating halo}`；MOSS/Krea2/Flux 等仅在修复轮已长出光环时才用三连否认。

## [P2] 大动态与动作格斗（Action & Motion）
- **触发关键词**: 格斗, 打斗, 挥剑, 持剑, 动作, 腾空, 滞空, 透视, 俯冲, 动态
- **核心解法**：
  1. **定格 0.3s 运动中段**：不写连续过程，定格在蓄势（Coil）、击发中段（Mid-Arc）、滞空顶点（Apex）或落地制动（Recovery）。
  2. **双手解剖闭环**：持械/单手动作的同时，**必须紧接着定义非持械手位置**（如 `while her left hand is pulled tight against her hip in a clenched counterbalance fist`），消除多余手臂。
  3. **羽翼气动力学**：翅膀随动作受力（俯冲时紧贴背脊、急停时向前反张做空气刹车、低掠时扫起尘土）。
  4. **透视安全笼**：禁裸写 `extreme foreshortening`，改为沿兵器平面的侧前方三七开跟拍，并声明面部比例不受透视拉扯。

## [P3] 双人互动与对峙（Multi-Character & Combat Staging）
- **触发关键词**: 双人, 两人, 对峙, 对打, 交锋, 拥抱, 牵手, 多人, 群像, 串脸
- **核心解法**：
  1. **四手全清点（Quad-Lock）**：按顺序写清 A 右手、A 左手、B 右手、B 左手的各自动作与抓握，不留悬空手。
  2. **空间分栏与防火墙**：禁止用 `they / the two girls` 统括；用 `On camera left...` 与 `On camera right...` 划分左右站位，在客体描述中加入**排他性阻断**（如 `wearing charcoal leather without wings and without hair ornaments`）防特征串色。
  3. **接触点物理锚**：交锋或接触中心写具体物理事件（如 `bright orange sparks and friction smoke at the blade contact`）作为身体分界。
  4. **画面左右锚定（G99）**：正面/低机位用 `arm on the left/right side of the image` 替代易镜像的解剖左右。

## [P4] 介质成像与物理光学（Optical Media & Reflections）
- **触发关键词**: 倒影, 水洼, 镜面, 雨夜, 雨滴, 玻璃, 窗户, 透光, 焦散, 雾, 水下, 光学
- **核心解法**：
  1. **纯倒影四证据链**：俯视水洼边缘（水面边界切过画幅上方）+ 倒立几何事实（发丝向底边垂落、倒像完全颠倒）+ 水面漂浮物打断倒影（落叶/涟漪投下双影）+ 暗路面衬亮倒像。
  2. **窗玻防面部避让**：水痕/雾气易在人物脸部自动消失，必须写死①全幅无死角（`zero clear spots`）、②点名水痕直接切过脸/发/衣（`slide directly over her face and hair`）、③产生折射形变。
  3. **禁 CG 术语，改写物理表象**：用 `translucent light penetrating outer feather barbs` 替 `subsurface scattering`；用 `rippling web of refracted gold light` 替 `caustics`；用 `dusty sunbeams catching airborne motes` 替 `volumetric god rays`。

## [P5] 战损物理与机能装束（Battle Damage & Tactical Couture）
- **触发关键词**: 战损, 破损, 破甲, 断羽, 绷带, 机能, 护甲, 武装
- **核心解法**：
  1. **克制边缘战损**：不用泛泛的 `torn clothes`（易走光崩坏），改写袖口/裙摆抽丝毛边、烟熏暗斑、小臂紧绷亚麻战术绷带；羽翼战损落到“最外侧初级飞羽尖端焦黑断裂 + 2–3 片落羽”，不写 `broken wings`。
  2. **机能四层穿搭**：①贴身丝质内衬 → ②硬质护胸甲 → ③十字交叉皮革武装带与扣具 → ④加固护膝过膝袜与战靴，防止绑带融进皮肤。

## [P6] 混合光源与双色温分裂（Mixed Lighting & Split Tones）
- **触发关键词**: 双色温, 冷暖, 霓虹, 双光源, 混合光, 夜景, 烛光
- **核心解法**：
  1. **主副光权力阶梯**：严禁等权重，一方做大面积塑形主光（Key Light，如高右暖钠灯），另一方仅做极窄高反差切边光（Rim Light，如低左冷青霓虹）。
  2. **暗部脊梁断路器**：光源分居左右两侧，并在人物背脊/衣褶/地面交界处保留纯黑遮蔽暗带（`clean obsidian occlusion shadows`），明写两色互不混成脏灰。

## [P7] 21:9 宽银幕与极端机位（Cinematic Geometries）
- **触发关键词**: 21:9, 宽银幕, 宽幅, 俯拍, 仰拍, 极端机位, 倾斜, dutch
- **核心解法**：
  1. **21:9 构图**：主体放水平 1/3 或 4/10 处，用展开的羽翼/披风/建筑长廊横跨半屏以上，配单向低角度横切光。
  2. **60° 俯拍四事实**：禁 `directly overhead`，改写“前上方 60°”+ ①头顶发旋可见、②肩胸垂直压缩、③鞋仅见正面与鞋尖不露鞋底、④地面向身后退去。
  3. **倾斜构图**：写旋转角度 + 点名 3 条以上长线 + `not one level edge and not one plumb line`。

## [P8] 多格漫画与连续分镜（Storyboard & Continuity）
- **触发关键词**: 四格, 多格, 漫画, 分镜, 连续, 一致性
- **核心解法**：
  1. **四格节奏**：第 1 格特写（情绪引子）→ 第 2 格中景动作（爆发）→ 第 3 格宽全景（空间纵深）→ 第 4 格落地收势（余韵），明确垂直与水平黑色分格线。
  2. **跨图一致性**：把角色的发型、发饰、瞳色、服装材质固化为 100% 字符相同的“Canonical Identity Block”复制到每张图，保持同一主光方位与色温，每步只改机位与动作相位。

## [P9] 无人空景与静物尺度（Scenery & Scale）
- **触发关键词**: 空景, 无人, 静物, 桌面, 废墟, 巨物, 尺度, 道具
- **核心解法**：
  1. **建筑模数当尺子**：无人时小道具极易膨胀成巨物，必须放在标准模数上（60cm 地砖、4cm 厚实木桌沿、2m 标准门框）。
  2. **三重尺度锁定**：真实厘米数（`five centimetres long`）+ 通识比对（`no wider than two fingers`）+ 排他性否定（`strictly a small personal pin, never a large sculpture`）。
  3. **缺席的主角与斜影**：加入刚离开的物理痕迹（温茶、插地佩剑、散落羽毛）并用画外光源投出对角线长斜影做视觉骨架。
