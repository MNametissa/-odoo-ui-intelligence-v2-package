from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .install import doctor, install_embedded_runtime
from .pipeline import run_scan, sync_runtime_registry
from .query_engine import (
    answer_query,
    load_registry,
    resolve_style,
    search_uupm_references,
    what_breaks,
)
from .runtime_probe import (
    list_responsive_profiles,
    list_surface_sets,
    probe_odoo_responsive_matrix,
    probe_odoo_runtime,
    probe_runtime,
)
from .schema import validate_registry
from .utils import read_text
from .v2 import (
    build_token_bridge,
    build_v2_artifacts,
    find_residue,
    graph_impact,
    load_v2_artifacts,
    plan_change,
    verify_state_parity,
)


class WorkspaceService:
    """Stable workspace-bound service API for CLI, MCP, and tests."""

    def __init__(self, workspace_root: str | Path):
        self.workspace_root = Path(workspace_root).resolve()

    @property
    def registry_root(self) -> Path:
        return self.workspace_root / "registry" / "generated"

    @property
    def artifacts_root(self) -> Path:
        return self.workspace_root / "artifacts"

    @property
    def docs_root(self) -> Path:
        return self.workspace_root / "docs"

    @property
    def reports_root(self) -> Path:
        return self.workspace_root / "reports"

    def registry_path(self) -> Path:
        return self.registry_root / "registry.json"

    def registry_exists(self) -> bool:
        return self.registry_path().exists()

    def load_registry(self) -> dict[str, Any]:
        if not self.registry_exists():
            raise FileNotFoundError(f"registry_not_found at {self.registry_path()}")
        return load_registry(self.workspace_root)

    def available_registry_entities(self) -> list[str]:
        if not self.registry_root.exists():
            return []
        return sorted(
            path.stem
            for path in self.registry_root.glob("*.json")
            if path.name not in {"registry.json", "summary.json"}
        )

    def available_doc_pages(self) -> list[str]:
        if not self.docs_root.exists():
            return []
        return sorted(path.stem for path in self.docs_root.glob("*.md"))

    def available_report_pages(self) -> list[str]:
        if not self.reports_root.exists():
            return []
        return sorted(path.stem for path in self.reports_root.glob("*.md"))

    def available_v2_artifacts(self) -> list[str]:
        artifact_names = sorted(load_v2_artifacts(self.workspace_root).keys())
        return [name for name in artifact_names if name != "summary"]

    def read_registry_summary(self) -> dict[str, Any]:
        path = self.registry_root / "summary.json"
        if not path.exists():
            raise FileNotFoundError(f"registry_summary_not_found at {path}")
        return json.loads(read_text(path))

    def read_registry_entity(self, name: str) -> Any:
        if "/" in name or ".." in name:
            raise ValueError("invalid_registry_entity_name")
        path = self.registry_root / f"{name}.json"
        if not path.exists():
            raise FileNotFoundError(f"registry_entity_not_found at {path}")
        return json.loads(read_text(path))

    def read_v2_summary(self) -> dict[str, Any]:
        path = self.artifacts_root / "v2" / "summary.json"
        if not path.exists():
            raise FileNotFoundError(f"v2_summary_not_found at {path}")
        return json.loads(read_text(path))

    def read_v2_artifact(self, name: str) -> Any:
        if "/" in name or ".." in name:
            raise ValueError("invalid_v2_artifact_name")
        if name == "summary":
            return self.read_v2_summary()
        path = self.artifacts_root / "v2" / f"{name}.json"
        if not path.exists():
            raise FileNotFoundError(f"v2_artifact_not_found at {path}")
        return json.loads(read_text(path))

    def read_doc_page(self, name: str) -> str:
        if "/" in name or ".." in name:
            raise ValueError("invalid_doc_page_name")
        path = self.docs_root / f"{name}.md"
        if not path.exists():
            raise FileNotFoundError(f"doc_page_not_found at {path}")
        return read_text(path)

    def read_report_page(self, name: str) -> str:
        if "/" in name or ".." in name:
            raise ValueError("invalid_report_page_name")
        path = self.reports_root / f"{name}.md"
        if not path.exists():
            raise FileNotFoundError(f"report_page_not_found at {path}")
        return read_text(path)

    def runtime_capabilities(self) -> dict[str, Any]:
        return {
            "surface_sets": list_surface_sets(),
            "responsive_profiles": list_responsive_profiles(),
        }

    def workspace_status(self) -> dict[str, Any]:
        status: dict[str, Any] = {
            "workspace_root": str(self.workspace_root),
            "registry_present": self.registry_exists(),
            "registry_entities": self.available_registry_entities(),
            "doc_pages": self.available_doc_pages(),
            "report_pages": self.available_report_pages(),
            "runtime_capabilities": self.runtime_capabilities(),
        }
        status["doctor"] = doctor(self.workspace_root)
        source_roots_path = self.artifacts_root / "source-roots.json"
        if source_roots_path.exists():
            status["source_roots"] = json.loads(read_text(source_roots_path))
        if self.registry_exists():
            registry = self.load_registry()
            status["coverage"] = registry.get("meta", {}).get("coverage", {})
            status["source_reference"] = registry.get("meta", {}).get("source_reference", {})
        v2_artifacts = load_v2_artifacts(self.workspace_root)
        if v2_artifacts:
            status["v2_artifacts"] = sorted(v2_artifacts.keys())
            if "summary" in v2_artifacts:
                status["v2_summary"] = v2_artifacts["summary"]
        return status

    def scan_source(
        self,
        source_root: str | Path,
        comparative_root: str | Path | None = None,
        module_filter: str | None = None,
    ) -> dict[str, Any]:
        registry = run_scan(
            Path(source_root).resolve(),
            self.workspace_root,
            Path(comparative_root).resolve() if comparative_root else None,
            module_filter=module_filter,
        )
        return {
            "workspace_root": str(self.workspace_root),
            "source_root": str(Path(source_root).resolve()),
            "comparative_root": str(Path(comparative_root).resolve()) if comparative_root else None,
            "module_filter": module_filter,
            "coverage": registry["meta"]["coverage"],
            "coverage_detail": registry["meta"].get("coverage_detail", {}),
            "uupm_summary": registry["meta"].get("uupm_summary", {}),
        }

    def rescan_module(
        self,
        source_root: str | Path,
        module: str,
        comparative_root: str | Path | None = None,
    ) -> dict[str, Any]:
        return self.scan_source(source_root, comparative_root=comparative_root, module_filter=module)

    def validate_registry(self) -> dict[str, Any]:
        registry = self.load_registry()
        errors = validate_registry(registry)
        return {
            "ok": not errors,
            "error_count": len(errors),
            "errors": errors,
        }

    def install_runtime_support(self) -> dict[str, Any]:
        return install_embedded_runtime(self.workspace_root)

    def doctor(self) -> dict[str, Any]:
        return doctor(self.workspace_root)

    def build_v2(self) -> dict[str, Any]:
        registry = self.load_registry()
        artifacts = build_v2_artifacts(self.workspace_root, registry)
        payload = load_v2_artifacts(self.workspace_root)
        return {
            "summary": payload.get("summary", {}),
            "artifact_keys": sorted(artifacts.keys()),
        }

    def query(self, question: str) -> dict[str, Any]:
        return answer_query(self.load_registry(), question, index_root=self.workspace_root)

    def resolve_style(self, family: str | None = None, metric: str | None = None) -> dict[str, Any]:
        return resolve_style(self.load_registry(), family=family, metric=metric)

    def what_breaks(self, surface: str) -> dict[str, Any]:
        return what_breaks(self.load_registry(), surface)

    def coverage(self) -> dict[str, Any]:
        registry = self.load_registry()
        return registry.get("meta", {}).get("coverage_detail", {})

    def uupm_search(self, query: str, limit: int = 20) -> dict[str, Any]:
        return search_uupm_references(self.load_registry(), query, limit=limit)

    def graph_impact(self, target: str, depth: int = 2, limit: int = 60) -> dict[str, Any]:
        artifacts = load_v2_artifacts(self.workspace_root)
        graph = artifacts.get("source_graph")
        if not graph:
            graph = build_v2_artifacts(self.workspace_root, self.load_registry())["source_graph"]
        return graph_impact(graph, target, depth=depth, limit=limit)

    def plan_change(self, request: str) -> dict[str, Any]:
        registry = self.load_registry()
        artifacts = load_v2_artifacts(self.workspace_root)
        if not artifacts:
            artifacts = build_v2_artifacts(self.workspace_root, registry)
        return plan_change(registry, artifacts["source_graph"], artifacts["semantic_anatomy"], request)

    def find_residue(self, request: str) -> dict[str, Any]:
        return find_residue(self.load_registry(), request)

    def verify_state_parity(self, scope: str | None = None) -> dict[str, Any]:
        return verify_state_parity(self.load_registry(), scope=scope)

    def token_bridge(self) -> dict[str, Any]:
        return build_token_bridge(self.load_registry())

    def probe_runtime(
        self,
        url: str,
        selectors: list[str],
        props: list[str] | None = None,
        width: int = 1440,
        height: int = 1024,
    ) -> dict[str, Any]:
        return probe_runtime(url, selectors=selectors, style_props=props, viewport=(width, height))

    def probe_odoo(
        self,
        base_url: str,
        login: str,
        password: str,
        database: str | None = None,
        selectors: list[str] | None = None,
        surface_sets: list[str] | None = None,
        props: list[str] | None = None,
        artifact_dir: str | None = None,
        path: str | None = None,
        wait_for_selector: str | None = None,
        actions: list[str] | None = None,
        no_open_apps_menu: bool = False,
        width: int = 1440,
        height: int = 1024,
    ) -> dict[str, Any]:
        payload = probe_odoo_runtime(
            base_url,
            login=login,
            password=password,
            database=database,
            selectors=selectors,
            surface_sets=surface_sets,
            style_props=props,
            viewport=(width, height),
            artifact_dir=artifact_dir,
            open_apps_menu=not no_open_apps_menu,
            path_hint=path,
            wait_for_selector=wait_for_selector,
            actions=actions,
        )
        if payload.get("available") and artifact_dir:
            self.sync_runtime_registry_if_possible()
        return payload

    def probe_odoo_responsive(
        self,
        base_url: str,
        login: str,
        password: str,
        database: str | None = None,
        selectors: list[str] | None = None,
        surface_sets: list[str] | None = None,
        props: list[str] | None = None,
        profiles: list[str] | None = None,
        viewports: list[str] | None = None,
        artifact_dir: str | None = None,
        path: str | None = None,
        wait_for_selector: str | None = None,
        actions: list[str] | None = None,
        no_open_apps_menu: bool = False,
    ) -> dict[str, Any]:
        payload = probe_odoo_responsive_matrix(
            base_url,
            login=login,
            password=password,
            database=database,
            selectors=selectors,
            surface_sets=surface_sets,
            style_props=props,
            profiles=profiles,
            viewport_specs=viewports,
            artifact_dir=artifact_dir,
            open_apps_menu=not no_open_apps_menu,
            path_hint=path,
            wait_for_selector=wait_for_selector,
            actions=actions,
        )
        if payload.get("available") and artifact_dir:
            self.sync_runtime_registry_if_possible()
        return payload

    def sync_runtime_registry_if_possible(self) -> dict[str, Any] | None:
        if not self.registry_exists():
            return None
        return sync_runtime_registry(self.workspace_root)
