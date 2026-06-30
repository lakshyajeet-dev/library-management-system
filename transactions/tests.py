from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

from accounts.models import User
from books.models import Author, Book, BookCopy
from transactions.models import Borrow, Reservation


class BorrowingFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.member1 = User.objects.create_user(
            username='testmember1', password='TestPass123!', role=User.Role.MEMBER
        )
        self.member2 = User.objects.create_user(
            username='testmember2', password='TestPass123!', role=User.Role.MEMBER
        )

        self.author = Author.objects.create(name='Test Author')
        self.book = Book.objects.create(title='Test Book', isbn='1111111111111')
        self.book.authors.add(self.author)
        self.copy = BookCopy.objects.create(book=self.book)

    def login(self, user):
        self.client.force_authenticate(user=user)

    def test_member_can_checkout_available_book(self):
        self.login(self.member1)
        response = self.client.post('/api/v1/borrows/checkout/', {'book': self.book.id})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.copy.refresh_from_db()
        self.assertEqual(self.copy.status, BookCopy.Status.BORROWED)

    def test_second_member_cannot_checkout_unavailable_book(self):
        self.login(self.member1)
        self.client.post('/api/v1/borrows/checkout/', {'book': self.book.id})

        self.login(self.member2)
        response = self.client.post('/api/v1/borrows/checkout/', {'book': self.book.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_member_can_reserve_unavailable_book(self):
        self.login(self.member1)
        self.client.post('/api/v1/borrows/checkout/', {'book': self.book.id})

        self.login(self.member2)
        response = self.client.post('/api/v1/reservations/reserve/', {'book': self.book.id})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'WAITING')

    def test_reservation_promotes_on_return(self):
        self.login(self.member1)
        checkout_response = self.client.post('/api/v1/borrows/checkout/', {'book': self.book.id})
        borrow_id = checkout_response.data['id']

        self.login(self.member2)
        self.client.post('/api/v1/reservations/reserve/', {'book': self.book.id})

        self.login(self.member1)
        return_response = self.client.post('/api/v1/borrows/return/', {'borrow_id': borrow_id})
        self.assertEqual(return_response.status_code, status.HTTP_200_OK)

        reservation = Reservation.objects.get(member=self.member2, book=self.book)
        self.assertEqual(reservation.status, Reservation.Status.READY)

    def test_borrowing_limit_enforced(self):
        self.member1.max_books_allowed = 1
        self.member1.save()

        second_copy_book = Book.objects.create(title='Another Book', isbn='2222222222222')
        BookCopy.objects.create(book=second_copy_book)

        self.login(self.member1)
        self.client.post('/api/v1/borrows/checkout/', {'book': self.book.id})

        response = self.client.post('/api/v1/borrows/checkout/', {'book': second_copy_book.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_member_cannot_view_others_borrows(self):
        self.login(self.member1)
        self.client.post('/api/v1/borrows/checkout/', {'book': self.book.id})

        self.login(self.member2)
        response = self.client.get('/api/v1/borrows/')
        self.assertEqual(len(response.data['results']) if 'results' in response.data else len(response.data), 0)