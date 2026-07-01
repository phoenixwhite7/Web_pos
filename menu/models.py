from django.db import models


class Category(models.Model):
    """Ürün kategorisi (Ana Yemek, İçecek, Tatlı vb.)"""
    name = models.CharField("Kategori Adı", max_length=100)
    order = models.PositiveIntegerField("Sıra", default=0)

    class Meta:
        verbose_name = "Kategori"
        verbose_name_plural = "Kategoriler"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    """Satılabilir ürün"""
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="products",
        verbose_name="Kategori"
    )
    name = models.CharField("Ürün Adı", max_length=150)
    price = models.DecimalField("Fiyat", max_digits=10, decimal_places=2)
    is_active = models.BooleanField("Satışta", default=True)
    stock_tracked = models.BooleanField("Stok Takip Edilsin", default=False)
    stock_quantity = models.PositiveIntegerField("Stok Adedi", default=0)
    image = models.ImageField("Görsel", upload_to="products/", blank=True, null=True)

    class Meta:
        verbose_name = "Ürün"
        verbose_name_plural = "Ürünler"
        ordering = ["category__order", "name"]

    def __str__(self):
        return f"{self.name} ({self.price} TL)"

    @property
    def in_stock(self):
        if not self.stock_tracked:
            return True
        return self.stock_quantity > 0
