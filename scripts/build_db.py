#!/usr/bin/env python3
"""Fetch and build a clean local Danbooru tags + wiki meanings + tag_groups database."""

from __future__ import annotations

import concurrent.futures
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URL = "https://danbooru.donmai.us"
HEADERS = {"User-Agent": "DanbooruRuleSkillBuilder/1.0"}
OUT_PATH = Path(__file__).resolve().parent.parent / "references" / "tags_db.json"


def fetch_json(url: str, retries: int = 3) -> dict | list:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            if attempt == retries - 1:
                raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc
            time.sleep(1.0 * (attempt + 1))
    return []


def clean_dtext(body: str) -> str:
    """Extract concise, readable meaning from Danbooru DText wiki body."""
    if not body:
        return ""
    # Cut off Examples / See also / Related sections
    body = re.split(r"(?im)^h[1-6]\.\s*(Examples|See also|Related|External links|Trivia|History)\b", body)[0]
    # Remove [expand]...[/expand], [quote]...[/quote], [tn]...[/tn] blocks
    body = re.sub(r"\[expand(?:=[^\]]*)?\].*?\[/expand\]", " ", body, flags=re.S | re.I)
    body = re.sub(r"\[/?(?:b|i|u|s|spoiler|nodtext|quote|tn|code)\]", "", body, flags=re.I)
    # Remove post/thumb embeds
    body = re.sub(r"!(?:post|asset)\s*#\d+", "", body)
    body = re.sub(r"thumb\s*#\d+", "", body)
    # Replace [[tag|label]] -> label, [[tag]] -> tag
    body = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", body)
    body = re.sub(r"\[\[([^\]]+)\]\]", r"\1", body)
    # Replace "text":url -> text
    body = re.sub(r'"([^"]+)"\s*:\s*https?://\S+', r"\1", body)
    # Remove remaining URLs and headings
    body = re.sub(r"https?://\S+", "", body)
    body = re.sub(r"(?m)^h[1-6](?:#\S+)?\.\s*", "", body)
    body = re.sub(r"(?m)^\*+\s*", "", body)
    # Collapse whitespace
    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    text = " ".join(lines)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 260:
        # Try to cut at sentence boundary
        cut = text[:260]
        last_dot = max(cut.rfind(". "), cut.rfind("。"))
        if last_dot > 80:
            text = cut[: last_dot + 1]
        else:
            text = cut.rstrip() + "..."
    return text


def _add_tag_batch(tags: dict[str, dict], data: list[dict], category_label: str) -> None:
    for item in data:
        name = item["name"]
        if name in tags:
            continue
        tags[name] = {
            "name": name,
            "post_count": item.get("post_count", 0),
            "category": category_label,
            "groups": [],
            "meaning": "",
        }


def fetch_tags() -> dict[str, dict]:
    tags: dict[str, dict] = {}
    # Category 0: General (5 pages x 1000 = 5000 top tags)
    for page in range(1, 6):
        url = f"{BASE_URL}/tags.json?limit=1000&page={page}&search[order]=count&search[category]=0&search[is_deprecated]=false"
        data = fetch_json(url)
        if not data:
            break
        _add_tag_batch(tags, data, "general")
        print(f"Fetched general tags page {page}: {len(data)} items (total {len(tags)})")
        time.sleep(0.25)

    # Category 0 derivative tags: *_(*) (e.g. tacet_mark_(wuthering_waves), vision_(genshin_impact))
    for page in range(1, 3):
        url = (
            f"{BASE_URL}/tags.json?limit=1000&page={page}"
            "&search[name_matches]=*_(*)&search[order]=count&search[category]=0&search[is_deprecated]=false"
        )
        data = fetch_json(url)
        if not data:
            break
        _add_tag_batch(tags, data, "general")
        print(f"Fetched derivative general tags page {page}: {len(data)} items (total {len(tags)})")
        time.sleep(0.25)

    # Category 3: Copyright / Game / Media franchises (top 1000)
    url = f"{BASE_URL}/tags.json?limit=1000&page=1&search[order]=count&search[category]=3&search[is_deprecated]=false"
    data = fetch_json(url)
    _add_tag_batch(tags, data, "copyright")
    print(f"Fetched copyright tags: {len(data)} items (total {len(tags)})")
    time.sleep(0.25)

    # Category 4: Characters (top 3000)
    for page in range(1, 4):
        url = f"{BASE_URL}/tags.json?limit=1000&page={page}&search[order]=count&search[category]=4&search[is_deprecated]=false"
        data = fetch_json(url)
        if not data:
            break
        _add_tag_batch(tags, data, "character")
        print(f"Fetched character tags page {page}: {len(data)} items (total {len(tags)})")
        time.sleep(0.25)

    # Category 5: Meta (top 500)
    url = f"{BASE_URL}/tags.json?limit=500&page=1&search[order]=count&search[category]=5&search[is_deprecated]=false"
    data = fetch_json(url)
    _add_tag_batch(tags, data, "meta")
    print(f"Fetched meta tags: {len(data)} items (total {len(tags)})")
    return tags


def fetch_wikis() -> dict[str, str]:
    wikis: dict[str, str] = {}
    for page in range(1, 11):
        url = (
            f"{BASE_URL}/wiki_pages.json?limit=1000&page={page}"
            "&search[order]=post_count&search[hide_deleted]=true&only=title,body"
        )
        data = fetch_json(url)
        if not data:
            break
        for item in data:
            title = item.get("title", "").strip().replace(" ", "_")
            body = item.get("body", "")
            if title and body:
                meaning = clean_dtext(body)
                if meaning:
                    wikis[title] = meaning
        print(f"Fetched wiki pages {page}: {len(data)} items (total meanings {len(wikis)})")
        time.sleep(0.2)
    return wikis


def fetch_single_group(group_title: str) -> tuple[str, list[str]]:
    encoded = urllib.parse.quote(group_title.replace(" ", "_"), safe="")
    url = f"{BASE_URL}/wiki_pages/{encoded}.json"
    try:
        data = fetch_json(url)
    except Exception:
        return group_title, []
    body = data.get("body", "") if isinstance(data, dict) else ""
    # Extract [[tag]] links excluding tag group/howto/help links
    raw_links = re.findall(r"\[\[([^\]|#]+)", body)
    found: list[str] = []
    for link in raw_links:
        t = link.strip().lower().replace(" ", "_")
        if not t or ":" in t:
            continue
        found.append(t)
    short_name = re.sub(r"^tag\s+group:\s*", "", group_title, flags=re.I).strip()
    return short_name, list(dict.fromkeys(found))


def fetch_tag_groups() -> dict[str, list[str]]:
    index = fetch_json(f"{BASE_URL}/wiki_pages/tag_groups.json")
    body = index.get("body", "") if isinstance(index, dict) else ""
    group_titles = re.findall(r"\[\[([Tt]ag [Gg]roup:[^\]|#]+)", body)
    group_titles = list(dict.fromkeys(g.strip() for g in group_titles))
    print(f"Found {len(group_titles)} tag groups, fetching...")

    tag_to_groups: dict[str, list[str]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for short_name, members in pool.map(fetch_single_group, group_titles):
            for tag in members:
                tag_to_groups.setdefault(tag, [])
                if short_name not in tag_to_groups[tag]:
                    tag_to_groups[tag].append(short_name)
    print(f"Mapped {len(tag_to_groups)} tags to tag groups")
    return tag_to_groups


def main() -> None:
    tags = fetch_tags()
    wikis = fetch_wikis()
    tag_to_groups = fetch_tag_groups()

    matched_wikis = 0
    matched_groups = 0
    for name, entry in tags.items():
        if name in wikis:
            entry["meaning"] = wikis[name]
            matched_wikis += 1
        if name in tag_to_groups:
            entry["groups"] = tag_to_groups[name]
            matched_groups += 1

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    sorted_tags = sorted(tags.values(), key=lambda x: x["post_count"], reverse=True)
    payload = {
        "source": "https://danbooru.donmai.us/",
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "count": len(sorted_tags),
        "tags": sorted_tags,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=None), encoding="utf-8")
    print(
        f"Saved {len(sorted_tags)} tags to {OUT_PATH} "
        f"(with wiki meaning: {matched_wikis}, with groups: {matched_groups})"
    )


if __name__ == "__main__":
    main()
