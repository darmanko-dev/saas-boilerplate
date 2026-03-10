"""
Free Money payment provider (Tigo/Free Senegal).
Placeholder — adapt endpoints to actual API docs.
"""

import logging

import requests
from django.conf import settings

from .base import BasePaymentProvider, PaymentResult

logger = logging.getLogger(__name__)


class FreeMoneyProvider(BasePaymentProvider):
    def __init__(self):
        self.api_key = getattr(settings, "FREE_MONEY_API_KEY", "")
        self.api_secret = getattr(settings, "FREE_MONEY_API_SECRET", "")

    def initiate_payment(self, *, amount: int, phone: str, reference: str, **kwargs) -> PaymentResult:
        # TODO: Implement with actual Free Money API
        logger.warning("Free Money provider not fully implemented")
        return PaymentResult(
            success=False,
            error_message="Free Money integration en cours de développement.",
        )

    def verify_payment(self, *, reference: str) -> PaymentResult:
        # TODO: Implement
        return PaymentResult(success=False, error_message="Not implemented")

    def handle_webhook(self, *, payload: dict, headers: dict) -> PaymentResult:
        # TODO: Implement
        return PaymentResult(success=False, error_message="Not implemented")
