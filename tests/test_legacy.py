"""The 0.1 classes and method names must keep working."""

import pytest

from arkesel_python import ArkeselOtp, ArkeselSMS, Contacts, SmsInfo

BASE = "https://sms.arkesel.com"


@pytest.fixture
def legacy(client):
    return {
        "sms": ArkeselSMS(client=client),
        "info": SmsInfo(client=client),
        "otp": ArkeselOtp(client=client),
        "contacts": Contacts(client=client),
    }


def test_send_sms(legacy, session):
    assert legacy["sms"].sendSms("Trial", "Hi", ["233540000000"]) == {
        "status": "success"
    }
    assert session.last["url"] == BASE + "/api/v2/sms/send"


def test_scheduled_webhook_and_sandbox(legacy, session):
    legacy["sms"].scheduledSms("T", "Hi", ["2335"], "2026-12-24 10:30 AM")
    assert session.last["json"]["scheduled_date"] == "2026-12-24 10:30 AM"
    legacy["sms"].webhookSms("T", "Hi", ["2335"], "https://example.com/h")
    assert session.last["json"]["callback_url"] == "https://example.com/h"
    legacy["sms"].sandBox("T", "Hi", ["2335"], True)
    assert session.last["json"]["sandbox"] is True


def test_group_sms(legacy, session):
    legacy["sms"].send_group_sms("T", "Staff", "Hi")
    assert session.last["url"] == BASE + "/api/v2/sms/send/contact-group"


def test_errors_are_returned_not_raised(legacy, session, fake_response):
    session.next_response = fake_response(
        401, {"status": "error", "message": "Authentication failed"}
    )
    body = legacy["sms"].sendSms("T", "Hi", ["2335"])
    assert body["message"] == "Authentication failed"


def test_sms_info(legacy, session):
    legacy["info"].smsBalance()
    assert session.last["url"] == BASE + "/api/v2/clients/balance-details"
    legacy["info"].smsDetails("abc-123")
    assert session.last["url"] == BASE + "/api/v2/sms/abc-123"
    legacy["info"].smsDetails(BASE + "/api/v2/sms/abc-456")
    assert session.last["url"] == BASE + "/api/v2/sms/abc-456"


def test_otp(legacy, session):
    legacy["otp"].sendOtp(5, 6, "sms", "Code %otp_code%", "2335", "T",
                          "numeric")
    assert session.last["url"] == BASE + "/api/otp/generate"
    legacy["otp"].verifyOtp("123456", "2335")
    assert session.last["json"] == {"number": "2335", "code": "123456"}


def test_contacts(legacy, session):
    legacy["contacts"].create_contact_group("Staff")
    assert session.last["json"] == {"group_name": "Staff"}
    legacy["contacts"].add_contact_to_group(
        "Staff", [{"phone_number": "2335"}]
    )
    assert session.last["url"] == BASE + "/api/v2/contacts"
