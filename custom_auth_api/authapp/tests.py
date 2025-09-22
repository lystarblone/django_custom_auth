from django.test import TestCase, Client
from django.urls import reverse
from authapp.models import User, Resource, Role, UserRole, Post
import json

# Create your tests here.

class AuthTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_superuser(
            email='ivan-feo40117@mail.ru', first_name='Ivan', password='3775'
        )
        self.regular_user = User.objects.create_user(
            email='test@example.com', first_name='Test', password='pass123'
        )
        self.read_resource = Resource.objects.create(name='posts', action='read')
        self.write_resource = Resource.objects.create(name='posts', action='write')
        self.admin_role = Role.objects.create(name='admin')
        self.admin_role.resources.add(self.read_resource, self.write_resource)
        self.user_role = Role.objects.create(name='user')
        self.user_role.resources.add(self.read_resource)
        UserRole.objects.create(user=self.admin_user, role=self.admin_role)
        UserRole.objects.create(user=self.regular_user, role=self.user_role)

    def test_register(self):
        response = self.client.post(
            reverse('register'),
            json.dumps({'email': 'new@example.com', 'password': 'pass123', 'password_confirm': 'pass123', 'first_name': 'New'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {'message': 'User registered'})
        self.assertTrue(User.objects.filter(email='new@example.com').exists())

    def test_login_success(self):
        response = self.client.post(
            reverse('login'),
            json.dumps({'email': 'test@example.com', 'password': 'pass123'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'message': 'Logged in'})

    def test_login_invalid_credentials(self):
        response = self.client.post(
            reverse('login'),
            json.dumps({'email': 'test@example.com', 'password': 'wrong'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {'error': 'Invalid credentials'})

    def test_logout(self):
        self.client.login(email='test@example.com', password='pass123')
        response = self.client.post(reverse('logout'), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'message': 'Logged out'})

    def test_profile_update(self):
        self.client.login(email='test@example.com', password='pass123')
        response = self.client.patch(
            reverse('profile'),
            json.dumps({'first_name': 'Updated'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'message': 'Profile updated'})
        self.regular_user.refresh_from_db()
        self.assertEqual(self.regular_user.first_name, 'Updated')

    def test_profile_delete(self):
        self.client.login(email='test@example.com', password='pass123')
        response = self.client.delete(reverse('profile'), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'message': 'Account deleted'})
        self.regular_user.refresh_from_db()
        self.assertFalse(self.regular_user.is_active)

    def test_posts_get_user(self):
        self.client.login(email='test@example.com', password='pass123')
        response = self.client.get(reverse('posts'), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('posts', response.json())

    def test_posts_post_user_forbidden(self):
        self.client.login(email='test@example.com', password='pass123')
        response = self.client.post(
            reverse('posts'),
            json.dumps({'title': 'Test Post', 'content': 'Content'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json(), {'error': 'Forbidden: Write permission required'})

    def test_posts_post_admin(self):
        self.client.login(email='ivan-feo40117@mail.ru', password='3775')
        response = self.client.post(
            reverse('posts'),
            json.dumps({'title': 'Test Post', 'content': 'Content'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {'message': 'Post created', 'id': 1})

    def test_permissions_post_admin(self):
        self.client.login(email='ivan-feo40117@mail.ru', password='3775')
        response = self.client.post(
            reverse('permissions'),
            json.dumps({'user_email': 'test@example.com', 'role_name': 'admin'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {'message': 'Role admin assigned to test@example.com'})

    def test_permissions_post_user_forbidden(self):
        self.client.login(email='test@example.com', password='pass123')
        response = self.client.post(
            reverse('permissions'),
            json.dumps({'user_email': 'test@example.com', 'role_name': 'admin'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json(), {'error': 'Forbidden: Admin access required'})