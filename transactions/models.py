from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

LOAN_PERIOD_DAYS = 14
FINE_PER_DAY = Decimal('5.00')


class Borrow(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        RETURNED = 'RETURNED', 'Returned'

    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='borrows')
    book_copy = models.ForeignKey('books.BookCopy', on_delete=models.CASCADE, related_name='borrow_records')
    borrow_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    return_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    fine_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    class Meta:
        ordering = ['-borrow_date']

    def save(self, *args, **kwargs):
        if not self.due_date:
            self.due_date = timezone.now() + timedelta(days=LOAN_PERIOD_DAYS)
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        if self.status == self.Status.RETURNED:
            return False
        return timezone.now() > self.due_date

    def calculate_fine(self):
        reference = self.return_date or timezone.now()
        if reference <= self.due_date:
            return Decimal('0.00')
        overdue_days = (reference - self.due_date).days
        return overdue_days * FINE_PER_DAY

    def mark_returned(self):
        self.return_date = timezone.now()
        self.fine_amount = self.calculate_fine()
        self.status = self.Status.RETURNED
        self.save()
        self.book_copy.status = self.book_copy.Status.AVAILABLE
        self.book_copy.save()

    def __str__(self):
        return f"{self.member} -> {self.book_copy} [{self.status}]"


class Reservation(models.Model):
    class Status(models.TextChoices):
        WAITING = 'WAITING', 'Waiting'
        READY = 'READY', 'Ready for pickup'
        CANCELLED = 'CANCELLED', 'Cancelled'

    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reservations')
    book = models.ForeignKey('books.Book', on_delete=models.CASCADE, related_name='reservations')
    reserved_at = models.DateTimeField(auto_now_add=True)
    queue_position = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.WAITING)

    def __str__(self):
        return f"{self.member} waiting for {self.book} (#{self.queue_position})"
