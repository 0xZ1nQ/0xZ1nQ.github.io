#!/usr/bin/env python3
"""Import a CTF writeup folder from ctf-writeups into a Hugo Page Bundle."""

import argparse
import datetime
import re
import shutil
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}


def slugify(text: str) -> str:
    """Convert arbitrary text into a URL-friendly lowercase slug."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug or "post"


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for importing a writeup directory."""
    parser = argparse.ArgumentParser(
        description="Import a writeup directory (e.g. Solve/) into content/posts/<category>/<slug>/."
    )
    parser.add_argument("source", type=Path, help="Path to the folder containing writeup.md and images.")
    parser.add_argument("--category", default="ctf-writeups", help="Target category folder under content/posts/.")
    parser.add_argument("--slug", help="Target post folder slug (auto-generated if omitted).")
    parser.add_argument("--title", help="Post title for generated frontmatter.")
    parser.add_argument("--date", default=datetime.date.today().isoformat(), help="Publish date (YYYY-MM-DD).")
    parser.add_argument("--tags", nargs="*", default=["web", "ctf"], help="List of tags.")
    parser.add_argument("--series", default="", help="Optional series name.")
    parser.add_argument("--description", default="", help="Short summary for post card.")
    parser.add_argument("--math", action="store_true", help="Enable KaTeX math rendering.")
    return parser.parse_args()


def build_frontmatter(args: argparse.Namespace, title: str) -> str:
    """Build Hugo YAML frontmatter compatible with both Spectra and other Hugo themes."""
    tags_yaml = ", ".join(f'"{t}"' for t in args.tags)
    lines = [
        "---",
        f'title: "{title}"',
        f"date: {args.date}",
        "draft: false",
        f'categories: ["{args.category}"]',
        f"tags: [{tags_yaml}]",
    ]
    if args.series:
        lines.append(f'series: ["{args.series}"]')
    lines.extend([
        f"math: {'true' if args.math else 'false'}",
        "toc: true",
        f'description: "{args.description}"',
        "---",
        "",
    ])
    return "\n".join(lines)


def copy_assets(src_dir: Path, dst_dir: Path) -> int:
    """Copy images and optional assets/ directory into the target Page Bundle."""
    copied = 0
    for item in src_dir.iterdir():
        if item.is_file() and item.suffix.lower() in IMAGE_EXTS:
            shutil.copy2(item, dst_dir / item.name)
            copied += 1
        elif item.is_dir() and item.name == "assets":
            shutil.copytree(item, dst_dir / "assets", dirs_exist_ok=True)
            copied += sum(1 for f in (dst_dir / "assets").rglob("*") if f.is_file())
    return copied


def main() -> None:
    """Run the import workflow."""
    args = parse_args()
    src_dir = args.source.resolve()
    md_file = src_dir / "writeup.md"
    if not md_file.is_file():
        raise SystemExit(f"Error: writeup.md not found in {src_dir}")

    repo_root = Path(__file__).resolve().parent.parent
    category_slug = slugify(args.category)
    default_name = src_dir.parent.name if src_dir.name.lower() == "solve" else src_dir.name
    post_slug = slugify(args.slug or default_name)
    title = args.title or default_name.replace("_", " ")

    dst_dir = repo_root / "content" / "posts" / category_slug / post_slug
    dst_dir.mkdir(parents=True, exist_ok=True)

    content = md_file.read_text(encoding="utf-8")
    if not content.lstrip().startswith("---\n"):
        content = build_frontmatter(args, title) + content

    (dst_dir / "index.md").write_text(content, encoding="utf-8")
    img_count = copy_assets(src_dir, dst_dir)
    print(f"Imported {md_file} -> {dst_dir / 'index.md'} ({img_count} image(s) copied)")


if __name__ == "__main__":
    main()
