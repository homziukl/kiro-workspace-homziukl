---
name: "Django Security"
version: "1.0.0"
description: "Django security best practices, CSRF, XSS prevention, SQL injection, auth backends, permissions"
tags:
  - django
  - security
  - csrf
  - authentication
  - permissions
---

# Django Security

## Kiedy używać
Przy zabezpieczaniu aplikacji Django. Aktywuj ten skill gdy:
- Konfigurujesz autentykację i autoryzację
- Implementujesz custom permissions
- Sprawdzasz bezpieczeństwo formularzy i API
- Konfigurujesz CSRF, CORS, security headers
- Robisz security audit aplikacji Django

## Instrukcje
1. **CSRF**: `{% csrf_token %}` w formularzach, DRF obsługuje automatycznie dla session auth
2. **XSS**: Django auto-escapes templates — NIGDY nie używaj `|safe` bez sanityzacji
3. **SQL injection**: ORM chroni domyślnie — uwaga na `raw()`, `extra()`, `RawSQL()`
4. **Auth backends**: `django.contrib.auth` + custom backend dla OAuth/LDAP
5. **Permissions**: `@permission_required`, `has_perm()`, DRF `permission_classes`
6. **Password hashing**: Django używa PBKDF2 domyślnie, skonfiguruj Argon2 jako preferowany
7. **Security headers**: `SECURE_HSTS_SECONDS`, `SECURE_CONTENT_TYPE_NOSNIFF`, `X_FRAME_OPTIONS`
8. **CORS**: `django-cors-headers` z whitelist, NIGDY `CORS_ALLOW_ALL_ORIGINS = True` na produkcji
9. **Rate limiting**: `django-ratelimit` na login i API endpoints
10. **Security check**: `python manage.py check --deploy` przed deploymentem

## Przykłady

```python
# settings/production.py — security settings
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# Password hashers (Argon2 preferred)
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
```

```python
# Custom permission
class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.owner == request.user

# Rate limiting on login
from django_ratelimit.decorators import ratelimit

@ratelimit(key="ip", rate="5/m", method="POST")
def login_view(request):
    if getattr(request, "limited", False):
        return HttpResponse("Too many attempts", status=429)
    # ... login logic
```

## Anty-wzorce
- `|safe` filter bez sanityzacji (XSS vulnerability)
- `raw()` z user input (SQL injection)
- `CORS_ALLOW_ALL_ORIGINS = True` na produkcji
- Brak `SECURE_SSL_REDIRECT` na produkcji
- Custom auth bez rate limiting (brute force)
- `DEBUG = True` na produkcji (ujawnia stack traces)
- Brak `manage.py check --deploy` przed deploymentem
- Przechowywanie SECRET_KEY w kodzie źródłowym
