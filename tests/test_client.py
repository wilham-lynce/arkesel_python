import pytest

from arkesel_python import APIKeyMissingError, ArkeselAPIError, ArkeselClient

BASE = "https://sms.arkesel.com"


def test_api_key_is_sent_in_header(client, session):
    client.get_balance()
    call = session.last
    assert call["method"] == "GET"
    assert call["url"] == BASE + "/api/v2/clients/balance-details"
    assert call["headers"]["api-key"] == "test-key"
    assert call["timeout"] == 30


def test_missing_api_key_raises_on_construction(monkeypatch):
    monkeypatch.delenv("ARKESEL_API_KEY", raising=False)
    monkeypatch.setattr(
        "arkesel_python.client._load_api_key_from_env", lambda: None
    )
    with pytest.raises(APIKeyMissingError):
        ArkeselClient()


def test_api_key_read_from_environment(monkeypatch, session):
    monkeypatch.setenv("ARKESEL_API_KEY", "env-key")
    client = ArkeselClient(session=session)
    client.get_balance()
    assert session.last["headers"]["api-key"] == "env-key"


def test_import_does_not_need_api_key(monkeypatch):
    # 0.1 raised at import time when the key was missing.
    import importlib

    import arkesel_python

    monkeypatch.delenv("ARKESEL_API_KEY", raising=False)
    importlib.reload(arkesel_python)


def test_send_sms_payload(client, session):
    client.send_sms("Arkesel", "Hello", ["233540000000", "233200000000"])
    call = session.last
    assert call["method"] == "POST"
    assert call["url"] == BASE + "/api/v2/sms/send"
    assert call["json"] == {
        "sender": "Arkesel",
        "message": "Hello",
        "recipients": ["233540000000", "233200000000"],
    }


def test_send_sms_optional_fields(client, session):
    client.send_sms(
        "Arkesel", "Hello", ["233540000000"],
        scheduled_date="2026-12-24 10:30 AM",
        callback_url="https://example.com/hook",
        sandbox=True,
        use_case="transactional",
    )
    assert session.last["json"] == {
        "sender": "Arkesel",
        "message": "Hello",
        "recipients": ["233540000000"],
        "scheduled_date": "2026-12-24 10:30 AM",
        "callback_url": "https://example.com/hook",
        "sandbox": True,
        "use_case": "transactional",
    }


def test_send_template_sms(client, session):
    recipients = {"233540000000": {"name": "Ama"}}
    client.send_template_sms("Arkesel", "Hi <%name%>", recipients)
    assert session.last["url"] == BASE + "/api/v2/sms/template/send"
    assert session.last["json"] == {
        "sender": "Arkesel",
        "message": "Hi <%name%>",
        "recipients": recipients,
    }


def test_send_group_sms(client, session):
    client.send_group_sms("Arkesel", "Staff", "Meeting at 3")
    assert session.last["url"] == BASE + "/api/v2/sms/send/contact-group"
    assert session.last["json"] == {
        "sender": "Arkesel", "group_name": "Staff", "message": "Meeting at 3",
    }


def test_sms_details_and_reports(client, session):
    client.get_sms_details("f3be70c1-3545-4677-b607-6b5f32202652")
    assert session.last["url"] == (
        BASE + "/api/v2/sms/f3be70c1-3545-4677-b607-6b5f32202652"
    )
    client.get_message_reports(["a", "b"])
    assert session.last["url"] == BASE + "/api/v2/sms/message-reports"
    assert session.last["json"] == {"msg_ids": ["a", "b"]}


def test_message_reports_limits(client):
    with pytest.raises(ValueError):
        client.get_message_reports([])
    with pytest.raises(ValueError):
        client.get_message_reports([str(i) for i in range(1001)])


def test_contacts(client, session):
    client.create_contact_group("Staff")
    assert session.last["url"] == BASE + "/api/v2/contacts/groups"
    assert session.last["json"] == {"group_name": "Staff"}

    client.add_contacts_to_group(
        "Staff", ["233540000000", {"phone_number": "233200000000"}]
    )
    assert session.last["url"] == BASE + "/api/v2/contacts"
    assert session.last["json"] == {
        "group_name": "Staff",
        "contacts": [
            {"phone_number": "233540000000"},
            {"phone_number": "233200000000"},
        ],
    }


def test_voice_sms_is_multipart_upload(client, session, tmp_path):
    audio = tmp_path / "hello.mp3"
    audio.write_bytes(b"ID3fake")
    client.send_voice_sms(
        audio, ["233540000000"], voice_id="0540000000", retry=False
    )
    call = session.last
    assert call["url"] == BASE + "/api/v2/sms/voice/send"
    assert call["json"] is None
    assert call["files"] == {"voice_file": b"ID3fake"}
    assert call["data"] == {
        "recipients[]": ["233540000000"],
        "voice_id": "0540000000",
        "retry": "false",
    }


def test_otp(client, session):
    client.generate_otp("233540000000", "Arkesel", "Your code is %otp_code%")
    assert session.last["url"] == BASE + "/api/otp/generate"
    assert session.last["json"] == {
        "expiry": 5,
        "length": 6,
        "medium": "sms",
        "message": "Your code is %otp_code%",
        "number": "233540000000",
        "sender_id": "Arkesel",
        "type": "numeric",
    }
    client.verify_otp("233540000000", "123456")
    assert session.last["url"] == BASE + "/api/otp/verify"
    assert session.last["json"] == {"number": "233540000000", "code": "123456"}


def test_otp_message_needs_placeholder(client):
    with pytest.raises(ValueError):
        client.generate_otp("233540000000", "Arkesel", "Your code")


def test_http_error_raises_arkesel_message(client, session, fake_response):
    session.next_response = fake_response(
        402, {"status": "error", "message": "Insufficient balance"}
    )
    with pytest.raises(ArkeselAPIError) as info:
        client.send_sms("Arkesel", "Hello", ["233540000000"])
    assert info.value.status_code == 402
    assert info.value.message == "Insufficient balance"
    assert "Insufficient balance" in str(info.value)


def test_non_json_error_body(client, session, fake_response):
    session.next_response = fake_response(500, None, text="Server Error")
    with pytest.raises(ArkeselAPIError) as info:
        client.get_balance()
    assert info.value.body == "Server Error"


def test_custom_base_url(session):
    client = ArkeselClient(api_key="k", base_url="https://example.test/",
                           session=session)
    client.get_balance()
    assert session.last["url"] == (
        "https://example.test/api/v2/clients/balance-details"
    )
