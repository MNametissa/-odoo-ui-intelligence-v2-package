from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

from ..ids import stable_id
from ..utils import (
    BOX_SHADOW_RE,
    BREAKPOINT_RE,
    CSS_VAR_RE,
    DIMENSION_RE,
    DURATION_RE,
    FONT_FAMILY_RE,
    FONT_SIZE_RE,
    FONT_WEIGHT_RE,
    HEX_COLOR_RE,
    HSL_COLOR_RE,
    LINE_HEIGHT_RE,
    RGB_COLOR_RE,
    SCSS_VAR_RE,
    read_text,
    top_items,
)


STYLE_CONTEXT_TOKENS = ("color", "background", "border", "shadow", "fill", "stroke", "style=", "$", "--", "outline")


def _match_value(match, kind: str) -> str:
    groups = match.groups()
    if kind in {"dimension", "duration"} and len(groups) >= 2:
        return f"{groups[0]}{groups[1]}"
    if groups:
        return groups[0]
    return match.group(0)


def analyze(source_root: Path, files: list[dict]) -> dict:
    style_values = []
    color_values = []
    selectors = []
    classes = []
    duplication_groups = []
    counters = defaultdict(Counter)
    file_usage = defaultdict(set)
    for entry in files:
        if entry["extension"] not in {".scss", ".css", ".xml", ".js"}:
            continue
        text = read_text(source_root / entry["path"])
        lines = text.splitlines()
        for regex, kind in [
            (SCSS_VAR_RE, "scss_var"),
            (CSS_VAR_RE, "css_var"),
            (DIMENSION_RE, "dimension"),
            (DURATION_RE, "duration"),
            (BOX_SHADOW_RE, "box_shadow"),
            (FONT_FAMILY_RE, "font_family"),
            (FONT_SIZE_RE, "font_size"),
            (FONT_WEIGHT_RE, "font_weight"),
            (LINE_HEIGHT_RE, "line_height"),
            (BREAKPOINT_RE, "breakpoint"),
        ]:
            for match in regex.finditer(text):
                raw = _match_value(match, kind)
                if not raw:
                    continue
                counters[kind][raw] += 1
                file_usage[(kind, raw)].add(entry["path"])
        for line in lines:
            if entry["extension"] not in {".scss", ".css"} and not any(token in line.lower() for token in STYLE_CONTEXT_TOKENS):
                continue
            for regex, kind in [
                (HEX_COLOR_RE, "hex_color"),
                (RGB_COLOR_RE, "rgb_color"),
                (HSL_COLOR_RE, "hsl_color"),
            ]:
                for match in regex.finditer(line):
                    raw = match.group(0)
                    counters[kind][raw] += 1
                    file_usage[(kind, raw)].add(entry["path"])
        if entry["extension"] in {".scss", ".css"}:
            for line in text.splitlines():
                if "{" in line and any(marker in line for marker in (".", "#", ":")):
                    selector = line.split("{", 1)[0].strip()
                    if selector:
                        selectors.append(
                            {
                                "id": stable_id("selector", entry["path"], selector),
                                "path": entry["path"],
                                "module": entry["module"],
                                "selector": selector[:220],
                                "specificity_score": selector.count(".") + selector.count(":") + selector.count("#"),
                            }
                        )
                if "." in line and "o_" in line:
                    classes.append(
                        {
                            "id": stable_id("class", entry["path"], line.strip()),
                            "path": entry["path"],
                            "module": entry["module"],
                            "value": line.strip()[:220],
                        }
                    )
    for kind, counter in counters.items():
        for raw, count in counter.most_common():
            entry = {
                "id": stable_id("style_value", kind, raw),
                "kind": kind,
                "raw_value": raw,
                "occurrence_count": count,
                "paths": sorted(file_usage[(kind, raw)])[:20],
            }
            style_values.append(entry)
            if "color" in kind:
                color_values.append(
                    {
                        "id": stable_id("color", kind, raw),
                        "kind": kind,
                        "value": raw,
                        "occurrence_count": count,
                        "paths": sorted(file_usage[(kind, raw)])[:20],
                    }
                )
            if count >= 2:
                duplication_groups.append(
                    {
                        "id": stable_id("duplication", kind, raw),
                        "kind": kind,
                        "value": raw,
                        "occurrence_count": count,
                        "paths": sorted(file_usage[(kind, raw)])[:20],
                    }
                )
    foundations = {
        "top_hex_colors": top_items(counters["hex_color"]),
        "top_rgb_colors": top_items(counters["rgb_color"]),
        "top_dimensions": top_items(counters["dimension"]),
        "top_durations": top_items(counters["duration"]),
        "top_breakpoints": top_items(counters["breakpoint"]),
        "top_font_families": top_items(counters["font_family"]),
        "top_font_sizes": top_items(counters["font_size"]),
        "top_font_weights": top_items(counters["font_weight"]),
        "top_line_heights": top_items(counters["line_height"]),
        "top_box_shadows": top_items(counters["box_shadow"]),
        "scss_variables": top_items(counters["scss_var"], limit=25),
        "css_variables": top_items(counters["css_var"], limit=25),
    }
    return {
        "foundations": foundations,
        "style_values": style_values,
        "color_values": color_values,
        "selectors": selectors,
        "classes": classes,
        "duplication_groups": duplication_groups,
    }
