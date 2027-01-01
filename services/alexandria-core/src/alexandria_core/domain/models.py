from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class DocumentType(str, Enum):
    PLAYBOOK = "playbook"
    LEARNING = "learning"
    APP_CONTEXT = "app_context"
    REFERENCE = "reference"
    FAQ = "faq"


class DocumentStatus(str, Enum):
    DRAFT = "draft"
    VALIDATED = "validated"
    CANONICAL = "canonical"
    DEPRECATED = "deprecated"


class KnowledgeBaseKind(str, Enum):
    PLAYBOOKS = "playbooks"
    LEARNINGS = "learnings"
    CONTEXT = "context"
    OBSIDIAN = "obsidian"
    FAQ = "faq"
    MIXED = "mixed"


class Scope(str, Enum):
    GLOBAL = "global"
    PROJECT = "project"
    PERSONAL = "personal"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass
class KnowledgeBase:
    slug: str
    name: str
    path: str
    kind: str = KnowledgeBaseKind.MIXED.value
    description: str = ""
    scope: str = Scope.GLOBAL.value
    read_only: bool = False
    tags: list[str] = field(default_factory=list)
    ignore_folders: list[str] = field(default_factory=lambda: [".obsidian", ".trash", ".git"])
    inbox_folder: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "slug": self.slug,
            "name": self.name,
            "path": self.path,
            "kind": self.kind,
            "description": self.description,
            "scope": self.scope,
            "readOnly": self.read_only,
            "tags": self.tags,
            "ignoreFolders": self.ignore_folders,
            "inboxFolder": self.inbox_folder,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> KnowledgeBase:
        return cls(
            slug=data["slug"],
            name=data["name"],
            path=data["path"],
            kind=data.get("kind", KnowledgeBaseKind.MIXED.value),
            description=data.get("description", ""),
            scope=data.get("scope", Scope.GLOBAL.value),
            read_only=bool(data.get("readOnly", data.get("read_only", False))),
            tags=list(data.get("tags", [])),
            ignore_folders=list(
                data.get("ignoreFolders", data.get("ignore_folders", [".obsidian", ".trash", ".git"]))
            ),
            inbox_folder=str(data.get("inboxFolder", data.get("inbox_folder", ""))),
        )


@dataclass
class ProjectConfig:
    id: str
    name: str
    mounted_kbs: list[str] = field(default_factory=list)
    stack: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "mountedKbs": self.mounted_kbs,
            "stack": self.stack,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ProjectConfig:
        return cls(
            id=data["id"],
            name=data.get("name", data["id"]),
            mounted_kbs=list(data.get("mountedKbs", data.get("mounted_kbs", []))),
            stack=list(data.get("stack", [])),
        )


@dataclass
class KnowledgeDocument:
    id: str
    kb: str
    type: str
    title: str
    body: str
    status: str = DocumentStatus.DRAFT.value
    subtype: str | None = None
    scope: str = Scope.GLOBAL.value
    project: str | None = None
    version: int = 1
    tags: list[str] = field(default_factory=list)
    triggers: list[str] = field(default_factory=list)
    questions: list[str] = field(default_factory=list)
    wikilinks: list[str] = field(default_factory=list)
    file_path: str = ""
    updated_at: str = field(default_factory=utc_now_iso)
    deprecated_reason: str | None = None
    superseded_by: str | None = None

    def to_dict(self, summary_only: bool = False) -> dict[str, Any]:
        snippet = self.body.strip().replace("\n", " ")[:280]
        data: dict[str, Any] = {
            "id": self.id,
            "kb": self.kb,
            "type": self.type,
            "subtype": self.subtype,
            "title": self.title,
            "scope": self.scope,
            "project": self.project,
            "status": self.status,
            "version": self.version,
            "tags": self.tags,
            "triggers": self.triggers,
            "questions": self.questions,
            "wikilinks": self.wikilinks,
            "filePath": self.file_path,
            "updatedAt": self.updated_at,
        }
        if self.deprecated_reason:
            data["deprecatedReason"] = self.deprecated_reason
        if self.superseded_by:
            data["supersededBy"] = self.superseded_by
        if summary_only:
            data["summary"] = snippet
        else:
            data["body"] = self.body
        return data


@dataclass
class SearchHit:
    document: KnowledgeDocument
    score: float
    matched_via: str = "bm25"
    linked_titles: list[str] = field(default_factory=list)
    backlinks: list[dict[str, str]] = field(default_factory=list)
    feedback: dict[str, int] = field(default_factory=lambda: {"helpful": 0, "failed": 0, "outdated": 0})

    def to_dict(self, summary_only: bool = True) -> dict[str, Any]:
        payload = self.document.to_dict(summary_only=summary_only)
        payload["score"] = round(self.score, 4)
        payload["matchedVia"] = self.matched_via
        payload["feedback"] = self.feedback
        if self.linked_titles:
            payload["linkedTitles"] = self.linked_titles
        if self.backlinks:
            payload["backlinks"] = self.backlinks
        return payload


@dataclass
class SecretFinding:
    rule: str
    preview: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
