# MOSS-Image 提示词工程规范（精简速查版）

## 1. 产物选型与格式
- **默认纯文本 Caption**：普通场景、人物写真、复杂插画一律使用纯文本正向提示词（本地草稿可为 `{"caption": "..."}`）。
- **Layout JSON（仅限必要时）**：仅在**明确文字排版（海报/封面）、多格分镜、或严格物体位置互锁**时使用：
  - 顶层字段：`width`, `height`, `bbox_coord_space: "abs"`, `bbox_format: "xyxy"`, `summary: {"caption": "...", "canvas": "single"}`, `items: [{"label": "object|character|text", "caption": "...", "bbox": [x1,y1,x2,y2]}]`。
  - 交付时在提示词外单独标明所需 `width × height`（如 `1536×1024`）。

## 2. MOSS 默认纪律与字数预算
- **五条默认纪律**：零文字（除非明确要字）、零质量词（禁 `masterpiece/best quality/8k`）、零画师串、只给正向、默认颗粒层前置到开头。
- **三档总预算**：紧 `450–550` 词（单主体特写）/ 标准 `600–800` 词（默认：人物+场所+证据物）/ 宽 `850–1100` 词（多道具/多空间层）。
- **单角色块控制（G64）**：`character` 块控制在 `200–320` 词；提示词过长且缺对位句时，人物会被放大 1.3–2.9 倍。

## 3. 十二个风格主头（一张图只开一个，质感层最多叠两层）
1. **自然光写实**：`The whole picture sits in the middle of the value range, and the light comes from one direction only.`（禁 `cinematic/dramatic`）
2. **电影感低调**：`Low key: everything is either in the one light or in a dark that has no light of its own.`（单光源+光路三落点+暗面积数字）
3. **硬光高调**：`High key: the lit surfaces are the subject and the shadow does the drawing.`（边缘 `cut like a blade, with no gradient at all` + 三个黑锚点）
4. **胶片/廉价相机**：`A badly exposed frame from a cheap camera, and the picture is the better for its mistakes.`（颗粒前置+1–2种可控缺陷+三处色相幸存）
5. **家庭录像/8mm**：`One frame from a home video camera: soft, slightly underexposed, with the colour drifting warm.`
6. **黑白**：`Black and white only: no colour anywhere, and the whole picture is built from four values.`（禁任何色相词）
7. **长曝光**：`A long exposure: everything that moved has left a smear and everything that stood still is sharp.`（运动物写成痕迹）
8. **古典名画**：`painted the way <作者> painted <具体作品>`（点名后删掉自己的笔触细节）
9. **木刻版画**：`A woodcut: flat black shapes cut by hand, with a knife mark wherever a line changes direction.`（禁网点/半调）
10. **水墨**：`Ink on paper: the picture is mostly empty paper, and the ink only does the work it has to.`（留白占 3–4 成，不把纸写成 item）
11. **极简平面/海报**：`A flat printed rectangle: no perspective, no camera, no depth.`（推荐用 Layout）
12. **建筑/空间**：`The room is the subject; the light is what describes it.`

## 4. 世界规则与尺寸四把尺（最易翻车点）
- **光环防“欲盖弥彰”律**：常规角色**首轮严禁**写 `no halo` 或 `nothing hovering`，自然写发丝与头顶背景衔接即可；仅当出图**已经**长出光环时，修复轮才用三连否认压制。
- **光源禁名词（G41）**：禁写 `lamp / bulb / tube / fixture`（否则灯会被画进画面），只写光从哪来、落在哪三处、衰减方向与未照亮区。
- **否定转正面规定（G42/G44/G80）**：不写“里面什么都没有 / 没有窗棂”，改为“里面装着什么”或“光从屋顶一道裂缝漏下”；不写“没有字的招牌”，改为“只有光的灯箱”。
- **机位写事实不写形容词**：禁只写 `from below / directly overhead / dutch angle`；俯拍写前上方 60° 并列四条事实（头顶发旋可见、肩胸压缩、鞋看顶面、地面向后退）；倾斜点名 3 条以上长线 + `not one level edge and not one plumb line`；复杂机位删 `full body`。
- **尺寸四把尺（按优先级）**：
  1. **去名尺**：要小就别叫名字（不叫“马克杯”，写“带单柄的白釉圆柱”）。
  2. **公认尺+距离**：砖 24cm、地砖 30–60cm、门高 2m、易拉罐 12cm。
  3. **同深度水平对位句**：`the top of her head sits a little below the top edge of the lockers`（那条边必须水平贯穿且同地面线）。
  4. **裁切尺（做巨大）**：`her forehead runs out past the top edge`。
