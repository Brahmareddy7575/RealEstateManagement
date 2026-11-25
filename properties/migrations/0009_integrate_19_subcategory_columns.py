from django.db import migrations, models


SUBCATEGORY_COLUMNS = [
    ('ready_for_rehab_decision_pending', 'Ready for Rehab_Decision Pending', 'Ready for Rehab - Decision Pending'),
    ('ready_for_rehab_seller_occupied', 'Ready for Rehab_Seller Occupied', 'Ready for Rehab - Seller Occupied'),
    ('ready_for_rehab_touch_ups_ready', 'Ready for Rehab_Touch-Ups Ready', 'Ready for Rehab - Touch-Ups Ready'),
    ('ready_for_rehab_asis_ready', 'Ready for Rehab_ASIS Ready', 'Ready for Rehab - ASIS Ready'),
    ('ready_for_rehab_full_rehab_ready', 'Ready for Rehab_Full Rehab Ready', 'Ready for Rehab - Full Rehab Ready'),
    ('rehab_full_rehab', 'Rehab_Full Rehab', 'Rehab - Full Rehab'),
    ('rehab_touch_ups', 'Rehab_Touch-Ups', 'Rehab - Touch-Ups'),
    ('rehab_asis', 'Rehab_ASIS', 'Rehab - ASIS'),
    ('active_full_rehab', 'Active_Full Rehab', 'Active - Full Rehab'),
    ('active_touch_ups', 'Active_Touch-Ups', 'Active - Touch-Ups'),
    ('active_move_in_ready_coming_soon', 'Active_Move-In Ready Coming Soon', 'Active - Move-In Ready Coming Soon'),
    ('active_asis', 'Active_ASIS', 'Active - ASIS'),
    ('active_as_is_coming_soon', 'Active_AS-IS Coming Soon', 'Active - AS-IS Coming Soon'),
    ('sold_rehab', 'Sold_Rehab', 'Sold - Rehab'),
    ('sold_touch_ups', 'Sold_Touch-Ups', 'Sold - Touch-Ups'),
    ('sold_asis', 'Sold_ASIS', 'Sold - ASIS'),
    ('sale_pending_rehab', 'Sale Pending_Rehab', 'Sale Pending - Rehab'),
    ('sale_pending_touch_ups', 'Sale Pending_Touch-Ups', 'Sale Pending - Touch-Ups'),
    ('sale_pending_asis', 'Sale Pending_ASIS', 'Sale Pending - ASIS'),
]


def sync_subcategory_columns(apps, schema_editor):
    connection = schema_editor.connection
    with connection.cursor() as cursor:
        if connection.vendor == 'mysql':
            # All 19 subcategory columns already exist in MilesWeb MySQL REAL_ESTATE_PORTFOLIO.
            # Do NOT execute ADD COLUMN unless missing.
            for _, db_col, _ in SUBCATEGORY_COLUMNS:
                cursor.execute("""
                    SELECT COUNT(1) FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = DATABASE()
                      AND TABLE_NAME = 'REAL_ESTATE_PORTFOLIO'
                      AND COLUMN_NAME = %s;
                """, [db_col])
                if cursor.fetchone()[0] == 0:
                    cursor.execute(f"ALTER TABLE `REAL_ESTATE_PORTFOLIO` ADD COLUMN `{db_col}` VARCHAR(100) NULL;")
        elif connection.vendor == 'sqlite':
            cursor.execute("PRAGMA table_info(REAL_ESTATE_PORTFOLIO);")
            existing_cols = {c[1] for c in cursor.fetchall()}
            for _, db_col, _ in SUBCATEGORY_COLUMNS:
                if db_col not in existing_cols:
                    cursor.execute(f'ALTER TABLE REAL_ESTATE_PORTFOLIO ADD COLUMN "{db_col}" VARCHAR(100);')


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0008_integrate_crew_rehabbudget_sellerproceeds'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(sync_subcategory_columns, reverse_code=migrations.RunPython.noop),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='property',
                    name=field_name,
                    field=models.CharField(
                        blank=True,
                        db_column=db_col,
                        max_length=100,
                        null=True,
                        verbose_name=verbose_name,
                    ),
                )
                for field_name, db_col, verbose_name in SUBCATEGORY_COLUMNS
            ],
        ),
    ]
