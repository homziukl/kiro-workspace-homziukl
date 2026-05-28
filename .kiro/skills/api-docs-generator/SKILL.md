---
name: "API Docs Generator"
version: "1.0.0"
description: "OpenAPI/Swagger documentation, Postman collections, API reference generation, SDK generation, interactive playground"
tags:
  - openapi
  - swagger
  - api-docs
  - postman
  - sdk-generation
  - api-reference
---

# API Docs Generator

## Kiedy używać
Aktywuj ten skill gdy:
- Writing or generating OpenAPI/Swagger specifications
- Creating Postman collections from API specs
- Generating API reference documentation (Redoc, Swagger UI, Stoplight)
- Auto-generating SDKs from OpenAPI specs (openapi-generator)
- Setting up interactive API playgrounds (try-it-out)
- Documenting REST, GraphQL, or gRPC APIs

## Instrukcje

### OpenAPI 3.1 Specification
```yaml
openapi: 3.1.0
info:
  title: My API
  version: 1.0.0
  description: API for managing resources
  contact: { email: api@example.com }
servers:
  - url: https://api.example.com/v1
    description: Production
  - url: https://staging-api.example.com/v1
    description: Staging
paths:
  /users:
    get:
      summary: List users
      operationId: listUsers
      tags: [Users]
      parameters:
        - name: page
          in: query
          schema: { type: integer, default: 1 }
        - name: limit
          in: query
          schema: { type: integer, default: 20, maximum: 100 }
      responses:
        '200':
          description: Paginated list of users
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserList'
        '401':
          $ref: '#/components/responses/Unauthorized'
components:
  schemas:
    User:
      type: object
      required: [id, email]
      properties:
        id: { type: string, format: uuid }
        email: { type: string, format: email }
        name: { type: string }
        createdAt: { type: string, format: date-time }
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
security:
  - bearerAuth: []
```

### Documentation Tools
```
Swagger UI: interactive try-it-out, classic look
  npx @redocly/cli preview-docs openapi.yaml

Redoc: clean read-only docs, three-panel layout
  npx @redocly/cli build-docs openapi.yaml -o docs/index.html

Stoplight Elements: modern, customizable, embeddable
  <elements-api apiDescriptionUrl="/openapi.yaml" />

Scalar: modern alternative to Swagger UI
  npm install @scalar/api-reference
```

### SDK Generation
```bash
# Generate TypeScript client
npx @openapitools/openapi-generator-cli generate \
  -i openapi.yaml -g typescript-fetch -o sdk/typescript

# Generate Python client
npx @openapitools/openapi-generator-cli generate \
  -i openapi.yaml -g python -o sdk/python

# Validate spec first
npx @redocly/cli lint openapi.yaml
```

### API Documentation Best Practices
```
Every endpoint needs:
  - Summary (short) + Description (detailed)
  - operationId (unique, used for SDK method names)
  - Request/response examples (realistic data)
  - Error responses (400, 401, 403, 404, 422, 500)
  - Authentication requirements

Organization:
  - Group by resource (tags: Users, Orders, Products)
  - Consistent naming: listUsers, getUser, createUser, updateUser, deleteUser
  - Reusable components ($ref) for shared schemas and responses
```

## Przykłady

### Example: Generating docs in CI/CD
```yaml
# .github/workflows/api-docs.yml
- name: Lint OpenAPI spec
  run: npx @redocly/cli lint openapi.yaml
- name: Build docs
  run: npx @redocly/cli build-docs openapi.yaml -o docs/index.html
- name: Deploy to GitHub Pages
  uses: peaceiris/actions-gh-pages@v3
  with:
    publish_dir: ./docs
```

## Anty-wzorce

1. **No examples in spec**: always include realistic request/response examples — they are the most-read part
2. **Generic error responses**: document specific error codes and messages, not just "400 Bad Request"
3. **Spec diverges from implementation**: generate spec from code or validate spec against code in CI
4. **No versioning in spec**: include version in info and server URL
5. **Undocumented authentication**: always document auth requirements per endpoint
6. **No operationId**: SDKs use operationId for method names — missing = ugly generated code
