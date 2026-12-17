"""Verify that a delivery callback really came from Arkesel.

Arkesel signs SMS and voice SMS callbacks with HMAC-SHA256. Use your
webhook secret (from the dashboard or ``GET /api/v2/webhooks/secret``).
"""

import hashlib
import hmac
import json
import time

DEFAULT_TOLERANCE_SECONDS = 300


def _canonical_json(value):
    # Sorted keys (nested too), no spaces, "/" left unescaped and non-ASCII
    # as \\uXXXX: the same bytes PHP's json_encode gives Arkesel's signer.
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def verify_webhook_signature(query_params, timestamp, signature_header,
                             secret, *, tolerance=DEFAULT_TOLERANCE_SECONDS,
                             now=None):
    """Return True when the callback's signature and timestamp are valid.

    ``query_params`` is the dict of query parameters the callback arrived
    with, ``timestamp`` the ``X-Arkesel-Webhook-Timestamp`` header and
    ``signature_header`` the ``X-Arkesel-Webhook-Signature`` header (it may
    hold two ``v1=`` signatures while a secret is being rotated).
    """
    timestamp = str(timestamp or "")
    if not timestamp.isdigit() or not signature_header or not secret:
        return False
    current = int(time.time() if now is None else now)
    if abs(current - int(timestamp)) > tolerance:
        return False

    signed = f"{timestamp}.{_canonical_json(dict(query_params))}"
    expected = hmac.new(secret.encode(), signed.encode(),
                        hashlib.sha256).hexdigest()
    for part in signature_header.split(","):
        part = part.strip()
        if part.startswith("v1=") and hmac.compare_digest(expected, part[3:]):
            return True
    return False
