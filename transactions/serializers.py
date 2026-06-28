from django.utils import timezone
from rest_framework import serializers

from books.models import Book, BookCopy
from .models import Borrow, Reservation


class BorrowSerializer(serializers.ModelSerializer):
    member_username = serializers.CharField(source='member.username', read_only=True)
    book_title = serializers.CharField(source='book_copy.book.title', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Borrow
        fields = [
            'id', 'member', 'member_username', 'book_copy', 'book_title',
            'borrow_date', 'due_date', 'return_date', 'status', 'fine_amount', 'is_overdue',
        ]
        read_only_fields = ['borrow_date', 'return_date', 'status', 'fine_amount']


class CheckoutSerializer(serializers.Serializer):
    """Input for borrowing a book. Pass either a specific book_copy, or a book
    (and we auto-pick the first available copy)."""

    book_copy = serializers.PrimaryKeyRelatedField(queryset=BookCopy.objects.all(), required=False)
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all(), required=False)

    def validate(self, attrs):
        if not attrs.get('book_copy') and not attrs.get('book'):
            raise serializers.ValidationError("Provide either 'book_copy' or 'book'.")

        request = self.context['request']
        member = request.user

        active_count = Borrow.objects.filter(member=member, status=Borrow.Status.ACTIVE).count()
        if active_count >= member.max_books_allowed:
            raise serializers.ValidationError(
                f"You've reached your borrowing limit ({member.max_books_allowed} books)."
            )

        if attrs.get('book_copy'):
            copy = attrs['book_copy']
            if copy.status != BookCopy.Status.AVAILABLE:
                raise serializers.ValidationError("This copy is not available.")
        else:
            book = attrs['book']
            copy = book.copies.filter(status=BookCopy.Status.AVAILABLE).first()
            if not copy:
                raise serializers.ValidationError(
                    "No available copies. Consider placing a reservation instead."
                )
            attrs['book_copy'] = copy

        return attrs

    def create(self, validated_data):
        copy = validated_data['book_copy']
        member = self.context['request'].user

        borrow = Borrow.objects.create(member=member, book_copy=copy)
        copy.status = BookCopy.Status.BORROWED
        copy.save()
        return borrow


class ReturnSerializer(serializers.Serializer):
    """Input for returning a borrowed book."""

    borrow_id = serializers.PrimaryKeyRelatedField(queryset=Borrow.objects.all())

    def validate_borrow_id(self, value):
        if value.status == Borrow.Status.RETURNED:
            raise serializers.ValidationError("This book has already been returned.")
        return value

    def save(self, **kwargs):
        borrow = self.validated_data['borrow_id']
        borrow.mark_returned()

        next_in_line = (
            Reservation.objects.filter(book=borrow.book_copy.book, status=Reservation.Status.WAITING)
            .order_by('queue_position')
            .first()
        )
        if next_in_line:
            next_in_line.status = Reservation.Status.READY
            next_in_line.save()
            copy = borrow.book_copy
            copy.status = BookCopy.Status.RESERVED
            copy.save()

        return borrow


class ReservationSerializer(serializers.ModelSerializer):
    member_username = serializers.CharField(source='member.username', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = Reservation
        fields = ['id', 'member', 'member_username', 'book', 'book_title', 'reserved_at', 'queue_position', 'status']
        read_only_fields = ['queue_position', 'status', 'reserved_at']


class ReserveSerializer(serializers.Serializer):
    """Input for placing a reservation on a book with no available copies."""

    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())

    def validate_book(self, book):
        if book.is_available:
            raise serializers.ValidationError("This book has available copies — borrow it directly instead.")
        request = self.context['request']
        exists = Reservation.objects.filter(
            book=book, member=request.user, status=Reservation.Status.WAITING
        ).exists()
        if exists:
            raise serializers.ValidationError("You already have a reservation for this book.")
        return book

    def create(self, validated_data):
        book = validated_data['book']
        member = self.context['request'].user
        last_position = (
            Reservation.objects.filter(book=book).order_by('-queue_position')
            .values_list('queue_position', flat=True).first() or 0
        )
        return Reservation.objects.create(member=member, book=book, queue_position=last_position + 1)