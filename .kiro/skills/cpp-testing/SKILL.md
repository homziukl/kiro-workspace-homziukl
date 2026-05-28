---
name: "C++ Testing"
version: "1.0.0"
description: "GoogleTest, CMake/CTest, gmock, Google Benchmark, sanitizers (ASan, TSan, UBSan)"
tags:
  - cpp
  - testing
  - googletest
  - benchmarks
  - sanitizers
---

# C++ Testing

## Kiedy używać
Przy pisaniu testów w C++. Aktywuj ten skill gdy:
- Konfigurujesz GoogleTest/GoogleMock w projekcie CMake
- Piszesz testy jednostkowe i integracyjne
- Implementujesz benchmarki z Google Benchmark
- Konfigurujesz sanitizers (ASan, TSan, UBSan)
- Integrujesz testy z CTest i CI/CD

## Instrukcje
1. **GoogleTest**: `TEST(SuiteName, TestName)` dla prostych testów, `TEST_F` z fixture
2. **Assertions**: `EXPECT_EQ` (kontynuuj), `ASSERT_EQ` (stop) — `EXPECT_*` preferowane
3. **GoogleMock**: `MOCK_METHOD` dla mockowania interfejsów, `EXPECT_CALL` dla weryfikacji
4. **Fixtures**: `class MyTest : public ::testing::Test` z `SetUp()` / `TearDown()`
5. **Parametrized**: `TEST_P` z `INSTANTIATE_TEST_SUITE_P` dla wielu input combinations
6. **Google Benchmark**: `BENCHMARK(BM_Function)` z `benchmark::DoNotOptimize()`
7. **ASan**: Address Sanitizer — wykrywa buffer overflow, use-after-free, memory leaks
8. **TSan**: Thread Sanitizer — wykrywa data races
9. **UBSan**: Undefined Behavior Sanitizer — wykrywa undefined behavior
10. **CTest**: `add_test()` w CMakeLists.txt, `ctest --output-on-failure`

## Przykłady

```cpp
// GoogleTest basic
TEST(CalculatorTest, AddPositiveNumbers) {
    Calculator calc;
    EXPECT_EQ(calc.add(2, 3), 5);
    EXPECT_EQ(calc.add(0, 0), 0);
}

// Test with fixture
class UserServiceTest : public ::testing::Test {
protected:
    void SetUp() override {
        db_ = std::make_unique<MockDatabase>();
        service_ = std::make_unique<UserService>(db_.get());
    }

    std::unique_ptr<MockDatabase> db_;
    std::unique_ptr<UserService> service_;
};

TEST_F(UserServiceTest, FindsExistingUser) {
    EXPECT_CALL(*db_, findById("123"))
        .WillOnce(Return(User{"123", "John"}));

    auto user = service_->getUser("123");
    ASSERT_TRUE(user.has_value());
    EXPECT_EQ(user->name, "John");
}
```

```cpp
// Parametrized test
class FibonacciTest : public ::testing::TestWithParam<std::pair<int, int>> {};

TEST_P(FibonacciTest, ComputesCorrectly) {
    auto [input, expected] = GetParam();
    EXPECT_EQ(fibonacci(input), expected);
}

INSTANTIATE_TEST_SUITE_P(FibValues, FibonacciTest,
    ::testing::Values(
        std::make_pair(0, 0),
        std::make_pair(1, 1),
        std::make_pair(10, 55)
    ));
```

```cmake
# CMakeLists.txt — test configuration
enable_testing()
find_package(GTest REQUIRED)

add_executable(tests test_calculator.cpp test_user_service.cpp)
target_link_libraries(tests GTest::gtest_main GTest::gmock)
add_test(NAME unit_tests COMMAND tests)

# Sanitizer flags
target_compile_options(tests PRIVATE -fsanitize=address,undefined -fno-omit-frame-pointer)
target_link_options(tests PRIVATE -fsanitize=address,undefined)
```

## Anty-wzorce
- `ASSERT_*` wszędzie zamiast `EXPECT_*` (test zatrzymuje się na pierwszym failure)
- Brak sanitizers w CI (memory leaks i data races niewykryte)
- Mockowanie concrete classes zamiast interfejsów
- Testy bez fixture (duplikacja setup code)
- Brak `DoNotOptimize` w benchmarkach (kompilator może usunąć kod)
- Ręczne zarządzanie pamięcią w testach (memory leaks w testach)
- Brak CTest integration (testy nie uruchamiają się w CI)
