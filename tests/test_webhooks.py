import hashlib
import hmac

from arkesel_python import verify_webhook_signature

SECRET = "whsec_test"
NOW = 1_800_000_000


def sign(canonical_json, timestamp=NOW, secret=SECRET):
    message = f"{timestamp}.{canonical_json}".encode()
    digest = hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()
    return "v1=" + digest


def test_valid_signature():
    params = {"status": "DELIVERED", "sms_id": "abc"}
    header = sign('{"sms_id":"abc","status":"DELIVERED"}')
    assert verify_webhook_signature(params, str(NOW), header, SECRET, now=NOW)


def test_canonical_json_matches_php_encoding():
    # Sorted keys, no spaces, "/" not escaped, non-ASCII as \u escapes.
    params = {"url": "https://x.test/a", "name": "Ama \u00e9"}
    header = sign('{"name":"Ama \\u00e9","url":"https://x.test/a"}')
    assert verify_webhook_signature(params, NOW, header, SECRET, now=NOW)


def test_rotation_header_with_two_signatures():
    params = {"sms_id": "abc"}
    good = sign('{"sms_id":"abc"}')
    old = sign('{"sms_id":"abc"}', secret="old-secret")
    assert verify_webhook_signature(
        params, NOW, f"{old}, {good}", SECRET, now=NOW
    )


def test_rejects_wrong_secret_tampering_and_old_timestamps():
    params = {"sms_id": "abc"}
    header = sign('{"sms_id":"abc"}')
    assert not verify_webhook_signature(params, NOW, header, "nope", now=NOW)
    assert not verify_webhook_signature(
        {"sms_id": "xyz"}, NOW, header, SECRET, now=NOW
    )
    assert not verify_webhook_signature(
        params, NOW, header, SECRET, now=NOW + 301
    )
    assert not verify_webhook_signature(params, "abc", header, SECRET, now=NOW)
    assert not verify_webhook_signature(params, NOW, "", SECRET, now=NOW)
