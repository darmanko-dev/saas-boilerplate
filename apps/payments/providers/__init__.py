from .base import BasePaymentProvider
from .free_money import FreeMoneyProvider
from .orange_money import OrangeMoneyProvider
from .wave import WaveProvider

PROVIDERS = {
    "wave": WaveProvider,
    "orange_money": OrangeMoneyProvider,
    "free_money": FreeMoneyProvider,
}


def get_provider(provider_name: str) -> BasePaymentProvider:
    """Factory — get payment provider by name."""
    provider_class = PROVIDERS.get(provider_name)
    if not provider_class:
        raise ValueError(f"Provider inconnu: {provider_name}")
    return provider_class()
