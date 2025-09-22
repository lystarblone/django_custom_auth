from django.http import JsonResponse
from authapp.models import User, Resource, UserRole

def has_permission(user, resource_name, action):
    if not user.is_active:
        return False
    if user.is_admin:
        return True
    return UserRole.objects.filter(
        user=user,
        role__resources__name=resource_name,
        role__resources__action=action
    ).exists()

class AccessControlMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path in ['/api/register/', '/api/login/', '/api/logout/', '/api/profile/']:
            return self.get_response(request)

        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        if request.path == '/api/posts/':
            if request.method == 'GET' and not has_permission(request.user, 'posts', 'read'):
                return JsonResponse({'error': 'Forbidden: Read permission required'}, status=403)
            if request.method == 'POST' and not has_permission(request.user, 'posts', 'write'):
                return JsonResponse({'error': 'Forbidden: Write permission required'}, status=403)

        if request.path == '/api/admin/permissions/' and not request.user.is_admin:
            return JsonResponse({'error': 'Forbidden: Admin access required'}, status=403)

        return self.get_response(request)