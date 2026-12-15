# AI 提示词统一助手（ai-prompt-assistant）

面向 AI 绘画与 AI 生视频工作流的统一提示词 Agent Skill，整合 **可扩展的本地 LoRA 检索接口**、**Danbooru 标准标签库** 以及 **MiniMax-H3 / Wan 2.2 / Qwen-Image** 等多模型官方提示词规范，通过单次脚本调用实现低 Token 消耗的联合检索与提示词组装。

> **项目定位与开源说明**：
> - 本项目**仅做提示词规范汇总、本地索引与检索辅助**，不包含任何底模权重或 LoRA 模型文件，也不直接生成图像或视频。
> - 本公开版本已移除个人本地 LoRA 索引条目，`references/loras.json` 默认为空的可扩展接口。**LoRA 检索与触发提示词功能需配合你本地已有的 LoRA 文件使用**——按下方接口规范将本地 LoRA 信息填入 `references/loras.json` 后即可运行。

## 核心功能

### 1. 本地 LoRA 检索与触发词注入（可扩展接口）
`scripts/prompt_hub.py` 通过读取 `references/loras.json` 中的 `loras` 数组，为本地已有 LoRA 提供：
- **多维度检索**：按任务类型（`image` / `video` / `edit` / `all`）、底模（`krea2` / `minimax` / `moss` / `qwen` / `wan` / `zimage`）、NSFW 过滤（`--nsfw`）及中英文关键词匹配最合适的本地 LoRA。
- **自动输出触发词与权重**：返回本地 LoRA 相对路径、建议权重区间、必加固定触发词（`triggers`）与可选辅助词（`optional_words`），并在生成提示词时自动将固定触发词原样嵌入正向提示词。

### 2. Danbooru 标签库与中文同义词映射
内置 `11,419` 条 Danbooru 标签及精简 Wiki 释义（`references/tags_db.json`），覆盖 `general`、`meta`、`copyright`、`character` 四类标签：
- **中文同义词映射**：内置常用中文视觉要素到标准 Danbooru 标签的映射（人物数量、发色瞳色、表情、服饰、姿势、镜头构图、场景光影及常见游戏/动画作品与衍生词）。
- **作品与角色检索**（`--franchise`）：一键列出指定作品的版权标签（`copyright`）、角色标签（`character`）及衍生特征标签（如声痕、光环、神之眼等）。
- **标签释义查询**（`--explain`）：查看指定标签的本地缓存 Wiki 释义。
- **专项词条检索**（`--genatomy`）：查询 `GenatomyFixer` 对应的 `z##` 词条。

### 3. 主流生图 / 生视频模型规范模板
- **MiniMax-H3**（`--h3`）：支持 `T2VA`、`I2VA`、`FL2VA`、`L2VA`、`Ref2VA` 五种模式模板，规范 `[Shot k]` 分镜切点、时间戳、运镜描述、`<d>[Lang] ...</d>` 台词与环境音景结构。
- **Wan 2.2**（`--wan`）：支持 `T2V`、`I2V`、`TI2V`、`Animate` 模式模板，提供主体/场景/运动/运镜公式与常用负向词参考，并提示 `HIGH/LOW` 成对加载。
- **Qwen-Image**（`--qwen`）：支持 `T2I`（纯英文观察者长段落规范）与 `Edit`（单图/多图 `<image1>/<image2>` 局部编辑保留规范）。
- **Danbooru 系底模**：兼容 `Illustrious`、`Pony`、`SDXL`、`Flux` 等，输出标准标签组合（支持逗号或 `--space` 空格分隔）。

### 4. 离线库构建脚本
`scripts/build_db.py` 支持从 Danbooru 接口抓取标签、清洗 DText Wiki 释义并重新生成本地 `references/tags_db.json`。

## 接入本地已有 LoRA

在 `references/loras.json` 的 `"loras"` 数组中添加你本地已有的 LoRA 条目即可启用 LoRA 检索与触发词提示（完整示例见 [references/loras.example.json](references/loras.example.json)）：

```json
{
  "version": "1.0",
  "loras": [
    {
      "id": 1,
      "path": "Moss\\your_local_lora.safetensors",
      "base": "moss",
      "task": ["image"],
      "type": "style",
      "nsfw": false,
      "desc": "LoRA 功能与画风说明（用于关键词检索与展示）",
      "triggers": ["your_trigger_word"],
      "trigger_mode": "fixed",
      "optional_words": ["optional_tag_1", "optional_tag_2"],
      "prompt_hint": "使用提示（如：必须加入触发词 your_trigger_word）",
      "weight": "0.6-0.8",
      "tags": ["moss", "关键词1", "关键词2"]
    }
  ]
}
```

关键字段说明：
- `path`：本地 ComfyUI `models/loras` 目录下的相对路径。
- `base`：所属底模标识，支持 `krea2` / `minimax` / `moss` / `qwen` / `wan` / `zimage`。
- `task`：适用任务列表，如 `["image"]`、`["video"]`、`["image", "edit"]`。
- `triggers`：固定触发词列表；若无需固定触发词可留空 `[]` 并把 `trigger_mode` 设为 `"natural_language"` 或 `"weight_only"`。
- `tags` / `desc`：检索匹配依据，建议同时填写中英文关键词。

## 目录结构

```text
ai-prompt-assistant/
├── SKILL.md                  # Agent Skill 核心指令与组装规范
├── README.md                 # 中文说明文档
├── .gitignore
├── scripts/
│   ├── prompt_hub.py         # 联合检索与模板输出主脚本（零第三方依赖）
│   └── build_db.py           # Danbooru 标签与释义库构建脚本
└── references/
    ├── loras.json            # 可扩展的本地 LoRA 接口文件（默认为空）
    ├── loras.example.json    # 本地 LoRA 条目配置示例
    ├── tags_db.json          # 11,419 条 Danbooru 标签及释义缓存
    ├── h3-base.txt           # MiniMax-H3 基础提示词规范参考
    ├── h3-ref.txt            # MiniMax-H3 参考图/主体一致性规范参考
    ├── qwen-t2i.md           # Qwen-Image 文生图规范参考
    ├── qwen-edit.md          # Qwen-Image 图像编辑规范参考
    └── wan22.md              # Wan 2.2 视频生成规范参考
```

## 快速开始

### 运行环境
- Python 3.10+（仅使用标准库，零第三方依赖，无需 API Key）

### 作为 Agent Skill 使用
将本目录放入支持 `SKILL.md` 规范的 Agent `skills/` 目录中，在 `references/loras.json` 配置好你本地的 LoRA 后，在对话中直接提出生图、改图、生视频、查 LoRA 触发词或 Danbooru 标签组合需求即可触发。

### 命令行独立检索示例

1. **查看内置资源统计**
   ```powershell
   python scripts/prompt_hub.py --summary
   ```

2. **联合检索（本地 LoRA + 触发词 + Danbooru 标签 + 模型模板）**
   ```powershell
   python scripts/prompt_hub.py --assist --task video --base wan --q "赛博朋克 霓虹 雨夜" --tags "少女,风衣,霓虹灯,雨夜" --wan T2V
   ```

3. **MiniMax-H3 首帧生视频（I2VA）模板检索**
   ```powershell
   python scripts/prompt_hub.py --assist --task video --base minimax --q "电影感 特写" --h3 I2VA
   ```

4. **检索作品、角色与衍生特征标签**
   ```powershell
   python scripts/prompt_hub.py --franchise "鸣潮"
   ```

5. **查询标签 Wiki 释义**
   ```powershell
   python scripts/prompt_hub.py --explain "cowboy_shot,tacet_mark_(wuthering_waves)"
   ```

6. **仅组合 Danbooru 标签（空格分隔）**
   ```powershell
   python scripts/prompt_hub.py --tags "少女,银发,红瞳,校服,逆光" --space
   ```

## 归属权与免责声明

1. **项目定位**：本项目仅提供提示词规范汇总、标签与本地 LoRA 索引检索工具，不提供任何模型权重、LoRA 文件或媒体生成服务。请使用者自行遵守所在地区法律法规及各 AI 模型/平台的使用条款。
2. **代码与文档归属**：本仓库中的检索脚本（`scripts/`）及 Skill 编排文档（`SKILL.md`、`README.md` 等）归项目作者所有，采用 [MIT License](LICENSE) 开源。
3. **Danbooru 标签数据归属**：`references/tags_db.json` 中的标签名称、分类、计数及精简 Wiki 释义均通过 `scripts/build_db.py` 采集自 [Danbooru](https://danbooru.donmai.us/) 公开只读接口，其原始数据与社区编写的 Wiki 内容归 Danbooru 及其社区贡献者所有。本仓库仅将其用于离线提示词检索与格式映射，不主张对该部分数据的版权，亦不作为独立商业数据库分发。
4. **模型规范与第三方资产归属**：`references/` 中整理的 MiniMax-H3、Wan 2.2、Qwen-Image 等提示词规范参考自各模型公开文档与社区实践，对应模型名称、商标及原始规范归各自官方所有；用户通过 `references/loras.json` 接入的本地 LoRA 文件及其触发词归各自创作者所有。

## 开源协议

本项目代码与原创文档采用 [MIT License](LICENSE) 开源。第三方公开数据与参考规范遵循其各自原始归属与使用条款。
