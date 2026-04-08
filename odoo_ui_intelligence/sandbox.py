from __future__ import annotations

import json
import shutil
import stat
import zipfile
from pathlib import Path


def extract_zip_tree(zip_path: Path, sandbox_root: Path) -> dict:
    zip_path = zip_path.resolve()
    sandbox_root = sandbox_root.resolve()
    sandbox_root.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path) as archive:
        file_names = [name for name in archive.namelist() if name and not name.endswith("/")]
        top_level_roots = sorted({Path(name).parts[0] for name in file_names if len(Path(name).parts) > 1})
        strip_first_part = len(top_level_roots) == 1
        extracted_files = 0

        for member in archive.infolist():
            if member.is_dir():
                continue
            member_path = Path(member.filename)
            target_rel = Path(*member_path.parts[1:]) if strip_first_part and len(member_path.parts) > 1 else member_path
            if not target_rel.parts:
                continue
            target_path = sandbox_root / target_rel
            target_path.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member) as src, target_path.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            mode = member.external_attr >> 16
            if mode:
                target_path.chmod(mode)
            extracted_files += 1

    return {
        "zip_path": str(zip_path),
        "sandbox_root": str(sandbox_root),
        "top_level_roots": top_level_roots,
        "extracted_files": extracted_files,
    }


def sync_addon_into_sandbox(addon_source: Path, sandbox_root: Path, addons_dir_name: str = "addons") -> dict:
    addon_source = addon_source.resolve()
    sandbox_root = sandbox_root.resolve()
    destination = sandbox_root / addons_dir_name / addon_source.name
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(addon_source, destination)
    return {
        "addon_source": str(addon_source),
        "addon_destination": str(destination),
    }


def build_sandbox_config(
    sandbox_root: Path,
    database: str,
    http_port: int,
    data_dir: Path,
    *,
    extra_addons: list[Path] | None = None,
    admin_password: str = "admin",
    db_host: str = "localhost",
    db_port: int = 5432,
    db_user: str = "odoo",
    db_password: str = "odoo",
) -> str:
    sandbox_root = sandbox_root.resolve()
    addons_paths = [
        sandbox_root / "addons",
        sandbox_root / "odoo" / "addons",
    ]
    for extra in extra_addons or []:
        resolved = extra.resolve()
        if resolved not in addons_paths:
            addons_paths.append(resolved)
    lines = [
        "[options]",
        f"addons_path = {','.join(str(path) for path in addons_paths)}",
        f"admin_passwd = {admin_password}",
        f"db_host = {db_host}",
        f"db_port = {db_port}",
        f"db_user = {db_user}",
        f"db_password = {db_password}",
        f"dbfilter = ^{database}$",
        "http_interface = 127.0.0.1",
        f"http_port = {http_port}",
        "without_demo = True",
        "proxy_mode = False",
        f"data_dir = {data_dir.resolve()}",
    ]
    return "\n".join(lines) + "\n"


def write_sandbox_config(config_path: Path, config_text: str) -> Path:
    config_path = config_path.resolve()
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(config_text, encoding="utf-8")
    config_path.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    return config_path


def write_sandbox_metadata(metadata_path: Path, payload: dict) -> Path:
    metadata_path = metadata_path.resolve()
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return metadata_path
