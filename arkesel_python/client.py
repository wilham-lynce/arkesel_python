"""A small client for Arkesel's messaging API (SMS v2, voice SMS, OTP)."""

import os

import requests

from .exceptions import APIKeyMissingError, ArkeselAPIError

DEFAULT_BASE_URL = "https://sms.arkesel.com"
DEFAULT_TIMEOUT = 30
API_KEY_ENV_VAR = "ARKESEL_API_KEY"


def _load_api_key_from_env():
    key = os.getenv(API_KEY_ENV_VAR)
    if key:
        return key
    # python-dotenv is optional: if it is installed, honour a .env file the
    # way version 0.1 did.
    try:
        from dotenv import load_dotenv
    except ImportError:
        return None
    load_dotenv()
    return os.getenv(API_KEY_ENV_VAR)


def _drop_none(payload):
    return {key: value for key, value in payload.items() if value is not None}


class ArkeselClient:
    """Client for the Arkesel messaging API.

    ``api_key`` defaults to the ``ARKESEL_API_KEY`` environment variable.
    Every method returns Arkesel's JSON response as a dict and raises
    :class:`ArkeselAPIError` when Arkesel answers with an HTTP error.
    """

    def __init__(self, api_key=None, base_url=DEFAULT_BASE_URL,
                 timeout=DEFAULT_TIMEOUT, session=None):
        self.api_key = api_key or _load_api_key_from_env()
        if not self.api_key:
            raise APIKeyMissingError(
                "No Arkesel API key. Pass api_key=... or set the "
                f"{API_KEY_ENV_VAR} environment variable. You can create a "
                "key at https://sms.arkesel.com/user/sms-api/info"
            )
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()

    def __repr__(self):
        return f"ArkeselClient(base_url={self.base_url!r})"

    # ------------------------------------------------------------------ http

    def _request(self, method, path, *, json=None, data=None, files=None,
                 raise_errors=True):
        url = path if path.startswith("http") else self.base_url + path
        headers = {"api-key": self.api_key, "Accept": "application/json"}
        response = self.session.request(
            method, url, headers=headers, json=json, data=data, files=files,
            timeout=self.timeout,
        )
        try:
            body = response.json()
        except ValueError:
            body = response.text
        if raise_errors and response.status_code >= 400:
            raise ArkeselAPIError(response.status_code, body)
        return body

    # ------------------------------------------------------------------- SMS

    def send_sms(self, sender, message, recipients, *, scheduled_date=None,
                 callback_url=None, sandbox=None, use_case=None):
        """Send one message to one or more numbers.

        ``scheduled_date`` uses Arkesel's format, e.g. "2026-12-24 10:30 AM".
        ``callback_url`` gets delivery reports. ``sandbox=True`` sends a free
        test message that is never delivered. ``use_case`` ("promotional" or
        "transactional") is only needed for Nigerian numbers.
        """
        payload = _drop_none({
            "sender": sender,
            "message": message,
            "recipients": list(recipients),
            "scheduled_date": scheduled_date,
            "callback_url": callback_url,
            "sandbox": sandbox,
            "use_case": use_case,
        })
        return self._request("POST", "/api/v2/sms/send", json=payload)

    def send_template_sms(self, sender, message, recipients, *,
                          scheduled_date=None, callback_url=None,
                          use_case=None):
        """Send a personalised message to each number.

        ``message`` holds placeholders like ``<%name%>`` and ``recipients``
        maps each number to its values, e.g.
        ``{"233540000000": {"name": "Ama"}}``.
        """
        payload = _drop_none({
            "sender": sender,
            "message": message,
            "recipients": dict(recipients),
            "scheduled_date": scheduled_date,
            "callback_url": callback_url,
            "use_case": use_case,
        })
        return self._request("POST", "/api/v2/sms/template/send",
                             json=payload)

    def send_group_sms(self, sender, group_name, message):
        """Send a message to every contact in a contact group."""
        payload = {"sender": sender, "group_name": group_name,
                   "message": message}
        return self._request("POST", "/api/v2/sms/send/contact-group",
                             json=payload)

    def get_balance(self):
        """Return the SMS and main balance of the account."""
        return self._request("GET", "/api/v2/clients/balance-details")

    def get_sms_details(self, sms_id):
        """Return delivery status and details for one sent SMS (its UUID)."""
        return self._request("GET", f"/api/v2/sms/{sms_id}")

    def get_message_reports(self, msg_ids):
        """Return details for up to 1000 sent SMS at once."""
        msg_ids = list(msg_ids)
        if not 1 <= len(msg_ids) <= 1000:
            raise ValueError("msg_ids must hold between 1 and 1000 SMS IDs")
        return self._request("POST", "/api/v2/sms/message-reports",
                             json={"msg_ids": msg_ids})

    # -------------------------------------------------------------- contacts

    def create_contact_group(self, group_name):
        """Create a contact group."""
        return self._request("POST", "/api/v2/contacts/groups",
                             json={"group_name": group_name})

    def add_contacts_to_group(self, group_name, contacts):
        """Add contacts to a group.

        ``contacts`` is a list of dicts, e.g. ``[{"phone_number": "233..."}]``.
        Plain phone number strings are accepted too.
        """
        contacts = [
            {"phone_number": c} if isinstance(c, str) else c
            for c in contacts
        ]
        return self._request("POST", "/api/v2/contacts",
                             json={"group_name": group_name,
                                   "contacts": contacts})

    # ----------------------------------------------------------------- voice

    def send_voice_sms(self, voice_file, recipients, *, voice_id=None,
                       retry=None, callback_url=None):
        """Send a recorded voice message (e.g. an MP3) to one or more numbers.

        ``voice_file`` is a path or an open binary file. Arkesel expects a
        multipart upload here, not JSON.
        """
        data = _drop_none({
            "recipients[]": list(recipients),
            "voice_id": voice_id,
            "retry": None if retry is None else str(bool(retry)).lower(),
            "callback_url": callback_url,
        })
        if isinstance(voice_file, (str, os.PathLike)):
            with open(voice_file, "rb") as handle:
                return self._request(
                    "POST", "/api/v2/sms/voice/send", data=data,
                    files={"voice_file": handle},
                )
        return self._request("POST", "/api/v2/sms/voice/send", data=data,
                             files={"voice_file": voice_file})

    # ------------------------------------------------------------------- OTP

    def generate_otp(self, number, sender_id, message, *, expiry=5,
                     length=6, medium="sms", type="numeric"):
        """Send a one-time password.

        ``message`` must contain ``%otp_code%`` (and may contain
        ``%expiry%``). ``expiry`` is in minutes (1 to 10), ``length`` 6 to
        15, ``medium`` "sms" or "voice", ``type`` "numeric" or
        "alphanumeric".
        """
        if "%otp_code%" not in message:
            raise ValueError("message must contain %otp_code%")
        payload = {
            "expiry": expiry,
            "length": length,
            "medium": medium,
            "message": message,
            "number": number,
            "sender_id": sender_id,
            "type": type,
        }
        return self._request("POST", "/api/otp/generate", json=payload)

    def verify_otp(self, number, code):
        """Check a code the user typed against the OTP sent to ``number``."""
        return self._request("POST", "/api/otp/verify",
                             json={"number": number, "code": code})
