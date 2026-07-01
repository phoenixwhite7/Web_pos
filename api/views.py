from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction

from menu.models import Category, Product
from orders.models import Table, Order, OrderItem, Payment
from .serializers import (
    CategorySerializer, ProductSerializer, TableSerializer,
    OrderSerializer, OrderItemSerializer, PaymentSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.prefetch_related("products").all()
    serializer_class = CategorySerializer


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer


class TableViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Table.objects.all()
    serializer_class = TableSerializer


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.prefetch_related("items__product").all()
    serializer_class = OrderSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        table = self.request.query_params.get("table")
        status_param = self.request.query_params.get("status")
        if table:
            qs = qs.filter(table_id=table)
        if status_param:
            qs = qs.filter(status=status_param)
        return qs

    def perform_create(self, serializer):

        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(cashier=user, status=Order.Status.OPEN)

    @action(detail=True, methods=["post"])
    def add_item(self, request, pk=None):
        """Siparişe ürün ekle. Body: {product: id, quantity: int, note: str}"""
        order = self.get_object()
        product_id = request.data.get("product")
        quantity = int(request.data.get("quantity", 1))
        note = request.data.get("note", "")

        try:
            product = Product.objects.get(pk=product_id, is_active=True)
        except Product.DoesNotExist:
            return Response({"detail": "Ürün bulunamadı."}, status=status.HTTP_404_NOT_FOUND)

        if product.stock_tracked and product.stock_quantity < quantity:
            return Response({"detail": "Yetersiz stok."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            item, created = OrderItem.objects.get_or_create(
                order=order, product=product, note=note,
                defaults={"quantity": quantity, "unit_price": product.price},
            )
            if not created:
                item.quantity += quantity
                item.save()

            if product.stock_tracked:
                product.stock_quantity -= quantity
                product.save()

        order = self.get_queryset().get(pk=order.pk)  # prefetch cache'i temizle
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["post"])
    def remove_item(self, request, pk=None):
        """Siparişten kalem sil. Body: {item_id: id}"""
        order = self.get_object()
        item_id = request.data.get("item_id")
        try:
            item = order.items.get(pk=item_id)
        except OrderItem.DoesNotExist:
            return Response({"detail": "Kalem bulunamadı."}, status=status.HTTP_404_NOT_FOUND)
        item.delete()
        order = self.get_queryset().get(pk=order.pk)
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["post"])
    def pay(self, request, pk=None):
        """Siparişi öde ve kapat. Body: {method: CASH|CARD|ONLINE, amount: decimal (opsiyonel)}"""
        order = self.get_object()
        if order.status != Order.Status.OPEN:
            return Response({"detail": "Bu sipariş zaten kapalı."}, status=status.HTTP_400_BAD_REQUEST)

        method = request.data.get("method", Payment.Method.CASH)
        amount = request.data.get("amount") or order.total

        with transaction.atomic():
            Payment.objects.create(order=order, amount=Decimal(amount), method=method)
            order.status = Order.Status.PAID
            from django.utils import timezone
            order.closed_at = timezone.now()
            order.save()

        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        order.status = Order.Status.CANCELLED
        order.save()
        return Response(OrderSerializer(order).data)
