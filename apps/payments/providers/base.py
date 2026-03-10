"""
Abstract base for payment providers.
Each provider (Wave, Orange Money, etc.) implements this interface.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PaymentResult:
    success: bool
    provider_reference: str = ""
    redirect_url: str = ""
    error_message: str = ""
    raw_response: dict = None

    def __post_init__(self):
        if self.raw_response is None:
            self.raw_response = {}


class BasePaymentProvider(ABC):
    """Interface for all payment providers."""

    @abstractmethod
    def initiate_payment(self, *, amount: int, phone: str, reference: str, **kwargs) -> PaymentResult:
        """Initiate a payment. Returns PaymentResult."""
        ...

    @abstractmethod
    def verify_payment(self, *, reference: str) -> PaymentResult:
        """Verify payment status. Returns PaymentResult."""
        ...

    @abstractmethod
    def handle_webhook(self, *, payload: dict, headers: dict) -> PaymentResult:
        """Process webhook callback from provider."""
        ...

    def refund(self, *, reference: str, amount: int = None) -> PaymentResult:
        """Refund a payment (optional, not all providers support it)."""
        return PaymentResult(success=False, error_message="Remboursement non supporté par ce provider.")
