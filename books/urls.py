from rest_framework.routers import DefaultRouter

from .views import AuthorViewSet, BookCopyViewSet, BookViewSet, CategoryViewSet

router = DefaultRouter()
router.register('books', BookViewSet, basename='book')
router.register('authors', AuthorViewSet, basename='author')
router.register('categories', CategoryViewSet, basename='category')
router.register('book-copies', BookCopyViewSet, basename='bookcopy')

urlpatterns = router.urls