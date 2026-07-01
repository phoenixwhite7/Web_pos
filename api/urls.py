from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, ProductViewSet, TableViewSet, OrderViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)
router.register("tables", TableViewSet)
router.register("orders", OrderViewSet)

urlpatterns = router.urls
