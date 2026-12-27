from __future__ import annotations

import re
from typing import Any

from alexandria_core.domain.models import KnowledgeDocument

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.DOTALL)
WIKILINK_RE = re.compile(r"\[\[([^\[\]|#]+)(?:#[^\[\]|]+)?(?:\|[^\[\]]+)?\]\]")
CODE_BLOCK_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_TAG_RE = re.compile(r"(?<!\w)#([a-zA-Z0-9][a-zA-Z0-9_/-]*)")
HEADING_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)


def _parse_scalar(raw: str) -> Any:
    value = raw.strip()
    if not value:
        return ""
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    lower = value.lower()
    if lower == "true":
        return True
    if lower == "false":
        return False
    if lower in ("null", "none", "~"):
        return None
    if value.isdigit():
        return int(value)
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(item) for item in inner.split(",")]
    return value


def parse_frontmatter(content: str) -> tuple[dict[str, Any], str]:
    """Parse Obsidian-compatible YAML frontmatter using stdlib only."""
    match = FRONTMATTER_RE.match(content)
    if not match:
        return {}, content

    raw_yaml = match.group(1)
    body = content[match.end() :]
    data: dict[str, Any] = {}
    current_list_key: str | None = None

    for line in raw_yaml.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_list_key is not None:
            data.setdefault(current_list_key, []).append(_parse_scalar(stripped[2:]))
            continue
        if ":" in line:
            key, raw_val = line.split(":", 1)
            key = key.strip()
            val_str = raw_val.strip()
            if not val_str:
                data[key] = []
                current_list_key = key
            else:
                data[key] = _parse_scalar(val_str)
                current_list_key = None

    return data, body


def extract_wikilinks(markdown_body: str) -> list[str]:
    cleaned = CODE_BLOCK_RE.sub("", markdown_body)
    seen: list[str] = []
    for match in WIKILINK_RE.finditer(cleaned):
        target = match.group(1).strip()
        if target and target not in seen:
            seen.append(target)
    return seen


def extract_inline_tags(markdown_body: str) -> list[str]:
    cleaned = CODE_BLOCK_RE.sub("", markdown_body)
    seen: list[str] = []
    for match in INLINE_TAG_RE.finditer(cleaned):
        tag = match.group(1).strip().lower()
        if tag and tag not in seen:
            seen.append(tag)
    return seen


def extract_title(frontmatter: dict[str, Any], markdown_body: str, fallback: str) -> str:
    if frontmatter.get("title"):
        return str(frontmatter["title"])
    heading = HEADING_RE.search(markdown_body)
    if heading:
        return heading.group(1).strip()
    return fallback


def _format_yaml_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    text = str(value)
    if any(ch in text for ch in [":", "#", "[", "]", '"', "\n"]) or text.startswith(" "):
        escaped = text.replace('"', '\\"')
        return f'"{escaped}"'
    return text


def serialize_obsidian_markdown(doc: KnowledgeDocument) -> str:
    """Serialize a KnowledgeDocument to Obsidian-native Markdown + YAML frontmatter."""
    lines = [
        "---",
        f"id: {_format_yaml_scalar(doc.id)}",
        f"title: {_format_yaml_scalar(doc.title)}",
        f"type: {_format_yaml_scalar(doc.type)}",
    ]
    if doc.subtype:
        lines.append(f"subtype: {_format_yaml_scalar(doc.subtype)}")
    lines.extend(
        [
            f"scope: {_format_yaml_scalar(doc.scope)}",
            f"status: {_format_yaml_scalar(doc.status)}",
            f"version: {doc.version}",
        ]
    )
    if doc.project:
        lines.append(f"project: {_format_yaml_scalar(doc.project)}")
    if doc.tags:
        lines.append("tags:")
        for tag in doc.tags:
            lines.append(f"  - {_format_yaml_scalar(tag)}")
    if doc.triggers:
        lines.append("triggers:")
        for trig in doc.triggers:
            lines.append(f"  - {_format_yaml_scalar(trig)}")
    if doc.questions:
        lines.append("questions:")
        for q in doc.questions:
            lines.append(f"  - {_format_yaml_scalar(q)}")
    if doc.deprecated_reason:
        lines.append(f"deprecated_reason: {_format_yaml_scalar(doc.deprecated_reason)}")
    if doc.superseded_by:
        lines.append(f"superseded_by: {_format_yaml_scalar(doc.superseded_by)}")
    lines.append(f"updated_at: {_format_yaml_scalar(doc.updated_at)}")
    lines.append("---")
    lines.append("")

    body = doc.body.lstrip("\n")
    if not body.startswith("# "):
        body = f"# {doc.title}\n\n{body}"
    return "\n".join(lines) + body.rstrip() + "\n"
