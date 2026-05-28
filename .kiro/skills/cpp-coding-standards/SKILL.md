---
name: "C++ Coding Standards"
version: "1.0.0"
description: "C++ Core Guidelines, RAII, smart pointers, move semantics, const correctness"
tags:
  - cpp
  - c-plus-plus
  - raii
  - smart-pointers
  - modern-cpp
---

# C++ Coding Standards

## Kiedy używać
Przy pracy z kodem C++. Aktywuj ten skill gdy:
- Piszesz nowy kod C++ (C++17/20/23)
- Projektujesz klasy z zarządzaniem zasobami
- Implementujesz move semantics i smart pointers
- Robisz code review kodu C++
- Refaktoryzujesz legacy C++ do modern C++

## Instrukcje
1. **RAII**: Resource Acquisition Is Initialization — zasoby zarządzane przez obiekty (konstruktor = acquire, destruktor = release)
2. **Smart pointers**: `std::unique_ptr` (ownership), `std::shared_ptr` (shared ownership), NIGDY raw `new`/`delete`
3. **Const correctness**: `const` na wszystkim co nie musi być mutable — parametry, metody, zmienne
4. **Move semantics**: `std::move` dla transferu ownership, move constructor/assignment operator
5. **Rule of 5/0**: jeśli definiujesz destruktor → definiuj copy/move constructor/assignment; albo nie definiuj żadnego (Rule of 0)
6. **auto**: używaj `auto` gdy typ jest oczywisty z kontekstu, nie gdy zaciemnia czytelność
7. **Range-based for**: `for (const auto& item : container)` zamiast iteratorów
8. **std::optional**: zamiast null pointers dla opcjonalnych wartości
9. **std::string_view**: zamiast `const std::string&` dla read-only string parameters
10. **Namespaces**: organizuj kod w namespaces, unikaj `using namespace std;` w headerach

## Przykłady

```cpp
// RAII: resource management
class FileHandle {
public:
    explicit FileHandle(const std::filesystem::path& path)
        : file_(std::fopen(path.c_str(), "r")) {
        if (!file_) throw std::runtime_error("Cannot open file");
    }
    ~FileHandle() { if (file_) std::fclose(file_); }

    // Rule of 5: non-copyable, movable
    FileHandle(const FileHandle&) = delete;
    FileHandle& operator=(const FileHandle&) = delete;
    FileHandle(FileHandle&& other) noexcept : file_(std::exchange(other.file_, nullptr)) {}
    FileHandle& operator=(FileHandle&& other) noexcept {
        std::swap(file_, other.file_);
        return *this;
    }

private:
    FILE* file_;
};
```

```cpp
// Smart pointers
auto user = std::make_unique<User>("John", 30);  // unique ownership
auto config = std::make_shared<Config>();          // shared ownership

// Pass by reference, not by smart pointer (unless transferring ownership)
void processUser(const User& user);               // GOOD: no ownership transfer
void takeOwnership(std::unique_ptr<User> user);    // GOOD: explicit ownership transfer
```

```cpp
// Modern C++ patterns
std::optional<User> findUser(std::string_view name) {
    auto it = std::ranges::find_if(users, [&](const auto& u) {
        return u.name == name;
    });
    if (it == users.end()) return std::nullopt;
    return *it;
}
```

## Anty-wzorce
- Raw `new`/`delete` zamiast smart pointers
- `using namespace std;` w header files
- Brak `const` na metodach i parametrach które nie mutują
- Kopiowanie dużych obiektów zamiast move/reference
- Raw pointers dla ownership (kto zwalnia pamięć?)
- Brak RAII (ręczne zarządzanie zasobami z `try/finally`)
- `void*` i C-style casts zamiast templates i `static_cast`
- Brak `noexcept` na move operations
