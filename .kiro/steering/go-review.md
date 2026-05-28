---
inclusion: manual
description: "Go code review: idioms, error handling, goroutine safety"
---

# Go Review — Go code review workflow

## Checklist
1. Error handling — czy wszystkie błędy są sprawdzane i wrappowane z kontekstem?
2. Goroutine safety — czy nie ma race conditions? Użyj `-race` flag
3. Interface compliance — czy interfejsy są małe (1-3 metody)?
4. Naming — czy nazwy są idiomatyczne Go? (camelCase, krótkie nazwy w małym scope)
5. Error types — czy custom errors implementują `error` interface?
6. Context propagation — czy `context.Context` jest przekazywany jako pierwszy argument?
7. Resource cleanup — czy `defer` jest używany do cleanup?
8. Linting — uruchom `golangci-lint run`
9. Testing — czy są table-driven tests? Coverage 80%+?
10. Documentation — czy publiczne funkcje mają godoc komentarze?
