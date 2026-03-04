from django.core.cache import cache
from django.db import transaction
from django.db.models import Q
from django.utils.dateparse import parse_date
from django.utils.timezone import localdate
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response

from .models import Booking, Hotel, Room
from .serializers import BookingSerializer, HotelSerializer, RoomSerializer


class HotelViewSet(viewsets.ModelViewSet):
    queryset = Hotel.objects.all()
    serializer_class = HotelSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        location = self.request.query_params.get("location")
        if location:
            return self.queryset.filter(location__iexact=location)
        return self.queryset

    def list(self, request, *args, **kwargs):
        query_parts = []
        for key, values in sorted(request.query_params.lists()):
            for value in values:
                query_parts.append(f"{key}={value}")
        query_string = "&".join(query_parts) if query_parts else "all"
        cache_key = f"hotels:list:{query_string}"

        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            data = self.get_paginated_response(serializer.data).data
            cache.set(cache_key, data, 300)
            return Response(data)

        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data
        cache.set(cache_key, data, 300)
        return Response(data)


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        with transaction.atomic():
            room_id = request.data.get("room")
            check_in_raw = request.data.get("check_in")
            check_out_raw = request.data.get("check_out")
            today = localdate()

            errors = {}

            check_in = parse_date(str(check_in_raw)) if check_in_raw else None
            if check_in is None:
                errors["check_in"] = "Invalid date. Use YYYY-MM-DD."

            check_out = parse_date(str(check_out_raw)) if check_out_raw else None
            if check_out is None:
                errors["check_out"] = "Invalid date. Use YYYY-MM-DD."

            if errors:
                return Response(errors, status=status.HTTP_400_BAD_REQUEST)

            if check_out <= check_in:
                return Response(
                    {"error": "check_out must be after check_in"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if check_in < today:
                return Response(
                    {"error": "check_in cannot be in the past"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            is_overlapping = (
                Booking.objects.select_for_update()
                .filter(room_id=room_id)
                .filter(
                    Q(check_in__lt=check_out) & Q(check_out__gt=check_in)
                )
                .exists()
            )
            if is_overlapping:
                return Response(
                    {"error": "Room already booked for selected dates"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            serializer = self.get_serializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {"error": "Invalid booking data", "details": serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
