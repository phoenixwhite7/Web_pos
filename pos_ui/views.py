from django.shortcuts import render, get_object_or_404
from orders.models import Table, Order


def cashier_screen(request):
    """Ana kasa ekranı - masa seçimi, ürünler, sepet burada JS ile yönetilir."""
    tables = Table.objects.all()
    return render(request, "pos_ui/cashier.html", {"tables": tables})


def order_receipt(request, order_id):
    """Yazdırılabilir fiş görünümü - ödenmiş/açık her siparişte kullanılabilir."""
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product").select_related("table", "payment"),
        pk=order_id,
    )
    return render(request, "pos_ui/receipt.html", {"order": order})
