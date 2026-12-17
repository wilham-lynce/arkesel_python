"""Python client for the Arkesel messaging API (SMS, voice SMS, OTP)."""

__author__ = """Wilham Opoku Danquah"""
__email__ = "wilhamlynce27@gmail.com"
__version__ = "0.2.0"

from .client import ArkeselClient
from .exceptions import APIKeyMissingError, ArkeselAPIError, ArkeselError
from .webhooks import verify_webhook_signature

# 0.1 classes, kept for backward compatibility.
from .arkesel_sms import ArkeselSMS, SmsInfo
from .arkesel_otp import ArkeselOtp
from .arkesel_contacts import Contacts

__all__ = [
    "ArkeselClient",
    "ArkeselError",
    "ArkeselAPIError",
    "APIKeyMissingError",
    "verify_webhook_signature",
    "ArkeselSMS",
    "SmsInfo",
    "ArkeselOtp",
    "Contacts",
]
