from __future__ import annotations

import hashlib


def stable_id(prefix: str, *parts: object) -> str:
    payload = "||".join("" if part is None else str(part) for part in parts)
    digest = hashlib.sha1(payload.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}:{digest}"
