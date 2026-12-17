"""0.1-style OTP class, kept so existing code keeps working.

New code should use :class:`arkesel_python.ArkeselClient`.
"""

from ._legacy import _LegacyBase


class ArkeselOtp(_LegacyBase):

    def sendOtp(self, expiry, length, medium, message, number, sender_id,
                type):
        return self._post("/api/otp/generate", {
            "expiry": expiry, "length": length, "medium": medium,
            "message": message, "number": number, "sender_id": sender_id,
            "type": type,
        })

    def verifyOtp(self, code, number):
        return self._post("/api/otp/verify", {"number": number, "code": code})
