from __future__ import annotations

from collections import defaultdict

from ..ids import stable_id
from ..utils import resolve_js_import_candidates

NODE_SPECS = (
    ("applications", "application", "name"),
    ("modules", "module", "name"),
    ("views", "view", "name"),
    ("templates", "template", "path"),
    ("js_entities", "js_entity", "path"),
    ("owl_components", "owl_component", "name"),
    ("component_families", "component_family", "name"),
    ("components", "component", "name"),
    ("patterns", "pattern", "name"),
    ("assets", "asset", "bundle"),
    ("report_surfaces", "report_surface", "path"),
    ("change_surfaces", "change_surface", "name"),
    ("traps", "trap", "summary"),
)


def _node(entity_type: str, item: dict, label_key: str) -> dict:
    label = item.get(label_key) or item.get("name") or item.get("path") or item.get("summary") or item.get("id")
    return {
        "id": item["id"],
        "kind": entity_type,
        "label": label,
        "module": item.get("module"),
        "path": item.get("path"),
        "paths": item.get("paths", []),
    }


def build_source_graph(registry: dict) -> dict:
    nodes = []
    node_by_id = {}
    seen_nodes = set()
    edges = []
    seen_edges = set()
    path_index: dict[str, list[str]] = defaultdict(list)
    module_index: dict[str, list[str]] = defaultdict(list)
    template_ref_index: dict[str, list[str]] = defaultdict(list)

    for key, entity_type, label_key in NODE_SPECS:
        for item in registry.get(key, []):
            if not isinstance(item, dict) or not item.get("id"):
                continue
            if item["id"] in seen_nodes:
                continue
            seen_nodes.add(item["id"])
            node = _node(entity_type, item, label_key)
            nodes.append(node)
            node_by_id[item["id"]] = node
            if item.get("module"):
                module_index[item["module"]].append(item["id"])
            for path in item.get("paths", []):
                path_index[path].append(item["id"])
            if item.get("path"):
                path_index[item["path"]].append(item["id"])
            if key == "templates":
                for ref in item.get("names", []):
                    template_ref_index[ref].append(item["id"])
                primary_name = item.get("primary_name")
                if primary_name:
                    template_ref_index[primary_name].append(item["id"])

    def add_edge(kind: str, from_id: str, to_id: str, reason: str, **extra):
        if not from_id or not to_id or from_id == to_id:
            return
        marker = (kind, from_id, to_id, reason)
        if marker in seen_edges:
            return
        seen_edges.add(marker)
        edges.append({
            "id": stable_id("graph_edge", kind, from_id, to_id, reason),
            "kind": kind,
            "from_id": from_id,
            "to_id": to_id,
            "reason": reason,
            **extra,
        })

    # Existing relationships
    for rel in registry.get("relationships", []):
        if rel.get("from_id") and rel.get("to_id"):
            add_edge(rel.get("kind", "relationship"), rel["from_id"], rel["to_id"], rel.get("target_ref") or rel.get("kind", "relationship"))
            continue
        if rel.get("kind") in {"template_calls", "template_inherits", "js_uses_template"} and rel.get("from_id") and rel.get("target_ref"):
            for target_id in template_ref_index.get(rel["target_ref"], []):
                add_edge(rel["kind"], rel["from_id"], target_id, rel["target_ref"])

    # View inheritance links
    for rel in registry.get("view_inheritance_links", []):
        if rel.get("view_id") and rel.get("parent_view_id"):
            add_edge("view_inheritance", rel["view_id"], rel["parent_view_id"], rel.get("inherit_ref") or "inherit")

    # Path co-location graph
    for path, ids in path_index.items():
        unique_ids = list(dict.fromkeys(ids))
        if len(unique_ids) < 2:
            continue
        for i, from_id in enumerate(unique_ids):
            for to_id in unique_ids[i + 1:]:
                add_edge("path_colocation", from_id, to_id, path, path=path)
                add_edge("path_colocation", to_id, from_id, path, path=path)

    # Module membership links
    for module_name, ids in module_index.items():
        module_id = next((item["id"] for item in registry.get("modules", []) if item.get("name") == module_name), None)
        if not module_id:
            continue
        for entity_id in dict.fromkeys(ids):
            if entity_id != module_id:
                add_edge("module_membership", module_id, entity_id, module_name, module=module_name)

    # Change surfaces -> path targets / module entities
    for surface in registry.get("change_surfaces", []):
        surface_id = surface.get("id")
        for path in surface.get("paths", []):
            for target_id in path_index.get(path, []):
                add_edge("change_surface_target", surface_id, target_id, path, path=path)
        for module_name in surface.get("modules", []):
            for target_id in module_index.get(module_name, []):
                add_edge("change_surface_module", surface_id, target_id, module_name, module=module_name)

    # Traps -> change surfaces / paths
    for trap in registry.get("traps", []):
        trap_id = trap.get("id")
        for path in trap.get("paths", []):
            for target_id in path_index.get(path, []):
                add_edge("trap_target", trap_id, target_id, path, path=path)

    # JS import graph
    for entity in registry.get("js_entities", []):
        from_id = entity.get("id")
        for import_ref in entity.get("imports", []):
            for candidate in resolve_js_import_candidates(entity.get("path", ""), import_ref):
                for target_id in path_index.get(candidate, []):
                    target = node_by_id.get(target_id)
                    if target and target.get("kind") == "js_entity":
                        add_edge("js_import", from_id, target_id, import_ref, resolved_path=candidate)

    return {
        "nodes": nodes,
        "edges": edges,
        "summary": {
            "node_count": len(nodes),
            "edge_count": len(edges),
            "kinds": dict(sorted({kind: sum(1 for n in nodes if n["kind"] == kind) for kind in {n["kind"] for n in nodes}}.items())),
        },
    }


def graph_impact(graph: dict, target: str, depth: int = 2, limit: int = 60) -> dict:
    target_lower = target.lower()
    matching = [n for n in graph.get("nodes", []) if target_lower in (n.get("label") or "").lower() or target_lower in (n.get("path") or "").lower()]
    adjacency: dict[str, list[dict]] = defaultdict(list)
    for edge in graph.get("edges", []):
        adjacency[edge["from_id"]].append(edge)

    visited = set()
    frontier = [(n["id"], 0) for n in matching[:10]]
    impacted = []
    while frontier and len(impacted) < limit:
        node_id, level = frontier.pop(0)
        if node_id in visited or level > depth:
            continue
        visited.add(node_id)
        node = next((n for n in graph.get("nodes", []) if n["id"] == node_id), None)
        if node:
            impacted.append({**node, "depth": level})
        for edge in adjacency.get(node_id, []):
            frontier.append((edge["to_id"], level + 1))

    impacted_ids = {item["id"] for item in impacted}
    supporting_edges = [edge for edge in graph.get("edges", []) if edge["from_id"] in impacted_ids and edge["to_id"] in impacted_ids][:limit]
    return {
        "target": target,
        "matches": matching[:10],
        "impacted_nodes": impacted,
        "supporting_edges": supporting_edges,
    }
