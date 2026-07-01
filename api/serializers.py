from rest_framework import serializers
from menu.models import Category, Product
from orders.models import Table, Order, OrderItem, Payment


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "price", "category", "is_active", "in_stock"]


class CategorySerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "order", "products"]


class TableSerializer(serializers.ModelSerializer):
    has_open_order = serializers.BooleanField(read_only=True)

    class Meta:
        model = Table
        fields = ["id", "name", "has_open_order"]


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_name", "quantity", "unit_price", "note", "subtotal"]
        read_only_fields = ["unit_price"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    table_name = serializers.CharField(source="table.name", read_only=True, default=None)

    class Meta:
        model = Order
        fields = ["id", "table", "table_name", "status", "cashier", "note", "created_at", "items", "total"]
        read_only_fields = ["cashier", "created_at"]


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "order", "amount", "method", "paid_at"]
        read_only_fields = ["paid_at"]
