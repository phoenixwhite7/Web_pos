from django.db import models
from django.conf import settings
from menu.models import Product


class Table(models.Model):
    """Restoran masası"""
    name = models.CharField("Masa Adı", max_length=50)  # örn: "Masa 5", "Bahçe 2"

    class Meta:
        verbose_name = "Masa"
        verbose_name_plural = "Masalar"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def has_open_order(self):
        return self.orders.filter(status=Order.Status.OPEN).exists()


class Order(models.Model):
    """Bir masa/müşteri için açılan sipariş"""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Açık"
        PAID = "PAID", "Ödendi"
        CANCELLED = "CANCELLED", "İptal"

    table = models.ForeignKey(
        Table, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="orders", verbose_name="Masa"
    )
    cashier = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="orders", verbose_name="Kasiyer"
    )
    status = models.CharField(
        "Durum", max_length=10, choices=Status.choices, default=Status.OPEN
    )
    created_at = models.DateTimeField("Oluşturulma", auto_now_add=True)
    closed_at = models.DateTimeField("Kapanış", null=True, blank=True)
    note = models.CharField("Not", max_length=255, blank=True)

    class Meta:
        verbose_name = "Sipariş"
        verbose_name_plural = "Siparişler"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Sipariş #{self.pk} - {self.table or 'Masasız'}"

    @property
    def total(self):
        return sum(item.subtotal for item in self.items.all())


class OrderItem(models.Model):
    """Sipariş içindeki her bir ürün satırı"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField("Adet", default=1)
    unit_price = models.DecimalField("Birim Fiyat", max_digits=10, decimal_places=2)
    note = models.CharField("Not", max_length=255, blank=True)  # "acısız", "buzsuz" vb.

    class Meta:
        verbose_name = "Sipariş Kalemi"
        verbose_name_plural = "Sipariş Kalemleri"

    def __str__(self):
        return f"{self.quantity}x {self.product.name}"

    @property
    def subtotal(self):
        return self.quantity * self.unit_price


class Payment(models.Model):
    """Bir sipariş için yapılan ödeme kaydı"""

    class Method(models.TextChoices):
        CASH = "CASH", "Nakit"
        CARD = "CARD", "Kart"
        ONLINE = "ONLINE", "Online"

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    amount = models.DecimalField("Tutar", max_digits=10, decimal_places=2)
    method = models.CharField("Yöntem", max_length=10, choices=Method.choices)
    paid_at = models.DateTimeField("Ödeme Zamanı", auto_now_add=True)

    class Meta:
        verbose_name = "Ödeme"
        verbose_name_plural = "Ödemeler"

    def __str__(self):
        return f"Ödeme #{self.pk} - {self.get_method_display()} - {self.amount} TL"
