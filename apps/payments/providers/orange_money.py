"""
Orange Money payment provider.
Docs: https://developer.orange.com/apis/om-webpay
"""

import logging

import requests
from django.conf import settings

from .base import BasePaymentProvider, PaymentResult

logger = logging.getLogger(__name__)

ORANGE_API_BASE = "https://api.orange.com/orange-money-webpay/dev/v1"


class OrangeMoneyProvider(BasePaymentProvider):
    def __init__(self):
        self.api_key = getattr(settings, "ORANGE_MONEY_API_KEY", "")
        self.api_secret = getattr(settings, "ORANGE_MONEY_API_SECRET", "")
        self.merchant_key = getattr(settings, "ORANGE_MONEY_MERCHANT_KEY", "")
        self._token = None

    def _get_token(self):
        """Get OAuth token from Orange API."""
        response = requests.post(
            "https://api.orange.com/oauth/v3/token",
            data={
                "grant_type": "client_credentials",
            },
            headers={
                "Authorization": f"Basic {self.api_key}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            timeout=30,
        )
        data = response.json()
        return data.get("access_token", "")

    @property
    def _headers(self):
        if not self._token:
            self._token = self._get_token()
        return {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        }

    def initiate_payment(self, *, amount: int, phone: str, reference: str, **kwargs) -> PaymentResult:
        try:
            response = requests.post(
                f"{ORANGE_API_BASE}/webpayment",
                json={
                    "merchant_key": self.merchant_key,
                    "currency": "OUV",  # XOF for Orange
                    "order_id": reference,
                    "amount": amount,
                    "return_url": kwargs.get("success_url", ""),
                    "cancel_url": kwargs.get("error_url", ""),
                    "notif_url": kwargs.get("webhook_url", ""),
                    "lang": "fr",
                },
                headers=self._headers,
                timeout=30,
            )
            data = response.json()

            if response.ok:
                return PaymentResult(
                    success=True,
                    provider_reference=data.get("pay_token", ""),
                    redirect_url=data.get("payment_url", ""),
                    raw_response=data,
                )
            return PaymentResult(
                success=False,
                error_message=data.get("message", "Erreur Orange Money"),
                raw_response=data,
            )
        except requests.RequestException as e:
            logger.error("Orange Money API error: %s", e)
            return PaymentResult(success=False, error_message=str(e))

    def verify_payment(self, *, reference: str) -> PaymentResult:
        try:
            response = requests.get(
                f"{ORANGE_API_BASE}/transactionstatus",
                params={
                    "order_id": reference,
                    "amount": "",
                    "pay_token": reference,
                },
                headers=self._headers,
                timeout=30,
            )
            data = response.json()
            is_complete = data.get("status") == "SUCCESS"
            return PaymentResult(
                success=is_complete,
                provider_reference=data.get("txnid", ""),
                raw_response=data,
            )
        except requests.RequestException as e:
            logger.error("Orange Money verify error: %s", e)
            return PaymentResult(success=False, error_message=str(e))

    def handle_webhook(self, *, payload: dict, headers: dict) -> PaymentResult:
        status = payload.get("status", "")
        if status == "SUCCESS":
            return PaymentResult(
                success=True,
                provider_reference=payload.get("txnid", ""),
                raw_response=payload,
            )
        return PaymentResult(
            success=False,
            error_message=f"Payment status: {status}",
            raw_response=payload,
        )
