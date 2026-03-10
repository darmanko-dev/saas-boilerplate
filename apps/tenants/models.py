from django.db import models
from django_tenants.models import DomainMixin, TenantMixin


class Tenant(TenantMixin):
    """
    Each tenant = one client/organization with its own schema.
    """

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=100, unique=True)
    owner_email = models.EmailField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Plan & billing
    plan = models.CharField(
        max_length=20,
        choices=[
            ("free", "Free"),
            ("starter", "Starter"),
            ("pro", "Pro"),
            ("enterprise", "Enterprise"),
        ],
        default="free",
    )
    trial_ends_at = models.DateTimeField(null=True, blank=True)

    auto_create_schema = True

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Domain(DomainMixin):
    """Domain associated with a tenant."""

    class Meta:
        ordering = ["-id"]
