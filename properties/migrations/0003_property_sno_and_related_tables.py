from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('properties', '0002_property_is_deleted_property_updated_by'),
    ]

    operations = [
        # Safe primary key migration: Rename id to sno
        migrations.RenameField(
            model_name='property',
            old_name='id',
            new_name='sno',
        ),
        migrations.AlterField(
            model_name='property',
            name='sno',
            field=models.BigAutoField(primary_key=True, serialize=False, verbose_name='SNO'),
        ),
        # Make all other columns nullable
        migrations.AlterField(
            model_name='property',
            name='llc_name',
            field=models.CharField(blank=True, max_length=255, null=True, verbose_name='LLC Name'),
        ),
        migrations.AlterField(
            model_name='property',
            name='property_address',
            field=models.TextField(blank=True, null=True, verbose_name='Property Address'),
        ),
        migrations.AlterField(
            model_name='property',
            name='price',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='Buy Price / Price'),
        ),
        migrations.AlterField(
            model_name='property',
            name='rehab_cost',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='Rehab Cost / Budget'),
        ),
        # Add new fields matching Excel sheets
        migrations.AddField(
            model_name='property',
            name='buyer_part',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='Buyer Part'),
        ),
        migrations.AddField(
            model_name='property',
            name='crew_name',
            field=models.CharField(blank=True, max_length=255, null=True, verbose_name='Crew Name'),
        ),
        migrations.AddField(
            model_name='property',
            name='in_portfolio',
            field=models.BooleanField(default=False, verbose_name='In 2026 Portfolio'),
        ),
        migrations.AddField(
            model_name='property',
            name='lender_part',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='Lender Part'),
        ),
        migrations.AddField(
            model_name='property',
            name='lending',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='Lending'),
        ),
        migrations.AddField(
            model_name='property',
            name='list_price',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='List Price'),
        ),
        migrations.AddField(
            model_name='property',
            name='notes',
            field=models.TextField(blank=True, null=True, verbose_name='Notes'),
        ),
        migrations.AddField(
            model_name='property',
            name='rehab_type',
            field=models.CharField(blank=True, max_length=255, null=True, verbose_name='Rehab Type'),
        ),
        migrations.AddField(
            model_name='property',
            name='stage_status',
            field=models.CharField(blank=True, db_index=True, max_length=50, null=True, verbose_name='Stage Status'),
        ),
        migrations.AddField(
            model_name='property',
            name='status',
            field=models.CharField(blank=True, max_length=100, null=True, verbose_name='Status / Portfolio Status'),
        ),
        migrations.AddIndex(
            model_name='property',
            index=models.Index(fields=['stage_status'], name='cbs_propert_stage_s_ee377f_idx'),
        ),
        migrations.AddIndex(
            model_name='property',
            index=models.Index(fields=['is_deleted'], name='cbs_propert_is_dele_69cc3e_idx'),
        ),
        # Create cbs_property_documents
        migrations.CreateModel(
            name='PropertyDocument',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('document_name', models.CharField(blank=True, max_length=255, null=True, verbose_name='Document Name')),
                ('file', models.FileField(upload_to='property_documents/', verbose_name='Document File')),
                ('document_type', models.CharField(blank=True, max_length=100, null=True, verbose_name='Document Type')),
                ('uploaded_at', models.DateTimeField(auto_now_add=True, verbose_name='Uploaded At')),
                ('notes', models.TextField(blank=True, null=True, verbose_name='Notes')),
                ('property', models.ForeignKey(db_column='property_sno', on_delete=django.db.models.deletion.CASCADE, related_name='documents', to='properties.property', verbose_name='Property')),
                ('uploaded_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='uploaded_documents', to=settings.AUTH_USER_MODEL, verbose_name='Uploaded By')),
            ],
            options={
                'verbose_name': 'Property Document',
                'verbose_name_plural': 'Property Documents',
                'db_table': 'cbs_property_documents',
                'ordering': ['-uploaded_at'],
            },
        ),
        # Create cbs_property_updates
        migrations.CreateModel(
            name='PropertyUpdate',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('update_type', models.CharField(blank=True, max_length=100, null=True, verbose_name='Update Type')),
                ('notes', models.TextField(blank=True, null=True, verbose_name='Notes')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Created At')),
                ('property', models.ForeignKey(db_column='property_sno', on_delete=django.db.models.deletion.CASCADE, related_name='updates', to='properties.property', verbose_name='Property')),
                ('updated_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='property_updates', to=settings.AUTH_USER_MODEL, verbose_name='Updated By')),
            ],
            options={
                'verbose_name': 'Property Update',
                'verbose_name_plural': 'Property Updates',
                'db_table': 'cbs_property_updates',
                'ordering': ['-created_at'],
            },
        ),
        # Create cbs_property_expenses
        migrations.CreateModel(
            name='PropertyExpense',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('expense_type', models.CharField(blank=True, max_length=100, null=True, verbose_name='Expense Type')),
                ('amount', models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='Amount')),
                ('expense_date', models.DateField(blank=True, null=True, verbose_name='Expense Date')),
                ('payee', models.CharField(blank=True, max_length=255, null=True, verbose_name='Payee')),
                ('notes', models.TextField(blank=True, null=True, verbose_name='Notes')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Created At')),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='property_expenses', to=settings.AUTH_USER_MODEL, verbose_name='Created By')),
                ('property', models.ForeignKey(db_column='property_sno', on_delete=django.db.models.deletion.CASCADE, related_name='expenses', to='properties.property', verbose_name='Property')),
            ],
            options={
                'verbose_name': 'Property Expense',
                'verbose_name_plural': 'Property Expenses',
                'db_table': 'cbs_property_expenses',
                'ordering': ['-expense_date', '-created_at'],
            },
        ),
        # Create cbs_property_assignments
        migrations.CreateModel(
            name='PropertyAssignment',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('crew_name', models.CharField(blank=True, max_length=255, null=True, verbose_name='Crew / Contractor Name')),
                ('role', models.CharField(blank=True, max_length=100, null=True, verbose_name='Assignment Role')),
                ('assigned_date', models.DateField(blank=True, null=True, verbose_name='Assigned Date')),
                ('notes', models.TextField(blank=True, null=True, verbose_name='Notes')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Created At')),
                ('assigned_user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='property_assignments', to=settings.AUTH_USER_MODEL, verbose_name='Assigned User')),
                ('property', models.ForeignKey(db_column='property_sno', on_delete=django.db.models.deletion.CASCADE, related_name='assignments', to='properties.property', verbose_name='Property')),
            ],
            options={
                'verbose_name': 'Property Assignment',
                'verbose_name_plural': 'Property Assignments',
                'db_table': 'cbs_property_assignments',
                'ordering': ['-assigned_date', '-created_at'],
            },
        ),
    ]
