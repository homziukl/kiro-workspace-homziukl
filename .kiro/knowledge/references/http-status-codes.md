# HTTP Status Codes — Quick Reference

## 1xx Informational
| Code | Name | Use |
|------|------|-----|
| 100 | Continue | Client should continue request |
| 101 | Switching Protocols | WebSocket upgrade |

## 2xx Success
| Code | Name | Use |
|------|------|-----|
| 200 | OK | Standard success |
| 201 | Created | Resource created (POST) |
| 202 | Accepted | Async processing started |
| 204 | No Content | Success, no body (DELETE) |

## 3xx Redirection
| Code | Name | Use |
|------|------|-----|
| 301 | Moved Permanently | URL changed permanently (SEO) |
| 302 | Found | Temporary redirect |
| 304 | Not Modified | Cache still valid (ETag) |
| 307 | Temporary Redirect | Preserves HTTP method |
| 308 | Permanent Redirect | Preserves HTTP method |

## 4xx Client Error
| Code | Name | Use |
|------|------|-----|
| 400 | Bad Request | Invalid input / validation error |
| 401 | Unauthorized | Not authenticated |
| 403 | Forbidden | Authenticated but not authorized |
| 404 | Not Found | Resource doesn't exist |
| 405 | Method Not Allowed | Wrong HTTP method |
| 409 | Conflict | Resource conflict (duplicate) |
| 413 | Payload Too Large | Request body too big |
| 415 | Unsupported Media Type | Wrong Content-Type |
| 422 | Unprocessable Entity | Validation error (semantic) |
| 429 | Too Many Requests | Rate limited |

## 5xx Server Error
| Code | Name | Use |
|------|------|-----|
| 500 | Internal Server Error | Unhandled server error |
| 502 | Bad Gateway | Upstream service error |
| 503 | Service Unavailable | Server overloaded / maintenance |
| 504 | Gateway Timeout | Upstream timeout |

## Common Patterns
- **REST CRUD:** POST→201, GET→200, PUT→200, PATCH→200, DELETE→204
- **Auth flow:** No token→401, Bad permissions→403
- **Validation:** Syntax error→400, Semantic error→422
- **Rate limit:** 429 + Retry-After header
