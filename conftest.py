"""Root conftest for pytest — shared fixtures."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    """DRF API client."""
    return APIClient()


@pytest.fixture
def user(db):
    """Standard test user."""
    return User.objects.create_user(
        email="user@test.com",
        password="TestPass123!",
        first_name="Test",
        last_name="User",
    )


@pytest.fixture
def admin_user(db):
    """Admin test user."""
    return User.objects.create_superuser(
        email="admin@test.com",
        password="AdminPass123!",
    )


@pytest.fixture
def auth_client(api_client, user):
    """Authenticated API client."""
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def admin_client(api_client, admin_user):
    """Admin-authenticated API client."""
    api_client.force_authenticate(user=admin_user)
    return api_client
