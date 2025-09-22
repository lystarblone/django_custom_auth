from django.http import JsonResponse
from django.views import View
from django.contrib.auth import login, logout
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from authapp.models import User, Post, Role, UserRole
import json

# Create your views here.

@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            email = data.get('email')
            password = data.get('password')
            password_confirm = data.get('password_confirm')
            first_name = data.get('first_name')
            last_name = data.get('last_name', '')
            patronymic = data.get('patronymic', '')

            if not all([email, password, password_confirm, first_name]):
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            if password != password_confirm:
                return JsonResponse({'error': 'Passwords do not match'}, status=400)
            if User.objects.filter(email=email).exists():
                return JsonResponse({'error': 'Email already exists'}, status=400)

            user = User(email=email, first_name=first_name, last_name=last_name, patronymic=patronymic)
            user.set_password(password)
            user.save()
            return JsonResponse({'message': 'User registered'}, status=201)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

@method_decorator(csrf_exempt, name='dispatch')
class LoginView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            email = data.get('email')
            password = data.get('password')

            try:
                user = User.objects.get(email=email)
                if not user.is_active:
                    return JsonResponse({'error': 'Account is disabled'}, status=403)
                if user.check_password(password):
                    login(request, user)
                    return JsonResponse({'message': 'Logged in'}, status=200)
                return JsonResponse({'error': 'Invalid credentials'}, status=401)
            except User.DoesNotExist:
                return JsonResponse({'error': 'Invalid credentials'}, status=401)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

@method_decorator(csrf_exempt, name='dispatch')
class LogoutView(View):
    def post(self, request):
        logout(request)
        return JsonResponse({'message': 'Logged out'}, status=200)

@method_decorator(csrf_exempt, name='dispatch')
class ProfileView(View):
    def patch(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        if not request.user.is_active:
            return JsonResponse({'error': 'Account is disabled'}, status=403)

        try:
            data = json.loads(request.body)
            user = request.user
            user.first_name = data.get('first_name', user.first_name)
            user.last_name = data.get('last_name', user.last_name)
            user.patronymic = data.get('patronymic', user.patronymic)
            if data.get('password'):
                user.set_password(data['password'])
            user.save()
            return JsonResponse({'message': 'Profile updated'}, status=200)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

    def delete(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        user = request.user
        user.is_active = False
        user.save()
        logout(request)
        return JsonResponse({'message': 'Account deleted'}, status=200)
    
@method_decorator(csrf_exempt, name='dispatch')
class PostView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        if not request.user.is_active:
            return JsonResponse({'error': 'Account is disabled'}, status=403)
        posts = Post.objects.all()
        posts_data = [{'id': post.id, 'title': post.title, 'content': post.content, 'author': post.author.email, 'created_at': post.created_at.isoformat()} for post in posts]
        return JsonResponse({'posts': posts_data}, status=200)

    def post(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        if not request.user.is_active:
            return JsonResponse({'error': 'Account is disabled'}, status=403)
        try:
            data = json.loads(request.body)
            title = data.get('title')
            content = data.get('content')
            if not all([title, content]):
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            post = Post(title=title, content=content, author=request.user)
            post.save()
            return JsonResponse({'message': 'Post created', 'id': post.id}, status=201)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

@method_decorator(csrf_exempt, name='dispatch')
class PermissionsView(View):
    def post(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        if not request.user.is_admin:
            return JsonResponse({'error': 'Forbidden: Admin access required'}, status=403)
        try:
            data = json.loads(request.body)
            user_email = data.get('user_email')
            role_name = data.get('role_name')
            if not all([user_email, role_name]):
                return JsonResponse({'error': 'Missing user_email or role_name'}, status=400)
            try:
                user = User.objects.get(email=user_email)
                role = Role.objects.get(name=role_name)
                UserRole.objects.get_or_create(user=user, role=role)
                return JsonResponse({'message': f'Role {role_name} assigned to {user_email}'}, status=201)
            except User.DoesNotExist:
                return JsonResponse({'error': 'User not found'}, status=404)
            except Role.DoesNotExist:
                return JsonResponse({'error': 'Role not found'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)