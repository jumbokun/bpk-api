from __future__ import annotations

import base64
import json
from typing import Any, Dict, Mapping, Tuple

from nacl.signing import SigningKey

from .utils.time import now_ms


def _sorted_param_pairs(params: Mapping[str, Any] | None) -> Tuple[str, Dict[str, Any]]:
    if not params:
        return "", {}

    # Normalize booleans and None handling
    def norm(v: Any) -> Any:
        if isinstance(v, bool):
            return "true" if v else "false"
        return v

    normalized = {k: norm(v) for k, v in params.items() if v is not None}
    parts = []
    for k in sorted(normalized.keys()):
        v = normalized[k]
        if isinstance(v, (dict, list)):
            v = json.dumps(v, separators=(",", ":"), ensure_ascii=False)
        parts.append(f"{k}={v}")
    return "&".join(parts), normalized


def build_signing_string(instruction: str, params: Mapping[str, Any] | None, ts_ms: int, window_ms: int) -> str:
    pairs, _ = _sorted_param_pairs(params)
    if pairs:
        return f"instruction={instruction}&{pairs}&timestamp={ts_ms}&window={window_ms}"
    else:
        return f"instruction={instruction}&timestamp={ts_ms}&window={window_ms}"


def sign_ed25519_base64(secret_b64: str, message: str) -> str:
    """Sign `message` with ED25519 using a base64-encoded 32-byte seed.

    Accepts 32-byte seed (or 64-byte expanded private key; first 32 bytes used).
    Returns base64 signature.
    """
    sk_bytes = base64.b64decode(secret_b64)
    if len(sk_bytes) >= 64:
        sk_bytes = sk_bytes[:32]
    if len(sk_bytes) != 32:
        raise ValueError("ED25519 secret must be 32 bytes (seed) or 64 bytes (expanded)")
    sk = SigningKey(sk_bytes)
    sig = sk.sign(message.encode("utf-8")).signature
    return base64.b64encode(sig).decode("ascii")


def build_auth_headers(
    api_key_b64: str,
    secret_b64: str,
    instruction: str,
    params: Mapping[str, Any] | None = None,
    ts_ms: int | None = None,
    window_ms: int = 5000,
) -> Dict[str, str]:
    ts = ts_ms if ts_ms is not None else now_ms()
    sign_str = build_signing_string(instruction, params, ts, window_ms)
    signature_b64 = sign_ed25519_base64(secret_b64, sign_str)
    return {
        "X-API-Key": api_key_b64,
        "X-Signature": signature_b64,
        "X-Timestamp": str(ts),
        "X-Window": str(window_ms),
    }


__all__ = [
    "build_signing_string",
    "sign_ed25519_base64",
    "build_auth_headers",
]
