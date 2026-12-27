from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from alexandria_core.domain.models import KnowledgeBase, KnowledgeBaseKind, ProjectConfig
from alexandria_core.storage.local_store import LocalKnowledgeStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Alexandria Core JSON Bridge for SDK/CLI")
    parser.add_argument("--workspace", required=True, help="Path to Alexandria workspace")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init")
    sub.add_parser("kb-list")

    p_kb_add = sub.add_parser("kb-register")
    p_kb_add.add_argument("--slug", required=True)
    p_kb_add.add_argument("--name", required=True)
    p_kb_add.add_argument("--path", required=True)
    p_kb_add.add_argument("--kind", default=KnowledgeBaseKind.MIXED.value)
    p_kb_add.add_argument("--description", default="")
    p_kb_add.add_argument("--read-only", action="store_true")

    p_mount = sub.add_parser("project-mount")
    p_mount.add_argument("--project", required=True)
    p_mount.add_argument("--name", default="")
    p_mount.add_argument("--kbs", required=True, help="Comma-separated KB slugs")

    p_sync = sub.add_parser("sync")
    p_sync.add_argument("--kb", default=None)

    p_search = sub.add_parser("search")
    p_search.add_argument("--query", required=True)
    p_search.add_argument("--kb", default=None)
    p_search.add_argument("--project", default=None)
    p_search.add_argument("--type", default=None)
    p_search.add_argument("--limit", type=int, default=8)

    p_approve = sub.add_parser("set-status")
    p_approve.add_argument("--id", required=True)
    p_approve.add_argument("--status", required=True)
    p_approve.add_argument("--reason", default=None)
    p_approve.add_argument("--superseded-by", default=None)

    p_export = sub.add_parser("export")
    p_export.add_argument("--output", required=True)
    p_export.add_argument("--kb", default=None)

    p_import = sub.add_parser("import")
    p_import.add_argument("--input", required=True)

    p_fb = sub.add_parser("feedback")
    p_fb.add_argument("--id", required=True)
    p_fb.add_argument("--outcome", required=True, choices=["helpful", "failed", "outdated"])
    p_fb.add_argument("--note", default="")

    p_prom = sub.add_parser("promote")
    p_prom.add_argument("--sources", required=True, help="Comma-separated source document IDs")
    p_prom.add_argument("--title", required=True)
    p_prom.add_argument("--kb", default="playbooks")

    sub.add_parser("drafts")
    sub.add_parser("analytics")
    sub.add_parser("token-list")

    p_tok_create = sub.add_parser("token-create")
    p_tok_create.add_argument("--name", required=True)
    p_tok_create.add_argument("--kbs", default="*", help="Comma-separated allowed KB slugs or *")
    p_tok_create.add_argument("--permissions", default="read,write")

    p_tok_rev = sub.add_parser("token-revoke")
    p_tok_rev.add_argument("--id", required=True)

    sub.add_parser("doctor")

    args = parser.parse_args(argv)
    store = LocalKnowledgeStore(Path(args.workspace))

    try:
        output: Any
        if args.command == "init":
            output = store.init_workspace()
        elif args.command == "kb-list":
            output = {"knowledgeBases": [kb.to_dict() for kb in store.list_kbs()]}
        elif args.command == "kb-register":
            kb = store.register_kb(
                KnowledgeBase(
                    slug=args.slug,
                    name=args.name,
                    path=args.path,
                    kind=args.kind,
                    description=args.description,
                    read_only=args.read_only,
                )
            )
            output = {"knowledgeBase": kb.to_dict()}
        elif args.command == "project-mount":
            kbs = [s.strip() for s in args.kbs.split(",") if s.strip()]
            proj = store.mount_project(
                ProjectConfig(id=args.project, name=args.name or args.project, mounted_kbs=kbs)
            )
            output = {"project": proj.to_dict()}
        elif args.command == "sync":
            output = store.sync_all(kb_slug=args.kb)
        elif args.command == "search":
            hits = store.search(
                query=args.query,
                kb=args.kb,
                project=args.project,
                doc_type=args.type,
                limit=args.limit,
            )
            output = {"count": len(hits), "results": [h.to_dict(summary_only=True) for h in hits]}
        elif args.command == "set-status":
            doc = store.update_status(
                args.id,
                args.status,
                reason=args.reason,
                superseded_by=args.superseded_by,
            )
            output = {"document": doc.to_dict(summary_only=True)}
        elif args.command == "export":
            output = store.export_bundle(args.output, kb_slug=args.kb)
        elif args.command == "import":
            output = store.import_bundle(args.input)
        elif args.command == "feedback":
            output = store.report_outcome(args.id, args.outcome, note=args.note)
        elif args.command == "promote":
            sources = [s.strip() for s in args.sources.split(",") if s.strip()]
            pb = store.promote_to_playbook(sources, args.title, kb=args.kb)
            output = {"playbook": pb.to_dict(summary_only=True)}
        elif args.command == "drafts":
            output = {"drafts": store.list_drafts()}
        elif args.command == "analytics":
            output = store.analytics()
        elif args.command == "token-list":
            output = {"tokens": [t.to_public_dict() for t in store.list_tokens()]}
        elif args.command == "token-create":
            allowed = [s.strip() for s in args.kbs.split(",") if s.strip()]
            perms = [s.strip() for s in args.permissions.split(",") if s.strip()]
            output = store.create_token(args.name, allowed_kbs=allowed, permissions=perms)
        elif args.command == "token-revoke":
            output = {"revoked": store.revoke_token(args.id)}
        elif args.command == "doctor":
            output = store.doctor()
        else:
            raise ValueError(f"Unsupported command: {args.command}")

        sys.stdout.write(json.dumps({"ok": True, "data": output}, ensure_ascii=False) + "\n")
        return 0
    except Exception as exc:  # noqa: BLE001
        sys.stdout.write(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False) + "\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
