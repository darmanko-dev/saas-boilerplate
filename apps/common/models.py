import uuid

from django.conf import settings
from django.db import models


class BaseQuerySet(models.QuerySet):
    """QuerySet that excludes soft-deleted objects by default."""

    def delete(self):
        """Soft delete all objects in the queryset."""
        return self.update(is_deleted=True)

    def hard_delete(self):
        """Permanently delete objects."""
        return super().delete()

    def alive(self):
        """Return only non-deleted objects."""
        return self.filter(is_deleted=False)

    def dead(self):
        """Return only soft-deleted objects."""
        return self.filter(is_deleted=True)


class BaseManager(models.Manager):
    """Manager that returns only non-deleted objects."""

    def get_queryset(self):
        return BaseQuerySet(self.model, using=self._db).alive()

    def all_with_deleted(self):
        return BaseQuerySet(self.model, using=self._db)

    def deleted(self):
        return BaseQuerySet(self.model, using=self._db).dead()


class BaseModel(models.Model):
    """
    Abstract base model for all project models.
    - UUID primary key
    - Soft delete (is_deleted + deleted_at)
    - Timestamps (created_at, updated_at)
    - Audit fields (created_by, updated_by)
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_updated",
    )

    objects = BaseManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True
        ordering = ["-created_at"]

    def delete(self, using=None, keep_parents=False):
        """Soft delete."""
        from django.utils import timezone

        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])

    def hard_delete(self, using=None, keep_parents=False):
        """Permanently delete."""
        super().delete(using=using, keep_parents=keep_parents)

    def restore(self):
        """Restore a soft-deleted object."""
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])
