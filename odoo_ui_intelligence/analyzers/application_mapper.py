from __future__ import annotations

from collections import defaultdict

from ..ids import stable_id


def analyze(modules: list[dict]) -> dict:
    grouped = defaultdict(list)
    enriched = []
    for module in modules:
        category = module.get("category") or "Uncategorized"
        app_name = category.split("/")[0].strip() or "Uncategorized"
        app_id = stable_id("application", app_name)
        enriched_module = dict(module)
        enriched_module["application_id"] = app_id
        enriched_module["shared_ui"] = module["frontend_relevant"] and (
            module["name"] == "web" or "web" in module.get("depends", [])
        )
        grouped[app_name].append(enriched_module)
        enriched.append(enriched_module)
    applications = []
    for app_name, app_modules in sorted(grouped.items()):
        applications.append(
            {
                "id": stable_id("application", app_name),
                "name": app_name,
                "module_ids": sorted(module["id"] for module in app_modules),
                "module_count": len(app_modules),
                "frontend_relevant_modules": sum(1 for module in app_modules if module["frontend_relevant"]),
                "shared_ui_modules": sum(1 for module in app_modules if module["shared_ui"]),
                "categories": sorted({module["category"] for module in app_modules}),
            }
        )
    return {"applications": applications, "modules": enriched}
