from django.contrib.auth import get_user_model
from django.db import transaction

from apps.common.exceptions import BusinessLogicError
from apps.common.services import BaseService

User = get_user_model()


class AccountService(BaseService):
    model = User

    @classmethod
    def register(cls, *, email, password, **kwargs):
        if User.objects.filter(email=email).exists():
            raise BusinessLogicError("Un compte avec cet email existe déjà.")

        with transaction.atomic():
            user = User.objects.create_user(email=email, password=password, **kwargs)
            # TODO: Send verification email via Celery
            return user

    @classmethod
    def change_password(cls, *, user, old_password, new_password):
        if not user.check_password(old_password):
            raise BusinessLogicError("Mot de passe actuel incorrect.")
        user.set_password(new_password)
        user.save(update_fields=["password"])
        return user

    @classmethod
    def verify_email(cls, *, user):
        user.is_verified = True
        user.save(update_fields=["is_verified"])
        return user
