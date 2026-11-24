from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from properties.models import Property, PropertyDocument, PropertyUpdate, PropertyExpense, PropertyAssignment
from properties.sheet_config import SHEET_KEYS, SHEET_CONFIGS, get_sheet_config
from properties.forms import get_sheet_property_form_class, BuyPendingPropertyForm, PortfolioPropertyForm, STATUS_CHOICES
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
        # All 8 sheets are present in navigation
        self.assertContains(response, 'Portfolio')
        self.assertContains(response, 'Buy Pending')
        self.assertContains(response, 'Ready for Rehab')
        self.assertContains(response, 'Rehab')
        self.assertContains(response, 'Close To Finish')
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
            is_deleted=True,
        )
        # Search LLC name
        resp = self.client.get(reverse('dashboard') + '?sheet=buy_pending&q_llc=Alpha')
        self.assertContains(resp, 'Alpha LLC')
        self.assertNotContains(resp, 'Beta Holdings')

        # Deleted status filter
        resp_del = self.client.get(reverse('dashboard') + '?sheet=buy_pending&status=deleted')
        self.assertContains(resp_del, 'Beta Holdings')
        self.assertNotContains(resp_del, 'Alpha LLC')

        # All status filter
        resp_all = self.client.get(reverse('dashboard') + '?sheet=buy_pending&status=all')
        self.assertContains(resp_all, 'Alpha LLC')
        self.assertContains(resp_all, 'Beta Holdings')

    def test_dashboard_eight_sheets_filtering(self):
        p_port = Property.objects.create(llc_name='Port Co', property_address='1 Port St', status='Active')
        p_buy = Property.objects.create(llc_name='Buy Co', property_address='10 Buy St', status='Buy Pending')
        p_ready = Property.objects.create(llc_name='Ready Co', property_address='60 Ready St', status='ReadyToRehab')
        p_rehab = Property.objects.create(llc_name='Rehab Co', property_address='20 Rehab St', status='Rehab')
        p_close = Property.objects.create(llc_name='Close Co', property_address='50 Close St', status='Close to Finish')
        p_active = Property.objects.create(llc_name='Active Co', property_address='40 Active St', status='Active')
        p_sale_pend = Property.objects.create(llc_name='SalePend Co', property_address='70 Sale St', status='Sale Pending')
        p_sold = Property.objects.create(llc_name='Sold Co', property_address='30 Sold St', status='Sold')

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

    def test_dropdown_contains_exact_five_options(self):
        """Verify that the dropdown options match the required five choices exactly."""
        expected_options = ['Buy Pending', 'Close to Finish', 'Active', 'Sale Pending', 'Sold']
        model_choices = [c[0] for c in STATUS_CHOICES]
        self.assertEqual(model_choices, expected_options)

        # Check in every sheet's form
        for sheet_key in SHEET_KEYS:
            form_class = get_sheet_property_form_class(sheet_key)
            form = form_class()
            self.assertIn('status', form.fields, f"Form for sheet '{sheet_key}' must have 'status' field")
            choices = [c[0] for c in form.fields['status'].widget.choices if c[0]]
            self.assertEqual(
                choices, expected_options,
                f"Form for sheet '{sheet_key}' status dropdown choices must match expected 5 options"
            )

    def test_status_values_saved_and_retrieved_correctly(self):
        """Verify that each of the 5 status options can be saved and retrieved from the database."""
        statuses = ['Buy Pending', 'Close to Finish', 'Active', 'Sale Pending', 'Sold']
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
        """Verify that GET requests to all 8 sheets render the 'Status' header in the HTML table."""
        for sheet_key in SHEET_KEYS:
            resp = self.client.get(reverse('dashboard') + f'?sheet={sheet_key}')
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'Status')

    def test_sheet_add_form_saves_selected_status_dropdown(self):
        """Verify adding a property through sheet add form saves chosen status."""
        add_url = reverse('sheet_property_add', kwargs={'sheet': 'buy_pending'})
        resp = self.client.post(add_url, {
            'property_address': '888 Add Status St',
            'status': 'Close to Finish',  # user selects from dropdown
            'llc_name': 'Add Status LLC',
            'price': '320000.00',
        })
        self.assertEqual(resp.status_code, 302)
        prop = Property.objects.get(property_address='888 Add Status St')
        self.assertEqual(prop.status, 'Close to Finish')

    def test_sheet_change_form_updates_status_dropdown(self):
        """Verify updating a property's status via sheet edit form."""
        prop = Property.objects.create(
            property_address='999 Edit Status St',
            status='Active',
            price=200000.00,
        )
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'active', 'pk': prop.pk})
        resp = self.client.post(edit_url, {
            'property_address': '999 Edit Status St',
            'status': 'Sold',  # Change status to Sold
            'price': '210000.00',
        })
        self.assertEqual(resp.status_code, 302)
        prop.refresh_from_db()
        self.assertEqual(prop.status, 'Sold')

    def test_existing_legacy_status_preserved(self):
        """Verify that existing property records with legacy statuses (e.g. ReadyToRehab) are preserved."""
        legacy_prop = Property.objects.create(
            property_address='777 Legacy Status Blvd',
            status='ReadyToRehab',
            price=150000.00,
        )
        retrieved = Property.objects.get(pk=legacy_prop.pk)
        self.assertEqual(retrieved.status, 'ReadyToRehab')

        # Form loads and includes existing legacy status
        form_class = get_sheet_property_form_class('ready_for_rehab')
        form = form_class(instance=retrieved)
        choice_keys = [c[0] for c in form.fields['status'].choices]
        self.assertIn('ReadyToRehab', choice_keys)


class AsisSheetsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='asistester',
            password='Password123!',
            email='asis@example.com'
        )
        self.client.login(username='asistester', password='Password123!')

        self.asis_pending_prop = Property.objects.create(
            llc_name='ASIS Pending LLC',
            property_address='101 Pending Way',
            buy_title='Clear',
            sell_title='Pending',
            seller='John Seller',
            lender='Hard Money',
            status='ASIS Pending',
            price=150000.00,
            arv=220000.00,
            lending=120000.00,
            buyer_part=30000.00,
            lender_part=120000.00,
            sale_price=210000.00,
        )

        self.asis_active_prop = Property.objects.create(
            llc_name='ASIS Active LLC',
            property_address='202 Active Blvd',
            buy_title='Clear',
            sell_title='Pending',
            seller='Mary Seller',
            lender='Private',
            status='ASIS Active',
            price=180000.00,
            arv=250000.00,
            lending=140000.00,
            buyer_part=40000.00,
            lender_part=140000.00,
            sale_price=245000.00,
        )

    def test_navigation_bars_contain_asis_pending_and_asis_active(self):
        """Verify Asis Pending and Asis Active appear in the navigation bar menu."""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Asis Pending')
        self.assertContains(response, 'Asis Active')

        nav_keys = [item['key'] for item in response.context['sheet_nav_items']]
        self.assertIn('asis_pending', nav_keys)
        self.assertIn('asis_active', nav_keys)

    def test_asis_pending_columns_order(self):
        """Verify Asis Pending contains all 16 columns in the exact requested order."""
        cfg = get_sheet_config('asis_pending')
        self.assertTrue(cfg.get('actions_first'))
        expected_fields = [
            'llc_name', 'property_address', 'buy_date', 'buy_title', 'sell_title',
            'seller', 'lender', 'status', 'price', 'arv', 'lending',
            'buyer_part', 'lender_part', 'sale_price', 'sell_date'
        ]
        actual_fields = [col['field'] for col in cfg['columns']]
        self.assertEqual(actual_fields, expected_fields)
        self.assertEqual(len(actual_fields) + 1, 16)  # Actions + 15 data columns = 16

    def test_asis_active_columns_order(self):
        """Verify Asis Active contains all 16 columns in the exact requested order."""
        cfg = get_sheet_config('asis_active')
        self.assertTrue(cfg.get('actions_first'))
        expected_fields = [
            'llc_name', 'property_address', 'buy_date', 'buy_title', 'sell_title',
            'seller', 'lender', 'status', 'price', 'arv', 'lending',
            'buyer_part', 'lender_part', 'sale_price', 'sell_date'
        ]
        actual_fields = [col['field'] for col in cfg['columns']]
        self.assertEqual(actual_fields, expected_fields)
        self.assertEqual(len(actual_fields) + 1, 16)  # Actions + 15 data columns = 16

    def test_asis_pending_and_active_data_filtering(self):
        """Verify correct properties appear in Asis Pending, Asis Active, and Portfolio."""
        # Asis Pending sheet
        resp_pending = self.client.get(reverse('dashboard') + '?sheet=asis_pending')
        self.assertEqual(resp_pending.status_code, 200)
        self.assertContains(resp_pending, '101 Pending Way')
        self.assertNotContains(resp_pending, '202 Active Blvd')

        # Asis Active sheet
        resp_active = self.client.get(reverse('dashboard') + '?sheet=asis_active')
        self.assertEqual(resp_active.status_code, 200)
        self.assertContains(resp_active, '202 Active Blvd')
        self.assertNotContains(resp_active, '101 Pending Way')

        # Portfolio sheet includes both
        resp_portfolio = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertContains(resp_portfolio, '101 Pending Way')
        self.assertContains(resp_portfolio, '202 Active Blvd')

    def test_asis_add_and_hard_delete(self):
        """Verify adding and hard-deleting a property on asis_pending sheet."""
        add_url = reverse('sheet_property_add', kwargs={'sheet': 'asis_pending'})
        post_data = {
            'llc_name': 'New ASIS LLC',
            'property_address': '303 New Asis St',
            'status': 'ASIS Pending',
            'price': '195000.00',
        }
        add_resp = self.client.post(add_url, post_data)
        self.assertEqual(add_resp.status_code, 302)
        new_prop = Property.objects.get(property_address='303 New Asis St')
        self.assertEqual(new_prop.status, 'ASIS Pending')

        # Hard delete
        del_url = reverse('sheet_property_delete', kwargs={'sheet': 'asis_pending', 'pk': new_prop.pk})
        del_resp = self.client.post(del_url)
        self.assertEqual(del_resp.status_code, 302)
        self.assertFalse(Property.objects.filter(pk=new_prop.pk).exists())
