
from django.db import transaction

from rest_framework import generics, viewsets
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import Doctor, DoctorSchedule
from .serializers import DoctorSerializer, DoctorScheduleSerializer
from accounts.permissions import IsAdminUser


class DoctorListView(generics.ListAPIView):
    queryset = Doctor.objects.filter(is_active=True)
    serializer_class = DoctorSerializer
    permission_classes = [AllowAny]


class DoctorAdminViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all().order_by('id')
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def destroy(self, request, *args, **kwargs):
        with transaction.atomic():
            doctor = self.get_object()
            doctor = Doctor.objects.select_for_update().get(pk=doctor.pk)

            if doctor.appointments.exists():
                return Response(
                    {'detail': 'این پزشک دارای نوبت ثبت‌شده است و قابل حذف نیست.'},
                    status=400
                )

            doctor.delete()

        return Response(status=204)


class DoctorScheduleListView(generics.ListAPIView):
    serializer_class = DoctorScheduleSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        doctor_id = self.kwargs['doctor_id']

        return DoctorSchedule.objects.filter(
            doctor_id=doctor_id,
            is_active=True,
            doctor__is_active=True
        ).select_related('doctor').order_by('weekday', 'start_time')


class DoctorScheduleAdminViewSet(viewsets.ModelViewSet):
    queryset = DoctorSchedule.objects.select_related(
        'doctor'
    ).all().order_by('doctor', 'weekday', 'start_time')

    serializer_class = DoctorScheduleSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
