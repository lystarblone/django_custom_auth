# django-custom-auth-rbac

Django-based custom authentication and RBAC (Role-Based Access Control) system.

## Database Schema
- **User**: `email`, `password`, `first_name`, `last_name`, `patronymic`, `is_active`, `is_admin`, `is_staff`.
- **Resource**: `name`, `action` (e.g., `posts:read`, `posts:write`).
- **Role**: `name`, `resources` (ManyToMany with Resource).
- **UserRole**: `user`, `role` (links users to roles).
- **Post**: `title`, `content`, `author`, `created_at`.

## API Endpoints
| Endpoint | Method | Description | Permissions |
|----------|--------|-------------|-------------|
| `/api/register/` | POST | Register a new user | None |
| `/api/login/` | POST | Log in a user | None |
| `/api/logout/` | POST | Log out a user | Authenticated |
| `/api/profile/` | PATCH | Update user profile | Authenticated |
| `/api/profile/` | DELETE | Soft delete user | Authenticated |
| `/api/posts/` | GET | List all posts | `posts:read` |
| `/api/posts/` | POST | Create a post | `posts:write` |
| `/api/admin/permissions/` | POST | Assign role to user | Admin only |

## Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/lystarblone/django_custom_auth
   cd django-custom-auth-rbac
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables in `.env`:
   ```
   SECRET_KEY=your-secret-key
   DB_NAME=mydb
   DB_USER=user
   DB_PASSWORD=pass
   DB_HOST=localhost
   DB_PORT=5432
   ```
5. Apply migrations:
   ```bash
   python manage.py migrate
   ```
6. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```
7. Run the server:
   ```bash
   python manage.py runserver
   ```

## Testing
Run tests:
```bash
python manage.py test
```

## Example Usage
- **Register**:
  ```bash
  curl -X POST http://127.0.0.1:8000/api/register/ -H "Content-Type: application/json" -d '{"email": "test@example.com", "password": "pass123", "password_confirm": "pass123", "first_name": "Test"}'
  ```
- **Login**:
  ```bash
  curl -X POST http://127.0.0.1:8000/api/login/ -H "Content-Type: application/json" -d '{"email": "test@example.com", "password": "pass123"}' --cookie-jar cookies.txt
  ```
- **Get Posts**:
  ```bash
  curl -X GET http://127.0.0.1:8000/api/posts/ -H "Content-Type: application/json" --cookie cookies.txt
  ```

## Admin Panel
Access at `http://127.0.0.1:8000/admin/` with superuser credentials.