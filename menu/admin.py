from django.contrib import admin
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order")
    list_editable = ("order",)
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_active", "stock_tracked", "stock_quantity")
    list_editable = ("price", "is_active", "stock_quantity")
    list_filter = ("category", "is_active", "stock_tracked")
    search_fields = ("name",)
