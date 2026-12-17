import json as jsonlib

import pytest


class FakeResponse:
    def __init__(self, status_code=200, body=None, text=None):
        self.status_code = status_code
        self._body = body
        self.text = text if text is not None else jsonlib.dumps(body)

    def json(self):
        if self._body is None:
            raise ValueError("no JSON")
        return self._body


class FakeSession:
    """Records requests instead of sending them."""

    def __init__(self):
        self.calls = []
        self.next_response = FakeResponse(200, {"status": "success"})

    def request(self, method, url, **kwargs):
        files = kwargs.get("files")
        if files:
            # Read uploads now: the client closes files it opened itself.
            kwargs["files"] = {k: v.read() for k, v in files.items()}
        self.calls.append({"method": method, "url": url, **kwargs})
        return self.next_response

    @property
    def last(self):
        return self.calls[-1]


@pytest.fixture
def session():
    return FakeSession()


@pytest.fixture
def client(session):
    from arkesel_python import ArkeselClient

    return ArkeselClient(api_key="test-key", session=session)


@pytest.fixture
def fake_response():
    return FakeResponse
