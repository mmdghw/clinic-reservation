
from rest_framework import serializers

from .models import Doctor, DoctorSchedule


class DoctorSerializer(serializers.ModelSerializer):

    class Meta:
        model = Doctor
        fields = [
            'id',
            'first_name',
            'last_name',
            'specialty',
            'phone',
            'description',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class DoctorScheduleSerializer(serializers.ModelSerializer):

    weekday_name = serializers.CharField(
        source='get_weekday_display',
        read_only=True
    )

    class Meta:
        model = DoctorSchedule
        fields = [
            'id',
            'doctor',
            'weekday',
            'weekday_name',
            'start_time',
            'end_time',
            'capacity',
            'is_active',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):

        if self.instance:
            doctor = attrs.get('doctor', self.instance.doctor)
            weekday = attrs.get('weekday', self.instance.weekday)
            start_time = attrs.get(
                'start_time',
                self.instance.start_time
            )
            end_time = attrs.get(
                'end_time',
                self.instance.end_time
            )
            is_active = attrs.get(
                'is_active',
                self.instance.is_active
            )
            capacity = attrs.get(
                'capacity',
                self.instance.capacity
            )
        else:
            doctor = attrs.get('doctor')
            weekday = attrs.get('weekday')
            start_time = attrs.get('start_time')
            end_time = attrs.get('end_time')
            is_active = attrs.get('is_active', True)
            capacity = attrs.get('capacity', 1)

        if capacity < 1:
            raise serializers.ValidationError(
                'ظرفیت باید حداقل ۱ باشد.'
            )

        if start_time >= end_time:
            raise serializers.ValidationError(
                'ساعت پایان باید بعد از ساعت شروع باشد.'
            )

        if is_active and not doctor.is_active:
            raise serializers.ValidationError(
                'برای پزشک غیرفعال نمی‌توان برنامه کاری فعال تعریف کرد.'
            )

        if is_active:
            overlapping_schedules = DoctorSchedule.objects.filter(
                doctor=doctor,
                weekday=weekday,
                is_active=True,
                start_time__lt=end_time,
                end_time__gt=start_time
            )

            if self.instance:
                overlapping_schedules = (
                    overlapping_schedules.exclude(
                        pk=self.instance.pk
                    )
                )

            if overlapping_schedules.exists():
                raise serializers.ValidationError(
                    'این بازه زمانی با برنامه کاری دیگری هم‌پوشانی دارد.'
                )

        return attrs
