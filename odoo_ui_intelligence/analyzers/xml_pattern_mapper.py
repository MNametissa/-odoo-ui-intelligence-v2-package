from __future__ import annotations

from collections import defaultdict

from ..config import PATTERN_DEFINITIONS
from ..ids import stable_id
from ..utils import read_text


XML_PATTERNS = {
    "form_sheet": ["oe_form_sheet", "o_form_sheet", "<sheet"],
    "control_panel": ["o_control_panel", "control_panel"],
    "button_box": ["button_box", "oe_stat_button", "o_stat_button"],
    "statusbar_header": ["statusbar", "<header"],
    "search_panel": ["searchpanel", "o_search_panel"],
    "kanban_card": ["<kanban", "o_kanban_record"],
    "notebook_tabs": ["<notebook", "<page "],
    "setting_box": ["o_setting_box"],
    "chatter_panel": ["chatter", "mail_thread"],
    "dialog_actions": ["modal-footer", "dialog"],
}


def analyze(source_root, files):
    bucket = defaultdict(lambda: {"paths": set(), "modules": set(), "views": 0})
    for entry in files:
        if entry["extension"] != ".xml":
            continue
        text = read_text(source_root / entry["path"])
        for name, markers in XML_PATTERNS.items():
            if any(marker in text for marker in markers):
                bucket[name]["paths"].add(entry["path"])
                bucket[name]["modules"].add(entry["module"])
                bucket[name]["views"] += 1
    patterns = []
    for name, payload in sorted(bucket.items()):
        patterns.append(
            {
                "id": stable_id("xml_pattern", name),
                "name": name,
                "paths": sorted(payload["paths"])[:25],
                "modules": sorted(payload["modules"]),
                "occurrence_count": payload["views"],
            }
        )
    return {"xml_patterns": patterns}
