#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path

DEFAULT_OLD_PREFIX = "/home/dev-laptop/.var/app/com.core447.StreamController/data"
DEFAULT_NEW_DATA_DIR = Path.home() / ".var/app/com.core447.StreamController/data"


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


def collect_audit_info(data: dict, new_data_dir: Path):
    plugins = set()
    referenced_pages = set()
    referenced_assets = set()
    missing_assets = []
    missing_pages = []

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

                    for action in state.get("actions") or []:
                        action_id = action.get("id", "")
                        if "::" in action_id:
                            plugins.add(action_id.split("::", 1)[0])
                        settings = action.get("settings") or {}
                        selected_page = settings.get("selected_page")
                        if isinstance(selected_page, str) and selected_page:
                            referenced_pages.add(selected_page)
                            if not Path(selected_page).exists():
                                missing_pages.append((page_name, selected_page))

                    media = state.get("media") or {}
                    media_path = media.get("path")
                    if isinstance(media_path, str) and media_path:
                        referenced_assets.add(media_path)
                        if not Path(media_path).exists():
                            missing_assets.append((page_name, media_path))

    return {
        "plugins": sorted(plugins),
        "referenced_pages": sorted(referenced_pages),
        "referenced_assets": sorted(referenced_assets),
        "missing_pages": missing_pages,
        "missing_assets": missing_assets,
        "data_dir_exists": new_data_dir.exists(),
    }


def main():
    parser = argparse.ArgumentParser(description="Migrate StreamController JSON config to a new Linux user/system.")
    parser.add_argument("input_json", type=Path, help="Path to exported or raw StreamController JSON")
    parser.add_argument("-o", "--output", type=Path, default=Path("migrated_config.json"), help="Output JSON file")
    parser.add_argument("--old-prefix", default=DEFAULT_OLD_PREFIX, help="Old StreamController data directory prefix")
    parser.add_argument("--new-data-dir", type=Path, default=DEFAULT_NEW_DATA_DIR, help="Target StreamController data directory")
    parser.add_argument("--deck-serial", default=None, help="Override deck_number serial (omit to keep existing)")
    args = parser.parse_args()

    raw = json.loads(args.input_json.read_text(encoding="utf-8"))
    new_prefix = str(args.new_data_dir).rstrip("/")

    rewritten = rewrite_paths_and_serial(raw, args.old_prefix, new_prefix, args.deck_serial)
    args.output.write_text(json.dumps(rewritten, indent=2) + "\n", encoding="utf-8")

    audit = collect_audit_info(rewritten, args.new_data_dir)
    print(f"Wrote cleaned config to: {args.output}")
    print(f"Target data dir exists: {audit['data_dir_exists']} ({new_prefix})")
    print("\nPlugins referenced by actions:")
    for p in audit["plugins"]:
        print(f"  - {p}")

    if audit["missing_pages"]:
        print("\nReferenced pages NOT found on disk:")
        for src_page, target in audit["missing_pages"]:
            print(f"  - [{src_page}] -> {target}")

    if audit["missing_assets"]:
        print("\nReferenced assets NOT found on disk:")
        for src_page, asset in audit["missing_assets"]:
            print(f"  - [{src_page}] -> {asset}")


if __name__ == "__main__":
    main()