# Web POS - Kasa Sistemi (Django MVP)

Restoran/kafe için tarayıcı üzerinden çalışan, donanım gerektirmeyen basit bir kasa (POS) sistemi.

## Kurulum

```bash
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser   # admin panel için kullanıcı oluştur
python manage.py runserver
```

Sonra tarayıcıda:
- **Kasa ekranı:** http://127.0.0.1:8000/
- **Yönetim paneli (ürün/kategori/masa ekleme):** http://127.0.0.1:8000/admin/

## İlk kurulumda yapman gerekenler

1. `/admin/` panelinden giriş yap
2. **Kategoriler** ekle (Ana Yemekler, İçecekler vb.)
3. Her kategoriye **Ürünler** ekle (isim + fiyat)
4. **Masalar** ekle (Masa 1, Masa 2 ...)
5. `/` adresine dön → kasa ekranı otomatik dolacak

## Proje Yapısı

```
posproject/     -> Django ayarları, ana url routing
menu/           -> Kategori, Ürün modelleri + admin
orders/         -> Masa, Sipariş, SiparişKalemi, Ödeme modelleri + admin
api/            -> REST API (Django REST Framework) - kasa ekranının kullandığı uçlar
pos_ui/         -> Kasa ekranı (tek sayfa, HTML+JS, /api'ye istek atar)
```

## API Uç Noktaları

- `GET  /api/categories/`         -> kategoriler + ürünleri
- `GET  /api/products/`
- `GET  /api/tables/`             -> masalar (açık sipariş durumu ile)
- `POST /api/orders/`             -> yeni sipariş aç  {table: id}
- `POST /api/orders/{id}/add_item/`     {product: id, quantity: n}
- `POST /api/orders/{id}/remove_item/`  {item_id: id}
- `POST /api/orders/{id}/pay/`          {method: "CASH"|"CARD"|"ONLINE"}
- `POST /api/orders/{id}/cancel/`

## Sonraki Adımlar (öneriler)

- Kasiyer girişi zorunlu hale getirilebilir (şu an `cashier` boş kalabiliyor)
- Günlük satış raporu ekranı (Order + Payment üzerinden toplam)
- Stok azaldığında admin panelde uyarı
- Fiş çıktısı: tarayıcıdan `window.print()` ile CSS `@media print` kullanarak fiş formatlı yazdırma eklenebilir
- Online ödeme entegrasyonu (iyzico/Stripe) `payments` akışına eklenebilir
