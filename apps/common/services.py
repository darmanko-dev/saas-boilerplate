"""
Base service class — business logic goes here, not in views or serializers.

Usage:
    class OrderService(BaseService):
        model = Order

        @classmethod
        def create_order(cls, *, user, items, **kwargs):
            with transaction.atomic():
                order = cls.model.objects.create(user=user, **kwargs)
                # ... business logic
                return order
"""

from django.db import transaction


class BaseService:
    """Base class for service layer."""

    model = None

    @classmethod
    def get_by_id(cls, pk):
        return cls.model.objects.filter(pk=pk).first()

    @classmethod
    def get_all(cls, **filters):
        return cls.model.objects.filter(**filters).select_related()

    @classmethod
    def create(cls, *, created_by=None, **kwargs):
        with transaction.atomic():
            instance = cls.model.objects.create(created_by=created_by, **kwargs)
            return instance

    @classmethod
    def update(cls, *, instance, updated_by=None, **kwargs):
        with transaction.atomic():
            for field, value in kwargs.items():
                setattr(instance, field, value)
            if updated_by:
                instance.updated_by = updated_by
            instance.save()
            return instance

    @classmethod
    def delete(cls, *, instance):
        instance.delete()
