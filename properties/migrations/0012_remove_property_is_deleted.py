from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0011_alter_property_status_max_length_50'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.RemoveField(
                    model_name='property',
                    name='is_deleted',
                ),
            ],
            database_operations=[],
        ),
    ]
