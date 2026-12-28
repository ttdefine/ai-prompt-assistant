#!/usr/bin/env python3
"""Unified, token-efficient LoRA + Danbooru prompt retriever and composer."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent
LORA_DB = BASE_DIR / "references" / "loras.json"
TAG_DB = BASE_DIR / "references" / "tags_db.json"

# Lightweight Chinese -> Danbooru standard tag hints
ZH_SYNONYMS: dict[str, list[str]] = {
    "少女": ["1girl"], "女孩": ["1girl"], "单人": ["solo"], "一个人": ["solo"],
    "少年": ["1boy"], "男孩": ["1boy"], "两女": ["2girls"], "一男一女": ["1girl+1boy"],
    "百合": ["yuri"], "银发": ["grey_hair", "white_hair"], "灰发": ["grey_hair"],
    "白发": ["white_hair"], "黑发": ["black_hair"], "金发": ["blonde_hair"],
    "红发": ["red_hair"], "粉发": ["pink_hair"], "蓝发": ["blue_hair"],
    "紫发": ["purple_hair"], "绿发": ["green_hair"], "棕发": ["brown_hair"],
    "长发": ["long_hair"], "短发": ["short_hair"], "双马尾": ["twintails"],
    "马尾": ["ponytail"], "呆毛": ["ahoge"], "刘海": ["bangs"], "披肩发": ["medium_hair"],
    "挑染": ["streaked_hair"], "红瞳": ["red_eyes"], "蓝瞳": ["blue_eyes"],
    "金瞳": ["yellow_eyes"], "紫瞳": ["purple_eyes"], "绿瞳": ["green_eyes"],
    "异色瞳": ["heterochromia"], "闭眼": ["closed_eyes"],
    "微笑": ["smile"], "笑": ["smile"], "大笑": ["laughing"], "脸红": ["blush"],
    "害羞": ["shy", "blush"], "哭": ["crying"], "流泪": ["tears"],
    "看镜头": ["looking_at_viewer"], "回头看": ["looking_back"],
    "张嘴": ["open_mouth"], "吐舌": ["tongue_out"], "冷漠": ["expressionless"],
    "鼓腮": ["pout"], "校服": ["school_uniform"], "水手服": ["serafuku"],
    "西装": ["suit"], "连衣裙": ["dress"], "和服": ["kimono"], "女仆装": ["maid"],
    "旗袍": ["china_dress"], "泳装": ["swimsuit"], "比基尼": ["bikini"],
    "内衣": ["lingerie"], "黑丝": ["black_pantyhose"], "白丝": ["white_thighhighs"],
    "过膝袜": ["thighhighs"], "丝袜": ["pantyhose"], "手套": ["gloves"],
    "眼镜": ["glasses"], "兜帽": ["hood"], "风衣": ["trench_coat"],
    "铠甲": ["armor"], "猫耳": ["cat_ears"], "狐耳": ["fox_ears"],
    "兽耳": ["animal_ears"], "翅膀": ["wings"], "尾巴": ["tail"],
    "站立": ["standing"], "坐着": ["sitting"], "躺着": ["lying"],
    "跪着": ["kneeling"], "奔跑": ["running"], "跳跃": ["jumping"],
    "抱膝": ["hugging_own_legs"], "比心": ["heart_hands"], "比耶": ["peace_sign"],
    "撑伞": ["holding_umbrella"], "持剑": ["holding_sword"],
    "特写": ["close-up"], "半身": ["upper_body", "cowboy_shot"], "全身": ["full_body"],
    "背影": ["from_behind"], "侧脸": ["profile"], "仰视": ["from_below"],
    "俯视": ["from_above"], "第一人称": ["pov"], "景深": ["depth_of_field"],
    "虚化": ["blurry_background"], "动态模糊": ["motion_blur"],
    "夜晚": ["night"], "雨夜": ["rain+night"], "下雨": ["rain"], "下雪": ["snow"],
    "樱花": ["cherry_blossoms"], "海边": ["beach"], "森林": ["forest"],
    "城市": ["cityscape"], "街道": ["street"], "屋顶": ["rooftop"],
    "教室": ["classroom"], "卧室": ["bedroom"], "废墟": ["ruins"],
    "星空": ["starry_sky"], "夕阳": ["sunset"], "日落": ["sunset"],
    "赛博朋克": ["cyberpunk"], "霓虹灯": ["neon_lights"], "逆光": ["backlighting"],
    "侧光": ["sidelighting"], "轮廓光": ["rim_light"], "倒影": ["reflection"], "雨滴": ["raindrops"],
    "水彩": ["watercolor_(medium)"], "油画": ["oil_painting_(medium)"],
    "黑白": ["monochrome"], "高画质": ["highres", "absurdres"], "漫画": ["comic"],
    # Games / Media / Derivative
    "鸣潮": ["wuthering_waves"], "声痕": ["tacet_mark_(wuthering_waves)"],
    "漂泊者": ["rover_(wuthering_waves)"], "明日方舟": ["arknights"],
    "源石": ["oripathy_lesion_(arknights)"], "阿米娅": ["amiya_(arknights)"],
    "原神": ["genshin_impact"], "神之眼": ["vision_(genshin_impact)"],
    "蔚蓝档案": ["blue_archive"], "光环": ["halo_(blue_archive)"],
    "星穹铁道": ["honkai:_star_rail"], "绝区零": ["zenless_zone_zero"],
    "邦布": ["bangboo_(zenless_zone_zero)"], "令咒": ["command_spell"],
    "赛博朋克边缘行者": ["cyberpunk_edgerunners"], "东方": ["touhou"],
}

H3_TEMPLATES: dict[str, str] = {
    "T2VA": (
        "## MiniMax-H3 [T2VA] (4-15s, English structure; keep <d> dialogue/on-screen text in original lang)\n"
        "integrated_multimodal_description: [Shot 1] <Style+initial framing+subject+action+camera(Type+Amp+Speed)+sound>. "
        "[Shot 2] At MM:SS.mmm, <cut/transition+action+speaker (S1) says: <d>[Lang] ...</d>>.\n"
        "overall_soundscape: <ambient audio, SFX, room tone; no full dialogue>\n"
        "non_diegetic_music: <BGM mood/instruments/tempo or 'None'>"
    ),
    "I2VA": (
        "## MiniMax-H3 [I2VA] (Start from <Picture 1> at 0.00s)\n"
        "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.\n"
        "integrated_multimodal_description: [Shot 1] <Style>, the subject shown in <Picture 1> <develops forward+camera(Type+Amp+Speed)+audio>. "
        "[Shot 2] At MM:SS.mmm, ...\n"
        "overall_soundscape: <ambient+SFX>\n"
        "non_diegetic_music: <BGM or 'None'>"
    ),
    "FL2VA": (
        "## MiniMax-H3 [FL2VA] (Continuous path <Picture 1> -> <Picture 2>, prefer single [Shot 1])\n"
        "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced; "
        "at S.SS seconds, <Picture 2> (from [Shot 1]) aligns with the end frame.\n"
        "integrated_multimodal_description: [Shot 1] <Style>, beginning from <Picture 1> and continuously transitioning to <Picture 2> <action+camera+audio>.\n"
        "overall_soundscape: <ambient+SFX>\n"
        "non_diegetic_music: <BGM or 'None'>"
    ),
    "L2VA": (
        "## MiniMax-H3 [L2VA] (Infer opening -> converge to <Picture 1> at end)\n"
        "How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark.\n"
        "integrated_multimodal_description: [Shot 1] <Style+plausible opening... converging onto <Picture 1> at S.SSs>.\n"
        "overall_soundscape: <ambient+SFX>\n"
        "non_diegetic_music: <BGM or 'None'>"
    ),
    "Ref2VA": (
        "## MiniMax-H3 [Ref2VA] (Full-reference: keep <Subject N>/<Picture N>/<Video N>/<Audio N> consistent)\n"
        "subject_definitions: <Subject 1>: ... | <Picture 1>: ...\n"
        "summary: <concise overview>\n"
        "retention_analysis: <Subject 1> (appears in [Shot 1]): fully_preserved - ...\n"
        "detailed_description: <Style opening>. [Shot 1] ... [Shot 2] At MM:SS.mmm, ...\n"
        "overall_soundscape: <ambient+SFX>\n"
        "non_diegetic_music: <BGM or 'None'>"
    ),
}

WAN_TEMPLATES: dict[str, str] = {
    "T2V": (
        "## Wan 2.2 [T2V] (25-80 words, front-load key traits; NO model/fps/res in prompt)\n"
        "Formula: Subject(desc) + Scene(desc) + Motion(speed+dir+bg motion) + Camera(pan/tilt/dolly/orbit/crane) + Aesthetic(2-6 anchors)\n"
        "Progression: Opening shot -> Camera motion -> Pay-off (single coherent clip)\n"
        "Neg: bright colors, overexposed, static, blurred details, low quality, extra fingers, malformed limbs, cluttered background"
    ),
    "I2V": (
        "## Wan 2.2 [I2V / TI2V] (Image anchors subject/style — DO NOT re-describe static appearance)\n"
        "Formula: Motion(subject action + speed/amplitude + subtle bg motion) + Camera(pan/tilt/dolly/orbit/crane + pace)\n"
        "Note: Focus only on what changes over time; load Wan 2.2 HIGH + LOW LoRAs in pairs.\n"
        "Neg: bright colors, overexposed, static, blurred details, low quality, extra fingers, malformed limbs"
    ),
    "Animate": (
        "## Wan Animate 2 (Separate main prompt + motion prompt)\n"
        "Main: Character appearance + Background + Optional viewpoint\n"
        "Motion: Explicit action sequence + camera move | Neg: static, blurred details, malformed limbs"
    ),
}

QWEN_TEMPLATES: dict[str, str] = {
    "T2I": (
        "## Qwen-Image [T2I] (Observer prose, ~20 sentences/400-500 words in English; NO '8K/masterpiece/highly detailed')\n"
        "Structure: Direct subject/scene opening (NO 'The image is a...' / 'This is a...' / meta-purpose framing) -> walk frame with 8-14 positional phrases -> quoted \"rendered text\" in original script -> lighting sentence -> closing composition summary.\n"
        "Rule: Do NOT write aspect ratio/pixels or task-purpose narration inside prompt (report wh_ratio separately, e.g. 3:2)."
    ),
    "Edit": (
        "## Qwen-Image [Edit] (Attribute disentanglement: edit ONLY named traits; blanket-preserve untargeted areas)\n"
        "Language: Prose matches user language (ZH/EN); rendered \"text\" follows user text > image text > instruction lang.\n"
        "Refs: N=1 use '图像'/'the image'; N>=2 MUST use <image1>, <image2>. Size: wh_ratio OR ratio_follow (mutually exclusive)."
    ),
}

MOSS_TEMPLATES: dict[str, str] = {
    "Caption": (
        "## MOSS-Image [Caption] (Default for normal scenes; 600-800w standard / 200-320w per character block)\n"
        "Rules: NO quality words, NO artist strings, NO text unless requested, NO meta-framing ('This is a...', '用于...', '参考...'), positive only, front-load film grain.\n"
        "Halo/Anti-Prior: NEVER write 'no halo' on first pass (describe hair/bg naturally); NO light nouns (lamp/bulb), write hit points + falloff.\n"
        "Scale (4 rulers): de-name small props -> known ruler (60cm slab/2m door) -> same-depth level alignment -> crop edge for huge."
    ),
    "Layout": (
        "## MOSS-Image [Layout] (ONLY for text posters, multi-panel, or strict object interlock)\n"
        "JSON: {width, height, bbox_coord_space:'abs', bbox_format:'xyxy', summary:{caption, canvas:'single'}, items:[{label, caption, bbox}]}\n"
        "Note: Keep character blocks 200-320w; report width x height separately outside compiled prompt."
    ),
}

NOOBAI_TEMPLATES: dict[str, str] = {
    "VPred": (
        "## NoobAI-XL [V-Pred] (Danbooru/e621 tags with spaces; NO Pony 'score_9' tags; NO long NL prose)\n"
        "Order: Quality/Era (masterpiece, best quality, very awa, newest, absurdres) -> Count -> Character -> Copyright -> Artist/Medium -> Appearance/Outfit/Pose/Framing/BG/Light\n"
        "Neg: worst aesthetic, lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality, normal quality, jpeg artifacts, signature, watermark, username, blurry\n"
        "Params: Euler, CFG 4.0-5.0 (avoid high CFG burn), Steps 28-35, 832x1216 / 1216x832 / 1024x1024."
    ),
    "EPS": (
        "## NoobAI-XL [EPS] (Danbooru/e621 tags with spaces; NO Pony 'score_9' tags; NO long NL prose)\n"
        "Order: Quality/Era (masterpiece, best quality, very awa, newest, absurdres) -> Count -> Character -> Copyright -> Artist/Medium -> Appearance/Outfit/Pose/Framing/BG/Light\n"
        "Neg: worst aesthetic, lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality, normal quality, jpeg artifacts, signature, watermark, username, blurry\n"
        "Params: CFG 5.0-7.0 (~5.5 recommended), Steps 28-35, 832x1216 / 1216x832 / 1024x1024."
    ),
}

GROUP_ORDER: list[tuple[int, set[str]]] = [
    (1, {"metatags", "Artistic license", "Censorship", "Text"}),
    (2, {"Character count"}),
    (3, {"Body", "Body parts", "Hair", "Hair styles", "Hair color", "Eyes", "Eyes tags", "Breasts", "Skin", "Wings", "Tail", "Animal ears"}),
    (4, {"Expressions", "Face tags", "Focus tags"}),
    (5, {"Attire", "Dress", "Swimwear", "Footwear", "Legwear", "Headwear", "Accessories", "Eyewear", "Gloves", "Armor"}),
    (6, {"Posture", "Gestures", "Hands", "Arms", "Legs", "Sexual positions", "Sex acts", "Sex"}),
    (7, {"Image composition", "Camera", "Framing", "View"}),
    (8, {"Backgrounds", "Locations", "Objects", "Plants", "Creatures", "Weather", "Time"}),
    (9, {"Lighting", "Colors", "Visual aesthetic", "Patterns", "Prints"}),
]


def load_loras() -> dict:
    return json.loads(LORA_DB.read_text(encoding="utf-8"))


def load_tags() -> list[dict]:
    return json.loads(TAG_DB.read_text(encoding="utf-8"))["tags"]


def search_protocols(query: str, limit: int = 2) -> list[str]:
    proto_file = BASE_DIR / "references" / "scene-protocols.md"
    if not query.strip() or not proto_file.exists():
        return []
    text = proto_file.read_text(encoding="utf-8")
    sections = re.split(r"(?=^## \[P\d+\])", text, flags=re.MULTILINE)
    q_l = query.lower()
    scored: list[tuple[int, str]] = []
    for sec in sections:
        if not sec.startswith("## [P"):
            continue
        m = re.search(r"\*\*触发关键词\*\*:\s*(.+)", sec)
        if not m:
            continue
        kws = [k.strip().lower() for k in m.group(1).split(",") if k.strip()]
        hits = sum(1 for k in kws if k in q_l)
        if hits > 0:
            scored.append((hits, sec.strip()))
    scored.sort(key=lambda x: -x[0])
    return [s for _, s in scored[:limit]]


def search_symptoms(query: str) -> None:
    sym_file = BASE_DIR / "references" / "symptoms.md"
    if not sym_file.exists():
        print("symptoms.md not found.")
        return
    text = sym_file.read_text(encoding="utf-8")
    terms = tokenize(query)
    hits: list[str] = []
    for line in text.splitlines():
        if not line.startswith("- **"):
            continue
        line_l = line.lower()
        if not terms or any(t in line_l for t in terms):
            hits.append(line)
    if not hits:
        print("Symptoms: no exact match. Try broader keywords (人太小/发灰/灯/居中/光环/手/倒影/颗粒).")
        return
    print("## Symptoms Diagnosis (edit ONLY the matched sentence)")
    for h in hits[:8]:
        print(h)


def tokenize(text: str) -> list[str]:
    return [p.strip().lower() for p in re.split(r"[\s,，、;；/+|]+", text) if p.strip()]


# ---------- LoRA Search ----------
def score_lora(item: dict, raw_q: str, terms: list[str]) -> int:
    if not raw_q:
        return 1
    raw_l = raw_q.lower()
    path_l = item["path"].lower()
    base_l = item["base"].lower()
    desc_l = item["desc"].lower()
    hint_l = item.get("prompt_hint", "").lower()
    tags_l = [t.lower() for t in item.get("tags", [])]
    trigs_l = [t.lower() for t in item.get("triggers", [])]
    opts_l = [t.lower() for t in item.get("optional_words", [])]
    hay = " ".join([path_l, base_l, desc_l, hint_l] + tags_l + trigs_l + opts_l)

    score = 0
    for term in terms:
        if term in path_l:
            score += 6
        if term in trigs_l:
            score += 6
        if term == base_l:
            score += 5
        if term in tags_l:
            score += 4
        elif term in hay:
            score += 2
    for tag in tags_l:
        if len(tag) >= 2 and tag in raw_l:
            score += 4
    for trig in trigs_l:
        if len(trig) >= 2 and trig in raw_l:
            score += 5
    if base_l in raw_l:
        score += 4
    return score


def search_loras(query: str, task: str = "all", base: str = "all", nsfw: str = "all", top: int = 4) -> list[dict]:
    data = load_loras()
    terms = tokenize(query)
    matched = []
    for item in data["loras"]:
        if task != "all" and task not in item["task"]:
            continue
        if base != "all" and item["base"] != base:
            continue
        if nsfw == "true" and not item["nsfw"]:
            continue
        if nsfw == "false" and item["nsfw"]:
            continue
        s = score_lora(item, query, terms)
        if s > 0:
            matched.append((s, item))
    matched.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [m[1] for m in matched[:top]]


def print_loras(results: list[dict]) -> None:
    if not results:
        print("LoRA: (no match)")
        return
    print("## LoRA")
    for r in results:
        trigs = ", ".join(r["triggers"]) if r["triggers"] else "自然语言/功能"
        opts = f" | 可选:{','.join(r['optional_words'])}" if r.get("optional_words") else ""
        print(f"- [{r['base']}|{'/'.join(r['task'])}] `{r['path']}` w={r['weight']} | 触发:`{trigs}`{opts} | {r['desc']} ({r['prompt_hint']})")
        if r.get("sub_tags"):
            st = r["sub_tags"]
            print(f"  sub_tags: pos={','.join(st['positions'])} | ang={','.join(st['angles'])}")


def search_genatomy(query: str) -> None:
    data = load_loras()
    terms = tokenize(query)
    raw_l = query.lower()
    scored = []
    for tok in data.get("genatomy_tokens", []):
        hay = " ".join([tok["token"], tok["word"], tok["zh"]] + tok["tags"]).lower()
        s = sum(3 for t in terms if t in hay) + sum(4 for tag in tok["tags"] if len(tag) >= 2 and tag.lower() in raw_l)
        if tok["zh"].lower() in raw_l or tok["token"].lower() in raw_l:
            s += 5
        if s > 0:
            scored.append((s, tok))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        print("Genatomy: no exact match (gate: n5fw)")
        return
    print("## GenatomyFixer (gate: `n5fw` + gender)")
    for _, tok in scored[:10]:
        print(f"- `{tok['token']}` {tok['word']} ({tok['zh']})")


# ---------- Danbooru Search & Compose ----------
def expand_query(raw_query: str) -> list[str]:
    q = raw_query.strip()
    if not q:
        return []
    tokens: list[str] = []
    remaining = q
    for zh in sorted(ZH_SYNONYMS.keys(), key=len, reverse=True):
        if zh in remaining:
            for item in ZH_SYNONYMS[zh]:
                tokens.extend(item.split("+"))
            remaining = remaining.replace(zh, " ")
    for part in re.split(r"[,，、/|;；]+", remaining):
        part = re.sub(r"\s+", " ", part).strip().lower()
        if part and not re.fullmatch(r"[\u4e00-\u9fff\s]+", part):
            tokens.append(part)
    return list(dict.fromkeys(tokens))


def score_tag(tag: dict, query: str) -> float:
    q = query.strip().lower().replace(" ", "_")
    q_space = q.replace("_", " ")
    name = tag["name"].lower()
    name_space = name.replace("_", " ")
    meaning = tag.get("meaning", "").lower()
    groups = " ".join(tag.get("groups", [])).lower()

    score = 0.0
    if name == q:
        score += 120.0
    elif name.startswith(q + "_") or name.endswith("_" + q):
        score += 65.0
    elif q in name:
        score += 45.0
    else:
        q_words = [w for w in q_space.split() if len(w) >= 2]
        if q_words:
            name_words = set(name_space.split())
            hits = sum(1 for w in q_words if w in name_words)
            if hits == len(q_words):
                score += 75.0
            elif hits > 0:
                score += 30.0 * (hits / len(q_words))

    if score == 0.0:
        q_words = [w for w in q_space.split() if len(w) >= 3]
        if q_space in groups:
            score += 22.0
        if q_space in meaning:
            score += 18.0
        elif q_words:
            hits = sum(1 for w in q_words if re.search(rf"\b{re.escape(w)}\b", meaning))
            if hits == len(q_words):
                score += 16.0
            elif hits > 0:
                score += 6.0 * (hits / len(q_words))

    if score <= 0.0:
        return 0.0
    return score + math.log10(max(tag.get("post_count", 0), 1) + 1) * 1.5


def search_tags(tags: list[dict], query: str, top: int = 6, group_f: str | None = None, cat_f: str | None = None) -> list[tuple[float, dict]]:
    expanded = expand_query(query) or [query.strip().lower()]
    res = []
    for tag in tags:
        if cat_f and tag.get("category") != cat_f:
            continue
        if group_f and not any(group_f.lower() in g.lower() for g in tag.get("groups", [])):
            continue
        best = max(score_tag(tag, sub) for sub in expanded)
        if best > 0:
            res.append((best, tag))
    res.sort(key=lambda x: (x[0], x[1].get("post_count", 0)), reverse=True)
    return res[:top]


def get_order_tier(tag: dict) -> int:
    cat = tag.get("category")
    if cat == "meta":
        return 1
    if cat in {"character", "copyright"}:
        return 2
    groups = set(tag.get("groups", []))
    for tier, tier_groups in GROUP_ORDER:
        if groups & tier_groups:
            return tier
    return 6


def compose_tags(tags: list[dict], raw: str, use_space: bool = False, per_term: int = 1, brief: bool = True) -> None:
    if re.search(r"[,，|;；]", raw):
        raw_terms = [p.strip() for p in re.split(r"[,，|;；]+", raw) if p.strip()]
    else:
        raw_terms = expand_query(raw) or [raw.strip()]

    terms: list[str] = []
    for rt in raw_terms:
        if rt in ZH_SYNONYMS and any("+" in x for x in ZH_SYNONYMS[rt]):
            for item in ZH_SYNONYMS[rt]:
                terms.extend(item.split("+"))
        else:
            terms.append(rt)

    chosen: dict[str, tuple[str, dict]] = {}
    unmatched: list[str] = []
    for term in terms:
        hits = search_tags(tags, term, top=per_term)
        if not hits:
            unmatched.append(term)
            continue
        for _, t in hits:
            if t["name"] not in chosen:
                chosen[t["name"]] = (term, t)

    if not chosen:
        print("Danbooru: (no match)")
        return

    ordered = sorted(chosen.values(), key=lambda x: (get_order_tier(x[1]), -x[1].get("post_count", 0)))
    fmt = (lambda s: s.replace("_", " ")) if use_space else (lambda s: s)
    print("## Danbooru Tags")
    print(", ".join(fmt(t["name"]) for _, t in ordered))
    if brief:
        # Ultra-compact notes: skip obvious >500k general tags to save tokens
        notes = []
        for term, t in ordered:
            if t["post_count"] >= 500000 and "(" not in t["name"]:
                continue
            m = (t.get("meaning") or "")[:45].rstrip()
            if len(t.get("meaning") or "") > 45:
                m += "..."
            notes.append(f"`{fmt(t['name'])}`({t['post_count']//1000}k:{m})")
        if notes:
            print("Notes: " + " | ".join(notes))
    if unmatched:
        print("Unmatched(use NL): " + ", ".join(unmatched))


def main() -> None:
    p = argparse.ArgumentParser(description="Unified LoRA + Danbooru Prompt Hub")
    p.add_argument("--assist", action="store_true", help="Combined LoRA + Danbooru lookup in one call")
    p.add_argument("--q", default="", help="Query for LoRA / Danbooru search")
    p.add_argument("--tags", default="", help="Comma-separated or NL concepts for Danbooru tag composition")
    p.add_argument("--task", default="all", choices=["all", "image", "video", "edit"])
    p.add_argument("--base", default="all", choices=["all", "krea2", "minimax", "moss", "qwen", "wan", "zimage", "sdxl", "illustrious", "pony", "noobai", "flux"])
    p.add_argument("--nsfw", default="all", choices=["all", "true", "false"])
    p.add_argument("--genatomy", default="", help="Search GenatomyFixer z## tokens")
    p.add_argument("--h3", default="", choices=["", "T2VA", "I2VA", "FL2VA", "L2VA", "Ref2VA"], help="Print compact MiniMax-H3 prompt template")
    p.add_argument("--wan", default="", choices=["", "T2V", "I2V", "TI2V", "Animate"], help="Print compact Wan 2.2 prompt template")
    p.add_argument("--qwen", default="", choices=["", "T2I", "Edit"], help="Print compact Qwen-Image prompt template")
    p.add_argument("--moss", default="", choices=["", "Caption", "Layout"], help="Print compact MOSS-Image prompt rules")
    p.add_argument("--noobai", default="", choices=["", "VPred", "EPS"], help="Print compact NoobAI-XL prompt rules")
    p.add_argument("--symptoms", default="", help="Diagnose image defects and locate single-sentence fixes")
    p.add_argument("--franchise", default="", help="List IP copyright, derivative tags, and characters")
    p.add_argument("--explain", default="", help="Full wiki explanation for comma-separated tags")
    p.add_argument("--category", choices=["general", "meta", "copyright", "character"], default=None)
    p.add_argument("--group", default=None)
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--per-term", type=int, default=1)
    p.add_argument("--space", action="store_true", help="Replace underscores with spaces in Danbooru tags")
    p.add_argument("--summary", action="store_true", help="Show LoRA & Danbooru DB summary")
    args = p.parse_args()

    if args.summary:
        loras = load_loras()["loras"]
        tags = load_tags()
        counts: dict[str, int] = {}
        for x in loras:
            counts[x["base"]] = counts.get(x["base"], 0) + 1
        print(f"LoRAs: {len(loras)} ({', '.join(f'{k}:{v}' for k, v in sorted(counts.items()))}) | Danbooru Tags: {len(tags)}")
        return

    if args.genatomy:
        search_genatomy(args.genatomy)
        return

    if args.symptoms:
        search_symptoms(args.symptoms)
        return

    if args.assist:
        # Map Danbooru-centric bases to "all" when searching LoRAs unless matching a local LoRA base
        lora_base = args.base if args.base in {"all", "krea2", "minimax", "moss", "qwen", "wan", "zimage"} else "all"
        if args.q and args.base in {"all", "krea2", "minimax", "moss", "qwen", "wan", "zimage"}:
            print_loras(search_loras(args.q, args.task, lora_base, args.nsfw, top=4))
        elif args.base not in {"all", "krea2", "minimax", "moss", "qwen", "wan", "zimage"}:
            print(f"## LoRA\n- Base `{args.base}`: no local ComfyUI LoRA entries (use Danbooru tags + NL).")
        tag_query = args.tags or args.q
        if tag_query:
            compose_tags(load_tags(), tag_query, use_space=args.space, per_term=args.per_term, brief=True)
        if args.h3:
            print(H3_TEMPLATES[args.h3])
        elif args.base == "minimax":
            print(H3_TEMPLATES["T2VA"])
            print("(Other H3 modes available via --h3 I2VA|FL2VA|L2VA|Ref2VA)")
        if args.wan:
            key = "I2V" if args.wan == "TI2V" else args.wan
            print(WAN_TEMPLATES[key])
        elif args.base == "wan":
            print(WAN_TEMPLATES["T2V"])
            print("(Other Wan modes available via --wan I2V|TI2V|Animate)")
        if args.qwen:
            print(QWEN_TEMPLATES[args.qwen])
        elif args.base == "qwen":
            qmode = "Edit" if args.task == "edit" else "T2I"
            print(QWEN_TEMPLATES[qmode])
        if args.moss:
            print(MOSS_TEMPLATES[args.moss])
        elif args.base == "moss":
            print(MOSS_TEMPLATES["Caption"])
            print("(Use --moss Layout ONLY for text posters, multi-panel, or strict object interlock)")
        if args.noobai:
            print(NOOBAI_TEMPLATES[args.noobai])
        elif args.base == "noobai":
            print(NOOBAI_TEMPLATES["VPred"])
            print("(Use --noobai EPS for epsilon-prediction checkpoints; add --space for space-separated tags)")
        protos = search_protocols(" ".join([args.q, args.tags]))
        if protos:
            print("## Scene Protocols (matched)")
            for sec in protos:
                print(sec)
        assist_hay = " ".join([args.q, args.tags]).lower()
        if args.nsfw == "true" or (
            any(k in assist_hay for k in ["真人", "写实", "photorealistic", "realism", "realistic"])
            and any(k in assist_hay for k in ["nsfw", "18+", "成人", "私处", "裸", "nude", "pussy", "penis", "sex"])
        ):
            print("## Realistic NSFW Skin & Anatomy Rule")
            print("- Pos: natural skin texture with visible pores, subtle imperfections, fine peach fuzz, matte-to-satin finish, realistic anatomical folds and natural pigmentation.")
            print("- Avoid/Neg: plastic skin, waxy, overly glossy, wet oily sheen, airbrushed, overly smooth.")
        return

    if args.h3:
        print(H3_TEMPLATES[args.h3])
        return
    if args.wan:
        key = "I2V" if args.wan == "TI2V" else args.wan
        print(WAN_TEMPLATES[key])
        return
    if args.qwen:
        print(QWEN_TEMPLATES[args.qwen])
        return
    if args.moss:
        print(MOSS_TEMPLATES[args.moss])
        return
    if args.noobai:
        print(NOOBAI_TEMPLATES[args.noobai])
        return

    if args.franchise:
        tags = load_tags()
        exp = expand_query(args.franchise)
        needle = (exp[0] if exp else args.franchise).strip().lower().replace(" ", "_")
        cps = [t for t in tags if t.get("category") == "copyright" and needle in t["name"].lower()][:5]
        derivs = [t for t in tags if t.get("category") == "general" and re.search(rf"_\([^)]*{re.escape(needle)}[^)]*\)", t["name"].lower())][:args.top]
        chars = [t for t in tags if t.get("category") == "character" and re.search(rf"_\([^)]*{re.escape(needle)}[^)]*\)", t["name"].lower())][:args.top]
        print(f"## Franchise: {args.franchise} (`{needle}`)")
        if cps:
            print("Copyright: " + ", ".join(f"`{t['name']}`({t['post_count']//1000}k)" for t in cps))
        if derivs:
            print("Derivatives: " + ", ".join(f"`{t['name']}`({t['post_count']})" for t in derivs))
        if chars:
            print("Characters: " + ", ".join(f"`{t['name']}`({t['post_count']//1000}k)" for t in chars))
        return

    if args.explain:
        by_name = {t["name"].lower(): t for t in load_tags()}
        for name in [p.strip().lower().replace(" ", "_") for p in re.split(r"[,，\s]+", args.explain) if p.strip()]:
            t = by_name.get(name)
            print(f"- `{name}`: {t['meaning'] if t else 'Not in cache'}")
        return

    if args.tags:
        compose_tags(load_tags(), args.tags, use_space=args.space, per_term=args.per_term, brief=True)
        return

    if args.q:
        hits = search_tags(load_tags(), args.q, top=args.top, group_f=args.group, cat_f=args.category)
        for idx, (sc, t) in enumerate(hits, 1):
            m = (t.get("meaning") or "")[:100]
            print(f"{idx}. `{t['name']}` ({t['category']}, {t['post_count']:,}) - {m}")
        return

    p.print_help()


if __name__ == "__main__":
    main()
