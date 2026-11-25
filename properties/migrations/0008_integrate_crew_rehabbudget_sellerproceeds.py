from django.db import migrations, models


def sync_portfolio_columns(apps, schema_editor):
    connection = schema_editor.connection
    with connection.cursor() as cursor:
        if connection.vendor == 'mysql':
            # Defensive check: columns Crew, RehabBudget, SellerProceeds already exist in MilesWeb MySQL.
            # Only add if missing so we never execute duplicate ADD COLUMN statements.
            columns_to_check = [
                ('Crew', 'VARCHAR(255) NULL'),
                ('RehabBudget', 'DECIMAL(15,2) NULL'),
                ('SellerProceeds', 'DECIMAL(15,2) NULL'),
            ]
            for col_name, col_def in columns_to_check:
                cursor.execute("""
                    SELECT COUNT(1) FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = DATABASE()
                      AND TABLE_NAME = 'REAL_ESTATE_PORTFOLIO'
                      AND COLUMN_NAME = %s;
                """, [col_name])
                if cursor.fetchone()[0] == 0:
                    cursor.execute(f"ALTER TABLE `REAL_ESTATE_PORTFOLIO` ADD COLUMN `{col_name}` {col_def};")
        elif connection.vendor == 'sqlite':
            cursor.execute("PRAGMA table_info(REAL_ESTATE_PORTFOLIO);")
            existing_cols = [c[1] for c in cursor.fetchall()]
            if 'Crew' not in existing_cols:
                cursor.execute("ALTER TABLE REAL_ESTATE_PORTFOLIO ADD COLUMN Crew VARCHAR(255);")
            if 'RehabBudget' not in existing_cols:
                cursor.execute("ALTER TABLE REAL_ESTATE_PORTFOLIO ADD COLUMN RehabBudget DECIMAL(15,2);")
            if 'SellerProceeds' not in existing_cols:
                cursor.execute("ALTER TABLE REAL_ESTATE_PORTFOLIO ADD COLUMN SellerProceeds DECIMAL(15,2);")


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0007_sync_foreignkey_db_column_property_sno'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(sync_portfolio_columns, reverse_code=migrations.RunPython.noop),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='property',
                    name='Crew',
                    field=models.CharField(blank=True, db_column='Crew', max_length=255, null=True, verbose_name='Crew'),
                ),
                migrations.AddField(
                    model_name='property',
                    name='RehabBudget',
                    field=models.DecimalField(blank=True, db_column='RehabBudget', decimal_places=2, max_digits=15, null=True, verbose_name='Rehab Budget'),
                ),
                migrations.AddField(
                    model_name='property',
                    name='SellerProceeds',
                    field=models.DecimalField(blank=True, db_column='SellerProceeds', decimal_places=2, max_digits=15, null=True, verbose_name='Seller Proceeds'),
                ),
            ],
        ),
    ]
