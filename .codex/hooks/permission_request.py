#!/usr/bin/env python3
"""Deny matching shell approval requests and defer all other decisions to Codex."""

from __future__ import annotations

import json
import re
import shlex
import sys
from typing import Any


DENY_PATTERNS = [
    r"\brm\s+-[^;&|]*r[^;&|]*f\b",
    r"\bgit\s+reset\s+--hard\b",
    r"\bgit\s+clean\b",
    r"\bgit\s+push\b.*\s--force(?:-with-lease)?\b",
    r"\bgit\s+push\b.*\s--mirror\b",
    r"\bgh\s+pr\s+merge\b",
    r"\bgh\s+release\b",
    r"\bnpm\s+publish\b",
    r"\bpnpm\s+publish\b",
    r"\byarn\s+npm\s+publish\b",
    r"\bbun\s+publish\b",
    r"\bcargo\s+publish\b",
    r"\btwine\s+upload\b",
    r"\bvercel\b.*\s--prod\b",
    r"\bfly\s+deploy\b",
    r"\bfirebase\s+deploy\b",
    r"\bnetlify\s+deploy\b.*\s--prod\b",
    r"\bterraform\s+(apply|destroy)\b",
    r"\bkubectl\s+(apply|delete|rollout|scale)\b",
    r"\b(push-protection|secret-scanning)\b.*\b(bypass|disable|skip)\b",
]

PUBLIC_EXPOSURE_PATTERNS = [
    r"\bngrok\b",
    r"\bcloudflared\s+tunnel\b",
    r"\blocaltunnel\b",
    r"\blt\s+--port\b",
    r"(--host|--hostname|--listen|--bind)\s+0\.0\.0\.0\b",
]

def emit_deny(message: str) -> None:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PermissionRequest",
                    "decision": {"behavior": "deny", "message": message},
                }
            }
        )
    )


def normalize_command(command: str) -> str:
    command = command.strip()
    try:
        parts = shlex.split(command)
    except ValueError:
        return command

    if len(parts) >= 3 and parts[0] in {"bash", "zsh", "sh"} and parts[1] in {"-c", "-lc", "-ic"}:
        return parts[2].strip()
    return command


def has_pattern(command: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, command) for pattern in patterns)


def main() -> int:
    try:
        payload: dict[str, Any] = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0

    tool_input = payload.get("tool_input") or {}
    command = tool_input.get("command")
    if not isinstance(command, str) or not command.strip():
        return 0

    normalized = normalize_command(command)
    lowered = normalized.lower()

    if has_pattern(lowered, DENY_PATTERNS) or has_pattern(lowered, PUBLIC_EXPOSURE_PATTERNS):
        emit_deny("Blocked by Codex command approval policy. This command is destructive, publishing-related, public-facing, or security-bypass related.")
        return 0

    # No decision: let Codex use the normal approval flow.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
