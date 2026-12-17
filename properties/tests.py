from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from properties.models import Property, PropertyDocument, PropertyUpdate, PropertyExpense, PropertyAssignment
from properties.sheet_config import SHEET_KEYS, SHEET_CONFIGS
from properties.forms import get_sheet_property_form_class, BuyPendingPropertyForm, PortfolioPropertyForm, PropertyForm, STATUS_CHOICES
from datetime import date

User = get_user_model()

class PropertyTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(username='testadmin', password='password123')
        self.regular_user = User.objects.create_user(username='regularjoe', password='password123')
        self.client = Client()
        self.client.force_login(self.user)
        self.property = Property.objects.create(
            llc_name='Alpha LLC',
            property_address='100 Broadway',
            price=250000.00,
            buy_date=date(2025, 1, 15),
            status='Buy Pending',
        )

    def test_propertyid_primary_key_and_id_property(self):
        # PropertyID is primary key
        self.assertIsNotNone(self.property.PropertyID)
        self.assertEqual(self.property.pk, self.property.PropertyID)
        # SNO and ID property aliases work
        self.assertEqual(self.property.sno, self.property.PropertyID)
        self.assertEqual(self.property.id, self.property.PropertyID)
        # Verify str representation
        self.assertIn(str(self.property.PropertyID), str(self.property))

    def test_dashboard_renders_eight_sheets(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        # Active sheets are present in navigation; Close To Finish is excluded
        self.assertContains(response, 'Portfolio')
        self.assertContains(response, 'Buy Pending')
        self.assertContains(response, 'Ready For Rehab')
        self.assertContains(response, 'Rehab')
        self.assertNotContains(response, 'Close To Finish')
        self.assertContains(response, 'Active')
        self.assertContains(response, 'Sale Pending')
        self.assertContains(response, 'Sold')

    def test_dashboard_defaults_to_portfolio(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['current_sheet'], 'portfolio')
        self.assertEqual(response.context['sheet_name'], 'Portfolio')

    def test_dashboard_actions_column_and_crud_buttons(self):
        # Create a property in portfolio to verify actions in portfolio sheet
        port_prop = Property.objects.create(
            llc_name='Alpha LLC',
            property_address='100 Broadway',
            status='Active',
        )
        response = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertEqual(response.status_code, 200)
        # Dedicated Actions column header is present
        self.assertContains(response, 'Actions')
        # Edit button is present linking to sheet_property_change
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'portfolio', 'pk': port_prop.pk})
        self.assertContains(response, edit_url)
        # Delete action form is present linking to sheet_property_delete
        delete_url = reverse('sheet_property_delete', kwargs={'sheet': 'portfolio', 'pk': port_prop.pk})
        self.assertContains(response, delete_url)
        # Add Property button is present in the header
        add_url = reverse('sheet_property_add', kwargs={'sheet': 'portfolio'})
        self.assertContains(response, add_url)

    def test_dashboard_search_and_filter(self):
        Property.objects.create(
            llc_name='Beta Holdings',
            property_address='200 Main St',
            price=300000.00,
            status='Buy Pending',
        )
        # Search LLC name
        resp = self.client.get(reverse('dashboard') + '?sheet=buy_pending&q_llc=Alpha')
        self.assertContains(resp, 'Alpha LLC')
        self.assertNotContains(resp, 'Beta Holdings')

        # Deleted status filter returns empty since hard-delete is used
        resp_del = self.client.get(reverse('dashboard') + '?sheet=buy_pending&status=deleted')
        self.assertNotContains(resp_del, 'Beta Holdings')
        self.assertNotContains(resp_del, 'Alpha LLC')

        # All status filter
        resp_all = self.client.get(reverse('dashboard') + '?sheet=buy_pending&status=all')
        self.assertContains(resp_all, 'Alpha LLC')
        self.assertContains(resp_all, 'Beta Holdings')

    def test_dashboard_eight_sheets_filtering(self):
        p_port = Property.objects.create(llc_name='Port Co', property_address='1 Port St', status='Active Full Rehab')
        p_buy = Property.objects.create(llc_name='Buy Co', property_address='10 Buy St', status='Buy Pending')
        p_ready = Property.objects.create(llc_name='Ready Co', property_address='60 Ready St', status='Full Rehab Ready')
        p_rehab = Property.objects.create(llc_name='Rehab Co', property_address='20 Rehab St', status='Rehab Full Rehab')
        p_close = Property.objects.create(llc_name='Close Co', property_address='50 Close St', status='Close to Finish')
        p_active = Property.objects.create(llc_name='Active Co', property_address='40 Active St', status='Active Full Rehab')
        p_sale_pend = Property.objects.create(llc_name='SalePend Co', property_address='70 Sale St', status='Sale Pending ASIS')
        p_sold = Property.objects.create(llc_name='Sold Co', property_address='30 Sold St', status='Sold ASIS')

        # Filter: Portfolio contains all active properties
        resp = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertContains(resp, '1 Port St')

        # Filter: Buy Pending
        resp = self.client.get(reverse('dashboard') + '?sheet=buy_pending')
        self.assertContains(resp, '10 Buy St')
        self.assertNotContains(resp, '20 Rehab St')

        # Filter: Ready for Rehab
        resp = self.client.get(reverse('dashboard') + '?sheet=ready_for_rehab')
        self.assertContains(resp, '60 Ready St')
        self.assertNotContains(resp, '10 Buy St')

        # Filter: Rehab
        resp = self.client.get(reverse('dashboard') + '?sheet=rehab')
        self.assertContains(resp, '20 Rehab St')
        self.assertNotContains(resp, '30 Sold St')

        # Filter: Close To Finish
        resp = self.client.get(reverse('dashboard') + '?sheet=close_to_finish')
        self.assertContains(resp, '50 Close St')

        # Filter: Active
        resp = self.client.get(reverse('dashboard') + '?sheet=active')
        self.assertContains(resp, '40 Active St')

        # Filter: Sale Pending
        resp = self.client.get(reverse('dashboard') + '?sheet=sale_pending')
        self.assertContains(resp, '70 Sale St')

        # Filter: Sold
        resp = self.client.get(reverse('dashboard') + '?sheet=sold')
        self.assertContains(resp, '30 Sold St')

    def test_dashboard_sorting(self):
        resp = self.client.get(reverse('dashboard') + '?sheet=buy_pending&sort=-price')
        self.assertEqual(resp.status_code, 200)

        resp_id = self.client.get(reverse('dashboard') + '?sheet=buy_pending&sort=-PropertyID')
        self.assertEqual(resp_id.status_code, 200)

        # Legacy 'sno' and 'id' sort maps gracefully to PropertyID
        resp_sno = self.client.get(reverse('dashboard') + '?sheet=buy_pending&sort=sno')
        self.assertEqual(resp_sno.status_code, 200)

    def test_exact_columns_rendered_for_each_sheet(self):
        for key in SHEET_KEYS:
            cfg = SHEET_CONFIGS[key]
            resp = self.client.get(reverse('dashboard') + f'?sheet={key}')
            self.assertEqual(resp.status_code, 200)
            # Each exact Excel column heading is present
            for col in cfg['columns']:
                self.assertContains(resp, col['header'])

    def test_sheet_forms_contain_only_sheet_fields(self):
        for key in SHEET_KEYS:
            cfg = SHEET_CONFIGS[key]
            form_class = get_sheet_property_form_class(key)
            form = form_class()
            self.assertEqual(list(form.fields.keys()), cfg['form_fields'])
            # Verify custom labels match Excel headings
            for field_name in form.fields.keys():
                expected_label = cfg['field_labels'].get(field_name)
                if expected_label:
                    self.assertEqual(form.fields[field_name].label, expected_label)

    def test_property_add_generic(self):
        get_resp = self.client.get(reverse('property_add'))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, '<label for="id_status" class="form-label fw-bold">Status</label>')
        self.assertNotContains(get_resp, 'Portfolio Status / Substatus')
        self.assertNotContains(get_resp, 'Rehab Type / Subcategory')
        self.assertNotContains(get_resp, 'Internal Notes')
        self.assertNotContains(get_resp, 'List Price ($)')
        self.assertEqual(get_resp.content.decode().count('id="id_status"'), 1)

        response = self.client.post(reverse('property_add'), {
            'llc_name': 'Gamma Properties LLC',
            'property_address': '300 Elm St',
            'status': 'Active',
            'price': '450000.00',
        })
        self.assertEqual(response.status_code, 302)
        new_prop = Property.objects.get(llc_name='Gamma Properties LLC')
        self.assertEqual(float(new_prop.price), 450000.00)
        self.assertEqual(new_prop.status, 'Active')

    def test_property_detail(self):
        response = self.client.get(reverse('property_detail', kwargs={'pk': self.property.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alpha LLC')
        self.assertContains(response, f"#{self.property.PropertyID}")

    def test_sheet_property_change_updates_in_place_without_duplicate(self):
        initial_count = Property.objects.count()
        prop_id = self.property.PropertyID
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'buy_pending', 'pk': self.property.pk})
        
        # GET loads form pre-populated with existing data
        get_resp = self.client.get(edit_url)
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, f"#{prop_id}")
        self.assertContains(get_resp, '100 Broadway')

        # POST updates existing record without duplicate
        post_resp = self.client.post(edit_url, {
            'property_address': '100 Broadway Suite 200',
            'status': 'Buy Pending',
            'llc_name': 'Alpha Updated LLC',
            'buy_date': '2025-01-15',
            'buy_title': 'Clear Title',
            'seller': 'Original Seller',
            'lender': 'First Bank',
            'price': '275000.00',
            'lender_part': '200000.00',
            'buyer_part': '75000.00',
            'arv': '350000.00',
        })
        self.assertEqual(post_resp.status_code, 302)
        self.assertIn('sheet=buy_pending', post_resp.url)

        # Refresh and verify
        self.property.refresh_from_db()
        self.assertEqual(Property.objects.count(), initial_count)
        self.assertEqual(self.property.PropertyID, prop_id)
        self.assertEqual(self.property.property_address, '100 Broadway Suite 200')
        self.assertEqual(self.property.llc_name, 'Alpha Updated LLC')
        self.assertEqual(float(self.property.price), 275000.00)

    def test_sheet_property_delete_hard_deletes_from_database(self):
        prop_id = self.property.pk
        delete_url = reverse('sheet_property_delete', kwargs={'sheet': 'buy_pending', 'pk': prop_id})
        
        # GET request is blocked (HTTP 405 Method Not Allowed)
        get_resp = self.client.get(delete_url)
        self.assertEqual(get_resp.status_code, 405)
        self.assertTrue(Property.objects.filter(pk=prop_id).exists())

        # POST request hard-deletes the record from the actual database
        post_resp = self.client.post(delete_url)
        self.assertEqual(post_resp.status_code, 302)
        self.assertIn('sheet=buy_pending', post_resp.url)
        self.assertFalse(Property.objects.filter(pk=prop_id).exists())

    def test_property_hard_delete_and_cascade(self):
        prop = Property.objects.create(
            llc_name='Cascade LLC',
            property_address='888 Cascade Blvd',
            status='Active',
        )
        prop_id = prop.pk
        doc = PropertyDocument.objects.create(
            property=prop,
            document_type='Contract',
            document_name='Purchase Agreement',
            file='documents/sample.pdf'
        )
        self.assertTrue(PropertyDocument.objects.filter(property_id=prop_id).exists())

        # Hard delete removes property and cascades to child tables
        del_resp = self.client.post(reverse('property_delete', kwargs={'pk': prop_id}))
        self.assertEqual(del_resp.status_code, 302)
        self.assertFalse(Property.objects.filter(pk=prop_id).exists())
        self.assertFalse(PropertyDocument.objects.filter(property_id=prop_id).exists())

    def test_property_validation_negative_price(self):
        response = self.client.post(reverse('property_add'), {
            'llc_name': 'Negative LLC',
            'property_address': '500 Pine St',
            'price': '-500.00',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'price', 'Price cannot be negative.')

    def test_property_validation_dates(self):
        response = self.client.post(reverse('property_add'), {
            'llc_name': 'Date LLC',
            'property_address': '600 Oak St',
            'buy_date': '2026-05-10',
            'sell_date': '2026-04-10',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'sell_date', 'Sell date cannot be earlier than buy date.')

    def test_property_related_models(self):
        update = PropertyUpdate.objects.create(
            property=self.property,
            update_type='Inspection',
            notes='Roof inspected successfully',
            updated_by=self.user
        )
        self.assertEqual(update.property, self.property)

        expense = PropertyExpense.objects.create(
            property=self.property,
            expense_type='Rehab',
            amount=3500.00,
            expense_date=date(2026, 4, 1),
            payee='ABC Roofing',
            created_by=self.user
        )
        self.assertEqual(float(expense.amount), 3500.00)

        assignment = PropertyAssignment.objects.create(
            property=self.property,
            assigned_user=self.regular_user,
            crew_name='JC Contractor',
            role='Lead Painter'
        )
        self.assertEqual(assignment.crew_name, 'JC Contractor')


class StatusColumnTests(TestCase):
    """
    Dedicated tests verifying the Status column across all navigation bar sheets,
    the 5 status options, dropdown selection, database persistence, and backward compatibility.
    """
    def setUp(self):
        self.user = User.objects.create_superuser(username='statusadmin', password='password123')
        self.client = Client()
        self.client.force_login(self.user)

    def test_all_eight_navigation_sheets_have_status_column(self):
        """Verify that EVERY navigation bar sheet contains the 'Status' column."""
        for sheet_key in SHEET_KEYS:
            cfg = SHEET_CONFIGS[sheet_key]
            field_names = [col['field'] for col in cfg['columns']]
            headers = [col['header'] for col in cfg['columns']]

            self.assertIn('status', field_names, f"Sheet '{sheet_key}' must have 'status' field in columns")
            self.assertIn('Status', headers, f"Sheet '{sheet_key}' must have 'Status' header in columns")

    def test_no_duplicate_status_columns_in_any_sheet(self):
        """Verify that NO sheet has duplicate 'Status' columns."""
        for sheet_key in SHEET_KEYS:
            cfg = SHEET_CONFIGS[sheet_key]
            status_cols = [col for col in cfg['columns'] if col['field'] == 'status']
            self.assertEqual(
                len(status_cols), 1,
                f"Sheet '{sheet_key}' must contain exactly one status column, found {len(status_cols)}"
            )

    def test_status_field_is_select_dropdown_and_max_length_50(self):
        """Verify that the status field in every sheet form and PropertyForm is a Select dropdown and accepts up to 50 chars."""
        from django import forms as django_forms
        self.assertEqual(Property._meta.get_field('status').max_length, 50)
        for sheet_key in SHEET_KEYS:
            form_class = get_sheet_property_form_class(sheet_key)
            form = form_class()
            self.assertIn('status', form.fields, f"Form for sheet '{sheet_key}' must have 'status' field")
            self.assertIsInstance(
                form.fields['status'].widget,
                django_forms.Select,
                f"Form for sheet '{sheet_key}' status widget must be Select, got {type(form.fields['status'].widget)}"
            )
            self.assertEqual(form.fields['status'].max_length, 50)

        # Full PropertyForm must also use Select dropdown with max_length 50
        p_form = PropertyForm()
        self.assertIn('status', p_form.fields)
        self.assertIsInstance(p_form.fields['status'].widget, django_forms.Select)
        self.assertEqual(p_form.fields['status'].max_length, 50)

    def test_status_values_saved_and_retrieved_correctly(self):
        """Verify that various status options (including custom ones) can be saved and retrieved from the database."""
        statuses = ['Buy Pending', 'Close to Finish', 'Active', 'Sale Pending', 'Sold', 'Custom Status Review']
        for i, status_val in enumerate(statuses, start=1):
            prop = Property.objects.create(
                llc_name=f'LLC {i}',
                property_address=f'{i}00 Test Ave',
                status=status_val,
                price=100000 * i,
            )
            retrieved = Property.objects.get(pk=prop.pk)
            self.assertEqual(retrieved.status, status_val)

            # Check that the status appears in the Portfolio sheet view
            resp = self.client.get(reverse('dashboard') + '?sheet=portfolio')
            self.assertContains(resp, status_val)

    def test_status_column_rendered_in_all_sheet_tables(self):
        """Verify that GET requests to all sheets render the 'Status' header in the HTML table."""
        for sheet_key in SHEET_KEYS:
            resp = self.client.get(reverse('dashboard') + f'?sheet={sheet_key}')
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'Status')

    def test_sheet_add_form_saves_selected_status_dropdown(self):
        """Verify adding a property through sheet add form saves selected status from dropdown."""
        add_url = reverse('sheet_property_add', kwargs={'sheet': 'buy_pending'})
        resp = self.client.post(add_url, {
            'property_address': '888 Add Status St',
            'status': 'Full Rehab Ready',
            'llc_name': 'Add Status LLC',
            'price': '320000.00',
        })
        self.assertEqual(resp.status_code, 302)
        prop = Property.objects.get(property_address='888 Add Status St')
        self.assertEqual(prop.status, 'Full Rehab Ready')

    def test_sheet_change_form_updates_status_dropdown_and_moves_category(self):
        """Verify updating a property's status moves it to the new category and subcategory."""
        prop = Property.objects.create(
            property_address='999 Edit Status St',
            status='Active',
            price=200000.00,
        )
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'active', 'pk': prop.pk})
        resp = self.client.post(edit_url, {
            'property_address': '999 Edit Status St',
            'status': 'Sale Pending ASIS',
            'price': '210000.00',
        })
        self.assertEqual(resp.status_code, 302)
        prop.refresh_from_db()
        self.assertEqual(prop.status, 'Sale Pending ASIS')

        # Appears in Sale Pending main & ASIS subcategory, not Active
        resp_old = self.client.get(reverse('dashboard') + '?sheet=active')
        self.assertNotContains(resp_old, '999 Edit Status St')
        resp_new_main = self.client.get(reverse('dashboard') + '?sheet=sale_pending')
        self.assertContains(resp_new_main, '999 Edit Status St')
        resp_new_sub = self.client.get(reverse('dashboard') + '?sheet=sale_pending&subcategory=sale_pending_asis')
        self.assertContains(resp_new_sub, '999 Edit Status St')

    def test_existing_legacy_status_preserved(self):
        """Verify that existing property records with any status load correctly into the text input."""
        legacy_prop = Property.objects.create(
            property_address='777 Legacy Status Blvd',
            status='ReadyToRehab',
            price=150000.00,
        )
        retrieved = Property.objects.get(pk=legacy_prop.pk)
        self.assertEqual(retrieved.status, 'ReadyToRehab')

        # Form loads and displays existing status in the field
        form_class = get_sheet_property_form_class('ready_for_rehab')
        form = form_class(instance=retrieved)
        self.assertEqual(form['status'].value(), 'ReadyToRehab')


class AsisSheetsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(username='asistester', password='password123')
        self.client = Client()
        self.client.force_login(self.user)

    def test_asis_active_and_pending_removed_from_sheet_keys(self):
        """Verify ASIS Active, ASIS Pending, and Close To Finish are removed from SHEET_KEYS."""
        self.assertNotIn('asis_active', SHEET_KEYS)
        self.assertNotIn('asis_pending', SHEET_KEYS)
        self.assertNotIn('close_to_finish', SHEET_KEYS)
        self.assertEqual(len(SHEET_KEYS), 7)

    def test_asis_active_and_pending_navigation_not_rendered(self):
        """Verify that neither ASIS Active nor ASIS Pending is rendered in the navigation bar."""
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, '?sheet=asis_active')
        self.assertNotContains(resp, '?sheet=asis_pending')
        self.assertNotContains(resp, 'ASIS Active')
        self.assertNotContains(resp, 'ASIS Pending')

    def test_asis_active_filters_only_asis_active_records(self):
        """Verify ASIS Active filters only ASIS Active properties and excludes Active."""
        p_asis = Property.objects.create(
            property_address='101 ASIS Active Way',
            status='ASIS Active',
            price=250000.00,
        )
        p_active = Property.objects.create(
            property_address='202 Regular Active St',
            status='Active Full Rehab',
            price=300000.00,
        )

        resp_asis = self.client.get(reverse('dashboard') + '?sheet=asis_active')
        self.assertEqual(resp_asis.status_code, 200)
        self.assertContains(resp_asis, '101 ASIS Active Way')
        self.assertNotContains(resp_asis, '202 Regular Active St')

        resp_active = self.client.get(reverse('dashboard') + '?sheet=active')
        self.assertEqual(resp_active.status_code, 200)
        self.assertContains(resp_active, '202 Regular Active St')
        self.assertNotContains(resp_active, '101 ASIS Active Way')

    def test_asis_pending_filters_only_asis_pending_records(self):
        """Verify ASIS Pending filters only ASIS Pending properties and excludes Sale Pending."""
        p_asis_pending = Property.objects.create(
            property_address='303 ASIS Pending Ave',
            status='ASIS Pending',
            price=180000.00,
        )
        p_sale_pending = Property.objects.create(
            property_address='404 Regular Sale Pending Rd',
            status='Sale Pending ASIS',
            price=190000.00,
        )

        resp_asis = self.client.get(reverse('dashboard') + '?sheet=asis_pending')
        self.assertEqual(resp_asis.status_code, 200)
        self.assertContains(resp_asis, '303 ASIS Pending Ave')
        self.assertNotContains(resp_asis, '404 Regular Sale Pending Rd')

        resp_sale = self.client.get(reverse('dashboard') + '?sheet=sale_pending')
        self.assertEqual(resp_sale.status_code, 200)
        self.assertContains(resp_sale, '404 Regular Sale Pending Rd')
        self.assertNotContains(resp_sale, '303 ASIS Pending Ave')

    def test_portfolio_contains_all_properties_including_asis(self):
        """Verify Portfolio sheet displays all properties including ASIS categories."""
        Property.objects.create(property_address='501 ASIS Port Active', status='ASIS Active')
        Property.objects.create(property_address='502 ASIS Port Pending', status='ASIS Pending')
        Property.objects.create(property_address='503 Port Sold', status='Sold')

        resp = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '501 ASIS Port Active')
        self.assertContains(resp, '502 ASIS Port Pending')
        self.assertContains(resp, '503 Port Sold')

    def test_asis_add_property_view(self):
        """Verify creating a property from the ASIS Active and ASIS Pending add views."""
        resp_act = self.client.post(reverse('sheet_property_add', kwargs={'sheet': 'asis_active'}), {
            'property_address': '601 Created ASIS Active',
            'status': 'ASIS Active',
            'llc_name': 'ASIS Active LLC',
        })
        self.assertEqual(resp_act.status_code, 302)
        prop_act = Property.objects.get(property_address='601 Created ASIS Active')
        self.assertEqual(prop_act.status, 'ASIS Active')

        resp_pen = self.client.post(reverse('sheet_property_add', kwargs={'sheet': 'asis_pending'}), {
            'property_address': '602 Created ASIS Pending',
            'status': 'ASIS Pending',
            'llc_name': 'ASIS Pending LLC',
        })
        self.assertEqual(resp_pen.status_code, 302)
        prop_pen = Property.objects.get(property_address='602 Created ASIS Pending')
        self.assertEqual(prop_pen.status, 'ASIS Pending')


class PortfolioNewColumnsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(username='porttester', password='password123')
        self.client = Client()
        self.client.force_login(self.user)

    def test_fields_are_nullable_and_optional(self):
        """Verify Crew, RehabBudget, and SellerProceeds can be left empty."""
        resp = self.client.post(reverse('sheet_property_add', kwargs={'sheet': 'portfolio'}), {
            'property_address': '700 Optional Fields Ave',
            'status': 'Active',
        })
        self.assertEqual(resp.status_code, 302)
        prop = Property.objects.get(property_address='700 Optional Fields Ave')
        self.assertIsNone(prop.Crew)
        self.assertIsNone(prop.RehabBudget)
        self.assertIsNone(prop.SellerProceeds)

    def test_add_edit_and_display_new_portfolio_columns(self):
        """Verify entering, editing, saving, and displaying Crew, RehabBudget, and SellerProceeds."""
        resp_add = self.client.post(reverse('sheet_property_add', kwargs={'sheet': 'portfolio'}), {
            'property_address': '701 Full Fields Blvd',
            'status': 'Active',
            'Crew': 'Alpha Builders',
            'RehabBudget': '45000.50',
            'SellerProceeds': '125000.75',
        })
        self.assertEqual(resp_add.status_code, 302)
        prop = Property.objects.get(property_address='701 Full Fields Blvd')
        self.assertEqual(prop.Crew, 'Alpha Builders')
        self.assertEqual(str(prop.RehabBudget), '45000.50')
        self.assertEqual(str(prop.SellerProceeds), '125000.75')

        # Verify Portfolio dashboard table displays headers and values
        resp_dash = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertEqual(resp_dash.status_code, 200)
        self.assertContains(resp_dash, 'Crew')
        self.assertContains(resp_dash, 'RehabBudget')
        self.assertContains(resp_dash, 'SellerProceeds')
        self.assertContains(resp_dash, 'Alpha Builders')
        self.assertContains(resp_dash, '$45,000.50')
        self.assertContains(resp_dash, '$125,000.75')

        # Edit through Portfolio change view
        resp_edit = self.client.post(reverse('sheet_property_change', kwargs={'sheet': 'portfolio', 'pk': prop.pk}), {
            'property_address': '701 Full Fields Blvd',
            'status': 'Sold',
            'Crew': 'Beta Contractors',
            'RehabBudget': '50000.00',
            'SellerProceeds': '140000.00',
        })
        self.assertEqual(resp_edit.status_code, 302)
        prop.refresh_from_db()
        self.assertEqual(prop.Crew, 'Beta Contractors')
        self.assertEqual(str(prop.RehabBudget), '50000.00')
        self.assertEqual(str(prop.SellerProceeds), '140000.00')

        # Verify detail view shows the updated fields
        resp_detail = self.client.get(reverse('property_detail', kwargs={'pk': prop.pk}))
        self.assertEqual(resp_detail.status_code, 200)
        self.assertContains(resp_detail, 'Beta Contractors')
        self.assertContains(resp_detail, '50000.00')
        self.assertContains(resp_detail, '140000.00')


class SubcategoryIntegrationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(username='subtester', password='password123')
        self.client = Client()
        self.client.force_login(self.user)

    def test_19_subcategory_fields_removed_from_model_and_portfolio_ui(self):
        """Verify the 19 subcategory fields are removed from Property model and Portfolio table UI."""
        from properties.sheet_config import SUBCATEGORY_MAP
        self.assertEqual(len(SUBCATEGORY_MAP), 19)
        model_field_names = {f.name for f in Property._meta.get_fields()}
        removed_headers = [
            'Ready for Rehab_Decision Pending',
            'Ready for Rehab_Seller Occupied',
            'Ready for Rehab_Touch-Ups Ready',
            'Ready for Rehab_ASIS Ready',
            'Ready for Rehab_Full Rehab Ready',
            'Rehab_Full Rehab',
            'Rehab_Touch-Ups',
            'Rehab_ASIS',
            'Active_Full Rehab',
            'Active_Touch-Ups',
            'Active_Move-In Ready Coming Soon',
            'Active_ASIS',
            'Active_AS-IS Coming Soon',
            'Sold_Rehab',
            'Sold_Touch-Ups',
            'Sold_ASIS',
            'Sale Pending_Rehab',
            'Sale Pending_Touch-Ups',
            'Sale Pending_ASIS',
        ]
        for sub_key in SUBCATEGORY_MAP:
            self.assertNotIn(sub_key, model_field_names)

        resp = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertEqual(resp.status_code, 200)
        rendered_headers = [col['header'] for col in resp.context['header_columns']]
        for header in removed_headers:
            self.assertNotIn(header, rendered_headers)
        self.assertIn('Status', rendered_headers)

    def test_main_categories_have_independent_links_and_dropdown_toggles(self):
        """Verify the 5 main categories render both main link and independent dropdown toggle with all 19 subcategories."""
        from properties.sheet_config import SUBCATEGORY_MAP
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        for main_key in ['ready_for_rehab', 'rehab', 'active', 'sale_pending', 'sold']:
            self.assertContains(resp, f'?sheet={main_key}')
        self.assertContains(resp, 'data-bs-toggle="dropdown"', count=5)
        for sub_key in SUBCATEGORY_MAP:
            self.assertContains(resp, f'subcategory={sub_key}')

    def test_empty_subcategory_pages_show_no_data_found(self):
        """Verify all 19 subcategory pages render 'No data found.' when empty."""
        from properties.sheet_config import SUBCATEGORY_MAP
        for sub_key, cfg in SUBCATEGORY_MAP.items():
            resp = self.client.get(reverse('dashboard') + f"?sheet={cfg['sheet_key']}&subcategory={sub_key}")
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'No data found.')

            # Also test dedicated URL route /subcategory/<key>/
            resp_url = self.client.get(reverse('subcategory_dashboard', kwargs={'subcategory': sub_key}))
            self.assertEqual(resp_url.status_code, 200)
            self.assertContains(resp_url, 'No data found.')

    def test_subcategory_filters_via_existing_status_column(self):
        """Verify subcategory filtering queries the existing Status column and isolates other subcategories."""
        p1 = Property.objects.create(
            property_address='111 Decision Pending Rd',
            status='Ready to Rehab_Decision Pending',
        )
        p2 = Property.objects.create(
            property_address='222 Rehab Full St',
            status='Rehab_Full Rehab',
        )
        p3 = Property.objects.create(
            property_address='333 Active TouchUps Ave',
            status='Active_Touch-Ups',
        )

        resp1 = self.client.get(reverse('dashboard') + '?sheet=ready_for_rehab&subcategory=ready_for_rehab_decision_pending')
        self.assertEqual(resp1.status_code, 200)
        self.assertContains(resp1, '111 Decision Pending Rd')
        self.assertNotContains(resp1, '222 Rehab Full St')

        resp2 = self.client.get(reverse('dashboard') + '?sheet=rehab&subcategory=rehab_full_rehab')
        self.assertEqual(resp2.status_code, 200)
        self.assertContains(resp2, '222 Rehab Full St')
        self.assertNotContains(resp2, '111 Decision Pending Rd')

        resp3 = self.client.get(reverse('dashboard') + '?sheet=active&subcategory=active_touch_ups')
        self.assertEqual(resp3.status_code, 200)
        self.assertContains(resp3, '333 Active TouchUps Ave')
        self.assertNotContains(resp3, '222 Rehab Full St')

        resp4 = self.client.get(reverse('dashboard') + '?sheet=sold&subcategory=sold_rehab')
        self.assertEqual(resp4.status_code, 200)
        self.assertContains(resp4, 'No data found.')

    def test_five_sheets_display_property_address_header_and_clickable_link(self):
        """Verify Ready for Rehab, Rehab, Close To Finish, Active, and Sale Pending display Property Address header and clickable address."""
        cases = [
            ('ready_for_rehab', 'Full Rehab Ready', '101 Ready Rehab Rd'),
            ('rehab', 'Rehab Full Rehab', '202 Rehab Progress St'),
            ('close_to_finish', 'CloseToFinish', '303 Close Finish Blvd'),
            ('active', 'Active Full Rehab', '404 Active Market Ave'),
            ('sale_pending', 'Sale Pending ASIS', '505 Sale Pending Ln'),
        ]
        for sheet_key, status_val, addr in cases:
            prop = Property.objects.create(property_address=addr, status=status_val)
            resp = self.client.get(reverse('dashboard') + f'?sheet={sheet_key}')
            self.assertEqual(resp.status_code, 200)
            headers = [col['header'] for col in resp.context['header_columns']]
            self.assertIn('Property Address', headers, f"Sheet '{sheet_key}' missing 'Property Address' header")
            self.assertIn('PropertyID', headers, f"Sheet '{sheet_key}' missing 'PropertyID' header")
            self.assertContains(resp, addr)
            self.assertContains(resp, str(prop.PropertyID))
            self.assertContains(resp, reverse('property_detail', kwargs={'pk': prop.pk}))

    def test_readytorehab_label_no_rehab_type_and_property_id_all_sheets(self):
        """Verify ReadyToRehab label, Rehab Type removed, PropertyID in all sheets, and subcategory preselection on Add."""
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Ready For Rehab')

        # Rehab Type removed from ReadyToRehab sheet
        resp_rfr = self.client.get(reverse('dashboard') + '?sheet=ready_for_rehab')
        headers_rfr = [col['header'] for col in resp_rfr.context['header_columns']]
        self.assertNotIn('Rehab Type', headers_rfr)
        self.assertIn('PropertyID', headers_rfr)

        # PropertyID appears in every sheet in SHEET_KEYS
        for sheet_key in SHEET_KEYS:
            r = self.client.get(reverse('dashboard') + f'?sheet={sheet_key}')
            self.assertIn('PropertyID', [col['header'] for col in r.context['header_columns']])

        # Clicking main category ReadyToRehab shows both ReadyToRehab and Ready for Rehab subcategory records
        Property.objects.create(property_address='123 Sub Ready St', status='Full Rehab Ready')
        resp_main = self.client.get(reverse('dashboard') + '?sheet=ready_for_rehab')
        self.assertContains(resp_main, '123 Sub Ready St')

        # Adding from a subcategory preselects its corresponding Status value
        add_sub_url = reverse('sheet_property_add', kwargs={'sheet': 'ready_for_rehab'}) + '?subcategory=ready_for_rehab_full_rehab_ready'
        resp_add_get = self.client.get(add_sub_url)
        self.assertEqual(resp_add_get.status_code, 200)
        self.assertEqual(resp_add_get.context['form'].initial.get('status'), 'Full Rehab Ready')

    def test_subcategory_dropdown_display_labels_without_underscores(self):
        """Verify Rehab, Active, Sold, and Sale Pending dropdowns display space-separated labels while keeping DB Status values."""
        expected_labels = [
            'Rehab Full Rehab',
            'Rehab Touch-Ups',
            'Rehab ASIS',
            'Active Full Rehab',
            'Active Touch-Ups',
            'Active Move-In Ready Coming Soon',
            'Active ASIS',
            'Active AS-IS Coming Soon',
            'Sold Rehab',
            'Sold Touch-Ups',
            'Sold ASIS',
            'Sale Pending Rehab',
            'Sale Pending Touch-Ups',
            'Sale Pending ASIS',
        ]
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        for label in expected_labels:
            self.assertContains(resp, label)

        # Form choices keep exact underscore DB value as key and space-separated label for display (zero underscores in any display label)
        for db_val, display_label in STATUS_CHOICES:
            self.assertNotIn('_', display_label, f"Display label '{display_label}' for '{db_val}' must not contain underscores")
        from properties.sheet_config import SUBCATEGORY_MAP
        for sub_key, cfg in SUBCATEGORY_MAP.items():
            self.assertNotIn('_', cfg['name'], f"Navbar label '{cfg['name']}' must not contain underscores")
            self.assertNotIn('_', cfg['full_name'], f"Page heading '{cfg['full_name']}' must not contain underscores")
        choice_dict = dict(STATUS_CHOICES)
        self.assertEqual(choice_dict['Decision Pending'], 'Decision Pending')
        self.assertEqual(choice_dict['Rehab Full Rehab'], 'Rehab Full Rehab')
        self.assertEqual(choice_dict['Active AS-IS Coming Soon'], 'Active AS-IS Coming Soon')
        self.assertEqual(choice_dict['Sold Touch-Ups'], 'Sold Touch-Ups')
        self.assertEqual(choice_dict['Sale Pending ASIS'], 'Sale Pending ASIS')

    def test_add_edit_delete_across_all_19_subcategories(self):
        """Verify Add (with status preselection & redirect), Edit (status move), and Delete work in all 19 subcategories."""
        from properties.sheet_config import SUBCATEGORY_MAP
        self.assertEqual(len(SUBCATEGORY_MAP), 19)

        for idx, (sub_key, cfg) in enumerate(SUBCATEGORY_MAP.items(), start=1):
            sheet_key = cfg['sheet_key']
            expected_status = cfg['status_values'][0]
            addr = f'{idx}00 Subcategory CRUD Ave'

            # 1. Empty subcategory view shows "No data found." AND Add Property button with ?subcategory=...
            sub_url = reverse('dashboard') + f'?sheet={sheet_key}&subcategory={sub_key}'
            resp_empty = self.client.get(sub_url)
            self.assertEqual(resp_empty.status_code, 200)
            self.assertContains(resp_empty, 'No data found.')
            add_url = reverse('sheet_property_add', kwargs={'sheet': sheet_key}) + f'?subcategory={sub_key}'
            self.assertContains(resp_empty, add_url)

            # 2. Add Property form preselects corresponding Status
            resp_add_get = self.client.get(add_url)
            self.assertEqual(resp_add_get.status_code, 200)
            self.assertEqual(resp_add_get.context['form'].initial.get('status'), expected_status)

            # 3. POST Add saves into Portfolio and redirects to same subcategory
            resp_add_post = self.client.post(add_url, {
                'property_address': addr,
                'status': expected_status,
                'subcategory': sub_key,
            })
            self.assertRedirects(resp_add_post, sub_url)
            prop = Property.objects.get(property_address=addr)
            self.assertEqual(prop.status, expected_status)

            # Subcategory view now shows the property + Edit & Delete buttons
            resp_list = self.client.get(sub_url)
            edit_url = reverse('sheet_property_change', kwargs={'sheet': sheet_key, 'pk': prop.pk}) + f'?subcategory={sub_key}'
            del_url = reverse('sheet_property_delete', kwargs={'sheet': sheet_key, 'pk': prop.pk}) + f'?subcategory={sub_key}'
            self.assertContains(resp_list, addr)
            self.assertContains(resp_list, edit_url)
            self.assertContains(resp_list, del_url)

            # 4. Edit property: change Status to a different subcategory ('Sold_ASIS' or 'Rehab_ASIS')
            target_sub_key = 'sold_asis' if sub_key != 'sold_asis' else 'rehab_asis'
            target_cfg = SUBCATEGORY_MAP[target_sub_key]
            new_status = target_cfg['status_values'][0]
            resp_edit_post = self.client.post(edit_url, {
                'property_address': addr,
                'status': new_status,
                'subcategory': sub_key,
            })
            expected_redirect = reverse('dashboard') + f"?sheet={target_cfg['sheet_key']}&subcategory={target_sub_key}"
            self.assertRedirects(resp_edit_post, expected_redirect)
            prop.refresh_from_db()
            self.assertEqual(prop.status, new_status)

            # Removed from old subcategory, visible in new subcategory & Portfolio
            self.assertNotContains(self.client.get(sub_url), addr)
            self.assertContains(self.client.get(expected_redirect), addr)

            # 5. Delete from the new subcategory redirects back to new subcategory and removes from DB
            new_del_url = reverse('sheet_property_delete', kwargs={'sheet': target_cfg['sheet_key'], 'pk': prop.pk}) + f'?subcategory={target_sub_key}'
            resp_del = self.client.post(new_del_url)
            self.assertRedirects(resp_del, expected_redirect)
            self.assertFalse(Property.objects.filter(pk=prop.pk).exists())

    def test_all_19_subcategory_headings_badges_and_add_buttons(self):
        """Verify all 19 subcategory pages display dark header, full_name heading, blue record badge, and green Add button."""
        from properties.sheet_config import SUBCATEGORY_MAP
        self.assertEqual(len(SUBCATEGORY_MAP), 19)
        for sub_key, cfg in SUBCATEGORY_MAP.items():
            url = reverse('dashboard') + f"?sheet={cfg['sheet_key']}&subcategory={sub_key}"
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'card-header bg-dark text-white')
            self.assertContains(resp, cfg['full_name'])
            self.assertContains(resp, '<span class="badge bg-primary fs-6">0 Records</span>')
            self.assertContains(resp, 'btn btn-success fw-semibold shadow-sm')
            self.assertContains(resp, 'Add New Property')
            self.assertNotContains(resp, f"Add Property to {cfg['full_name']}")
            self.assertNotIn('_', cfg['full_name'])
            if cfg['sheet_key'] == 'active':
                self.assertNotContains(resp, 'Active - Active')
                self.assertEqual(cfg['full_name'], cfg['name'])
            if cfg['sheet_key'] == 'ready_for_rehab':
                self.assertNotContains(resp, 'ReadyToRehab -')
                self.assertEqual(cfg['full_name'], cfg['name'])

    def test_portfolio_add_edit_delete_syncs_all_19_subcategories(self):
        """Verify adding, editing, and deleting in Portfolio automatically syncs all 19 subcategory views and counts."""
        from properties.sheet_config import SUBCATEGORY_MAP
        portfolio_add_url = reverse('sheet_property_add', kwargs={'sheet': 'portfolio'})
        created_props = []

        # 1. Add a property in Portfolio with each of the 19 subcategory Status values
        for idx, (sub_key, cfg) in enumerate(SUBCATEGORY_MAP.items(), start=1):
            status_val = cfg['status_values'][0]
            addr = f'{idx}50 Portfolio Sync Blvd'
            resp = self.client.post(portfolio_add_url, {
                'property_address': addr,
                'llc_name': f'Sync LLC {idx}',
                'status': status_val,
                'price': '150000.00',
            })
            self.assertEqual(resp.status_code, 302)
            prop = Property.objects.get(property_address=addr)
            created_props.append((prop, sub_key, cfg))

            # Appears in Portfolio with matching PropertyID
            resp_port = self.client.get(reverse('dashboard') + '?sheet=portfolio')
            self.assertContains(resp_port, addr)
            self.assertContains(resp_port, str(prop.PropertyID))

            # Automatically appears in matching subcategory with same PropertyID and dynamic count '1 Records'
            sub_url = reverse('dashboard') + f"?sheet={cfg['sheet_key']}&subcategory={sub_key}"
            resp_sub = self.client.get(sub_url)
            self.assertEqual(resp_sub.status_code, 200)
            self.assertContains(resp_sub, addr)
            self.assertContains(resp_sub, str(prop.PropertyID))
            self.assertContains(resp_sub, '<span class="badge bg-primary fs-6">1 Records</span>')

        # 2. Edit first property's Status in Portfolio -> moves from old subcategory to new subcategory
        prop0, old_sub_key, old_cfg = created_props[0]
        new_sub_key = 'sale_pending_asis'
        new_cfg = SUBCATEGORY_MAP[new_sub_key]
        resp_edit = self.client.post(
            reverse('sheet_property_change', kwargs={'sheet': 'portfolio', 'pk': prop0.pk}),
            {
                'property_address': prop0.property_address,
                'llc_name': prop0.llc_name,
                'status': 'Sale Pending ASIS',
                'price': '150000.00',
            },
        )
        self.assertEqual(resp_edit.status_code, 302)
        resp_old_sub = self.client.get(reverse('dashboard') + f"?sheet={old_cfg['sheet_key']}&subcategory={old_sub_key}")
        self.assertNotContains(resp_old_sub, prop0.property_address)
        self.assertContains(resp_old_sub, '<span class="badge bg-primary fs-6">0 Records</span>')

        resp_new_sub = self.client.get(reverse('dashboard') + f"?sheet={new_cfg['sheet_key']}&subcategory={new_sub_key}")
        self.assertContains(resp_new_sub, prop0.property_address)
        self.assertContains(resp_new_sub, '<span class="badge bg-primary fs-6">2 Records</span>')

        # 3. Delete from Portfolio -> removed from Portfolio and from subcategory
        resp_del = self.client.post(reverse('sheet_property_delete', kwargs={'sheet': 'portfolio', 'pk': prop0.pk}))
        self.assertEqual(resp_del.status_code, 302)
        self.assertFalse(Property.objects.filter(pk=prop0.pk).exists())
        resp_new_sub_after = self.client.get(reverse('dashboard') + f"?sheet={new_cfg['sheet_key']}&subcategory={new_sub_key}")
        self.assertNotContains(resp_new_sub_after, prop0.property_address)
        self.assertContains(resp_new_sub_after, '<span class="badge bg-primary fs-6">1 Records</span>')

    def test_parent_statuses_excluded_from_subcategory_tables_and_dropdown(self):
        """Verify parent navigation Status records are excluded from subcategory tables and Status dropdown (except Buy Pending)."""
        from properties.forms import STATUS_CHOICES, PropertyForm
        from properties.sheet_config import SUBCATEGORY_MAP

        choice_values = [c[0] for c in STATUS_CHOICES]
        for removed_parent in ['ReadyToRehab', 'Rehab', 'Active', 'Sold', 'Sale Pending', 'Close to Finish']:
            self.assertNotIn(removed_parent, choice_values)
        self.assertIn('Buy Pending', choice_values)
        self.assertEqual(len(SUBCATEGORY_MAP), 19)
        for cfg in SUBCATEGORY_MAP.values():
            self.assertIn(cfg['status_values'][0], choice_values)

        parent_cases = [
            ('ready_for_rehab', 'ReadyToRehab'),
            ('rehab', 'Rehab'),
            ('active', 'Active'),
            ('sold', 'Sold'),
            ('sale_pending', 'Sale Pending'),
        ]
        parent_props = {
            sk: Property.objects.create(llc_name=f'Parent {sk}', property_address=f'ParentAddr {sk}', status=sv)
            for sk, sv in parent_cases
        }
        sub_props = {
            sub_key: Property.objects.create(
                llc_name=f'Sub {idx}',
                property_address=f'SubAddr {idx} {sub_key}',
                status=cfg['status_values'][0],
            )
            for idx, (sub_key, cfg) in enumerate(SUBCATEGORY_MAP.items(), start=1)
        }

        # Main category tables (ReadyToRehab, Rehab, Active, Sold, Sale Pending) exclude parent Status records
        for sk, _sv in parent_cases:
            resp_main = self.client.get(reverse('dashboard') + f'?sheet={sk}')
            self.assertEqual(resp_main.status_code, 200)
            self.assertNotContains(resp_main, parent_props[sk].property_address)

        # Each of the 19 subcategory tables displays only its matching Status record and excludes parent Status records
        for sub_key, cfg in SUBCATEGORY_MAP.items():
            sk = cfg['sheet_key']
            resp_sub = self.client.get(reverse('dashboard') + f'?sheet={sk}&subcategory={sub_key}')
            self.assertEqual(resp_sub.status_code, 200)
            self.assertContains(resp_sub, sub_props[sub_key].property_address)
            self.assertContains(resp_sub, '<span class="badge bg-primary fs-6">1 Records</span>')
            self.assertNotContains(resp_sub, parent_props[sk].property_address)
            for other_key, other_prop in sub_props.items():
                if other_key != sub_key:
                    self.assertNotContains(resp_sub, other_prop.property_address)

        # Editing an existing legacy parent-status record preserves its current status in the form dropdown
        legacy_form = PropertyForm(instance=parent_props['ready_for_rehab'])
        self.assertIn(('ReadyToRehab', 'ReadyToRehab'), legacy_form.fields['status'].widget.choices)

    def test_buy_pending_regression(self):
        """Verify Buy Pending navigation, URL, filtering, counts, sorting, and Add/Edit/Delete remain unchanged."""
        Property.objects.create(llc_name='BP Co 2', property_address='200 Buy Pending Rd', status='Buy Pending', price=120000)
        Property.objects.create(llc_name='BP Co 1', property_address='100 Buy Pending Rd', status='Buy Pending', price=100000)
        Property.objects.create(llc_name='Sub Co', property_address='300 Rehab Sub Rd', status='Rehab Full Rehab')

        bp_url = reverse('dashboard') + '?sheet=buy_pending&status=active&sort=PropertyID'
        resp = self.client.get(bp_url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '?sheet=buy_pending&status=active&sort=PropertyID')
        self.assertContains(resp, '100 Buy Pending Rd')
        self.assertContains(resp, '200 Buy Pending Rd')
        self.assertNotContains(resp, '300 Rehab Sub Rd')
        self.assertContains(resp, '<span class="badge bg-primary fs-6">2 Records</span>')

        resp_add = self.client.post(reverse('sheet_property_add', kwargs={'sheet': 'buy_pending'}), {
            'property_address': '300 Buy Pending Rd',
            'status': 'Buy Pending',
            'price': '150000.00',
        })
        self.assertEqual(resp_add.status_code, 302)
        p3 = Property.objects.get(property_address='300 Buy Pending Rd')
        orig_id = p3.PropertyID

        resp_edit = self.client.post(reverse('sheet_property_change', kwargs={'sheet': 'buy_pending', 'pk': p3.pk}), {
            'property_address': '300 Buy Pending Updated',
            'status': 'Buy Pending',
            'price': '160000.00',
        })
        self.assertEqual(resp_edit.status_code, 302)
        p3.refresh_from_db()
        self.assertEqual(p3.PropertyID, orig_id)
        self.assertEqual(p3.property_address, '300 Buy Pending Updated')

        resp_del = self.client.post(reverse('sheet_property_delete', kwargs={'sheet': 'buy_pending', 'pk': p3.pk}))
        self.assertEqual(resp_del.status_code, 302)
        self.assertFalse(Property.objects.filter(pk=p3.pk).exists())

    def test_property_creation_success_messages_all_20_locations_and_portfolio(self):
        """Verify exact success message for all 19 subcategories, Buy Pending, and direct Portfolio creation."""
        from properties.sheet_config import SUBCATEGORY_MAP

        self.assertEqual(len(SUBCATEGORY_MAP), 19)

        # 1. All 19 subcategories
        for idx, (sub_key, cfg) in enumerate(SUBCATEGORY_MAP.items(), start=1):
            addr = f'Msg Sub {idx} {sub_key}'
            add_url = reverse('sheet_property_add', kwargs={'sheet': cfg['sheet_key']}) + f'?subcategory={sub_key}'
            resp = self.client.post(
                add_url,
                {
                    'property_address': addr,
                    'status': cfg['status_values'][0],
                    'subcategory': sub_key,
                },
                follow=True,
            )
            self.assertEqual(resp.status_code, 200)
            prop = Property.objects.get(property_address=addr)
            expected_msg = f"Property #{prop.PropertyID} created successfully in '{cfg['name']}' and Portfolio."
            msgs = [str(m) for m in resp.context['messages']]
            self.assertIn(expected_msg, msgs)

        # 2. Buy Pending
        bp_addr = 'Msg Buy Pending St'
        resp_bp = self.client.post(
            reverse('sheet_property_add', kwargs={'sheet': 'buy_pending'}),
            {
                'property_address': bp_addr,
                'status': 'Buy Pending',
            },
            follow=True,
        )
        self.assertEqual(resp_bp.status_code, 200)
        bp_prop = Property.objects.get(property_address=bp_addr)
        bp_msgs = [str(m) for m in resp_bp.context['messages']]
        self.assertIn(f"Property #{bp_prop.PropertyID} created successfully in 'Buy Pending' and Portfolio.", bp_msgs)

        # 3. Direct Portfolio creation (both sheet_property_add('portfolio') and property_add)
        port_addr = 'Msg Direct Portfolio St'
        resp_port = self.client.post(
            reverse('sheet_property_add', kwargs={'sheet': 'portfolio'}),
            {
                'property_address': port_addr,
                'status': 'Sold ASIS',
            },
            follow=True,
        )
        self.assertEqual(resp_port.status_code, 200)
        port_prop = Property.objects.get(property_address=port_addr)
        port_msgs = [str(m) for m in resp_port.context['messages']]
        self.assertIn(f"Property #{port_prop.PropertyID} created successfully in 'Portfolio'.", port_msgs)
        self.assertNotIn(f"Property #{port_prop.PropertyID} created successfully in 'Portfolio' and Portfolio.", port_msgs)

        port_addr2 = 'Msg Generic Portfolio St'
        resp_port2 = self.client.post(
            reverse('property_add'),
            {
                'property_address': port_addr2,
                'status': 'Active Full Rehab',
            },
            follow=True,
        )
        self.assertEqual(resp_port2.status_code, 200)
        port_prop2 = Property.objects.get(property_address=port_addr2)
        port_msgs2 = [str(m) for m in resp_port2.context['messages']]
        self.assertIn(f"Property #{port_prop2.PropertyID} created successfully in 'Portfolio'.", port_msgs2)

    def test_add_property_forms_status_dropdown_excludes_parent_names(self):
        """Verify all Add Property forms display Buy Pending + subcategory statuses and exclude parent navigation names."""
        from properties.sheet_config import SHEET_KEYS, SUBCATEGORY_MAP

        parent_names = {'ReadyToRehab', 'Rehab', 'Active', 'Sale Pending', 'Sold'}
        urls_to_check = [reverse('property_add')]
        urls_to_check.extend(reverse('sheet_property_add', kwargs={'sheet': sk}) for sk in SHEET_KEYS)
        urls_to_check.extend(
            reverse('sheet_property_add', kwargs={'sheet': cfg['sheet_key']}) + f'?subcategory={sub_key}'
            for sub_key, cfg in SUBCATEGORY_MAP.items()
        )

        for url in urls_to_check:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            if url != reverse('property_add'):
                self.assertNotContains(resp, 'Add Property &mdash;')
                self.assertNotContains(resp, 'Excel Sheet Layout')
                self.assertNotContains(resp, 'CR Master')
            choices = [c[0] for c in resp.context['form'].fields['status'].widget.choices if c[0]]
            for parent in parent_names:
                self.assertNotIn(parent, choices, f"Parent status '{parent}' should not be in dropdown for {url}")
            self.assertIn('Buy Pending', choices)
            for cfg in SUBCATEGORY_MAP.values():
                self.assertIn(cfg['status_values'][0], choices)

    def test_add_property_forms_synced_with_table_columns(self):
        """Verify all navigation table columns are present in their Add Property forms and save to Portfolio."""
        col_to_form_field = {'crew_name': 'Crew', 'rehab_cost': 'RehabBudget'}
        for sk in SHEET_KEYS:
            cfg = SHEET_CONFIGS[sk]
            form_fields = set(get_sheet_property_form_class(sk).Meta.fields)
            for col in cfg['columns']:
                f = col['field']
                if f == 'PropertyID':
                    continue
                expected_field = col_to_form_field.get(f, f)
                self.assertIn(expected_field, form_fields, f"Missing '{expected_field}' in '{sk}' form")

        # Save Crew & RehabBudget via Rehab Add Property form and verify in Rehab & Portfolio tables
        resp = self.client.post(
            reverse('sheet_property_add', kwargs={'sheet': 'rehab'}) + '?subcategory=rehab_full_rehab',
            {
                'Crew': 'Alpha Crew',
                'property_address': '901 Synced Columns Ave',
                'status': 'Rehab Full Rehab',
                'RehabBudget': '27500.00',
                'subcategory': 'rehab_full_rehab',
            },
        )
        self.assertEqual(resp.status_code, 302)
        prop = Property.objects.get(property_address='901 Synced Columns Ave')
        self.assertEqual(prop.Crew, 'Alpha Crew')
        self.assertEqual(float(prop.RehabBudget), 27500.00)

        resp_rehab = self.client.get(reverse('dashboard') + '?sheet=rehab&subcategory=rehab_full_rehab')
        self.assertContains(resp_rehab, 'Alpha Crew')
        self.assertContains(resp_rehab, '$27,500.00')

        # Check 10-column table rendering on Sold ASIS and Portfolio with NULL fields
        Property.objects.create(
            PropertyID=81,
            llc_name='Nandireddy LLC',
            property_address='302 Main St, Shirley, IN 47384',
            buy_date='2025-08-08',
            buy_title='Hocker',
            seller='VR',
            lender='Cash',
            status='Sold ASIS',
            price=35000.00,
        )
        for url in [
            reverse('dashboard') + '?sheet=portfolio',
            reverse('dashboard') + '?sheet=sold',
            reverse('dashboard') + '?sheet=sold&subcategory=sold_asis',
        ]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, '302 Main St, Shirley, IN 47384')
            self.assertContains(resp, 'Nandireddy LLC')
            self.assertContains(resp, 'Sold ASIS')

        resp_port = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertContains(resp_port, '<span class="badge bg-primary fs-6">')
        self.assertContains(resp_port, 'Alpha Crew')
        self.assertContains(resp_port, '$27,500.00')


class RoleBasedAccessControlTests(TestCase):
    """Verify ADMIN, SALES, and HR role-based permissions in UI and backend views."""

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='rbac_admin',
            email='admin@ops.local',
            password='password123',
        )
        self.sales = User.objects.create_user(
            username='rbac_sales',
            email='sales@ops.local',
            password='password123',
        )
        self.sales.set_role(User.ROLE_SALES)
        self.hr = User.objects.create_user(
            username='rbac_hr',
            email='hr@ops.local',
            password='password123',
        )
        self.hr.set_role(User.ROLE_HR)
        self.prop = Property.objects.create(
            llc_name='RBAC LLC',
            property_address='500 RBAC Blvd',
            status='Sold ASIS',
            price=125000.00,
        )
        self.client = Client()

    def test_admin_has_full_access(self):
        from properties.sheet_config import SHEET_KEYS, SUBCATEGORY_MAP
        self.client.force_login(self.admin)
        self.assertTrue(self.admin.is_admin_role)

        # All main sheets and subcategories accessible
        for sk in SHEET_KEYS:
            resp = self.client.get(reverse('dashboard') + f'?sheet={sk}')
            self.assertEqual(resp.status_code, 200)
        for sub_key, cfg in SUBCATEGORY_MAP.items():
            resp = self.client.get(reverse('dashboard') + f"?sheet={cfg['sheet_key']}&subcategory={sub_key}")
            self.assertEqual(resp.status_code, 200)

        # Portfolio shows Add New Property, Edit, Delete, and Manage Users
        resp_port = self.client.get(reverse('dashboard'))
        self.assertContains(resp_port, 'Add New Property')
        self.assertContains(resp_port, 'Edit')
        self.assertContains(resp_port, 'Delete')
        self.assertContains(resp_port, 'Manage Users')

        # Manage Users accessible
        self.assertEqual(self.client.get(reverse('manage_users')).status_code, 200)

    def _assert_readonly_portfolio_only(self, user):
        from properties.sheet_config import SHEET_KEYS, SUBCATEGORY_MAP
        self.client.force_login(user)

        # Portfolio is accessible read-only
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '500 RBAC Blvd')
        self.assertNotContains(resp, 'Add New Property')
        self.assertNotContains(resp, 'Manage Users')
        self.assertNotContains(resp, 'btn-action-edit')
        self.assertNotContains(resp, 'btn-action-delete')
        self.assertNotContains(resp, 'Buy Pending')
        self.assertNotContains(resp, 'Ready For Rehab')

        # Property detail is readable, but edit/delete buttons are hidden
        resp_detail = self.client.get(reverse('property_detail', kwargs={'pk': self.prop.pk}))
        self.assertEqual(resp_detail.status_code, 200)
        self.assertContains(resp_detail, '500 RBAC Blvd')
        self.assertNotContains(resp_detail, 'Edit Property')
        self.assertNotContains(resp_detail, 'btn-outline-danger')

        # Restricted sheets return 403
        for sk in SHEET_KEYS:
            if sk != 'portfolio':
                r = self.client.get(reverse('dashboard') + f'?sheet={sk}')
                self.assertEqual(r.status_code, 403, f"Expected 403 for sheet={sk}")

        # All 19 subcategories (query param and URL route) return 403
        for sub_key, cfg in SUBCATEGORY_MAP.items():
            r1 = self.client.get(reverse('dashboard') + f"?sheet={cfg['sheet_key']}&subcategory={sub_key}")
            self.assertEqual(r1.status_code, 403)
            r2 = self.client.get(reverse('subcategory_dashboard', kwargs={'subcategory': sub_key}))
            self.assertEqual(r2.status_code, 403)

        # Add, Edit, Delete, and User Management endpoints return 403
        forbidden_get_urls = [
            reverse('property_add'),
            reverse('sheet_property_add', kwargs={'sheet': 'portfolio'}),
            reverse('sheet_property_change', kwargs={'sheet': 'portfolio', 'pk': self.prop.pk}),
            reverse('property_edit', kwargs={'pk': self.prop.pk}),
            reverse('property_detail', kwargs={'pk': self.prop.pk}) + '?edit=true',
            reverse('manage_users'),
            reverse('user_create'),
            reverse('user_edit', kwargs={'pk': self.sales.pk}),
        ]
        for url in forbidden_get_urls:
            self.assertEqual(self.client.get(url).status_code, 403, f"Expected 403 GET for {url}")

        forbidden_post_urls = [
            reverse('property_add'),
            reverse('sheet_property_add', kwargs={'sheet': 'portfolio'}),
            reverse('sheet_property_change', kwargs={'sheet': 'portfolio', 'pk': self.prop.pk}),
            reverse('sheet_property_delete', kwargs={'sheet': 'portfolio', 'pk': self.prop.pk}),
            reverse('property_delete', kwargs={'pk': self.prop.pk}),
            reverse('property_detail', kwargs={'pk': self.prop.pk}),
            reverse('user_create'),
        ]
        for url in forbidden_post_urls:
            self.assertEqual(self.client.post(url, {'property_address': 'Hack'}).status_code, 403, f"Expected 403 POST for {url}")

        # Verify property record was not modified or deleted
        self.assertTrue(Property.objects.filter(pk=self.prop.pk, property_address='500 RBAC Blvd').exists())

    def test_sales_role_portfolio_readonly_and_403_restrictions(self):
        self._assert_readonly_portfolio_only(self.sales)

    def test_hr_role_portfolio_readonly_and_403_restrictions(self):
        self._assert_readonly_portfolio_only(self.hr)
