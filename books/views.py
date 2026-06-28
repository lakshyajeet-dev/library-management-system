from rest_framework import viewsets, permissions

from .models import Author, Book, BookCopy, Category
from .serializers import AuthorSerializer, BookCopySerializer, BookSerializer, CategorySerializer


class IsLibrarianOrAdminOrReadOnly(permissions.BasePermission):
    """Anyone logged in can view. Only librarians/admins can create, edit, delete."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.is_staff_role


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsLibrarianOrAdminOrReadOnly]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsLibrarianOrAdminOrReadOnly]


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsLibrarianOrAdminOrReadOnly]
    search_fields = ['title', 'isbn', 'description']
    filterset_fields = ['categories', 'authors']


class BookCopyViewSet(viewsets.ModelViewSet):
    queryset = BookCopy.objects.all()
    serializer_class = BookCopySerializer
    permission_classes = [IsLibrarianOrAdminOrReadOnly]
    filterset_fields = ['book', 'status']
