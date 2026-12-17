"""0.1-style SMS classes, kept so existing code keeps working.

New code should use :class:`arkesel_python.ArkeselClient`.
"""

from ._legacy import _LegacyBase


class ArkeselSMS(_LegacyBase):

    def sendSms(self, sender, message, recipients):
        return self._post("/api/v2/sms/send", {
            "sender": sender, "message": message,
            "recipients": list(recipients),
        })

    def scheduledSms(self, sender, message, recipients, scheduled_date):
        return self._post("/api/v2/sms/send", {
            "sender": sender, "message": message,
            "recipients": list(recipients), "scheduled_date": scheduled_date,
        })

    def webhookSms(self, sender, message, recipients, callback_url):
        return self._post("/api/v2/sms/send", {
            "sender": sender, "message": message,
            "recipients": list(recipients), "callback_url": callback_url,
        })

    def sandBox(self, sender, message, recipients, sandbox):
        return self._post("/api/v2/sms/send", {
            "sender": sender, "message": message,
            "recipients": list(recipients), "sandbox": sandbox,
        })

    def voice_sms(self, voice_file, recipients):
        # 0.1 posted the file path as JSON, which Arkesel never accepted.
        # Arkesel wants a multipart upload, which the client sends.
        return self._client.send_voice_sms(voice_file, recipients)

    def send_group_sms(self, sender, group_name, message):
        return self._post("/api/v2/sms/send/contact-group", {
            "sender": sender, "group_name": group_name, "message": message,
        })


class SmsInfo(_LegacyBase):

    def smsBalance(self):
        return self._get("/api/v2/clients/balance-details")

    def smsDetails(self, sms_id_or_url):
        """Accepts the SMS UUID or, as in 0.1, the full details URL."""
        if "/" not in str(sms_id_or_url):
            sms_id_or_url = f"/api/v2/sms/{sms_id_or_url}"
        return self._get(sms_id_or_url)
