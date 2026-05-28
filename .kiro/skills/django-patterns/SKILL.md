---
name: "Django Patterns"
version: "1.0.0"
description: "Django models, views (CBV/FBV), serializers (DRF), signals, middleware, admin, management commands"
tags:
  - django
  - python
  - orm
  - drf
  - web-framework
---

# Django Patterns

## Kiedy używać
Przy pracy z Django framework. Aktywuj ten skill gdy:
- Projektujesz modele Django (ORM)
- Implementujesz views (Class-Based lub Function-Based)
- Tworzysz API z Django REST Framework (DRF)
- Konfigurujesz signals, middleware, admin
- Piszesz management commands

## Instrukcje
1. **Models**: Fat models, thin views — logika biznesowa w modelach i managerach, nie w views
2. **CBV vs FBV**: CBV dla CRUD (generics), FBV dla custom logic — nie mieszaj bez powodu
3. **DRF Serializers**: `ModelSerializer` dla prostych CRUD, `Serializer` dla custom validation
4. **Querysets**: chain querysets, używaj `select_related` / `prefetch_related` dla FK/M2M
5. **Signals**: `post_save`, `pre_delete` — używaj oszczędnie, preferuj explicit method calls
6. **Middleware**: request/response processing pipeline, kolejność ma znaczenie
7. **Admin**: `ModelAdmin` z `list_display`, `search_fields`, `list_filter` dla szybkiego prototypowania
8. **Management commands**: `BaseCommand` dla CLI tasks (import danych, cleanup, migracje)
9. **Settings**: `base.py` → `development.py` / `production.py`, env variables przez `django-environ`
10. **URLs**: namespace URLs, `app_name` w każdym `urls.py`, `reverse()` zamiast hardcoded paths

## Przykłady

```python
# Fat model with custom manager
class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

class User(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = models.Manager()
    active = ActiveManager()

    def deactivate(self) -> None:
        self.is_active = False
        self.save(update_fields=["is_active"])
```

```python
# DRF ViewSet with serializer
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "name", "email", "created_at"]
        read_only_fields = ["id", "created_at"]

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.active.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["is_active"]

    def get_queryset(self):
        return super().get_queryset().select_related("profile")
```

## Anty-wzorce
- Logika biznesowa w views (fat views, thin models)
- Brak `select_related` / `prefetch_related` (N+1 queries)
- Signals do logiki biznesowej (trudne do debugowania, implicit coupling)
- `settings.py` z hardcoded secrets
- Brak namespace w URLs (`reverse("detail")` zamiast `reverse("users:detail")`)
- Raw SQL zamiast ORM (chyba że uzasadnione wydajnością)
- Brak `update_fields` w `save()` (aktualizuje wszystkie kolumny)
