#!/usr/bin/env python3
from odoo_ui_intelligence.cli import main


if __name__ == "__main__":
    raise SystemExit(main(["rescan-module", *(__import__("sys").argv[1:])]))
