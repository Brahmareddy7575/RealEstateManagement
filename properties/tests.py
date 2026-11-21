from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from properties.models import Property, PropertyDocument, PropertyUpdate, PropertyExpense, PropertyAssignment
from properties.sheet_config import SHEET_KEYS, SHEET_CONFIGS
from properties.forms import get_sheet_property_form_class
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
            stage_status='buy_pending',
            in_portfolio=True,
            updated_by=self.user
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
            stage_status='portfolio',
            updated_by=self.user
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
            stage_status='buy_pending',
            is_deleted=True,
            updated_by=self.user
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
        p_port = Property.objects.create(llc_name='Port Co', property_address='1 Port St', in_portfolio=True, stage_status='portfolio')
        p_buy = Property.objects.create(llc_name='Buy Co', property_address='10 Buy St', stage_status='buy_pending')
        p_ready = Property.objects.create(llc_name='Ready Co', property_address='60 Ready St', stage_status='ready_for_rehab')
        p_rehab = Property.objects.create(llc_name='Rehab Co', property_address='20 Rehab St', stage_status='rehab')
        p_close = Property.objects.create(llc_name='Close Co', property_address='50 Close St', stage_status='close_to_finish')
        p_active = Property.objects.create(llc_name='Active Co', property_address='40 Active St', stage_status='active')
        p_sale_pend = Property.objects.create(llc_name='SalePend Co', property_address='70 Sale St', stage_status='sale_pending')
        p_sold = Property.objects.create(llc_name='Sold Co', property_address='30 Sold St', stage_status='sold')

        # Filter: Portfolio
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
            'stage_status': 'rehab',
            'crew_name': 'Joseph',
            'price': '450000.00',
            'rehab_cost': '25000.00',
        })
        self.assertEqual(response.status_code, 302)
        new_prop = Property.objects.get(llc_name='Gamma Properties LLC')
        self.assertEqual(new_prop.updated_by, self.user)
        self.assertEqual(float(new_prop.price), 450000.00)
        self.assertEqual(new_prop.crew_name, 'Joseph')
        self.assertEqual(new_prop.stage_status, 'rehab')

    def test_property_detail(self):
        response = self.client.get(reverse('property_detail', kwargs={'pk': self.property.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alpha LLC')
        self.assertContains(response, f"#{self.property.PropertyID}")

    def test_property_detail_actions(self):
        response = self.client.get(reverse('property_detail', kwargs={'pk': self.property.pk}))
        self.assertEqual(response.status_code, 200)
        # Edit Property action button is present
        edit_url = reverse('sheet_property_change', kwargs={'sheet': self.property.stage_status, 'pk': self.property.pk})
        self.assertContains(response, edit_url)
        # Delete action button is present
        delete_url = reverse('sheet_property_delete', kwargs={'sheet': self.property.stage_status, 'pk': self.property.pk})
        self.assertContains(response, delete_url)
        # Back to Dashboard button is present
        self.assertContains(response, 'Back to Dashboard')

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

    def test_sheet_property_delete_soft_deletes_and_requires_post(self):
        delete_url = reverse('sheet_property_delete', kwargs={'sheet': 'buy_pending', 'pk': self.property.pk})
        
        # GET request is blocked (HTTP 405 Method Not Allowed)
        get_resp = self.client.get(delete_url)
        self.assertEqual(get_resp.status_code, 405)
        self.property.refresh_from_db()
        self.assertFalse(self.property.is_deleted)

        # POST request soft-deletes the record
        post_resp = self.client.post(delete_url)
        self.assertEqual(post_resp.status_code, 302)
        self.assertIn('sheet=buy_pending', post_resp.url)
        self.property.refresh_from_db()
        self.assertTrue(self.property.is_deleted)

    def test_portfolio_sale_price_and_sale_date_table_and_edit(self):
        # Create a portfolio property
        port_prop = Property.objects.create(
            llc_name='Crown Holdings LLC',
            property_address='777 Ocean Ave',
            price=500000.00,
            buy_date=date(2024, 6, 1),
            stage_status='portfolio',
            in_portfolio=True,
            updated_by=self.user
        )

        # 1. View Portfolio table - SalePrice and SaleDate headers present, empty values render as '-'
        resp = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'SalePrice')
        self.assertContains(resp, 'SaleDate')
        self.assertContains(resp, '777 Ocean Ave')

        # 2. Edit Portfolio property with SalePrice and SaleDate
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'portfolio', 'pk': port_prop.pk})
        get_resp = self.client.get(edit_url)
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'SalePrice')
        self.assertContains(get_resp, 'SaleDate')

        post_resp = self.client.post(edit_url, {
            'property_address': '777 Ocean Ave',
            'llc_name': 'Crown Holdings LLC',
            'buy_date': '2024-06-01',
            'buy_title': 'Title OK',
            'sell_title': 'Sell OK',
            'seller': 'Smith',
            'lender': 'Chase',
            'status': 'Sold-Portfolio',
            'price': '500000.00',
            'sale_price': '625000.00',
            'sell_date': '2025-03-15',
            'x_price': '650000.00',
            'arv': '700000.00',
            'lending': '400000.00',
            'buyer_part': '100000.00',
            'lender_part': '400000.00',
        })
        self.assertEqual(post_resp.status_code, 302)
        self.assertIn('sheet=portfolio', post_resp.url)

        # 3. Verify in DB
        port_prop.refresh_from_db()
        self.assertEqual(float(port_prop.sale_price), 625000.00)
        self.assertEqual(port_prop.sell_date.strftime('%Y-%m-%d'), '2025-03-15')

        # 4. Verify formatted output on Portfolio dashboard table
        resp_after = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertContains(resp_after, '$625,000.00')
        self.assertContains(resp_after, '03/15/2025')

    def test_ready_for_rehab_status_column_and_edit(self):
        # Create a Ready for Rehab property
        rehab_prop = Property.objects.create(
            property_address='456 Market St',
            rehab_type='Touchups',
            price=180000.00,
            buy_date=date(2025, 2, 1),
            stage_status='ready_for_rehab',
            in_portfolio=True,
            updated_by=self.user
        )

        # 1. View Ready for Rehab table - Status header present
        resp = self.client.get(reverse('dashboard') + '?sheet=ready_for_rehab')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Status')

        # 2. Edit Ready for Rehab property to update status
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'ready_for_rehab', 'pk': rehab_prop.pk})
        get_resp = self.client.get(edit_url)
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Decision Pending')
        self.assertContains(get_resp, 'name="ready_for_rehab_status"')

        post_resp = self.client.post(edit_url, {
            'rehab_type': 'Full Rehab',
            'property_address': '456 Market St',
            'ready_for_rehab_status': 'Scope Assessment',
            'buy_date': '2025-02-01',
            'buy_title': 'Clean',
            'seller': 'Jones',
            'lender': 'Kiavi',
            'llc_name': 'Market LLC',
            'price': '180000.00',
            'rehab_cost': '35000.00',
            'arv': '260000.00',
        })
        self.assertEqual(post_resp.status_code, 302)
        self.assertIn('sheet=ready_for_rehab', post_resp.url)

        # 3. Verify in DB
        rehab_prop.refresh_from_db()
        self.assertEqual(rehab_prop.ready_for_rehab_status, 'Scope Assessment')
        self.assertEqual(rehab_prop.rehab_type, 'Full Rehab')

        # 4. Verify status renders in Ready for Rehab table
        resp_after = self.client.get(reverse('dashboard') + '?sheet=ready_for_rehab')
        self.assertContains(resp_after, 'Scope Assessment')

    def test_rehab_status_column_and_edit(self):
        # Create a Rehab property
        rehab_prop = Property.objects.create(
            property_address='789 Builder Lane',
            crew_name='Elite Contractors',
            price=220000.00,
            buy_date=date(2025, 3, 1),
            stage_status='rehab',
            updated_by=self.user
        )

        # 1. View Rehab table - Status header present
        resp = self.client.get(reverse('dashboard') + '?sheet=rehab')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Status')

        # 2. Edit Rehab property to update status
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'rehab', 'pk': rehab_prop.pk})
        get_resp = self.client.get(edit_url)
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Elite Contractors')
        self.assertContains(get_resp, 'name="rehab_status"')

        post_resp = self.client.post(edit_url, {
            'crew_name': 'Elite Contractors',
            'property_address': '789 Builder Lane',
            'rehab_status': 'Drywall & Paint',
            'buy_date': '2025-03-01',
            'buy_title': 'Clear',
            'seller': 'Smith',
            'lender': 'Finance Corp',
            'llc_name': 'Rehab LLC',
            'price': '220000.00',
            'rehab_cost': '45000.00',
            'arv': '320000.00',
        })
        self.assertEqual(post_resp.status_code, 302)
        self.assertIn('sheet=rehab', post_resp.url)

        # 3. Verify in DB
        rehab_prop.refresh_from_db()
        self.assertEqual(rehab_prop.rehab_status, 'Drywall & Paint')

        # 4. Verify status renders in Rehab table
        resp_after = self.client.get(reverse('dashboard') + '?sheet=rehab')
        self.assertContains(resp_after, 'Drywall &amp; Paint')

    def test_independent_status_ready_for_rehab_and_rehab(self):
        prop = Property.objects.create(
            property_address='999 Dual Status Blvd',
            ready_for_rehab_status='Estimating / Bidding',
            rehab_status='Demolition',
            stage_status='rehab',
            updated_by=self.user
        )

        # Update via Ready for Rehab form - should NOT change rehab_status
        edit_ready_url = reverse('sheet_property_change', kwargs={'sheet': 'ready_for_rehab', 'pk': prop.pk})
        self.client.post(edit_ready_url, {
            'property_address': '999 Dual Status Blvd',
            'ready_for_rehab_status': 'Contractor Assigned',
        })
        prop.refresh_from_db()
        self.assertEqual(prop.ready_for_rehab_status, 'Contractor Assigned')
        self.assertEqual(prop.rehab_status, 'Demolition')  # Unchanged!

        # Update via Rehab form - should NOT change ready_for_rehab_status
        edit_rehab_url = reverse('sheet_property_change', kwargs={'sheet': 'rehab', 'pk': prop.pk})
        self.client.post(edit_rehab_url, {
            'property_address': '999 Dual Status Blvd',
            'rehab_status': 'Rough-In (Plumbing/Electric)',
        })
        prop.refresh_from_db()
        self.assertEqual(prop.ready_for_rehab_status, 'Contractor Assigned')  # Unchanged!
        self.assertEqual(prop.rehab_status, 'Rough-In (Plumbing/Electric)')

    def test_sheets_are_independent_add_does_not_affect_other_sheets(self):
        # Capture counts of each sheet before addition
        port_count_before = Property.objects.filter(stage_status='portfolio', is_deleted=False).count()
        rehab_count_before = Property.objects.filter(stage_status='rehab', is_deleted=False).count()

        # Add a property directly to the Rehab sheet
        add_url = reverse('sheet_property_add', kwargs={'sheet': 'rehab'})
        post_resp = self.client.post(add_url, {
            'property_address': '101 Isolated Rehab Rd',
            'crew_name': 'Solo Crew',
            'rehab_status': 'Plumbing Phase 1',
            'price': '300000.00',
        })
        self.assertEqual(post_resp.status_code, 302)

        # Verify property belongs ONLY to rehab
        created_prop = Property.objects.get(property_address='101 Isolated Rehab Rd')
        self.assertEqual(created_prop.stage_status, 'rehab')

        # Rehab count increased by 1
        self.assertEqual(
            Property.objects.filter(stage_status='rehab', is_deleted=False).count(),
            rehab_count_before + 1
        )
        # Portfolio count is COMPLETELY UNCHANGED
        self.assertEqual(
            Property.objects.filter(stage_status='portfolio', is_deleted=False).count(),
            port_count_before
        )

        # Appears in Rehab sheet view
        resp_rehab = self.client.get(reverse('dashboard') + '?sheet=rehab')
        self.assertContains(resp_rehab, '101 Isolated Rehab Rd')

        # Does NOT appear in Portfolio sheet view
        resp_port = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertNotContains(resp_port, '101 Isolated Rehab Rd')

    def test_sheets_are_independent_edit_does_not_affect_other_sheets(self):
        buy_prop = Property.objects.create(
            property_address='202 Buy Pending Way',
            stage_status='buy_pending',
            price=250000.00,
            updated_by=self.user
        )
        port_count_before = Property.objects.filter(stage_status='portfolio', is_deleted=False).count()

        # Edit the property in Buy Pending
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'buy_pending', 'pk': buy_prop.pk})
        post_resp = self.client.post(edit_url, {
            'property_address': '202 Buy Pending Way Updated',
            'price': '265000.00',
        })
        self.assertEqual(post_resp.status_code, 302)

        # Property remains strictly in buy_pending
        buy_prop.refresh_from_db()
        self.assertEqual(buy_prop.stage_status, 'buy_pending')
        self.assertEqual(buy_prop.property_address, '202 Buy Pending Way Updated')

        # Portfolio count remains unchanged
        self.assertEqual(
            Property.objects.filter(stage_status='portfolio', is_deleted=False).count(),
            port_count_before
        )
        # Does not appear in Portfolio
        resp_port = self.client.get(reverse('dashboard') + '?sheet=portfolio')
        self.assertNotContains(resp_port, '202 Buy Pending Way Updated')

    def test_sheets_are_independent_delete_does_not_affect_other_sheets(self):
        ready_prop = Property.objects.create(
            property_address='303 Ready Delete St',
            stage_status='ready_for_rehab',
            updated_by=self.user
        )
        other_prop = Property.objects.create(
            property_address='404 Active Safe St',
            stage_status='active',
            updated_by=self.user
        )

        # Delete the ready_for_rehab property
        del_url = reverse('sheet_property_delete', kwargs={'sheet': 'ready_for_rehab', 'pk': ready_prop.pk})
        post_resp = self.client.post(del_url)
        self.assertEqual(post_resp.status_code, 302)

        # ready_prop is soft deleted
        ready_prop.refresh_from_db()
        self.assertTrue(ready_prop.is_deleted)

        # other_prop is completely unaffected
        other_prop.refresh_from_db()
        self.assertFalse(other_prop.is_deleted)

    def test_status_fields_accept_free_text_without_fixed_dropdown_choices(self):
        # 1. Custom status in Ready for Rehab
        ready_url = reverse('sheet_property_add', kwargs={'sheet': 'ready_for_rehab'})
        self.client.post(ready_url, {
            'property_address': '505 Custom Status Ready',
            'ready_for_rehab_status': 'Custom Free Text Status - Bidding 2026',
        })
        ready_prop = Property.objects.get(property_address='505 Custom Status Ready')
        self.assertEqual(ready_prop.ready_for_rehab_status, 'Custom Free Text Status - Bidding 2026')

        # 2. Custom status in Rehab
        rehab_url = reverse('sheet_property_add', kwargs={'sheet': 'rehab'})
        self.client.post(rehab_url, {
            'property_address': '606 Custom Status Rehab',
            'rehab_status': 'Non-Standard Phase: Waiting for HVAC Parts',
        })
        rehab_prop = Property.objects.get(property_address='606 Custom Status Rehab')
        self.assertEqual(rehab_prop.rehab_status, 'Non-Standard Phase: Waiting for HVAC Parts')

        # 3. Custom status in Portfolio
        port_url = reverse('sheet_property_add', kwargs={'sheet': 'portfolio'})
        self.client.post(port_url, {
            'property_address': '707 Custom Status Portfolio',
            'status': 'Rented to Corporate Tenant',
        })
        port_prop = Property.objects.get(property_address='707 Custom Status Portfolio')
        self.assertEqual(port_prop.status, 'Rented to Corporate Tenant')
        self.assertEqual(port_prop.stage_status, 'portfolio')

    def test_portfolio_sale_date_validation(self):
        port_prop = Property.objects.create(
            llc_name='Validation LLC',
            property_address='888 Pine St',
            buy_date=date(2025, 6, 1),
            stage_status='portfolio',
            in_portfolio=True,
            updated_by=self.user
        )
        edit_url = reverse('sheet_property_change', kwargs={'sheet': 'portfolio', 'pk': port_prop.pk})
        post_resp = self.client.post(edit_url, {
            'property_address': '888 Pine St',
            'buy_date': '2025-06-01',
            'sell_date': '2025-05-01',  # Earlier than buy_date
        })
        self.assertEqual(post_resp.status_code, 200)
        self.assertFormError(post_resp.context['form'], 'sell_date', 'Sale/Sell date cannot be earlier than buy date.')

    def test_property_soft_delete_and_restore(self):
        # Soft delete
        del_resp = self.client.post(reverse('property_delete', kwargs={'pk': self.property.pk}))
        self.assertEqual(del_resp.status_code, 302)
        self.property.refresh_from_db()
        self.assertTrue(self.property.is_deleted)

        # Restore
        res_resp = self.client.post(reverse('property_restore', kwargs={'pk': self.property.pk}))
        self.assertEqual(res_resp.status_code, 302)
        self.property.refresh_from_db()
        self.assertFalse(self.property.is_deleted)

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

    # =========================================================================
    # Property Document URL Removal & Model Preservation Tests
    # =========================================================================
    def test_property_document_urls_removed(self):
        from django.urls.exceptions import NoReverseMatch
        for url_name in ['document_upload', 'document_view', 'document_download', 'document_delete']:
            with self.assertRaises(NoReverseMatch):
                reverse(url_name, kwargs={'pk': 1} if url_name != 'document_upload' else None)

        self.assertEqual(self.client.get('/properties/documents/upload/').status_code, 404)
        self.assertEqual(self.client.get('/properties/documents/1/view/').status_code, 404)
        self.assertEqual(self.client.get('/properties/documents/1/download/').status_code, 404)
        self.assertEqual(self.client.post('/properties/documents/1/delete/').status_code, 404)

    def test_property_detail_and_dashboard_have_no_document_links(self):
        dash_resp = self.client.get(reverse('dashboard'))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertNotContains(dash_resp, 'Property Documents')
        self.assertNotContains(dash_resp, 'tab=documents')

        detail_resp = self.client.get(reverse('property_detail', kwargs={'pk': self.property.pk}))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertNotContains(detail_resp, 'Attached Documents')
        self.assertNotContains(detail_resp, 'Attach Document')

    def test_property_document_model_preserved(self):
        dummy_file = SimpleUploadedFile("sample.txt", b"Sample content", content_type="text/plain")
        doc = PropertyDocument.objects.create(
            property=self.property,
            document_name='Preserved Doc',
            document_type='Contract',
            file=dummy_file,
            uploaded_by=self.user
        )
        self.assertEqual(doc.property, self.property)
        self.assertEqual(doc.document_name, 'Preserved Doc')
        self.assertTrue(PropertyDocument.objects.filter(pk=doc.pk).exists())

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
