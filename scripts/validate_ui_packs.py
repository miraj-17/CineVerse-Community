#!/usr/bin/env python3
"""Validate CineVerse community catalog entries against the native UI Pack parser."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "ui-packs.json"
BASE = "https://raw.githubusercontent.com/miraj-17/CineVerse-Community/main/"
ALLOWED_TYPES = {
    "column", "stack", "row", "carousel", "card", "banner", "text", "heading",
    "label", "image", "poster", "button", "chip", "badge", "icon", "progress",
    "box", "overlay", "section", "grid", "spacer", "divider", "slot",
}
ALLOWED_ROUTES = {
    "home", "library", "settings", "account", "appearance", "servers",
    "integrations", "uipacks", "search",
}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".avif"}
FONT_EXTENSIONS = {".ttf", ".otf"}
ERRORS = []


def fail(where, message):
    ERRORS.append(f"{where}: {message}")


def safe_relative(value):
    if not value or value.startswith("/") or "\\" in value:
        return False
    return all(part not in ("", ".", "..") for part in value.split("/"))


def validate_layout(layout, pack_dir, where):
    if not isinstance(layout, dict):
        fail(where, "ui.json root must be an object")
        return
    if layout.get("schemaVersion", 1) not in (1, 2):
        fail(where, "schemaVersion must be 1 or 2")
    count = 0

    def visit(nodes, depth, location):
        nonlocal count
        if nodes is None:
            return
        if not isinstance(nodes, list):
            fail(location, "component collection must be an array")
            return
        if depth > 12:
            fail(location, "layout nesting exceeds app limit (12)")
            return
        if len(nodes) > 300:
            fail(location, "component collection exceeds app limit (300)")
            return
        for index, node in enumerate(nodes):
            item_where = f"{location}[{index}]"
            count += 1
            if count > 600:
                fail(item_where, "layout exceeds app limit (600 components)")
                return
            if not isinstance(node, dict):
                fail(item_where, "component must be an object")
                continue
            kind = str(node.get("type", "text")).lower()
            if kind not in ALLOWED_TYPES:
                fail(item_where, f"unsupported component type: {kind}")
            if len(str(node.get("text", ""))) > 2000:
                fail(item_where, "text exceeds app limit (2,000 characters)")
            action = str(node.get("action", "")).strip().lower()
            if action and action not in ALLOWED_ROUTES:
                fail(item_where, f"unsupported navigation action: {action}")
            if kind in ("image", "poster"):
                src = str(node.get("src", "")).strip()
                parsed = urlparse(src)
                if parsed.scheme or parsed.netloc:
                    if parsed.scheme != "https" or not parsed.hostname or parsed.username:
                        fail(item_where, "remote image URLs must use HTTPS")
                elif not safe_relative(src):
                    fail(item_where, "unsafe relative image path")
                else:
                    asset = (pack_dir / unquote(src)).resolve()
                    if not asset.is_relative_to(pack_dir.resolve()) or not asset.is_file():
                        fail(item_where, f"referenced image asset does not exist: {src}")
                    elif asset.suffix.lower() not in IMAGE_EXTENSIONS:
                        fail(item_where, f"unsupported image asset type: {asset.suffix}")
            visit(node.get("children"), depth + 1, item_where)

    for key in ("home", "library", "integrations", "account", "appearance", "settings"):
        if key in layout:
            visit(layout[key], 0, f"{where}.{key}")
    pages = layout.get("pages")
    if pages is not None:
        if not isinstance(pages, dict):
            fail(where, "pages must be an object")
        else:
            for key in ("library", "integrations", "account", "appearance", "settings"):
                if key in pages:
                    visit(pages[key], 0, f"{where}.pages.{key}")

    theme = layout.get("theme") or {}
    if not isinstance(theme, dict):
        fail(where, "theme must be an object")
    else:
        if len(str(theme.get("fontFamily", ""))) > 100:
            fail(where, "theme.fontFamily exceeds 100 characters")
        font_asset = str(theme.get("fontAsset", "")).strip()
        if font_asset:
            if not safe_relative(font_asset) or Path(font_asset).suffix.lower() not in FONT_EXTENSIONS:
                fail(where, "theme.fontAsset must be a safe relative .ttf or .otf path")
            else:
                asset = (pack_dir / unquote(font_asset)).resolve()
                if not asset.is_relative_to(pack_dir.resolve()) or not asset.is_file():
                    fail(where, f"referenced font asset does not exist: {font_asset}")

    navigation = layout.get("navigation")
    if navigation is not None:
        if not isinstance(navigation, list) or len(navigation) > 8:
            fail(where, "navigation must be an array of at most 8 items")
        else:
            for index, item in enumerate(navigation):
                route = str(item.get("route", "")).lower() if isinstance(item, dict) else ""
                if route not in ALLOWED_ROUTES:
                    fail(where, f"navigation[{index}] has unsupported route: {route or '(missing)'}")


def main():
    if not CATALOG.is_file():
        print("ERROR: ui-packs.json is missing", file=sys.stderr)
        return 1
    try:
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: ui-packs.json is invalid JSON: {exc}", file=sys.stderr)
        return 1

    if not isinstance(catalog, dict) or catalog.get("schemaVersion", 1) != 1:
        fail("ui-packs.json", "root must be an object with schemaVersion 1")
    packs = catalog.get("packs", []) if isinstance(catalog, dict) else None
    if not isinstance(packs, list):
        fail("ui-packs.json", "packs must be an array")
        packs = []
    if len(packs) > 100:
        fail("ui-packs.json", "app supports at most 100 catalog entries")

    seen_urls, seen_ids = set(), set()
    for index, entry in enumerate(packs):
        where = f"ui-packs.json packs[{index}]"
        if not isinstance(entry, dict):
            fail(where, "entry must be an object")
            continue
        url = str(entry.get("manifestUrl", "")).strip()
        if not url.startswith(BASE):
            fail(where, "manifestUrl must use this repository's canonical raw URL")
            continue
        if url in seen_urls:
            fail(where, "duplicate manifestUrl")
            continue
        seen_urls.add(url)
        parsed = urlparse(url)
        relative = unquote(parsed.path.split("/main/", 1)[-1])
        if not relative.startswith("packs/") or not relative.endswith("/ui.json") or not safe_relative(relative):
            fail(where, "manifestUrl must target packs/<pack-name>/ui.json with a safe path")
            continue
        file_path = (ROOT / relative).resolve()
        if not file_path.is_relative_to(ROOT.resolve()) or not file_path.is_file():
            fail(where, f"manifest file is missing from repository: {relative}")
            continue
        if file_path.stat().st_size > 512 * 1024:
            fail(where, "ui.json exceeds app manifest limit (512 KB)")
            continue
        try:
            layout = json.loads(file_path.read_text(encoding="utf-8"))
        except Exception as exc:
            fail(relative, f"invalid JSON: {exc}")
            continue
        if not isinstance(layout, dict):
            fail(relative, "root must be an object")
            continue
        for field in ("id", "name", "version", "author", "previewImageUrl", "sourceUrl", "license"):
            if not str(layout.get(field, "")).strip():
                fail(relative, f"required field '{field}' is missing")
        preview_url = str(layout.get("previewImageUrl", "")).strip()
        preview_parsed = urlparse(preview_url)
        if preview_parsed.scheme != "https" or not preview_parsed.hostname or preview_parsed.username:
            fail(relative, "previewImageUrl must be a public HTTPS image URL")
        source_url = str(layout.get("sourceUrl", "")).strip()
        source_parsed = urlparse(source_url)
        if source_parsed.scheme != "https" or not source_parsed.hostname or source_parsed.username:
            fail(relative, "sourceUrl must be a public HTTPS source page")
        if len(str(layout.get("license", ""))) > 200:
            fail(relative, "license field exceeds 200 characters")
        pack_id = str(layout.get("id", "")).strip()
        if pack_id:
            if not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", pack_id):
                fail(relative, "id must use 1-64 letters, numbers, dot, underscore or hyphen")
            if pack_id in seen_ids:
                fail(relative, f"duplicate pack id: {pack_id}")
            seen_ids.add(pack_id)
        if not isinstance(layout.get("home"), list):
            fail(relative, "home must be an array of native layout components")
        validate_layout(layout, file_path.parent, relative)

    if ERRORS:
        print("UI PACK VALIDATION FAILED")
        for error in ERRORS:
            print(f" - {error}")
        return 1
    print(f"UI PACK VALIDATION PASSED: {len(packs)} catalog entries checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
