from rest_framework import serializers

from .models import Author, Book, BookCopy, Category


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ['id', 'name', 'bio', 'nationality']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class BookCopySerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = BookCopy
        fields = ['id', 'book', 'book_title', 'copy_code', 'status', 'shelf_location', 'acquired_date']
        read_only_fields = ['acquired_date']


class BookSerializer(serializers.ModelSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    author_ids = serializers.PrimaryKeyRelatedField(
        queryset=Author.objects.all(), source='authors', many=True, write_only=True
    )
    categories = CategorySerializer(many=True, read_only=True)
    category_ids = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='categories', many=True, write_only=True, required=False
    )
    copies = BookCopySerializer(many=True, read_only=True)
    total_copies = serializers.IntegerField(read_only=True)
    available_copies_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'isbn', 'authors', 'author_ids', 'categories', 'category_ids',
            'description', 'publisher', 'publication_date', 'pages',
            'copies', 'total_copies', 'available_copies_count', 'created_at',
        ]