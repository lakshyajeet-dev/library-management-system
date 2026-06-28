from rest_framework.routers import DefaultRouter

from .views import BorrowViewSet, ReservationViewSet

router = DefaultRouter()
router.register('borrows', BorrowViewSet, basename='borrow')
router.register('reservations', ReservationViewSet, basename='reservation')

urlpatterns = router.urls