from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('doctors', '0002_doctorschedule'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='doctorschedule',
            name='unique_doctor_weekday',
        ),
    ]
    