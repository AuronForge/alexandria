from __future__ import annotations

import argparse
from pathlib import Path

from alexandria_core.http_server.server import create_server, seed_demo_content
from alexandria_core.storage.local_store import LocalKnowledgeStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Alexandria Local HTTP Server + Web Explorer")
    parser.add_argument(
        "--workspace",
        default=str(Path.cwd() / ".alexandria-demo-workspace"),
        help="Workspace directory",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--seed-demo", action="store_true", help="Seed sample Playbook, Learning, Context and FAQ")
    parser.add_argument("--require-auth", action="store_true", help="Require Bearer token on POST /mcp")
    args = parser.parse_args()

    store = LocalKnowledgeStore(args.workspace)
    if args.seed_demo:
        seed_demo_content(store)
    elif not store.config_path.exists():
        store.init_workspace()

    server = create_server(store, host=args.host, port=args.port, require_auth=args.require_auth)
    print(f"Alexandria rodando em http://{args.host}:{args.port} (workspace: {store.workspace_dir})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
