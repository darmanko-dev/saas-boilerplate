from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("", views.CreatePaymentView.as_view(), name="create"),
    path("list/", views.PaymentListView.as_view(), name="list"),
    path("<str:reference>/", views.PaymentDetailView.as_view(), name="detail"),
    path("<str:reference>/verify/", views.VerifyPaymentView.as_view(), name="verify"),
    path("webhook/<str:provider>/", views.WebhookView.as_view(), name="webhook"),
]
