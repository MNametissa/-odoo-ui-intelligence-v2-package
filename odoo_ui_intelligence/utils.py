from __future__ import annotations

import ast
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

from .ids import stable_id

HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
RGB_COLOR_RE = re.compile(r"rgba?\([^)]+\)")
HSL_COLOR_RE = re.compile(r"hsla?\([^)]+\)")
SCSS_VAR_RE = re.compile(r"(?m)^\s*(\$[\w-]+)\s*:\s*([^;]+);")
CSS_VAR_RE = re.compile(r"(?m)^\s*(--[\w-]+)\s*:\s*([^;]+);")
DIMENSION_RE = re.compile(r"(?<![\w-])(-?\d*\.?\d+)(px|rem|em|%|vh|vw)\b")
DURATION_RE = re.compile(r"(?<![\w-])(-?\d*\.?\d+)(ms|s)\b")
BOX_SHADOW_RE = re.compile(r"box-shadow\s*:\s*([^;]+);")
FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;]+);")
FONT_SIZE_RE = re.compile(r"font-size\s*:\s*([^;]+);")
FONT_WEIGHT_RE = re.compile(r"font-weight\s*:\s*([^;]+);")
LINE_HEIGHT_RE = re.compile(r"line-height\s*:\s*([^;]+);")
BREAKPOINT_RE = re.compile(r"@media[^{]*\((?:min|max)-width\s*:\s*([^)]+)\)")
CLASS_ATTR_RE = re.compile(r'class\s*=\s*"([^"]+)"')
TEMPLATE_NAME_RE = re.compile(r't-name\s*=\s*"([^"]+)"')
TEMPLATE_INHERIT_RE = re.compile(r't-inherit\s*=\s*"([^"]+)"')
TEMPLATE_CALL_RE = re.compile(r't-call(?:-assets)?\s*=\s*"([^"]+)"')
REGISTRY_RE = re.compile(r'registry\.category\(["\']([^"\']+)["\']\)\.add\(["\']([^"\']+)["\']')
CLASS_EXTENDS_RE = re.compile(r'class\s+(\w+)\s+extends\s+(\w+)')
STATIC_TEMPLATE_RE = re.compile(r'static\s+template\s*=\s*["\']([^"\']+)["\']|\.template\s*=\s*["\']([^"\']+)["\']')
USE_SERVICE_RE = re.compile(r'useService\(["\']([^"\']+)["\']\)')
PATCH_RE = re.compile(r'\bpatch\s*\(')
XPATH_RE = re.compile(r"<xpath\b")
IMPORTANT_RE = re.compile(r"!important")


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, payload: object) -> None:
    write_text(path, json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=False))


def relative_path(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def list_files(root: Path) -> Iterable[Path]:
    for path in sorted(root.rglob("*")):
        if path.is_file():
            yield path


def parse_manifest(path: Path) -> dict:
    source = read_text(path)
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError:
        return {}
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict):
            try:
                return ast.literal_eval(node.value)
            except Exception:
                return {}
    return {}


def try_parse_xml(text: str):
    for candidate in (text, f"<root>{text}</root>"):
        try:
            return ET.fromstring(candidate)
        except ET.ParseError:
            continue
    return None


def extract_classes(text: str) -> list[str]:
    classes = []
    for match in CLASS_ATTR_RE.findall(text):
        for item in match.split():
            if item not in classes:
                classes.append(item)
    return classes


def file_layer(rel_path: str, suffix: str) -> str:
    if rel_path.endswith("__manifest__.py"):
        return "manifest"
    if suffix in {".scss", ".css"}:
        return "style"
    if suffix == ".js":
        return "javascript"
    if suffix == ".xml":
        if "/static/src/xml/" in rel_path or "/templates/" in rel_path:
            return "template_xml"
        if "/views/" in rel_path or "/wizard/" in rel_path or "/report/" in rel_path:
            return "view_xml"
        return "xml"
    if suffix == ".py":
        if "/controllers/" in rel_path:
            return "controller_py"
        return "python"
    return "other"


def is_ui_relevant(rel_path: str, suffix: str) -> bool:
    if rel_path.endswith("__manifest__.py"):
        return True
    if suffix in {".scss", ".css", ".js"}:
        return True
    if suffix == ".xml" and any(token in rel_path for token in ("/views/", "/static/src/xml/", "/templates/", "/report/", "/wizard/")):
        return True
    if suffix == ".py" and "/controllers/" in rel_path:
        return True
    return False


def top_items(counter: Counter, limit: int = 10):
    return [{"value": value, "count": count} for value, count in counter.most_common(limit)]


def ensure_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def line_hits(text: str, needle: str, limit: int = 8) -> list[int]:
    hits = []
    for index, line in enumerate(text.splitlines(), start=1):
        if needle in line:
            hits.append(index)
            if len(hits) >= limit:
                break
    return hits


def regex_hits(text: str, pattern: re.Pattern[str], limit: int = 8) -> list[int]:
    hits = []
    for index, line in enumerate(text.splitlines(), start=1):
        if pattern.search(line):
            hits.append(index)
            if len(hits) >= limit:
                break
    return hits


def count_layers(files: list[dict]) -> dict[str, int]:
    counts = defaultdict(int)
    for entry in files:
        counts[entry["layer"]] += 1
    return dict(sorted(counts.items()))


def entity(prefix: str, **payload):
    if "id" not in payload:
        raise ValueError(f"Missing id for {prefix}")
    return payload


def compact_paths(paths: list[str], limit: int = 12) -> list[str]:
    return sorted(paths)[:limit]


def normalize_xml_ref(module: str, xml_id: str | None) -> str | None:
    if not xml_id:
        return None
    if "." in xml_id:
        return xml_id
    return f"{module}.{xml_id}"


def counter_of_values(items: list[dict], key: str) -> Counter:
    counter = Counter()
    for item in items:
        value = item.get(key)
        if value:
            counter[value] += 1
    return counter
