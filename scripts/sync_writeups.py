#!/usr/bin/env python3
"""Sync valid writeups from ctf-writeups into grouped Hugo Page Bundles under content/posts/."""

import argparse
import datetime
import re
import shutil
import subprocess
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
SKIP_DIR_NAMES = {".git", ".github", "node_modules", "__pycache__"}
PLATFORM_CATEGORIES = {
    "portswigger": "PortSwigger Labs",
    "tryhackme": "TryHackMe",
}


def slugify(text: str) -> str:
    """Convert arbitrary text into a URL-friendly lowercase slug."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug or "post"


def extract_table_fields(text: str) -> dict[str, str]:
    """Parse key-value pairs from a Markdown Challenge Info table."""
    fields: dict[str, str] = {}
    for line in text.splitlines():
        match = re.match(r"^\|\s*\*\*([^*|]+)\*\*\s*\|\s*(.+?)\s*\|$", line.strip())
        if not match:
            continue
        key = match.group(1).strip().lower()
        val = match.group(2).strip().strip("`").strip()
        if val:
            fields[key] = val
    return fields


def parse_date(fields: dict[str, str], md_file: Path, source_root: Path) -> str:
    """Resolve publish date (YYYY-MM-DD) from table, git log, or today."""
    raw = fields.get("date solved") or fields.get("date", "")
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        if raw:
            try:
                return datetime.datetime.strptime(raw, fmt).date().isoformat()
            except ValueError:
                pass
    try:
        rel = md_file.relative_to(source_root)
        out = subprocess.check_output(
            ["git", "-C", str(source_root), "log", "-1", "--format=%cs", "--", str(rel)],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        if re.match(r"^\d{4}-\d{2}-\d{2}$", out):
            return out
    except (subprocess.SubprocessError, ValueError):
        pass
    return datetime.date.today().isoformat()


def extract_description(text: str, name: str, competition: str) -> str:
    """Extract a short clean summary outside code blocks or build a fallback description."""
    in_code = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not stripped or stripped.startswith(("#", "|", "![", ">", "---")):
            continue
        if stripped.startswith("- "):
            stripped = stripped[2:].strip()
        if len(stripped) >= 25:
            clean = re.sub(r"[`*_]", "", stripped).replace('"', "'")
            return (clean[:147] + "...") if len(clean) > 150 else clean
    if competition:
        return f"Writeup bài {name} ({competition}).".replace('"', "'")
    return f"Writeup bài {name}.".replace('"', "'")


def build_frontmatter(
    title: str,
    date_str: str,
    category_label: str,
    tags: list[str],
    series: str,
    description: str,
    has_math: bool,
) -> str:
    """Build Hugo YAML frontmatter compatible with Spectra and other Hugo themes."""
    tags_yaml = ", ".join(f'"{t}"' for t in tags)
    lines = [
        "---",
        f'title: "{title.replace(chr(34), chr(39))}"',
        f"date: {date_str}",
        "draft: false",
        f'categories: ["{category_label}"]',
        f"tags: [{tags_yaml}]",
    ]
    if series:
        lines.append(f'series: ["{series.replace(chr(34), chr(39))}"]')
    lines.extend([
        f"math: {'true' if has_math else 'false'}",
        "toc: true",
        f'description: "{description}"',
        "---",
        "",
    ])
    return "\n".join(lines)


def ensure_section_index(section_dir: Path, title: str, description: str = "") -> None:
    """Ensure a nested section (e.g. a CTF event) has an _index.md file."""
    section_dir.mkdir(parents=True, exist_ok=True)
    index_file = section_dir / "_index.md"
    escaped_title = title.replace('"', "'")
    lines = ["---", f'title: "{escaped_title}"']
    if description:
        lines.append(f'description: "{description.replace(chr(34), chr(39))}"')
    lines.extend(["---", ""])
    index_file.write_text("\n".join(lines), encoding="utf-8")


def discover_writeups(source_root: Path) -> list[tuple[Path, str, str, str, tuple[str, ...]]]:
    """Return list of (writeup_md_path, category_slug, group_slug, post_slug, logical_parts)."""
    discovered: list[tuple[Path, str, str, str, tuple[str, ...]]] = []
    for md_file in sorted(source_root.rglob("writeup.md")):
        if any(part in SKIP_DIR_NAMES for part in md_file.parts):
            continue
        if md_file.stat().st_size == 0:
            continue

        rel_parts = md_file.relative_to(source_root).parts
        logical = rel_parts[:-1]
        if logical and logical[-1].lower() == "solve":
            logical = logical[:-1]
        if len(logical) < 2:
            continue

        root_key = logical[0].lower()
        if root_key in PLATFORM_CATEGORIES:
            category_slug = root_key
            if len(logical) >= 3:
                group_slug = slugify(logical[1])
                post_slug = slugify(logical[2])
            else:
                group_slug = ""
                post_slug = slugify(logical[1])
        else:
            category_slug = "ctf-writeups"
            group_slug = slugify(logical[0])
            post_slug = slugify(logical[1])

        discovered.append((md_file, category_slug, group_slug, post_slug, logical))
    return discovered


def sync_one(
    md_file: Path,
    category_slug: str,
    group_slug: str,
    post_slug: str,
    logical: tuple[str, ...],
    source_root: Path,
    blog_root: Path,
) -> int:
    """Sync a single writeup.md and its sibling images into a grouped Hugo Page Bundle."""
    src_dir = md_file.parent
    raw_text = md_file.read_text(encoding="utf-8")
    fields = extract_table_fields(raw_text)

    if category_slug in PLATFORM_CATEGORIES:
        cat_label = PLATFORM_CATEGORIES[category_slug]
        group_title = logical[1].replace("_", " ").replace("-", " ") if group_slug else cat_label
        fallback_name = logical[2] if group_slug else logical[1]
    else:
        cat_label = "CTF Writeups"
        group_title = fields.get("competition") or fields.get("competitions") or logical[0].replace("_", " ")
        fallback_name = logical[1]

    base_dir = blog_root / "content" / "posts" / category_slug
    if group_slug:
        group_dir = base_dir / group_slug
        ensure_section_index(group_dir, group_title)
        dst_dir = group_dir / post_slug
    else:
        dst_dir = base_dir / post_slug

    dst_dir.mkdir(parents=True, exist_ok=True)

    if raw_text.lstrip().startswith("---\n"):
        final_text = raw_text
    else:
        name = fields.get("name", fallback_name.replace("_", " "))
        title = name
        date_str = parse_date(fields, md_file, source_root)

        raw_tags = [fields.get("category", "web"), logical[0]]
        if category_slug in PLATFORM_CATEGORIES and group_slug:
            raw_tags.append(logical[1])
        tags = list(dict.fromkeys(slugify(t) for t in raw_tags if t))
        description = extract_description(raw_text, name, group_title)
        has_math = "$$" in raw_text

        final_text = build_frontmatter(
            title=title,
            date_str=date_str,
            category_label=cat_label,
            tags=tags,
            series=group_title,
            description=description,
            has_math=has_math,
        ) + raw_text

    (dst_dir / "index.md").write_text(final_text, encoding="utf-8")

    copied = 0
    for item in src_dir.iterdir():
        if item.is_file() and item.suffix.lower() in IMAGE_EXTS:
            shutil.copy2(item, dst_dir / item.name)
            copied += 1
        elif item.is_dir() and item.name == "assets":
            shutil.copytree(item, dst_dir / "assets", dirs_exist_ok=True)
            copied += sum(1 for f in (dst_dir / "assets").rglob("*") if f.is_file())
    solve_assets = src_dir / "Solve" / "assets"
    if solve_assets.is_dir():
        shutil.copytree(solve_assets, dst_dir / "Solve" / "assets", dirs_exist_ok=True)
        copied += sum(1 for f in (dst_dir / "Solve" / "assets").rglob("*") if f.is_file())
    return copied


def main() -> None:
    """Parse arguments and sync all writeups from source_root to blog_root."""
    blog_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Sync writeups from ctf-writeups into grouped Hugo content/posts/.")
    parser.add_argument("--source", type=Path, default=blog_root.parent / "ctf-writeups", help="Path to ctf-writeups repo.")
    args = parser.parse_args()

    source_root = args.source.resolve()
    if not source_root.is_dir():
        raise SystemExit(f"Error: source directory not found: {source_root}")

    items = discover_writeups(source_root)
    for md_file, category_slug, group_slug, post_slug, logical in items:
        img_count = sync_one(md_file, category_slug, group_slug, post_slug, logical, source_root, blog_root)
        rel_out = f"{category_slug}/{group_slug}/{post_slug}" if group_slug else f"{category_slug}/{post_slug}"
        print(f"[OK] {md_file.relative_to(source_root)} -> content/posts/{rel_out}/index.md ({img_count} images)")
    print(f"Synced {len(items)} writeup(s).")


if __name__ == "__main__":
    main()
