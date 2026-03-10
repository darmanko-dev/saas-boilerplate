from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("reference", "user", "amount", "provider", "status", "paid_at", "created_at")
    list_filter = ("status", "provider")
    search_fields = ("reference", "provider_reference", "user__email")
    readonly_fields = ("id", "reference", "provider_reference", "created_at", "updated_at")
    date_hierarchy = "created_at"
