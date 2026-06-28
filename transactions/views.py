from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Borrow, Reservation
from .serializers import (
    BorrowSerializer,
    CheckoutSerializer,
    ReservationSerializer,
    ReserveSerializer,
    ReturnSerializer,
)


class IsOwnerOrStaff(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff_role:
            return True
        return obj.member == request.user


class BorrowViewSet(viewsets.ModelViewSet):
    serializer_class = BorrowSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrStaff]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff_role:
            return Borrow.objects.all()
        return Borrow.objects.filter(member=user)

    @action(detail=False, methods=['post'])
    def checkout(self, request):
        serializer = CheckoutSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        borrow = serializer.save()
        return Response(BorrowSerializer(borrow).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path='return')
    def return_book(self, request):
        serializer = ReturnSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        borrow = serializer.save()
        return Response(BorrowSerializer(borrow).data)

    @action(detail=False, methods=['get'])
    def my_borrows(self, request):
        qs = Borrow.objects.filter(member=request.user)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrStaff]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff_role:
            return Reservation.objects.all()
        return Reservation.objects.filter(member=user)

    @action(detail=False, methods=['post'])
    def reserve(self, request):
        serializer = ReserveSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        reservation = serializer.save()
        return Response(ReservationSerializer(reservation).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def my_reservations(self, request):
        qs = Reservation.objects.filter(member=request.user)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)