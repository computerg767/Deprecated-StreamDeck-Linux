#!/usr/bin/env python3
import argparse
import json
import shutil
from pathlib import Path

DEFAULT_OLD_PREFIX = "/home/dev-laptop/.var/app/com.core447.StreamController/data"
DEFAULT_NEW_DATA_DIR = Path.home() / ".var/app/com.core447.StreamController/data"
DEFAULT_ICONS_DIR = Path(__file__).resolve().parent / "Icons"


def rewrite_paths_and_serial(obj, old_prefix: str, new_prefix: str, deck_serial: str | None):
    if isinstance(obj, dict):
        updated = {}
        for k, v in obj.items():
            if k == "deck_number" and deck_serial is not None:
                updated[k] = deck_serial
            else:
                updated[k] = rewrite_paths_and_serial(v, old_prefix, new_prefix, deck_serial)
        return updated
    if isinstance(obj, list):
        return [rewrite_paths_and_serial(item, old_prefix, new_prefix, deck_serial) for item in obj]
    if isinstance(obj, str) and old_prefix in obj:
        return obj.replace(old_prefix, new_prefix)
    return obj


def build_icon_lookup(icons_dir: Path) -> dict[str, Path]:
    lookup: dict[str, Path] = {}
    if not icons_dir.is_dir():
        return lookup
    for file_path in icons_dir.rglob("*"):
        if file_path.is_file():
            lookup.setdefault(file_path.name.lower(), file_path)
    return lookup


def import_missing_icons(
    data: dict,
    target_assets_dir: Path,
    icons_dir: Path,
    overwrite_icons: bool = False,
    dry_run: bool = False,
):
    icon_lookup = build_icon_lookup(icons_dir)
    imported = []
    skipped_existing = []
    still_missing = []
    seen_targets = set()

    for page_name, page_cfg in data.items():
        if not isinstance(page_cfg, dict):
            continue
        for section in ("keys", "dials"):
            items = page_cfg.get(section)
            if not isinstance(items, dict):
                continue
            for _, slot in items.items():
                states = slot.get("states") if isinstance(slot, dict) else None
                if not isinstance(states, dict):
                    continue
                for _, state in states.items():
                    if not isinstance(state, dict):
                        continue
                    media = state.get("media")
                    if not isinstance(media, dict):
                        continue
                    media_path_str = media.get("path")
                    if not isinstance(media_path_str, str) or not media_path_str:
                        continue

                    target_path = Path(media_path_str)
                    source_icon = icon_lookup.get(target_path.name.lower())

                    if target_path.exists() and not overwrite_icons:
                        key = (page_name, str(target_path))
                        if key not in seen_targets:
                            seen_targets.add(key)
                            skipped_existing.append((page_name, str(target_path)))
                        continue

                    if source_icon is not None:
                        dest_path = target_assets_dir / target_path.name
                        if not dry_run:
                            dest_path.parent.mkdir(parents=True, exist_ok=True)
                            if overwrite_icons or not dest_path.exists():
                                shutil.copy2(source_icon, dest_path)
                        media["path"] = str(dest_path)
                        key = (str(source_icon), str(dest_path))
                        if key not in seen_targets:
                            seen_targets.add(key)
                            imported.append((page_name, source_icon.name, str(dest_path)))
                    elif not target_path.exists():
                        still_missing.append((page_name, str(target_path)))

    return imported, skipped_existing, still_missing


def write_individual_pages(data: dict, pages_dir: Path) -> list[Path]:
    written_pages: list[Path] = []
    if not isinstance(data, dict):
        return written_pages
    pages_dir.mkdir(parents=True, exist_ok=True)
    for page_key, page_content in data.items():
        if isinstance(page_content, dict) and page_key.endswith(".json"):
            page_file = pages_dir / page_key
            page_file.write_text(json.dumps(page_content, indent=2) + "\n", encoding="utf-8")
            written_pages.append(page_file)
    return written_pages


def collect_audit_info(data: dict, new_data_dir: Path, pages_dir: Path, split_pages: bool):
    plugins = set()
    referenced_pages = set()
    missing_pages = []
    bundle_page_names = {
        k for k, v in data.items() if isinstance(v, dict) and k.endswith(".json")
    }

    for page_name, page_cfg in data.items():
        if not isinstance(page_cfg, dict):
            continue
        for section in ("keys", "dials"):
            items = page_cfg.get(section)
            if not isinstance(items, dict):
                continue
            for _, slot in items.items():
                states = slot.get("states") if isinstance(slot, dict) else None
                if not isinstance(states, dict):
                    continue
                for _, state in states.items():
                    if not isinstance(state, dict):
                        continue
                    actions = state.get("actions")
                    if not isinstance(actions, list):
                        continue
                    for action in actions:
                        if not isinstance(action, dict):
                            continue
                        action_id = action.get("id", "")
                        if isinstance(action_id, str) and "::" in action_id:
                            plugins.add(action_id.split("::", 1)[0])
                        settings = action.get("settings")
                        if not isinstance(settings, dict):
                            continue
                        selected_page = settings.get("selected_page")
                        if isinstance(selected_page, str) and selected_page:
                            referenced_pages.add(selected_page)
                            target_page = Path(selected_page)
                            will_be_written = (
                                split_pages
                                and target_page.parent == pages_dir
                                and target_page.name in bundle_page_names
                            )
                            if not target_page.exists() and not will_be_written:
                                missing_pages.append((page_name, selected_page))

    return {
        "plugins": sorted(plugins),
        "referenced_pages": sorted(referenced_pages),
        "missing_pages": missing_pages,
        "data_dir_exists": new_data_dir.exists(),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Migrate StreamController JSON config, import missing icons, and split page files."
    )
    parser.add_argument("input_json", type=Path, help="Path to StreamController JSON config")
    parser.add_argument("-o", "--output", type=Path, default=Path("migrated_config.json"), help="Output bundle JSON file")
    parser.add_argument("--old-prefix", default=DEFAULT_OLD_PREFIX, help="Old StreamController data directory prefix")
    parser.add_argument(
        "--new-data-dir", type=Path, default=DEFAULT_NEW_DATA_DIR, help="Target StreamController data directory"
    )
    parser.add_argument(
        "--icons-dir", type=Path, default=DEFAULT_ICONS_DIR, help="Local Icons directory containing icon files"
    )
    parser.add_argument(
        "--assets-dir",
        type=Path,
        default=None,
        help="Destination Assets directory (defaults to <new-data-dir>/Assets/AssetManager/Assets)",
    )
    parser.add_argument("--deck-serial", default=None, help="Override deck_number serial (omit to keep existing)")
    parser.add_argument(
        "--overwrite-icons",
        action="store_true",
        help="Overwrite existing files in destination Assets directory when found in --icons-dir",
    )
    parser.add_argument(
        "--no-split-pages",
        action="store_true",
        help="Skip writing individual page JSON files into <new-data-dir>/pages",
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without copying icons or writing files")
    args = parser.parse_args()

    raw = json.loads(args.input_json.read_text(encoding="utf-8"))
    new_prefix = str(args.new_data_dir).rstrip("/")
    target_assets_dir = (
        args.assets_dir
        if args.assets_dir is not None
        else Path(new_prefix) / "Assets" / "AssetManager" / "Assets"
    )
    pages_dir = Path(new_prefix) / "pages"

    rewritten = rewrite_paths_and_serial(raw, args.old_prefix, new_prefix, args.deck_serial)
    imported, skipped_existing, still_missing = import_missing_icons(
        rewritten,
        target_assets_dir,
        args.icons_dir,
        overwrite_icons=args.overwrite_icons,
        dry_run=args.dry_run,
    )

    written_pages: list[Path] = []
    if not args.dry_run:
        args.output.write_text(json.dumps(rewritten, indent=2) + "\n", encoding="utf-8")
        if not args.no_split_pages:
            written_pages = write_individual_pages(rewritten, pages_dir)

    audit = collect_audit_info(rewritten, Path(new_prefix), pages_dir, split_pages=not args.no_split_pages)

    print(f"{'Would write' if args.dry_run else 'Wrote'} migrated bundle to: {args.output}")
    if not args.no_split_pages:
        if args.dry_run:
            page_names = [k for k, v in rewritten.items() if isinstance(v, dict) and k.endswith(".json")]
            print(f"Would write {len(page_names)} individual page file(s) to: {pages_dir}")
        else:
            print(f"Wrote {len(written_pages)} individual page file(s) to: {pages_dir}")

    print(f"Target data dir exists: {audit['data_dir_exists']} ({new_prefix})")
    print(f"Icons folder scanned: {args.icons_dir} (exists: {args.icons_dir.is_dir()})")
    print(f"Icons {'to import' if args.dry_run else 'imported'}: {len(imported)}")
    for page_name, icon_name, dest in imported:
        print(f"  + [{page_name}] {icon_name} -> {dest}")

    if skipped_existing:
        print(f"\nIcons already present at target (skipped): {len(skipped_existing)}")
        for page_name, existing_path in skipped_existing:
            print(f"  = [{page_name}] {existing_path}")

    if still_missing:
        print("\nIcons still missing (not found in Icons folder or target path):")
        for page_name, missing_path in still_missing:
            print(f"  - [{page_name}] {missing_path}")

    print("\nPlugins referenced by actions:")
    for p in audit["plugins"]:
        print(f"  - {p}")

    if audit["missing_pages"]:
        print("\nReferenced pages NOT found on disk or in bundle:")
        for src_page, target in audit["missing_pages"]:
            print(f"  - [{src_page}] -> {target}")


if __name__ == "__main__":
    main()
