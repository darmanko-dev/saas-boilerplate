import uuid
import logging

from django.db import transaction
from django.utils import timezone

from apps.common.exceptions import BusinessLogicError
from apps.common.services import BaseService

from .models import Payment
from .providers import get_provider

logger = logging.getLogger(__name__)


class PaymentService(BaseService):
    model = Payment

    @classmethod
    def create_payment(cls, *, user, amount, provider, phone="", metadata=None, **kwargs):
        """Create a payment and initiate it with the provider."""
        if amount <= 0:
            raise BusinessLogicError("Le montant doit être supérieur à 0.")

        reference = f"PAY-{uuid.uuid4().hex[:12].upper()}"

        with transaction.atomic():
            payment = Payment.objects.create(
                user=user,
                amount=amount,
                provider=provider,
                phone=phone,
                reference=reference,
                metadata=metadata or {},
                created_by=user,
            )

            # COD doesn't need provider API call
            if provider == Payment.Provider.COD:
                return payment

            # Initiate payment with provider
            payment_provider = get_provider(provider)
            result = payment_provider.initiate_payment(
                amount=int(amount),
                phone=phone,
                reference=reference,
                **kwargs,
            )

            if result.success:
                payment.provider_reference = result.provider_reference
                payment.status = Payment.Status.PROCESSING
                payment.metadata["redirect_url"] = result.redirect_url
                payment.save(update_fields=["provider_reference", "status", "metadata"])
            else:
                payment.status = Payment.Status.FAILED
                payment.failure_reason = result.error_message
                payment.save(update_fields=["status", "failure_reason"])
                raise BusinessLogicError(f"Échec du paiement: {result.error_message}")

            return payment

    @classmethod
    def verify_payment(cls, *, reference):
        """Verify payment status with provider."""
        payment = Payment.objects.filter(reference=reference).first()
        if not payment:
            raise BusinessLogicError("Paiement introuvable.")

        if payment.is_paid:
            return payment

        provider = get_provider(payment.provider)
        result = provider.verify_payment(reference=payment.provider_reference or reference)

        if result.success:
            cls._mark_as_paid(payment)
        return payment

    @classmethod
    def handle_webhook(cls, *, provider_name, payload, headers):
        """Process incoming webhook from payment provider."""
        provider = get_provider(provider_name)
        result = provider.handle_webhook(payload=payload, headers=headers)

        if not result.success:
            logger.warning("Webhook failed for %s: %s", provider_name, result.error_message)
            return None

        # Find payment by provider reference
        payment = Payment.objects.filter(
            provider_reference=result.provider_reference
        ).first()

        if payment and not payment.is_paid:
            cls._mark_as_paid(payment)

        return payment

    @classmethod
    def _mark_as_paid(cls, payment):
        payment.status = Payment.Status.COMPLETED
        payment.paid_at = timezone.now()
        payment.save(update_fields=["status", "paid_at", "updated_at"])
        logger.info("Payment %s marked as paid", payment.reference)
