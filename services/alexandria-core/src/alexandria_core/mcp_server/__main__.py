from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from alexandria_core.mcp_server.server import AlexandriaMCPServer
from alexandria_core.storage.local_store import LocalKnowledgeStore


def main() -> None:
    # Guarantee UTF-8 on Windows stdio pipes for MCP JSON-RPC framing
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    default_ws = os.environ.get("ALEXANDRIA_WORKSPACE") or str(Path.home() / ".alexandria-workspace")
    parser = argparse.ArgumentParser(description="Alexandria by AuronForge — MCP stdio server")
    parser.add_argument(
        "--workspace",
        default=default_ws,
        help="Path to the Alexandria workspace directory (or set ALEXANDRIA_WORKSPACE)",
    )
    args = parser.parse_args()

    store = LocalKnowledgeStore(args.workspace)
    if not store.config_path.exists():
        store.init_workspace()
    server = AlexandriaMCPServer(store)
    server.run_stdio()


if __name__ == "__main__":
    main()
