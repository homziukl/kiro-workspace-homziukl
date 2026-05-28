---
name: "Error Handling Patterns"
version: "1.0.0"
description: "Result/Either, error boundaries, global handlers, RFC 7807, error taxonomy, retry/circuit breaker"
tags:
  - error-handling
  - result-type
  - error-boundaries
  - rfc-7807
  - circuit-breaker
  - retry
---

# Error Handling Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie error handling strategy (cross-language)
- Implementacja Result/Either pattern (functional error handling)
- React Error Boundaries, global exception handlers
- API error responses (RFC 7807 Problem Details)
- Retry logic z exponential backoff i circuit breaker
- Error taxonomy i classification

## Instrukcje

### Error Taxonomy
```
Operational Errors (expected, recoverable):
  - Network timeout → retry with backoff
  - DB connection lost → reconnect, retry
  - Rate limited → backoff, queue
  - Invalid user input → return 400 with details
  - Resource not found → return 404

Programming Errors (bugs, not recoverable):
  - TypeError, ReferenceError → fix the code
  - Assertion failure → fix the logic
  - Stack overflow → fix recursion
  → These should crash the process (fail fast)
```

### Result/Either Pattern
```typescript
// TypeScript Result type — no exceptions, explicit error handling
type Result<T, E = Error> = { ok: true; value: T } | { ok: false; error: E };

function ok<T>(value: T): Result<T, never> { return { ok: true, value }; }
function err<E>(error: E): Result<never, E> { return { ok: false, error }; }

async function createUser(data: UserInput): Promise<Result<User, ValidationError | DbError>> {
  const validation = validateUser(data);
  if (!validation.ok) return err(validation.error);

  try {
    const user = await db.users.create(data);
    return ok(user);
  } catch (e) {
    return err(new DbError('Failed to create user', { cause: e }));
  }
}

// Usage — caller MUST handle both cases
const result = await createUser(input);
if (result.ok) {
  res.status(201).json(result.value);
} else {
  res.status(400).json({ error: result.error.message });
}
```

### RFC 7807 Problem Details (API errors)
```json
{
  "type": "https://api.example.com/errors/insufficient-funds",
  "title": "Insufficient Funds",
  "status": 422,
  "detail": "Account balance ($10.00) is less than the transfer amount ($50.00)",
  "instance": "/transfers/txn-abc123",
  "balance": 1000,
  "required": 5000
}
```

```typescript
// Express global error handler
app.use((err: AppError, req: Request, res: Response, next: NextFunction) => {
  const problem = {
    type: `https://api.example.com/errors/${err.code}`,
    title: err.title || 'Internal Server Error',
    status: err.statusCode || 500,
    detail: err.message,
    instance: req.originalUrl,
    traceId: req.headers['x-trace-id'],
  };
  res.status(problem.status).json(problem);
});
```

### React Error Boundaries
```tsx
class ErrorBoundary extends React.Component<Props, State> {
  state = { hasError: false, error: null };

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    reportError(error, info.componentStack);
  }

  render() {
    if (this.state.hasError) {
      return <ErrorFallback error={this.state.error} onRetry={() => this.setState({ hasError: false })} />;
    }
    return this.props.children;
  }
}

// Usage: wrap feature boundaries, not the entire app
<ErrorBoundary fallback={<PaymentErrorUI />}>
  <PaymentForm />
</ErrorBoundary>
```

### Retry with Exponential Backoff
```typescript
async function withRetry<T>(
  fn: () => Promise<T>,
  options: { maxRetries?: number; baseDelay?: number; maxDelay?: number } = {}
): Promise<T> {
  const { maxRetries = 3, baseDelay = 1000, maxDelay = 30000 } = options;

  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      return await fn();
    } catch (error) {
      if (attempt === maxRetries) throw error;
      if (!isRetryable(error)) throw error;

      const delay = Math.min(baseDelay * 2 ** attempt + Math.random() * 1000, maxDelay);
      await sleep(delay);
    }
  }
  throw new Error('Unreachable');
}

function isRetryable(error: unknown): boolean {
  if (error instanceof HttpError) return [408, 429, 500, 502, 503, 504].includes(error.status);
  if (error instanceof Error && error.message.includes('ECONNRESET')) return true;
  return false;
}
```

### Circuit Breaker
```typescript
class CircuitBreaker {
  private failures = 0;
  private lastFailure = 0;
  private state: 'closed' | 'open' | 'half-open' = 'closed';

  constructor(
    private threshold: number = 5,
    private resetTimeout: number = 30000,
  ) {}

  async execute<T>(fn: () => Promise<T>): Promise<T> {
    if (this.state === 'open') {
      if (Date.now() - this.lastFailure > this.resetTimeout) {
        this.state = 'half-open';
      } else {
        throw new CircuitOpenError('Circuit breaker is open');
      }
    }
    try {
      const result = await fn();
      this.onSuccess();
      return result;
    } catch (error) {
      this.onFailure();
      throw error;
    }
  }

  private onSuccess() { this.failures = 0; this.state = 'closed'; }
  private onFailure() {
    this.failures++;
    this.lastFailure = Date.now();
    if (this.failures >= this.threshold) this.state = 'open';
  }
}
```

## Przykłady

### Example: Layered error handling
```
Controller: catch domain errors → map to HTTP status + RFC 7807
Service: catch infra errors → wrap in domain errors, retry transient
Repository: catch DB errors → wrap in RepositoryError
Infrastructure: raw errors (network, timeout, connection)
```

## Anty-wzorce

1. **Swallowing errors**: `catch (e) {}` — always log, report, or re-throw
2. **Generic error messages**: "Something went wrong" — provide actionable details
3. **Throwing strings**: `throw "error"` — always throw Error objects with stack traces
4. **Retrying non-retryable errors**: retrying 404 or 401 is pointless — classify errors first
5. **No circuit breaker**: failing service gets hammered with retries — break the circuit after threshold
6. **Exposing internal errors**: stack traces in API responses — sanitize errors for external consumers
7. **Catch-all at every level**: try/catch in every function — handle at appropriate boundaries only
8. **No error monitoring**: errors happen silently — use Sentry, Datadog, or similar for alerting
