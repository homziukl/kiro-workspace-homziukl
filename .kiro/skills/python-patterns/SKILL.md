---
name: "Python Patterns"
version: "1.0.0"
description: "Python idioms, type hints, dataclasses/pydantic, async/await, context managers"
tags:
  - python
  - type-hints
  - dataclasses
  - async
  - pydantic
---

# Python Patterns

## Kiedy używać
Przy pracy z kodem Python. Aktywuj ten skill gdy:
- Piszesz nowy kod Python
- Projektujesz modele danych (dataclasses, Pydantic)
- Implementujesz async/await patterns
- Dodajesz type hints do istniejącego kodu
- Robisz code review kodu Python

## Instrukcje
1. **Type hints**: dodawaj type hints do wszystkich funkcji publicznych (`def func(name: str) -> bool:`)
2. **Dataclasses**: `@dataclass` dla prostych data containers, `@dataclass(frozen=True)` dla immutable
3. **Pydantic**: `BaseModel` dla walidacji danych z zewnątrz (API input, config, env)
4. **Context managers**: `with` statement dla resource management (files, connections, locks)
5. **Comprehensions**: list/dict/set comprehensions zamiast pętli z append
6. **Generators**: `yield` dla lazy evaluation dużych kolekcji
7. **Pathlib**: `Path` zamiast `os.path` dla operacji na ścieżkach
8. **F-strings**: `f"Hello {name}"` zamiast `.format()` lub `%`
9. **Enum**: `enum.Enum` dla stałych z ograniczonym zbiorem wartości
10. **Async**: `async/await` dla I/O-bound operations, `asyncio.gather()` dla równoległych

## Przykłady

```python
# Pydantic model with validation
from pydantic import BaseModel, EmailStr, Field

class CreateUserRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(ge=0, le=150)

# Automatic validation on instantiation
user = CreateUserRequest(name="John", email="john@example.com", age=30)
```

```python
# Dataclass (frozen = immutable)
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def distance_to(self, other: 'Point') -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5
```

```python
# Context manager for resource management
from contextlib import asynccontextmanager

@asynccontextmanager
async def get_db_connection():
    conn = await asyncpg.connect(DATABASE_URL)
    try:
        yield conn
    finally:
        await conn.close()

async def get_user(user_id: str) -> User | None:
    async with get_db_connection() as conn:
        row = await conn.fetchrow("SELECT * FROM users WHERE id = $1", user_id)
        return User(**row) if row else None
```

```python
# Generator for lazy evaluation
def read_large_file(path: Path) -> Iterator[dict]:
    with open(path) as f:
        for line in f:
            yield json.loads(line)

# Process without loading entire file into memory
for record in read_large_file(Path("data.jsonl")):
    process(record)
```

## Anty-wzorce
- Brak type hints na publicznych funkcjach
- `dict` zamiast dataclass/Pydantic dla structured data
- Bare `except:` (łapie KeyboardInterrupt, SystemExit)
- Mutable default arguments (`def func(items=[])`)
- `os.path` zamiast `pathlib.Path`
- String concatenation zamiast f-strings
- Synchroniczne I/O w async context (blokuje event loop)
- `import *` (namespace pollution, unclear dependencies)
