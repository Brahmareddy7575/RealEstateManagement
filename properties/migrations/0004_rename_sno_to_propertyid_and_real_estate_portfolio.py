from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def apply_schema_changes(apps, schema_editor):
    connection = schema_editor.connection
    if connection.vendor == 'mysql':
        with connection.cursor() as cursor:
            cursor.execute("SHOW TABLES LIKE 'cbs_properties';")
            cbs_exists = cursor.fetchone()
            cursor.execute("SHOW TABLES LIKE 'REAL_ESTATE_PORTFOLIO';")
            portfolio_exists = cursor.fetchone()

            if cbs_exists and not portfolio_exists:
                for child_table in ['cbs_property_documents', 'cbs_property_updates', 'cbs_property_expenses', 'cbs_property_assignments']:
                    cursor.execute(f"""
                        SELECT CONSTRAINT_NAME 
                        FROM information_schema.KEY_COLUMN_USAGE 
                        WHERE TABLE_NAME = '{child_table}' AND REFERENCED_TABLE_NAME = 'cbs_properties'
                    """)
                    for fk in cursor.fetchall():
                        cursor.execute(f"ALTER TABLE `{child_table}` DROP FOREIGN KEY `{fk[0]}`;")

                cursor.execute("RENAME TABLE `cbs_properties` TO `REAL_ESTATE_PORTFOLIO`;")

                cursor.execute("""
                    ALTER TABLE `REAL_ESTATE_PORTFOLIO`
                      CHANGE COLUMN `sno` `PropertyID` INT NOT NULL AUTO_INCREMENT,
                      CHANGE COLUMN `llc_name` `LLCName` VARCHAR(100) NULL,
                      CHANGE COLUMN `property_address` `PropertyAddress` VARCHAR(255) NULL,
                      CHANGE COLUMN `buy_date` `BuyDate` DATETIME NULL,
                      CHANGE COLUMN `buy_title` `BuyTitle` VARCHAR(50) NULL,
                      CHANGE COLUMN `sell_title` `SellTitle` VARCHAR(50) NULL,
                      CHANGE COLUMN `seller` `Seller` VARCHAR(50) NULL,
                      CHANGE COLUMN `lender` `Lender` VARCHAR(50) NULL,
                      CHANGE COLUMN `status` `Status` VARCHAR(50) NULL,
                      CHANGE COLUMN `price` `BuyPrice` DECIMAL(13,2) NULL,
                      CHANGE COLUMN `buyer_part` `BuyerPart` DECIMAL(13,2) NULL,
                      CHANGE COLUMN `lender_part` `LenderPart` DECIMAL(13,2) NULL,
                      CHANGE COLUMN `lending` `Lending` DECIMAL(13,2) NULL,
                      CHANGE COLUMN `arv` `ARV` VARCHAR(50) NULL,
                      CHANGE COLUMN `rehab_type` `RehabType` VARCHAR(100) NULL,
                      CHANGE COLUMN `crew_name` `CrewName` VARCHAR(100) NULL,
                      CHANGE COLUMN `rehab_cost` `RehabBudget` DECIMAL(13,2) NULL,
                      CHANGE COLUMN `sell_date` `SaleDate` DATETIME NULL,
                      CHANGE COLUMN `sale_price` `SalePrice` DECIMAL(13,2) NULL,
                      CHANGE COLUMN `list_price` `ListPrice` DECIMAL(13,2) NULL,
                      ADD COLUMN `XPrice` DECIMAL(13,2) NULL;
                """)

                cursor.execute("ALTER TABLE `REAL_ESTATE_PORTFOLIO` AUTO_INCREMENT = 100000;")

                for child_table in ['cbs_property_documents', 'cbs_property_updates', 'cbs_property_expenses', 'cbs_property_assignments']:
                    cursor.execute(f"ALTER TABLE `{child_table}` CHANGE COLUMN `property_sno` `PropertyID` INT NOT NULL;")
                    cursor.execute(f"ALTER TABLE `{child_table}` ADD CONSTRAINT `fk_{child_table}_property` FOREIGN KEY (`PropertyID`) REFERENCES `REAL_ESTATE_PORTFOLIO`(`PropertyID`) ON DELETE CASCADE;")
            elif portfolio_exists:
                cursor.execute("ALTER TABLE `REAL_ESTATE_PORTFOLIO` AUTO_INCREMENT = 100000;")
    elif connection.vendor == 'sqlite':
        with connection.cursor() as cursor:
            cursor.execute("PRAGMA foreign_keys = OFF;")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS REAL_ESTATE_PORTFOLIO (
                    PropertyID INTEGER PRIMARY KEY AUTOINCREMENT,
                    LLCName VARCHAR(100),
                    PropertyAddress VARCHAR(255),
                    BuyDate DATETIME,
                    BuyTitle VARCHAR(50),
                    SellTitle VARCHAR(50),
                    Seller VARCHAR(50),
                    Lender VARCHAR(50),
                    Status VARCHAR(50),
                    BuyPrice DECIMAL(13,2),
                    XPrice DECIMAL(13,2),
                    ARV VARCHAR(50),
                    Lending DECIMAL(13,2),
                    BuyerPart DECIMAL(13,2),
                    LenderPart DECIMAL(13,2),
                    RehabType VARCHAR(100),
                    CrewName VARCHAR(100),
                    RehabBudget DECIMAL(13,2),
                    SaleDate DATETIME,
                    SalePrice DECIMAL(13,2),
                    ListPrice DECIMAL(13,2),
                    stage_status VARCHAR(50),
                    in_portfolio BOOL NOT NULL DEFAULT 0,
                    notes TEXT,
                    is_deleted BOOL NOT NULL DEFAULT 0,
                    updated_by_id BIGINT,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cursor.execute("DROP TABLE IF EXISTS cbs_properties;")
            cursor.execute("DROP TABLE IF EXISTS cbs_property_documents;")
            cursor.execute("DROP TABLE IF EXISTS cbs_property_updates;")
            cursor.execute("DROP TABLE IF EXISTS cbs_property_expenses;")
            cursor.execute("DROP TABLE IF EXISTS cbs_property_assignments;")

            cursor.execute("""
                CREATE TABLE cbs_property_documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_name VARCHAR(255),
                    file VARCHAR(100) NOT NULL,
                    document_type VARCHAR(100),
                    uploaded_at DATETIME NOT NULL,
                    notes TEXT,
                    PropertyID INTEGER NOT NULL REFERENCES REAL_ESTATE_PORTFOLIO(PropertyID),
                    uploaded_by_id BIGINT
                );
            """)
            cursor.execute("""
                CREATE TABLE cbs_property_updates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    update_type VARCHAR(100),
                    notes TEXT,
                    created_at DATETIME NOT NULL,
                    PropertyID INTEGER NOT NULL REFERENCES REAL_ESTATE_PORTFOLIO(PropertyID),
                    updated_by_id BIGINT
                );
            """)
            cursor.execute("""
                CREATE TABLE cbs_property_expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    expense_type VARCHAR(100),
                    amount DECIMAL(12,2),
                    expense_date DATE,
                    payee VARCHAR(255),
                    notes TEXT,
                    created_at DATETIME NOT NULL,
                    created_by_id BIGINT,
                    PropertyID INTEGER NOT NULL REFERENCES REAL_ESTATE_PORTFOLIO(PropertyID)
                );
            """)
            cursor.execute("""
                CREATE TABLE cbs_property_assignments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    crew_name VARCHAR(255),
                    role VARCHAR(100),
                    assigned_date DATE,
                    notes TEXT,
                    created_at DATETIME NOT NULL,
                    assigned_user_id BIGINT,
                    PropertyID INTEGER NOT NULL REFERENCES REAL_ESTATE_PORTFOLIO(PropertyID)
                );
            """)
            cursor.execute("PRAGMA foreign_keys = ON;")


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('properties', '0003_property_sno_and_related_tables'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(apply_schema_changes, reverse_code=migrations.RunPython.noop),
            ],
            state_operations=[
                migrations.RenameField(
                    model_name='property',
                    old_name='sno',
                    new_name='PropertyID',
                ),
                migrations.AlterField(
                    model_name='property',
                    name='PropertyID',
                    field=models.AutoField(primary_key=True, serialize=False, db_column='PropertyID', verbose_name='Property ID'),
                ),
                migrations.AlterModelTable(
                    name='property',
                    table='REAL_ESTATE_PORTFOLIO',
                ),
                migrations.AddField(
                    model_name='property',
                    name='x_price',
                    field=models.DecimalField(blank=True, decimal_places=2, max_digits=13, null=True, db_column='XPrice', verbose_name='X Price'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='arv',
                    field=models.CharField(blank=True, max_length=50, null=True, db_column='ARV', verbose_name='ARV'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='buy_date',
                    field=models.DateTimeField(blank=True, null=True, db_column='BuyDate', verbose_name='Buy Date'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='buy_title',
                    field=models.CharField(blank=True, max_length=50, null=True, db_column='BuyTitle', verbose_name='Buy Title'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='buyer_part',
                    field=models.DecimalField(blank=True, decimal_places=2, max_digits=13, null=True, db_column='BuyerPart', verbose_name='Buyer Part'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='crew_name',
                    field=models.CharField(blank=True, max_length=100, null=True, db_column='CrewName', verbose_name='Crew Name'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='lender',
                    field=models.CharField(blank=True, max_length=50, null=True, db_column='Lender', verbose_name='Lender'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='lender_part',
                    field=models.DecimalField(blank=True, decimal_places=2, max_digits=13, null=True, db_column='LenderPart', verbose_name='Lender Part'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='lending',
                    field=models.DecimalField(blank=True, decimal_places=2, max_digits=13, null=True, db_column='Lending', verbose_name='Lending'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='list_price',
                    field=models.DecimalField(blank=True, decimal_places=2, max_digits=13, null=True, db_column='ListPrice', verbose_name='List Price'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='llc_name',
                    field=models.CharField(blank=True, max_length=100, null=True, db_column='LLCName', verbose_name='LLC Name'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='price',
                    field=models.DecimalField(blank=True, decimal_places=2, max_digits=13, null=True, db_column='BuyPrice', verbose_name='Buy Price / Price'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='property_address',
                    field=models.CharField(blank=True, max_length=255, null=True, db_column='PropertyAddress', verbose_name='Property Address'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='rehab_cost',
                    field=models.DecimalField(blank=True, decimal_places=2, max_digits=13, null=True, db_column='RehabBudget', verbose_name='Rehab Cost / Budget'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='rehab_type',
                    field=models.CharField(blank=True, max_length=100, null=True, db_column='RehabType', verbose_name='Rehab Type'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='sale_price',
                    field=models.DecimalField(blank=True, decimal_places=2, max_digits=13, null=True, db_column='SalePrice', verbose_name='Sale Price'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='sell_date',
                    field=models.DateTimeField(blank=True, null=True, db_column='SaleDate', verbose_name='Sell Date / Sale Date'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='sell_title',
                    field=models.CharField(blank=True, max_length=50, null=True, db_column='SellTitle', verbose_name='Sell Title'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='seller',
                    field=models.CharField(blank=True, max_length=50, null=True, db_column='Seller', verbose_name='Seller'),
                ),
                migrations.AlterField(
                    model_name='property',
                    name='status',
                    field=models.CharField(blank=True, max_length=50, null=True, db_column='Status', verbose_name='Status'),
                ),
                migrations.AlterField(
                    model_name='propertyassignment',
                    name='property',
                    field=models.ForeignKey(db_column='PropertyID', on_delete=django.db.models.deletion.CASCADE, related_name='assignments', to='properties.property', verbose_name='Property'),
                ),
                migrations.AlterField(
                    model_name='propertydocument',
                    name='property',
                    field=models.ForeignKey(db_column='PropertyID', on_delete=django.db.models.deletion.CASCADE, related_name='documents', to='properties.property', verbose_name='Property'),
                ),
                migrations.AlterField(
                    model_name='propertyexpense',
                    name='property',
                    field=models.ForeignKey(db_column='PropertyID', on_delete=django.db.models.deletion.CASCADE, related_name='expenses', to='properties.property', verbose_name='Property'),
                ),
                migrations.AlterField(
                    model_name='propertyupdate',
                    name='property',
                    field=models.ForeignKey(db_column='PropertyID', on_delete=django.db.models.deletion.CASCADE, related_name='updates', to='properties.property', verbose_name='Property'),
                ),
            ]
        ),
    ]
