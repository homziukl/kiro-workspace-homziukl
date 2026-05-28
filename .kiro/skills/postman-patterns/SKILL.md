---
name: "Postman Patterns"
version: "1.0.0"
description: "Collection organization, environments, pre-request scripts, test scripts, Newman CI/CD integration"
tags:
  - postman
  - api-testing
  - newman
  - collections
  - environments
---

# Postman Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Organizing Postman collections for team collaboration
- Writing pre-request scripts (auth tokens, dynamic data)
- Writing test scripts for API response validation
- Setting up environments (dev, staging, prod)
- Running collections in CI/CD with Newman
- Generating documentation from Postman collections

## Instrukcje

### Collection Organization
```
Collection: My API
├── Auth/
│   ├── Login (POST /auth/login)
│   ├── Refresh Token (POST /auth/refresh)
│   └── Logout (POST /auth/logout)
├── Users/
│   ├── List Users (GET /users)
│   ├── Get User (GET /users/:id)
│   ├── Create User (POST /users)
│   ├── Update User (PATCH /users/:id)
│   └── Delete User (DELETE /users/:id)
└── Orders/
    ├── Create Order (POST /orders)
    └── Get Order (GET /orders/:id)

Naming convention: HTTP_METHOD Resource_Action
  GET List Users, POST Create User, PATCH Update User
```

### Environment Variables
```json
{
  "dev": {
    "baseUrl": "http://localhost:3000/api/v1",
    "authToken": "",
    "testUserId": ""
  },
  "staging": {
    "baseUrl": "https://staging-api.example.com/v1",
    "authToken": "",
    "testUserId": ""
  }
}
```

### Pre-Request Scripts
```javascript
// Auto-login before protected requests
if (!pm.environment.get('authToken')) {
  pm.sendRequest({
    url: pm.environment.get('baseUrl') + '/auth/login',
    method: 'POST',
    header: { 'Content-Type': 'application/json' },
    body: {
      mode: 'raw',
      raw: JSON.stringify({
        email: pm.environment.get('testEmail'),
        password: pm.environment.get('testPassword')
      })
    }
  }, (err, res) => {
    const token = res.json().token;
    pm.environment.set('authToken', token);
  });
}

// Generate dynamic data
pm.variables.set('randomEmail', `test-${Date.now()}@example.com`);
pm.variables.set('timestamp', new Date().toISOString());
```

### Test Scripts
```javascript
// Status code
pm.test('Status 200', () => pm.response.to.have.status(200));

// Response structure
pm.test('Response has required fields', () => {
  const json = pm.response.json();
  pm.expect(json).to.have.property('id');
  pm.expect(json).to.have.property('email');
  pm.expect(json.email).to.be.a('string');
});

// Save response data for chaining
const userId = pm.response.json().id;
pm.environment.set('testUserId', userId);

// Response time
pm.test('Response time < 500ms', () => {
  pm.expect(pm.response.responseTime).to.be.below(500);
});

// JSON Schema validation
const schema = { type: 'object', required: ['id', 'email'] };
pm.test('Schema valid', () => pm.response.to.have.jsonSchema(schema));
```

### Newman CI/CD
```bash
# Install
npm install -g newman newman-reporter-htmlextra

# Run collection
newman run collection.json \
  -e environments/staging.json \
  --reporters cli,htmlextra \
  --reporter-htmlextra-export reports/api-test.html \
  --iteration-count 1 \
  --bail  # stop on first failure
```

## Przykłady

### Example: GitHub Actions integration
```yaml
- name: Run API tests
  run: |
    npx newman run tests/api-collection.json \
      -e tests/environments/ci.json \
      --reporters cli,junit \
      --reporter-junit-export results.xml
- name: Publish results
  uses: dorny/test-reporter@v1
  with:
    name: API Tests
    path: results.xml
    reporter: java-junit
```

## Anty-wzorce

1. **Hardcoded URLs in requests**: always use `{{baseUrl}}` environment variable
2. **No test scripts**: collections without tests are just documentation — add assertions
3. **Shared credentials in collection**: use environment variables, never commit secrets
4. **No request chaining**: use `pm.environment.set()` to pass data between requests (e.g., created ID)
5. **Ignoring Newman for CI**: manual Postman testing doesn't scale — automate with Newman
6. **Monolithic collection**: split by resource/domain — large collections are hard to maintain
