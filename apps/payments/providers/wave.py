"""
Wave payment provider.
Docs: https://docs.wave.com
"""

import hashlib
import hmac
import logging

import requests
from django.conf import settings

from .base import BasePaymentProvider, PaymentResult

logger = logging.getLogger(__name__)

WAVE_API_BASE = "https://api.wave.com/v1"


class WaveProvider(BasePaymentProvider):
    def __init__(self):
        self.api_key = getattr(settings, "WAVE_API_KEY", "")
        self.api_secret = getattr(settings, "WAVE_API_SECRET", "")
        self.webhook_secret = getattr(settings, "WAVE_WEBHOOK_SECRET", "")

    @property
    def _headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def initiate_payment(self, *, amount: int, phone: str, reference: str, **kwargs) -> PaymentResult:
        try:
            response = requests.post(
                f"{WAVE_API_BASE}/checkout/sessions",
                json={
                    "amount": str(amount),
                    "currency": "XOF",
                    "client_reference": reference,
                    "success_url": kwargs.get("success_url", ""),
                    "error_url": kwargs.get("error_url", ""),
                },
                headers=self._headers,
                timeout=30,
            )
            data = response.json()

            if response.ok:
                return PaymentResult(
                    success=True,
                    provider_reference=data.get("id", ""),
                    redirect_url=data.get("wave_launch_url", ""),
                    raw_response=data,
                )
            return PaymentResult(
                success=False,
                error_message=data.get("message", "Erreur Wave"),
                raw_response=data,
            )
        except requests.RequestException as e:
            logger.error("Wave API error: %s", e)
            return PaymentResult(success=False, error_message=str(e))

    def verify_payment(self, *, reference: str) -> PaymentResult:
        try:
            response = requests.get(
                f"{WAVE_API_BASE}/checkout/sessions/{reference}",
                headers=self._headers,
                timeout=30,
            )
            data = response.json()
            is_complete = data.get("payment_status") == "succeeded"
            return PaymentResult(
                success=is_complete,
                provider_reference=data.get("id", ""),
                raw_response=data,
            )
        except requests.RequestException as e:
            logger.error("Wave verify error: %s", e)
            return PaymentResult(success=False, error_message=str(e))

    def handle_webhook(self, *, payload: dict, headers: dict) -> PaymentResult:
        # Verify webhook signature
        signature = headers.get("wave-signature", "")
        if self.webhook_secret and not self._verify_signature(payload, signature):
            return PaymentResult(success=False, error_message="Invalid signature")

        event_type = payload.get("type", "")
        data = payload.get("data", {})

        if event_type == "checkout.session.completed":
            return PaymentResult(
                success=True,
                provider_reference=data.get("id", ""),
                raw_response=payload,
            )
        return PaymentResult(success=False, error_message=f"Unhandled event: {event_type}")

    def _verify_signature(self, payload: dict, signature: str) -> bool:
        import json

        computed = hmac.new(
            self.webhook_secret.encode(),
            json.dumps(payload, separators=(",", ":")).encode(),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(computed, signature)
