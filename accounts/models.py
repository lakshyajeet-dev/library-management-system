from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model. Extends Django's built-in user with a `role` field
    so we can tell apart Admins, Librarians, and ordinary Members,
    and use that role to control what each person is allowed to do.
    """

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        LIBRARIAN = 'LIBRARIAN', 'Librarian'
        MEMBER = 'MEMBER', 'Member'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER,
    )
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    max_books_allowed = models.PositiveIntegerField(default=3)

    def save(self, *args, **kwargs):
        # Anyone created with createsuperuser should automatically be ADMIN,
        # so we don't have to manually fix their role every time.
        if self.is_superuser and self.role != self.Role.ADMIN:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

    @property
    def is_librarian(self):
        return self.role == self.Role.LIBRARIAN

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def is_staff_role(self):
        """True for library staff (admin or librarian) — used for permissions."""
        return self.role in (self.Role.ADMIN, self.Role.LIBRARIAN)

    def __str__(self):
        return f"{self.username} ({self.role})"
