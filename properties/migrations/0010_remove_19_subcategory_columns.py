from django.db import migrations


SUBCATEGORY_COLUMNS = [
    ('ready_for_rehab_decision_pending', 'Ready for Rehab_Decision Pending'),
    ('ready_for_rehab_seller_occupied', 'Ready for Rehab_Seller Occupied'),
    ('ready_for_rehab_touch_ups_ready', 'Ready for Rehab_Touch-Ups Ready'),
    ('ready_for_rehab_asis_ready', 'Ready for Rehab_ASIS Ready'),
    ('ready_for_rehab_full_rehab_ready', 'Ready for Rehab_Full Rehab Ready'),
    ('rehab_full_rehab', 'Rehab_Full Rehab'),
    ('rehab_touch_ups', 'Rehab_Touch-Ups'),
    ('rehab_asis', 'Rehab_ASIS'),
    ('active_full_rehab', 'Active_Full Rehab'),
    ('active_touch_ups', 'Active_Touch-Ups'),
    ('active_move_in_ready_coming_soon', 'Active_Move-In Ready Coming Soon'),
    ('active_asis', 'Active_ASIS'),
    ('active_as_is_coming_soon', 'Active_AS-IS Coming Soon'),
    ('sold_rehab', 'Sold_Rehab'),
    ('sold_touch_ups', 'Sold_Touch-Ups'),
    ('sold_asis', 'Sold_ASIS'),
    ('sale_pending_rehab', 'Sale Pending_Rehab'),
    ('sale_pending_touch_ups', 'Sale Pending_Touch-Ups'),
    ('sale_pending_asis', 'Sale Pending_ASIS'),
]


def drop_subcategory_columns(apps, schema_editor):
    connection = schema_editor.connection
    with connection.cursor() as cursor:
        if connection.vendor == 'mysql':
            for _, db_col in SUBCATEGORY_COLUMNS:
                cursor.execute("""
                    SELECT COUNT(1) FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = DATABASE()
                      AND TABLE_NAME = 'REAL_ESTATE_PORTFOLIO'
                      AND COLUMN_NAME = %s;
                """, [db_col])
                if cursor.fetchone()[0] > 0:
                    cursor.execute(f"ALTER TABLE `REAL_ESTATE_PORTFOLIO` DROP COLUMN `{db_col}`;")
        elif connection.vendor == 'sqlite':
            cursor.execute("PRAGMA table_info(REAL_ESTATE_PORTFOLIO);")
            existing_cols = {c[1] for c in cursor.fetchall()}
            for _, db_col in SUBCATEGORY_COLUMNS:
                if db_col in existing_cols:
                    cursor.execute(f'ALTER TABLE REAL_ESTATE_PORTFOLIO DROP COLUMN "{db_col}";')


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0009_integrate_19_subcategory_columns'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(drop_subcategory_columns, reverse_code=migrations.RunPython.noop),
            ],
            state_operations=[
                migrations.RemoveField(
                    model_name='property',
                    name=field_name,
                )
                for field_name, _ in SUBCATEGORY_COLUMNS
            ],
        ),
    ]
