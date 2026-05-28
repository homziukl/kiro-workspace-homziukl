---
name: "Python Testing"
version: "1.0.0"
description: "pytest fixtures, parametrize, conftest, pytest-cov, hypothesis, factory_boy"
tags:
  - python
  - testing
  - pytest
  - hypothesis
  - fixtures
---

# Python Testing

## Kiedy używać
Przy pisaniu testów w Python. Aktywuj ten skill gdy:
- Piszesz testy z pytest
- Konfigurujesz fixtures i conftest.py
- Używasz parametrize dla wielu test cases
- Implementujesz property-based testing z Hypothesis
- Tworzysz test factories z factory_boy

## Instrukcje
1. **pytest fixtures**: `@pytest.fixture` dla setup/teardown, scope: function/class/module/session
2. **conftest.py**: shared fixtures w `conftest.py` — automatycznie dostępne w testach
3. **parametrize**: `@pytest.mark.parametrize` dla wielu input/output combinations
4. **Hypothesis**: property-based testing — definiuj properties, framework generuje test cases
5. **factory_boy**: `Factory` classes dla tworzenia test objects z sensownymi defaults
6. **pytest-cov**: `pytest --cov=src --cov-report=html` dla coverage reports
7. **pytest-asyncio**: `@pytest.mark.asyncio` dla testów async functions
8. **Markers**: `@pytest.mark.slow`, `@pytest.mark.integration` do kategoryzacji testów
9. **Assertions**: plain `assert` z opisowymi messages, pytest automatycznie pokazuje diff
10. **Mocking**: `unittest.mock.patch` lub `pytest-mock` — mockuj na granicy systemu, nie wewnątrz

## Przykłady

```python
# Parametrized test
@pytest.mark.parametrize("input_val,expected", [
    ("hello", "HELLO"),
    ("", ""),
    ("Hello World", "HELLO WORLD"),
])
def test_to_uppercase(input_val: str, expected: str):
    assert to_uppercase(input_val) == expected
```

```python
# Fixture with cleanup
@pytest.fixture
async def db_session():
    session = await create_test_session()
    yield session
    await session.rollback()
    await session.close()

async def test_create_user(db_session):
    user = await create_user(db_session, name="John", email="john@test.com")
    assert user.id is not None
    assert user.name == "John"
```

```python
# Hypothesis property-based test
from hypothesis import given, strategies as st

@given(st.lists(st.integers()))
def test_sort_preserves_length(items: list[int]):
    sorted_items = sorted(items)
    assert len(sorted_items) == len(items)

@given(st.lists(st.integers(), min_size=1))
def test_sort_first_is_minimum(items: list[int]):
    sorted_items = sorted(items)
    assert sorted_items[0] == min(items)
```

```python
# factory_boy
class UserFactory(factory.Factory):
    class Meta:
        model = User

    name = factory.Faker("name")
    email = factory.LazyAttribute(lambda o: f"{o.name.lower().replace(' ', '.')}@test.com")
    is_active = True

def test_deactivate_user():
    user = UserFactory(is_active=True)
    user.deactivate()
    assert not user.is_active
```

## Anty-wzorce
- Fixtures z scope `session` dla mutable data (shared state between tests)
- Brak conftest.py (duplikacja fixtures w każdym pliku testowym)
- Mockowanie wewnętrznych implementacji zamiast granic systemu
- Testy bez assertions (test "przechodzi" ale nic nie sprawdza)
- Brak `pytest.mark.asyncio` na async testach (test nie wykonuje się)
- Hardcoded test data zamiast factory_boy (trudne do utrzymania)
- Ignorowanie Hypothesis shrinking (counterexample to minimum failing case)
