from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from odoo_ui_intelligence.mcp_server import build_server
from odoo_ui_intelligence.pipeline import run_scan


class MCPServerTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp_dir = tempfile.TemporaryDirectory()
        cls.workspace_root = Path(cls.tmp_dir.name)
        fixtures_root = Path(__file__).resolve().parent / "fixtures"
        run_scan(fixtures_root / "sample_odoo", cls.workspace_root, fixtures_root / "sample_uiux")
        cls.server = build_server(cls.workspace_root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    async def test_lists_expected_tools(self):
        tools = await self.server.list_tools()
        tool_names = {tool.name for tool in tools}
        self.assertIn("scan", tool_names)
        self.assertIn("plan_change", tool_names)
        self.assertIn("query", tool_names)
        self.assertIn("probe_odoo_responsive", tool_names)

    async def test_lists_expected_resource_templates(self):
        templates = await self.server.list_resource_templates()
        template_uris = {template.uriTemplate for template in templates}
        self.assertIn("odoo-ui-intel://registry/entity/{name}", template_uris)
        self.assertIn("odoo-ui-intel://docs/page/{name}", template_uris)
        self.assertIn("odoo-ui-intel://artifacts/v2/{name}", template_uris)

    async def test_reads_static_resource(self):
        contents = await self.server.read_resource("odoo-ui-intel://registry/summary")
        payload = json.loads(contents[0].content)
        self.assertIn("coverage", payload)

    async def test_reads_template_resource(self):
        contents = await self.server.read_resource("odoo-ui-intel://docs/page/architecture")
        self.assertIn("Architecture", contents[0].content)

    async def test_workspace_status_tool(self):
        _, payload = await self.server.call_tool("workspace_status", {})
        self.assertEqual(payload["workspace_root"], str(self.workspace_root.resolve()))
        self.assertTrue(payload["registry_present"])

    async def test_query_tool(self):
        _, payload = await self.server.call_tool("query", {"question": "quelle est la hauteur de la navbar desktop"})
        self.assertEqual(payload["kind"], "resolved_metric")
        self.assertTrue(payload["answer"])

    async def test_plan_change_tool(self):
        _, payload = await self.server.call_tool("plan_change", {"request": "add a sidebar and remove the navbar"})
        self.assertEqual(payload["profile"], "sidebar-shell")
        self.assertTrue(payload["patch_targets"])


if __name__ == "__main__":
    unittest.main()
