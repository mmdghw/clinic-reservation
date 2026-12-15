
from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from drf_spectacular.utils import extend_schema

from .models import User
from .permissions import IsAdminUser
from .serializers import (
    RegisterSerializer,
    ProfileSerializer,
    PatientListSerializer,
    PatientDetailSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class ProfileView(generics.GenericAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses=ProfileSerializer,
        summary='دریافت پروفایل کاربر',
        description='اطلاعات حساب کاربر واردشده را برمی‌گرداند.'
    )
    def get(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)


class PatientListView(generics.ListAPIView):
    serializer_class = PatientListSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get_queryset(self):
        queryset = User.objects.filter(
            role=User.Role.USER
        ).order_by('-date_joined')

        search = self.request.query_params.get('search', '').strip()

        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(username__icontains=search)
                | Q(phone__icontains=search)
            )

        return queryset


class PatientDetailView(generics.RetrieveAPIView):
    lookup_url_kwarg = 'patient_id'
    serializer_class = PatientDetailSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get_queryset(self):
        return User.objects.filter(
            role=User.Role.USER
        ).prefetch_related('appointments__doctor')


class PatientActivationView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    @extend_schema(
        summary='فعال یا غیرفعال‌سازی حساب بیمار',
        description='با ارسال is_active وضعیت حساب بیمار تغییر می‌کند.'
    )
    def patch(self, request, patient_id):
        patient = get_object_or_404(
            User,
            id=patient_id,
            role=User.Role.USER
        )

        is_active = request.data.get('is_active')

        if not isinstance(is_active, bool):
            return Response(
                {'error': 'مقدار is_active باید true یا false باشد.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        patient.is_active = is_active
        patient.save(update_fields=['is_active'])

        return Response({
            'message': 'وضعیت حساب بیمار با موفقیت تغییر کرد.',
            'is_active': patient.is_active
        })
