from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

from ..config import INTERESTING_EXTENSIONS
from ..ids import stable_id
from ..utils import file_layer, is_ui_relevant, list_files, parse_manifest, relative_path


def _manifest_paths(source_root: Path) -> list[Path]:
    module_roots = [source_root / "addons", source_root / "odoo" / "addons"]
    manifests = []
    for module_root in module_roots:
        if module_root.exists():
            manifests.extend(sorted(module_root.glob("*/__manifest__.py")))
    if not manifests:
        expected = ", ".join(str(path) for path in module_roots)
        raise FileNotFoundError(f"Expected at least one addons directory at: {expected}")
    return manifests


def analyze(source_root: Path) -> dict:
    modules = []
    files = []
    manifests = {}
    manifest_paths = _manifest_paths(source_root)
    for manifest_path in manifest_paths:
        module_name = manifest_path.parent.name
        rel_manifest = relative_path(manifest_path, source_root)
        module_rel_path = relative_path(manifest_path.parent, source_root)
        manifest = parse_manifest(manifest_path)
        manifests[module_name] = manifest
        module_files = []
        ext_counter = Counter()
        layer_counter = Counter()
        ui_files = 0
        for path in list_files(manifest_path.parent):
            rel_path = relative_path(path, source_root)
            suffix = path.suffix.lower()
            layer = file_layer(rel_path, suffix)
            relevant = is_ui_relevant(rel_path, suffix)
            if suffix in INTERESTING_EXTENSIONS or path.name == "__manifest__.py":
                entry = {
                    "id": stable_id("file", rel_path),
                    "module_id": stable_id("module", module_name, module_rel_path),
                    "module": module_name,
                    "module_path": module_rel_path,
                    "path": rel_path,
                    "layer": layer,
                    "extension": suffix or "<none>",
                    "size": path.stat().st_size,
                    "ui_relevant": relevant,
                }
                files.append(entry)
                module_files.append(entry)
                ext_counter[entry["extension"]] += 1
                layer_counter[layer] += 1
                if relevant:
                    ui_files += 1
        modules.append(
            {
                "id": stable_id("module", module_name, module_rel_path),
                "name": module_name,
                "path": module_rel_path,
                "category": manifest.get("category", "Uncategorized"),
                "depends": sorted(manifest.get("depends", [])),
                "data_files": sorted(manifest.get("data", [])),
                "frontend_relevant": bool(ui_files or manifest.get("assets")),
                "ui_file_count": ui_files,
                "asset_bundle_count": len(manifest.get("assets", {})),
                "file_counts": dict(sorted(ext_counter.items())),
                "layer_counts": dict(sorted(layer_counter.items())),
                "manifest_path": rel_manifest,
            }
        )
    layer_counts = defaultdict(int)
    for entry in files:
        layer_counts[entry["layer"]] += 1
    return {
        "modules": modules,
        "files": files,
        "manifests": manifests,
        "summary": {
            "module_count": len(modules),
            "file_count": len(files),
            "frontend_relevant_modules": sum(1 for module in modules if module["frontend_relevant"]),
            "layer_counts": dict(sorted(layer_counts.items())),
            "module_roots": sorted({path.parent.parent.as_posix().replace(str(source_root.as_posix()) + "/", "") for path in manifest_paths}),
        },
    }
