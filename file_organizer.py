"""
Python File Organizer
=====================
Automatically sort files into folders by type, extension, or date.
Pure Python - no dependencies.

Author : Shareya Islam (DEVELOPER)
GitHub : shareyaislam02-bot (https://github.com/shareyaislam02-bot)
Email  : shareyaislam02@gmail.com

Usage:
    python file_organizer.py ~/Downloads
    python file_organizer.py ~/Downloads --by date
    python file_organizer.py ~/Downloads --by extension --dry-run
    python file_organizer.py ~/Downloads --recursive
"""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

CATEGORIES: dict[str, set[str]] = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".odt", ".rtf"},
    "Spreadsheets": {".csv", ".xls", ".xlsx", ".ods"},
    "Presentations": {".ppt", ".pptx", ".odp"},
    "Audio": {".mp3", ".wav", ".ogg", ".flac", ".m4a"},
    "Video": {".mp4", ".mkv", ".avi", ".mov", ".webm"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp", ".json", ".php"},
    "Programs": {".exe", ".msi", ".dmg", ".deb", ".apk"},
}
EXT_TO_CATEGORY = {ext: cat for cat, exts in CATEGORIES.items() for ext in exts}


def unique_path(path: Path) -> Path:
    """Avoid overwriting: add (1), (2), ... if the target exists."""
    if not path.exists():
        return path
    n = 1
    while (candidate := path.with_name(f"{path.stem} ({n}){path.suffix}")).exists():
        n += 1
    return candidate


def folder_for(item: Path, mode: str) -> str:
    if mode == "extension":
        return item.suffix.lower().lstrip(".") or "no-extension"
    if mode == "date":
        return datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m")
    return EXT_TO_CATEGORY.get(item.suffix.lower(), "Others")


def organize(folder: Path, mode: str = "type", dry_run: bool = False, recursive: bool = False) -> int:
    if not folder.is_dir():
        print(f"Not a folder: {folder}")
        return 1
    items = folder.rglob("*") if recursive else folder.iterdir()
    moved = 0
    for item in sorted(items):
        if not item.is_file() or item.parent.name in CATEGORIES:
            continue
        target_dir = folder / folder_for(item, mode)
        if item.parent == target_dir:
            continue
        target = unique_path(target_dir / item.name)
        print(f"{'[dry-run] ' if dry_run else ''}{item.name} -> {target_dir.name}/")
        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(item), str(target))
        moved += 1
    print(f"{'Would move' if dry_run else 'Moved'} {moved} file(s).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Organize files into folders automatically.")
    parser.add_argument("folder", type=Path, help="Folder to organize, e.g. ~/Downloads")
    parser.add_argument("--by", choices=["type", "extension", "date"], default="type")
    parser.add_argument("--dry-run", action="store_true", help="Preview only")
    parser.add_argument("--recursive", action="store_true", help="Include subfolders")
    args = parser.parse_args(argv)
    return organize(args.folder.expanduser(), mode=args.by, dry_run=args.dry_run, recursive=args.recursive)


if __name__ == "__main__":
    sys.exit(main())
