from django.urls import path
from . import views

urlpatterns = [
    path("", views.cashier_screen, name="cashier"),
    path("receipt/<int:order_id>/", views.order_receipt, name="order_receipt"),
]
