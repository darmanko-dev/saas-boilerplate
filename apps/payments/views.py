import json
import logging

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Payment
from .serializers import CreatePaymentSerializer, PaymentSerializer
from .services import PaymentService

logger = logging.getLogger(__name__)


class CreatePaymentView(generics.CreateAPIView):
    """POST /api/v1/payments/ — initiate a payment."""

    serializer_class = CreatePaymentSerializer
    permission_classes = (IsAuthenticated,)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payment = PaymentService.create_payment(
            user=request.user,
            **serializer.validated_data,
        )
        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class PaymentDetailView(generics.RetrieveAPIView):
    """GET /api/v1/payments/<reference>/ — get payment status."""

    serializer_class = PaymentSerializer
    permission_classes = (IsAuthenticated,)
    lookup_field = "reference"

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)


class PaymentListView(generics.ListAPIView):
    """GET /api/v1/payments/list/ — list user payments."""

    serializer_class = PaymentSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user).select_related("user")


class VerifyPaymentView(APIView):
    """POST /api/v1/payments/<reference>/verify/ — verify with provider."""

    permission_classes = (IsAuthenticated,)

    def post(self, request, reference):
        payment = PaymentService.verify_payment(reference=reference)
        return Response(PaymentSerializer(payment).data)


class WebhookView(APIView):
    """POST /api/v1/payments/webhook/<provider>/ — handle provider callbacks."""

    permission_classes = (AllowAny,)
    authentication_classes = ()

    def post(self, request, provider):
        try:
            payload = request.data if isinstance(request.data, dict) else json.loads(request.body)
        except (json.JSONDecodeError, Exception):
            return Response(status=status.HTTP_400_BAD_REQUEST)

        PaymentService.handle_webhook(
            provider_name=provider,
            payload=payload,
            headers=dict(request.headers),
        )
        return Response({"status": "ok"}, status=status.HTTP_200_OK)
