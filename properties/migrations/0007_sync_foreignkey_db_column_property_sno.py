from django.db import migrations, models
import django.db.models.deletion


def sync_child_table_fk_columns(apps, schema_editor):
    connection = schema_editor.connection
    if connection.vendor == 'mysql':
        # On MySQL, the tables cbs_property_documents, cbs_property_updates,
        # cbs_property_expenses, and cbs_property_assignments already use
        # column `property_sno`. No SQL alteration is needed.
        pass
    elif connection.vendor == 'sqlite':
        # On SQLite test database, migration 0004 created PropertyID instead of property_sno.
        # Align SQLite test tables with the real MySQL column name `property_sno`.
        with connection.cursor() as cursor:
            for table in ['cbs_property_documents', 'cbs_property_updates', 'cbs_property_expenses', 'cbs_property_assignments']:
                cursor.execute(f"PRAGMA table_info({table});")
                cols = [c[1] for c in cursor.fetchall()]
                if 'PropertyID' in cols and 'property_sno' not in cols:
                    cursor.execute(f"ALTER TABLE {table} RENAME COLUMN PropertyID TO property_sno;")


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0006_sync_property_model_and_is_deleted'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(sync_child_table_fk_columns, reverse_code=migrations.RunPython.noop),
            ],
            state_operations=[
                migrations.AlterField(
                    model_name='propertydocument',
                    name='property',
                    field=models.ForeignKey(
                        db_column='property_sno',
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='documents',
                        to='properties.property',
                        verbose_name='Property'
                    ),
                ),
                migrations.AlterField(
                    model_name='propertyupdate',
                    name='property',
                    field=models.ForeignKey(
                        db_column='property_sno',
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='updates',
                        to='properties.property',
                        verbose_name='Property'
                    ),
                ),
                migrations.AlterField(
                    model_name='propertyexpense',
                    name='property',
                    field=models.ForeignKey(
                        db_column='property_sno',
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='expenses',
                        to='properties.property',
                        verbose_name='Property'
                    ),
                ),
                migrations.AlterField(
                    model_name='propertyassignment',
                    name='property',
                    field=models.ForeignKey(
                        db_column='property_sno',
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='assignments',
                        to='properties.property',
                        verbose_name='Property'
                    ),
                ),
            ]
        )
    ]
