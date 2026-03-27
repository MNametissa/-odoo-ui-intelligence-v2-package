from __future__ import annotations

import json
import sqlite3
from pathlib import Path


def build_query_index(root: Path, registry: dict) -> dict:
    artifacts_root = root / "artifacts"
    artifacts_root.mkdir(parents=True, exist_ok=True)
    db_path = artifacts_root / "query-index.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute("create virtual table docs using fts5(entity_id, entity_type, title, body, payload)")
    rows = []
    for metric in registry.get("resolved_metrics", []):
        title = f"{metric['family']} {metric['metric']} {metric['breakpoint']}"
        body = f"value {metric['value']} source {metric['source_path']} confidence {metric['confidence']}"
        rows.append((metric["id"], "resolved_metric", title, body, json.dumps(metric, ensure_ascii=False)))
    for surface in registry.get("change_surfaces", []):
        title = surface["name"]
        body = " ".join([surface["description"], *surface.get("hidden_dependencies", []), *surface.get("paths", [])])
        rows.append((surface["id"], "change_surface", title, body, json.dumps(surface, ensure_ascii=False)))
    for trap in registry.get("traps", []):
        title = trap["kind"]
        body = " ".join([trap["summary"], *trap.get("paths", [])])
        rows.append((trap["id"], "trap", title, body, json.dumps(trap, ensure_ascii=False)))
    for family in registry.get("component_families", []):
        title = family["name"]
        body = " ".join([*family.get("kinds", []), *family.get("paths", [])])
        rows.append((family["id"], "component_family", title, body, json.dumps(family, ensure_ascii=False)))
    for surface in registry.get("runtime_surface_profiles", []):
        title = f"{surface.get('family') or 'runtime'} {surface.get('profile')} {surface.get('selector')}"
        body = " ".join(
            [
                surface.get("artifact_path", ""),
                surface.get("selector", ""),
                surface.get("family", "") or "",
                surface.get("final_url", "") or "",
                json.dumps(surface.get("styles", {}), ensure_ascii=False),
            ]
        )
        rows.append((surface["id"], "runtime_surface_profile", title, body, json.dumps(surface, ensure_ascii=False)))
    for summary in registry.get("responsive_runtime_summaries", []):
        title = f"{summary.get('family') or 'responsive'} {summary.get('profile')} {summary.get('selector')}"
        body = " ".join(
            [
                summary.get("artifact_path", ""),
                summary.get("selector", "") or "",
                summary.get("property", "") or "",
                summary.get("issue", "") or "",
                str(summary.get("baseline", "") or ""),
                str(summary.get("observed", "") or ""),
            ]
        )
        rows.append((summary["id"], "responsive_runtime_summary", title, body, json.dumps(summary, ensure_ascii=False)))
    for ref in registry.get("uupm_references", []):
        title = ref["title"]
        body = " ".join([ref["path"], ref.get("summary", ""), " ".join(ref.get("keywords", []))])
        rows.append((ref["id"], "uupm_reference", title, body, json.dumps(ref, ensure_ascii=False)))
    conn.executemany("insert into docs(entity_id, entity_type, title, body, payload) values (?, ?, ?, ?, ?)", rows)
    conn.commit()
    conn.close()
    return {"path": str(db_path), "row_count": len(rows)}


def search_query_index(root: Path, query: str, limit: int = 10) -> list[dict]:
    db_path = root / "artifacts" / "query-index.sqlite"
    if not db_path.exists():
        return []
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "select entity_id, entity_type, title, payload, rank from docs where docs match ? order by rank limit ?",
            (query, limit),
        ).fetchall()
    except sqlite3.OperationalError:
        rows = conn.execute(
            "select entity_id, entity_type, title, payload from docs where title like ? or body like ? limit ?",
            (f"%{query}%", f"%{query}%", limit),
        ).fetchall()
    finally:
        conn.close()
    return [
        {
            "entity_id": row["entity_id"],
            "entity_type": row["entity_type"],
            "title": row["title"],
            "payload": json.loads(row["payload"]),
        }
        for row in rows
    ]
