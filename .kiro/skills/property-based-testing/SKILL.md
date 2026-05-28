---
name: "Property-Based Testing"
version: "1.0.0"
description: "Property-based testing guidance for multiple languages. Generate random inputs, verify invariants. From Trail of Bits."
tags:
  - testing
  - property-based
  - hypothesis
  - fast-check
  - trail-of-bits
---

# Property-Based Testing (Trail of Bits)

## Kiedy używać
- Testowanie funkcji z wieloma możliwymi inputami
- Szukanie edge cases których nie przewidziałeś
- Weryfikacja invariantów (properties) które powinny zawsze być prawdziwe
- Testowanie serializacji/deserializacji (roundtrip property)
- Testowanie idempotentności operacji

## Instrukcje
1. Zidentyfikuj properties (invarianty):
   - Roundtrip: `decode(encode(x)) == x`
   - Idempotency: `f(f(x)) == f(x)`
   - Monotonicity: `if x <= y then f(x) <= f(y)`
   - Commutativity: `f(x, y) == f(y, x)`
   - No crash: `for all x, f(x) does not throw`
2. Wybierz bibliotekę:
   - Python: `hypothesis`
   - JavaScript/TypeScript: `fast-check`
   - Go: `gopter` lub `rapid`
   - Rust: `proptest`
   - Java: `jqwik`
3. Napisz generatory dla custom types
4. Uruchom z dużą liczbą iteracji (min. 100)
5. Gdy test znajdzie counterexample — shrink do minimalnego przypadku

## Przykłady
```python
from hypothesis import given, strategies as st

@given(st.lists(st.integers()))
def test_sort_preserves_length(xs):
    assert len(sorted(xs)) == len(xs)

@given(st.text())
def test_encode_decode_roundtrip(s):
    assert decode(encode(s)) == s
```

## Anty-wzorce
- Testowanie tylko z hardcoded wartościami (to unit test, nie PBT)
- Zbyt słabe generatory (nie pokrywają edge cases)
- Ignorowanie shrunk counterexamples
- Brak custom generatorów dla domain types
