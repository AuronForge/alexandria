from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass, field
from typing import Any

from alexandria_core.domain.models import utc_now_iso


@dataclass
class AccessToken:
    id: str
    name: str
    token_hash: str
    prefix: str
    allowed_kbs: list[str] = field(default_factory=lambda: ["*"])
    permissions: list[str] = field(default_factory=lambda: ["read", "write"])
    created_at: str = field(default_factory=utc_now_iso)

    def allows_kb(self, kb_slug: str) -> bool:
        return "*" in self.allowed_kbs or kb_slug in self.allowed_kbs

    def allows_write(self) -> bool:
        return "write" in self.permissions

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "prefix": self.prefix,
            "allowedKbs": self.allowed_kbs,
            "permissions": self.permissions,
            "createdAt": self.created_at,
        }

    def to_storage_dict(self) -> dict[str, Any]:
        data = self.to_public_dict()
        data["tokenHash"] = self.token_hash
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AccessToken:
        return cls(
            id=data["id"],
            name=data["name"],
            token_hash=data["tokenHash"],
            prefix=data["prefix"],
            allowed_kbs=list(data.get("allowedKbs", ["*"])),
            permissions=list(data.get("permissions", ["read", "write"])),
            created_at=data.get("createdAt", utc_now_iso()),
        )


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_token(
    name: str,
    allowed_kbs: list[str] | None = None,
    permissions: list[str] | None = None,
) -> tuple[str, AccessToken]:
    """Generate a new Alexandria Bearer token; returns (plaintext_once, AccessToken)."""
    raw = f"alx_{secrets.token_urlsafe(24)}"
    token = AccessToken(
        id=f"tok_{secrets.token_hex(4)}",
        name=name,
        token_hash=hash_token(raw),
        prefix=f"{raw[:10]}...",
        allowed_kbs=allowed_kbs or ["*"],
        permissions=permissions or ["read", "write"],
    )
    return raw, token
