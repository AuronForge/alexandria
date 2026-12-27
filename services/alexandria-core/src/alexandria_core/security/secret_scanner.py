from __future__ import annotations

import re

from alexandria_core.domain.models import SecretFinding

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b")),
    ("openai_api_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    (
        "generic_secret_assignment",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret|password|passwd|access[_-]?token|bearer)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-./+]{12,}['\"]?"
        ),
    ),
]


class SecretDetectedError(ValueError):
    """Raised when sensitive credentials are found in content being persisted."""

    def __init__(self, findings: list[SecretFinding]) -> None:
        self.findings = findings
        rules = ", ".join(sorted({f.rule for f in findings}))
        super().__init__(
            f"Captura bloqueada pelo Secret Scanner: detectamos possível credencial ({rules}). "
            "Remova o segredo ou adicione o arquivo ao .alexandriaignore antes de salvar na Alexandria."
        )


def scan_secrets(text: str) -> list[SecretFinding]:
    findings: list[SecretFinding] = []
    for rule_name, pattern in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            raw = match.group(0)
            preview = f"{raw[:6]}...{raw[-4:]}" if len(raw) > 12 else "***"
            findings.append(SecretFinding(rule=rule_name, preview=preview))
    return findings


def assert_no_secrets(text: str) -> None:
    findings = scan_secrets(text)
    if findings:
        raise SecretDetectedError(findings)
