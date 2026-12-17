from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

class AccountTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='superman',
            email='superman@ops.local',
            password='password123'
        )
        self.regular_user = User.objects.create_user(
            username='regularjoe',
            email='joe@ops.local',
            password='password123'
        )
        self.client = Client()
        self.client.force_login(self.admin)

    def test_manage_users_search(self):
        response = self.client.get(reverse('manage_users') + '?q=super')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'superman')

    def test_admin_self_edit_does_not_fail(self):
        # Admin editing their own profile (with disabled is_admin in HTML omitting the field)
        response = self.client.post(reverse('user_edit', kwargs={'pk': self.admin.pk}), {
            'email': 'super_new@ops.local',
            'first_name': 'Super',
            'last_name': 'Admin',
        })
        self.assertEqual(response.status_code, 302)
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.email, 'super_new@ops.local')
        self.assertTrue(self.admin.is_superuser)

    def test_admin_can_revoke_other_admin_privileges(self):
        other_admin = User.objects.create_superuser(
            username='otheradmin',
            email='other@ops.local',
            password='password123'
        )
        response = self.client.post(reverse('user_toggle_admin', kwargs={'pk': other_admin.pk}))
        self.assertEqual(response.status_code, 302)
        other_admin.refresh_from_db()
        self.assertFalse(other_admin.is_superuser)
        self.assertFalse(other_admin.is_staff)
        self.assertEqual(other_admin.effective_role, User.ROLE_SALES)

    def test_admin_can_create_non_admin_user_without_role_field(self):
        resp_get = self.client.get(reverse('user_create'))
        self.assertEqual(resp_get.status_code, 200)
        self.assertNotIn('role', resp_get.context['form'].fields)
        self.assertNotContains(resp_get, 'id_role')

        resp_post = self.client.post(reverse('user_create'), {
            'username': 'salesuser1',
            'password': 'password123',
            'email': 'sales1@ops.local',
        })
        self.assertEqual(resp_post.status_code, 302)
        sales_u = User.objects.get(username='salesuser1')
        self.assertEqual(sales_u.effective_role, User.ROLE_SALES)
        self.assertFalse(sales_u.is_superuser)

    def test_toggle_login_access(self):
        # Disable login
        response = self.client.post(reverse('user_toggle_login', kwargs={'pk': self.regular_user.pk}))
        self.assertEqual(response.status_code, 302)
        self.regular_user.refresh_from_db()
        self.assertFalse(self.regular_user.is_active)

        # Re-enable login
        response = self.client.post(reverse('user_toggle_login', kwargs={'pk': self.regular_user.pk}))
        self.assertEqual(response.status_code, 302)
        self.regular_user.refresh_from_db()
        self.assertTrue(self.regular_user.is_active)

    def test_cannot_disable_own_login_or_delete_self(self):
        # Toggle login on self
        resp_toggle = self.client.post(reverse('user_toggle_login', kwargs={'pk': self.admin.pk}))
        self.assertEqual(resp_toggle.status_code, 302)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

        # Delete self
        resp_del = self.client.post(reverse('user_delete', kwargs={'pk': self.admin.pk}))
        self.assertEqual(resp_del.status_code, 302)
        self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())

    def test_user_reset_password(self):
        response = self.client.post(reverse('user_reset_password', kwargs={'pk': self.regular_user.pk}), {
            'password': 'newpassword123',
        })
        self.assertEqual(response.status_code, 302)
        self.regular_user.refresh_from_db()
        self.assertTrue(self.regular_user.check_password('newpassword123'))

    def test_profile_view(self):
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'superman')
        self.assertContains(response, 'Administrator')

    def test_regular_user_cannot_access_manage_users(self):
        self.client.force_login(self.regular_user)
        response = self.client.get(reverse('manage_users'))
        self.assertEqual(response.status_code, 403)

    def test_top_navigation_single_admin_button_no_duplicate(self):
        # Admin is logged in (username='superman', is_superuser=True)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

        # Check that core navigation links exist
        self.assertContains(response, 'Properties')
        self.assertContains(response, 'Add New Property')
        self.assertNotContains(response, 'href="/properties/add/"')
        self.assertContains(response, 'Manage Users')
        self.assertContains(response, 'Logout')

        # Check that the username display is kept in the navigation
        self.assertContains(response, 'superman')

        # Check that the duplicate badge inside the navbar is removed
        self.assertNotContains(response, '<span class="badge bg-secondary me-1">Admin</span>')
        self.assertNotContains(response, '<span class="badge bg-secondary me-1">User</span>')

    def test_manage_users_search_controls_commented_out(self):
        response = self.client.get(reverse('manage_users'))
        self.assertEqual(response.status_code, 200)

        # Page and table render normally
        self.assertContains(response, 'User Directory')
        self.assertContains(response, 'superman')

        # Search bar input, Search button, and Clear button must not be visible/rendered
        self.assertNotContains(response, '<input type="text" name="q"')
        self.assertNotContains(response, '<button type="submit" class="btn btn-sm btn-dark flex-grow-1">Search</button>')
        self.assertNotContains(response, 'Clear</a>')

    def test_login_page_has_password_toggle(self):
        anon = Client()
        response = anon.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'type="password"')
        self.assertContains(response, 'class="password-toggle-btn"', count=1)
        self.assertContains(response, 'data-target="id_password"', count=1)
        self.assertContains(response, 'bi-eye', count=1)

        # Authentication still works properly
        login_resp = anon.post(reverse('login'), {
            'username': 'regularjoe',
            'password': 'password123',
        })
        self.assertEqual(login_resp.status_code, 302)

    def test_login_get_sets_csrf_cookie_and_no_cache_headers(self):
        anon = Client()
        response = anon.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('csrftoken', response.cookies)
        self.assertEqual(response.headers.get('X-LiteSpeed-Cache-Control'), 'no-cache')
        cache_control = response.headers.get('Cache-Control', '')
        self.assertIn('no-cache', cache_control)
        self.assertIn('no-store', cache_control)
