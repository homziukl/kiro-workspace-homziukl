---
name: "Django TDD"
version: "1.0.0"
description: "Django TDD workflow, TestCase vs TransactionTestCase, factory_boy, API testing z DRF, fixtures"
tags:
  - django
  - tdd
  - testing
  - factory-boy
  - drf-testing
---

# Django TDD

## Kiedy używać
Przy pisaniu testów w Django. Aktywuj ten skill gdy:
- Implementujesz nową funkcjonalność w Django (TDD)
- Piszesz testy dla modeli, views, serializers
- Testujesz API endpoints z DRF
- Konfigurujesz factory_boy dla test data
- Wybierasz między TestCase a TransactionTestCase

## Instrukcje
1. **TestCase vs TransactionTestCase**: `TestCase` (szybszy, wraps in transaction) dla większości; `TransactionTestCase` gdy testujesz transaction behavior
2. **factory_boy**: `DjangoModelFactory` dla tworzenia test objects z sensownymi defaults
3. **DRF testing**: `APIClient` z `force_authenticate()`, sprawdzaj status codes i response data
4. **Fixtures**: factory_boy > JSON fixtures (łatwiejsze do utrzymania, type-safe)
5. **Test isolation**: każdy test niezależny, `setUp()` / `tearDown()` dla cleanup
6. **Database**: `@pytest.mark.django_db` z pytest-django, lub `TestCase` z unittest
7. **Mocking**: `unittest.mock.patch` dla external services (email, payment, API)
8. **Coverage**: `pytest --cov=apps --cov-report=html` — target 80%+
9. **Test naming**: `test_<action>_<condition>_<expected>` np. `test_create_user_with_valid_data_returns_201`
10. **Speed**: `--reuse-db` z pytest-django, `SimpleTestCase` dla testów bez DB

## Przykłady

```python
# factory_boy
import factory
from apps.users.models import User

class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    name = factory.Faker("name")
    email = factory.LazyAttribute(lambda o: f"{o.name.lower().replace(' ', '.')}@test.com")
    is_active = True
```

```python
# DRF API test
from rest_framework.test import APIClient
import pytest

@pytest.mark.django_db
class TestUserAPI:
    def setup_method(self):
        self.client = APIClient()
        self.user = UserFactory()
        self.client.force_authenticate(user=self.user)

    def test_list_users_returns_200(self):
        response = self.client.get("/api/v1/users/")
        assert response.status_code == 200
        assert len(response.data["results"]) >= 1

    def test_create_user_with_valid_data_returns_201(self):
        data = {"name": "Jane", "email": "jane@test.com"}
        response = self.client.post("/api/v1/users/", data)
        assert response.status_code == 201
        assert response.data["name"] == "Jane"

    def test_create_user_without_email_returns_400(self):
        response = self.client.post("/api/v1/users/", {"name": "Jane"})
        assert response.status_code == 400
        assert "email" in response.data
```

## Anty-wzorce
- JSON fixtures zamiast factory_boy (trudne do utrzymania, brittle)
- `TransactionTestCase` wszędzie (wolniejsze niż `TestCase`)
- Brak `force_authenticate` w DRF testach (testowanie auth zamiast logiki)
- Testy zależne od danych z innego testu
- Mockowanie ORM zamiast używania test database
- Brak testów dla permissions i edge cases (tylko happy path)
- `self.client.login()` zamiast `force_authenticate()` w API testach
