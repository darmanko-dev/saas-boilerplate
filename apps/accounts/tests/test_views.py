import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user_data():
    return {
        "email": "new@example.com",
        "first_name": "New",
        "last_name": "User",
        "phone": "+221771234567",
        "password": "StrongPass123!",
        "password_confirm": "StrongPass123!",
    }


@pytest.fixture
def existing_user():
    return User.objects.create_user(
        email="existing@example.com",
        password="ExistingPass123!",
        first_name="Existing",
        last_name="User",
    )


@pytest.mark.django_db
class TestRegister:
    def test_register_success(self, api_client, user_data):
        url = reverse("accounts:register")
        response = api_client.post(url, user_data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(email="new@example.com").exists()

    def test_register_password_mismatch(self, api_client, user_data):
        user_data["password_confirm"] = "DifferentPass123!"
        url = reverse("accounts:register")
        response = api_client.post(url, user_data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLogin:
    def test_login_success(self, api_client, existing_user):
        url = reverse("accounts:login")
        response = api_client.post(
            url,
            {"email": "existing@example.com", "password": "ExistingPass123!"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK

    def test_login_wrong_password(self, api_client, existing_user):
        url = reverse("accounts:login")
        response = api_client.post(
            url,
            {"email": "existing@example.com", "password": "WrongPass!"},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestProfile:
    def test_get_profile_authenticated(self, api_client, existing_user):
        api_client.force_authenticate(user=existing_user)
        url = reverse("accounts:profile")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK

    def test_get_profile_unauthenticated(self, api_client):
        url = reverse("accounts:profile")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
