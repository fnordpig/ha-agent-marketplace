"""Check a private directory of saved dashboard exports without contacting HA."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ENTITY = re.compile(r"[a-z_][a-z_0-9]*\.[a-z_0-9]+")
LIGHT_MODES = {
    "light-color": {"rgb", "rgbw", "rgbww", "hs", "xy"},
    "light-color-temp": {"color_temp"},
    "light-brightness": {"brightness", "color_temp", "hs", "xy", "rgb", "rgbw", "rgbww", "white"},
}


def load_dashboards(directory: Path) -> dict[str, list[dict]]:
    result = {}
    for path in sorted(directory.glob("*.json")):
        obj = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(obj, dict) or not isinstance(obj.get("config"), dict):
            raise ValueError("Expected an export with url_path and config")
        route, views = obj.get("url_path"), obj["config"].get("views")
        if not isinstance(route, str) or not route or "/" in route or route in result:
            raise ValueError("Missing, invalid or duplicate dashboard route")
        if not isinstance(views, list) or not views or not all(isinstance(v, dict) for v in views):
            raise ValueError("Expected non-empty array of stored views")
        result[route] = views
    if not result:
        raise ValueError("No dashboard exports")
    return result


def walk(obj, path=""):
    if isinstance(obj, list):
        for index, item in enumerate(obj):
            yield from walk(item, f"{path}/{index}")
    elif isinstance(obj, dict):
        yield path, obj
        for key, item in obj.items():
            yield from walk(item, f"{path}/{key}")


def literal_entities(obj):
    """Skip wildcards, service names, templates, and non-entity rows."""
    for key in ("entity", "entity_id", "entities", "camera_image"):
        value = obj.get(key)
        if isinstance(value, dict):
            # scene.apply has a mapping keyed by entity ID.
            value = list(value)
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, str) and ENTITY.fullmatch(item):
                yield item


def audit(dashboards, inventory=None, baseline=None):
    errors, notes, refs = [], [], set()
    paths = {}
    for route, views in dashboards.items():
        paths[route] = {str(i): i for i in range(len(views))}
        for i, view in enumerate(views):
            path = view.get("path")
            if path is None:
                continue
            if not isinstance(path, str) or not path or "/" in path or paths[route].get(path, i) != i:
                errors.append(f"{route}[{i}]: invalid or duplicate view path")
            else:
                paths[route][path] = i

    for route, original in (baseline or {}).items():
        for i, old in enumerate(original):
            where = f"{route}[{i}]"
            if i >= len(dashboards.get(route, [])):
                errors.append(f"{where}: original view missing")
                continue
            new = dashboards[route][i]
            if old.get("path") != new.get("path"):
                errors.append(f"{where}: original route changed")
            if old.get("visible") != new.get("visible"):
                errors.append(f"{where}: view visibility changed")
            if bool(old.get("subview")) != bool(new.get("subview")):
                errors.append(f"{where}: subview status changed")

    hashes = {
        (route, i): {obj["hash"] for _, obj in walk(view) if isinstance(obj.get("hash"), str)}
        for route, views in dashboards.items()
        for i, view in enumerate(views)
    }
    links = 0
    for route, views in dashboards.items():
        for i, view in enumerate(views):
            prefix = f"{route}[{i}]"
            for path, obj in walk(view):
                where = prefix + path
                for entity in literal_entities(obj):
                    refs.add(entity)
                    if inventory is not None and entity not in inventory:
                        errors.append(f"{where}: missing entity {entity}")
                entity = obj.get("entity")
                if isinstance(entity, str) and entity.startswith("light.") and obj.get("features"):
                    modes = (inventory or {}).get(entity, {}).get("supported_color_modes")
                    for feature in obj["features"]:
                        kind = feature.get("type") if isinstance(feature, dict) else None
                        if kind in LIGHT_MODES and modes and LIGHT_MODES[kind].isdisjoint(modes):
                            errors.append(f"{where}: unsupported {kind} for {entity}")
                        elif kind in LIGHT_MODES and not modes and inventory is not None:
                            notes.append(f"{where}: unknown capabilities for {entity}")
                for key in ("navigation_path", "back_path"):
                    if key not in obj:
                        continue
                    links += 1
                    value = obj[key]
                    if not isinstance(value, str) or not value:
                        errors.append(f"{where}: empty {key}")
                        continue
                    url = urlsplit(value)
                    if url.netloc or url.scheme or (url.path and not url.path.startswith("/")):
                        notes.append(f"{where}: review external or relative {key}")
                        continue
                    destination = (route, i)
                    if url.path:
                        dest, _, tab = url.path.strip("/").partition("/")
                        if dest not in paths:
                            notes.append(f"{where}: destination outside supplied exports")
                            continue
                        if tab and tab not in paths[dest]:
                            errors.append(f"{where}: unresolved {key}")
                            continue
                        destination = (dest, paths[dest][tab or "0"])
                    if url.fragment and "#" + url.fragment not in hashes[destination]:
                        notes.append(f"{where}: check destination fragment")
    return errors, list(dict.fromkeys(notes)), len(refs), links


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="one JSON export per dashboard")
    parser.add_argument("--baseline", type=Path, help="original exports for route comparison")
    parser.add_argument("--inventory", type=Path, help="JSON object keyed by entity ID")
    args = parser.parse_args()
    try:
        dashboards = load_dashboards(args.directory)
        baseline = load_dashboards(args.baseline) if args.baseline else None
        inventory = None
        if args.inventory:
            inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
            if not isinstance(inventory, dict) or not inventory:
                raise ValueError("Expected non-empty inventory")
            for entity, record in inventory.items():
                if not ENTITY.fullmatch(entity) or not isinstance(record, dict):
                    raise ValueError("Expected entity IDs mapped to objects")
                modes = record.get("supported_color_modes", [])
                if not isinstance(modes, list) or not all(isinstance(m, str) for m in modes):
                    raise ValueError("Invalid supported_color_modes")
        errors, notes, refs, links = audit(dashboards, inventory, baseline)
    except (OSError, ValueError, TypeError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    print(f"{len(dashboards)} dashboards, {sum(map(len, dashboards.values()))} views, "
          f"{links} links, {refs} distinct literal entities")
    if inventory is None:
        print("No inventory: skipped entity existence and light capability checks.")
    for note in notes:
        print(f"Review: {note}")
    for error in errors:
        print(f"Error: {error}")
    print(f"{len(errors)} errors, {len(notes)} items to review")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
