from rest_framework import serializers

from .models import Payment


class CreatePaymentSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=0)
    provider = serializers.ChoiceField(choices=Payment.Provider.choices)
    phone = serializers.CharField(max_length=20, required=False, default="")
    success_url = serializers.URLField(required=False, default="")
    error_url = serializers.URLField(required=False, default="")

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être supérieur à 0.")
        return value


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = (
            "id",
            "reference",
            "amount",
            "currency",
            "provider",
            "status",
            "phone",
            "paid_at",
            "created_at",
        )
        read_only_fields = fields
