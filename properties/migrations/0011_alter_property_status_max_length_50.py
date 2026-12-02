from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0010_remove_19_subcategory_columns'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                # MySQL Status column is already VARCHAR(50); no database alteration needed.
            ],
            state_operations=[
                migrations.AlterField(
                    model_name='property',
                    name='status',
                    field=models.CharField(
                        blank=True,
                        db_column='Status',
                        max_length=50,
                        null=True,
                        verbose_name='Status',
                    ),
                ),
            ],
        ),
    ]
