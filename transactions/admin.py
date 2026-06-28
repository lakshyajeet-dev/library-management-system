from django.contrib import admin

from .models import Borrow, Reservation


@admin.register(Borrow)
class BorrowAdmin(admin.ModelAdmin):
    list_display = ['member', 'book_copy', 'status', 'borrow_date', 'due_date', 'fine_amount']
    list_filter = ['status']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['member', 'book', 'queue_position', 'status', 'reserved_at']
    list_filter = ['status']