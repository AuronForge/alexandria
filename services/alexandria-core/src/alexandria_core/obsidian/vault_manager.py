from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

DEFAULT_IGNORE_FOLDERS = [".obsidian", ".trash", ".git", "node_modules"]


def _obsidian_config_candidates() -> list[Path]:
    candidates: list[Path] = []
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            candidates.append(Path(appdata) / "obsidian" / "obsidian.json")
    elif sys.platform == "darwin":
        candidates.append(Path.home() / "Library" / "Application Support" / "obsidian" / "obsidian.json")
    else:
        candidates.append(Path.home() / ".config" / "obsidian" / "obsidian.json")
    return candidates


def discover_local_vaults(config_override: Path | None = None) -> list[dict[str, Any]]:
    """Read Obsidian's local obsidian.json (read-only) to suggest existing vaults."""
    candidates = [config_override] if config_override else _obsidian_config_candidates()
    discovered: list[dict[str, Any]] = []
    seen_paths: set[str] = set()

    for cfg_path in candidates:
        if not cfg_path or not cfg_path.exists():
            continue
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        vaults = data.get("vaults") or {}
        if not isinstance(vaults, dict):
            continue
        for vault_id, meta in vaults.items():
            raw_path = meta.get("path") if isinstance(meta, dict) else None
            if not raw_path:
                continue
            p = Path(raw_path)
            norm = str(p.resolve()) if p.exists() else str(p)
            if norm in seen_paths:
                continue
            seen_paths.add(norm)
            discovered.append(
                {
                    "vaultId": str(vault_id),
                    "name": p.name or "Obsidian Vault",
                    "path": norm,
                    "exists": p.exists(),
                    "isOpen": bool(meta.get("open", False)) if isinstance(meta, dict) else False,
                }
            )
    return discovered


def inspect_vault_path(raw_path: str, ignore_folders: list[str] | None = None) -> dict[str, Any]:
    """Validate a folder path and summarize Markdown files and Obsidian structure."""
    if not raw_path or not raw_path.strip():
        return {"valid": False, "error": "Informe o caminho da pasta do Vault do Obsidian."}

    p = Path(raw_path.strip()).expanduser()
    if not p.exists():
        return {"valid": False, "path": str(p), "error": f"Pasta não encontrada: {p}"}
    if not p.is_dir():
        return {"valid": False, "path": str(p), "error": f"O caminho informado não é uma pasta: {p}"}

    ignored = {f.strip().lower() for f in (ignore_folders or DEFAULT_IGNORE_FOLDERS) if f.strip()}
    md_count = 0
    sample_files: list[str] = []
    top_folders: set[str] = set()

    for item in p.iterdir():
        if item.is_dir() and not item.name.startswith("."):
            top_folders.add(item.name)

    for md_file in p.rglob("*.md"):
        rel_parts = md_file.relative_to(p).parts
        if any(part.startswith(".") or part.lower() in ignored for part in rel_parts[:-1]):
            continue
        md_count += 1
        if len(sample_files) < 6:
            sample_files.append(md_file.relative_to(p).as_posix())

    return {
        "valid": True,
        "path": str(p.resolve()),
        "name": p.name or "Obsidian Vault",
        "hasObsidianDir": (p / ".obsidian").is_dir(),
        "markdownCount": md_count,
        "topFolders": sorted(top_folders)[:12],
        "sampleFiles": sample_files,
    }
