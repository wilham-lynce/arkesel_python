"""Exceptions raised by arkesel_python."""


class ArkeselError(Exception):
    """Base class for every error this library raises."""


class APIKeyMissingError(ArkeselError):
    """No API key was passed and ``ARKESEL_API_KEY`` is not set."""


class ArkeselAPIError(ArkeselError):
    """Arkesel answered with an HTTP error (401, 402, 403, 422, 500...).

    ``status_code`` is the HTTP status, ``body`` is the decoded JSON body
    when there is one (otherwise the raw text), and ``message`` is
    Arkesel's own error message when the body carries one.
    """

    def __init__(self, status_code, body=None):
        self.status_code = status_code
        self.body = body
        self.message = None
        if isinstance(body, dict):
            self.message = body.get("message")
        detail = self.message or (body if isinstance(body, str) else "")
        super().__init__(
            f"Arkesel API returned HTTP {status_code}"
            + (f": {detail}" if detail else "")
        )
