from __future__ import annotations

import argparse
from pathlib import Path

from alexandria_core.mcp_server.server import AlexandriaMCPServer
from alexandria_core.storage.local_store import LocalKnowledgeStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Alexandria MCP stdio server")
    parser.add_argument(
        "--workspace",
        default=str(Path.home() / ".alexandria-workspace"),
        help="Path to the Alexandria workspace directory",
    )
    args = parser.parse_args()

    store = LocalKnowledgeStore(args.workspace)
    if not store.config_path.exists():
        store.init_workspace()
    server = AlexandriaMCPServer(store)
    server.run_stdio()


if __name__ == "__main__":
    main()
