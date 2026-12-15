
from datetime import datetime, timedelta

from django.db import transaction
from django.utils import timezone

from drf_spectacular.utils import extend_schema

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Appointment
from .serializers import (
    AppointmentSerializer,
    AppointmentStatusSerializer,
    AvailableSlotsResponseSerializer,
)

from accounts.permissions import IsAdminUser
from doctors.models import Doctor, DoctorSchedule

from notifications.services import send_appointment_email


class AppointmentCreateView(generics.CreateAPIView):

    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):

        doctor_id = request.data.get('doctor')

        try:
            doctor_id = int(doctor_id)
        except (TypeError, ValueError):
            doctor_id = None

        with transaction.atomic():

            if doctor_id is not None:
                Doctor.objects.select_for_update().filter(
                    pk=doctor_id
                ).first()

            return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):

        start_time = serializer.validated_data['start_time']

        end_time = (
            datetime.combine(datetime.min.date(), start_time)
            + timedelta(hours=1)
        ).time()

        appointment = serializer.save(
            user=self.request.user,
            end_time=end_time
        )

        email_message = (
            f'سلام {appointment.user.username} عزیز\n\n'
            f'نوبت شما با موفقیت ثبت شد.\n'
            f'پزشک: {appointment.doctor}\n'
            f'تاریخ: {appointment.date}\n'
            f'ساعت: {appointment.start_time}\n'
            f'وضعیت: در انتظار تأیید\n\n'
            f'برای پیگیری نوبت به سامانه مراجعه کنید.'
        )

        transaction.on_commit(
            lambda: send_appointment_email(
                appointment,
                'ثبت نوبت در سامانه کلینیک',
                email_message
            )
        )


class MyAppointmentsView(generics.ListAPIView):

    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Appointment.objects.filter(
            user=self.request.user
        ).select_related(
            'doctor',
            'user'
        ).order_by('-date', '-start_time')


class AppointmentCancelView(generics.UpdateAPIView):

    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Appointment.objects.filter(
            user=self.request.user,
            status__in=[
                Appointment.Status.PENDING,
                Appointment.Status.CONFIRMED,
            ]
        )

    def update(self, request, *args, **kwargs):

        with transaction.atomic():

            appointment = self.get_object()

            Doctor.objects.select_for_update().get(
                pk=appointment.doctor_id
            )

            locked_appointment = Appointment.objects.select_for_update().filter(
                pk=appointment.pk,
                user=request.user,
                status__in=[
                    Appointment.Status.PENDING,
                    Appointment.Status.CONFIRMED,
                ]
            ).first()

            if not locked_appointment:

                return Response(
                    {
                        'detail': (
                            'این نوبت قبلاً لغو شده یا قابل لغو نیست.'
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            locked_appointment.status = Appointment.Status.CANCELLED

            locked_appointment.save(
                update_fields=['status']
            )

            email_message = (
                f'سلام {locked_appointment.user.username} عزیز\n\n'
                f'نوبت شما لغو شد.\n'
                f'پزشک: {locked_appointment.doctor}\n'
                f'تاریخ: {locked_appointment.date}\n'
                f'ساعت: {locked_appointment.start_time}'
            )

            transaction.on_commit(
                lambda: send_appointment_email(
                    locked_appointment,
                    'لغو نوبت در سامانه کلینیک',
                    email_message
                )
            )

            return Response(
                self.get_serializer(locked_appointment).data
            )


class AdminAppointmentsView(generics.ListAPIView):

    queryset = Appointment.objects.select_related(
        'doctor',
        'user'
    ).all().order_by('-date', '-start_time')

    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]


class AdminAppointmentStatusView(generics.UpdateAPIView):

    queryset = Appointment.objects.select_related(
        'doctor',
        'user'
    ).all()

    serializer_class = AppointmentStatusSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def update(self, request, *args, **kwargs):

        with transaction.atomic():

            appointment = self.get_object()

            Doctor.objects.select_for_update().get(
                pk=appointment.doctor_id
            )

            locked_appointment = Appointment.objects.select_for_update().get(
                pk=appointment.pk
            )

            serializer = self.get_serializer(
                locked_appointment,
                data=request.data,
                partial=kwargs.pop('partial', False)
            )

            serializer.is_valid(raise_exception=True)

            self.perform_update(serializer)

            return Response(serializer.data)

    def perform_update(self, serializer):

        appointment = serializer.save()

        status_messages = {
            Appointment.Status.CONFIRMED: (
                'تأیید نوبت',
                'نوبت شما توسط مدیر سامانه تأیید شد.'
            ),
            Appointment.Status.CANCELLED: (
                'لغو نوبت',
                'نوبت شما توسط مدیر سامانه لغو شد.'
            ),
            Appointment.Status.COMPLETED: (
                'اتمام نوبت',
                'وضعیت نوبت شما به انجام‌شده تغییر کرد.'
            ),
        }

        email_data = status_messages.get(appointment.status)

        if email_data:

            subject, message = email_data

            email_message = (
                f'سلام {appointment.user.username} عزیز\n\n'
                f'{message}\n'
                f'پزشک: {appointment.doctor}\n'
                f'تاریخ: {appointment.date}\n'
                f'ساعت: {appointment.start_time}'
            )

            transaction.on_commit(
                lambda: send_appointment_email(
                    appointment,
                    subject,
                    email_message
                )
            )


class AvailableSlotsView(APIView):

    permission_classes = [AllowAny]

    @extend_schema(
        responses=AvailableSlotsResponseSerializer,
        summary='دریافت ساعت‌های خالی پزشک',
        description=(
            'ساعت‌های قابل رزرو پزشک را با ظرفیت باقی‌مانده نمایش می‌دهد.'
        )
    )
    def get(self, request):

        doctor_id = request.query_params.get('doctor')
        appointment_date = request.query_params.get('date')

        if not doctor_id or not appointment_date:

            return Response(
                {'error': 'پزشک و تاریخ الزامی هستند.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            doctor_id = int(doctor_id)

            if doctor_id <= 0:
                raise ValueError

        except (TypeError, ValueError):

            return Response(
                {'error': 'شناسه پزشک نامعتبر است.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            doctor = Doctor.objects.get(
                id=doctor_id,
                is_active=True
            )

        except Doctor.DoesNotExist:

            return Response(
                {'error': 'پزشک موردنظر پیدا نشد.'},
                status=status.HTTP_404_NOT_FOUND
            )

        try:

            appointment_date = datetime.strptime(
                appointment_date,
                '%Y-%m-%d'
            ).date()

        except ValueError:

            return Response(
                {'error': 'فرمت تاریخ نامعتبر است.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        today = timezone.localdate()

        if appointment_date < today:

            return Response({
                'available_slots': []
            })

        current_time = timezone.localtime().time().replace(
            tzinfo=None
        )

        schedules = DoctorSchedule.objects.filter(
            doctor=doctor,
            weekday=appointment_date.weekday(),
            is_active=True
        ).order_by('start_time')

        available_slots = []

        for schedule in schedules:

            slot_start = datetime.combine(
                appointment_date,
                schedule.start_time
            )

            schedule_end = datetime.combine(
                appointment_date,
                schedule.end_time
            )

            while slot_start + timedelta(hours=1) <= schedule_end:

                slot_end = slot_start + timedelta(hours=1)

                if appointment_date == today:

                    if slot_start.time() <= current_time:
                        slot_start = slot_end
                        continue

                booked_count = Appointment.objects.filter(
                    doctor=doctor,
                    date=appointment_date,
                    status__in=[
                        Appointment.Status.PENDING,
                        Appointment.Status.CONFIRMED,
                    ],
                    start_time__lt=slot_end.time(),
                    end_time__gt=slot_start.time()
                ).count()

                remaining_capacity = (
                    schedule.capacity - booked_count
                )

                if remaining_capacity > 0:

                    available_slots.append({
                        'start_time': slot_start.strftime('%H:%M'),
                        'end_time': slot_end.strftime('%H:%M'),
                        'capacity': schedule.capacity,
                        'booked_count': booked_count,
                        'remaining_capacity': remaining_capacity,
                    })

                slot_start = slot_end

        return Response({
            'available_slots': available_slots
        })
