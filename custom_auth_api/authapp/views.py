from django.http import JsonResponse
from django.views import View
from django.contrib.auth import authenticate, login, logout
from authapp.models import User, Post, Role, UserRole
import json

# Create your views here.

class RegisterView(View):
    def post(self, request):
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')
        password_confirm = data.get('password_confirm')
        first_name = data.get('first_name')
        if not all([email, password, password_confirm, first_name]):
            return JsonResponse({'error': 'Missing fields'}, status=400)
        if password != password_confirm:
            return JsonResponse({'error': 'Passwords do not match'}, status=400)
        if User.objects.filter(email=email).exists():
            return JsonResponse({'error': 'Email already exists'}, status=400)
        user = User.objects.create_user(email=email, password=password, first_name=first_name)
        return JsonResponse({'message': 'User registered'}, status=201)

class LoginView(View):
    def post(self, request):
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')
        user = authenticate(request, email=email, password=password)
        if user is None:
            return JsonResponse({'error': 'Invalid credentials'}, status=401)
        if not user.is_active:
            return JsonResponse({'error': 'Account is disabled'}, status=403)
        login(request, user)
        return JsonResponse({'message': 'Logged in'}, status=200)

class LogoutView(View):
    def post(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        logout(request)
        return JsonResponse({'message': 'Logged out'}, status=200)

class ProfileView(View):
    def patch(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        data = json.loads(request.body)
        user = request.user
        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        user.patronymic = data.get('patronymic', user.patronymic)
        user.save()
        return JsonResponse({'message': 'Profile updated'}, status=200)

    def delete(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        user = request.user
        user.is_active = False
        user.save()
        logout(request)
        return JsonResponse({'message': 'Account deleted'}, status=200)

class PostView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        posts = Post.objects.all().values('id', 'title', 'content', 'author__email', 'created_at')
        return JsonResponse({'posts': list(posts)}, status=200)

    def post(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        data = json.loads(request.body)
        title = data.get('title')
        content = data.get('content')
        if not all([title, content]):
            return JsonResponse({'error': 'Missing fields'}, status=400)
        post = Post.objects.create(title=title, content=content, author=request.user)
        return JsonResponse({'message': 'Post created', 'id': post.id}, status=201)

class PermissionsView(View):
    def post(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        if not request.user.is_admin:
            return JsonResponse({'error': 'Forbidden: Admin access required'}, status=403)
        data = json.loads(request.body)
        user_email = data.get('user_email')
        role_name = data.get('role_name')
        try:
            user = User.objects.get(email=user_email)
            role = Role.objects.get(name=role_name)
            UserRole.objects.get_or_create(user=user, role=role)
            return JsonResponse({'message': f'Role {role_name} assigned to {user_email}'}, status=201)
        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found'}, status=404)
        except Role.DoesNotExist:
            return JsonResponse({'error': 'Role not found'}, status=404)