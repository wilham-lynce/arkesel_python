"""Plumbing shared by the 0.1-style classes kept for compatibility."""

from .client import ArkeselClient


class _LegacyBase:
    """0.1 methods returned Arkesel's JSON even on an HTTP error; keep that."""

    def __init__(self, api_key=None, client=None):
        self._client = client or ArkeselClient(api_key=api_key)

    def _post(self, path, payload):
        return self._client._request("POST", path, json=payload,
                                     raise_errors=False)

    def _get(self, path):
        return self._client._request("GET", path, raise_errors=False)
