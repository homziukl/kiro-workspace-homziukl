---
name: "Backend Patterns"
version: "1.0.0"
description: "Middleware pipeline, error handling, logging, caching, background jobs, graceful shutdown"
tags:
  - backend
  - middleware
  - caching
  - logging
  - error-handling
---

# Backend Patterns

## Kiedy używać
Przy pracy z backendem aplikacji. Aktywuj ten skill gdy:
- Projektujesz architekturę serwera (Express, Fastify, Django, Go)
- Implementujesz middleware pipeline
- Konfigurujesz logging, caching, background jobs
- Obsługujesz błędy i graceful shutdown
- Projektujesz warstwę serwisową (service layer)

## Instrukcje
1. **Layered architecture**: Controller → Service → Repository — separacja odpowiedzialności
2. **Middleware pipeline**: auth → rate limit → validation → handler → error handler
3. **Error handling**: centralized error handler, custom error classes, proper HTTP status codes
4. **Logging**: structured logging (JSON), correlation ID per request, log levels (error/warn/info/debug)
5. **Caching**: Redis/Memcached dla hot data, cache invalidation strategy, TTL na każdym kluczu
6. **Background jobs**: kolejki (Bull, Celery, Asynq) dla długich operacji, retry z exponential backoff
7. **Graceful shutdown**: obsłuż SIGTERM, dokończ aktywne requesty, zamknij połączenia DB/Redis
8. **Health checks**: `/health` endpoint (liveness), `/ready` endpoint (readiness — DB, Redis, etc.)
9. **Configuration**: env variables, config validation at startup (fail fast), no hardcoded values
10. **Rate limiting**: per IP, per user, per endpoint — sliding window algorithm

## Przykłady

```typescript
// Layered architecture
// Controller — HTTP concerns only
class UserController {
  constructor(private userService: UserService) {}

  async getUser(req: Request, res: Response) {
    const user = await this.userService.findById(req.params.id);
    res.json({ data: user, error: null });
  }
}

// Service — business logic
class UserService {
  constructor(private userRepo: UserRepository) {}

  async findById(id: string): Promise<User> {
    const user = await this.userRepo.findById(id);
    if (!user) throw new NotFoundError(`User ${id} not found`);
    return user;
  }
}

// Repository — data access
class UserRepository {
  async findById(id: string): Promise<User | null> {
    return db.query('SELECT * FROM users WHERE id = $1', [id]);
  }
}
```

```typescript
// Graceful shutdown
process.on('SIGTERM', async () => {
  logger.info('SIGTERM received, shutting down gracefully');
  server.close();
  await db.end();
  await redis.quit();
  process.exit(0);
});
```

```typescript
// Centralized error handler
app.use((err: Error, req: Request, res: Response, next: NextFunction) => {
  const status = err instanceof AppError ? err.statusCode : 500;
  const message = status === 500 ? 'Internal Server Error' : err.message;
  logger.error({ err, requestId: req.id, path: req.path });
  res.status(status).json({ data: null, error: { code: err.name, message } });
});
```

## Anty-wzorce
- Logika biznesowa w kontrolerach (mieszanie HTTP z domeną)
- Brak centralized error handling (try/catch w każdym handlerze)
- `console.log` zamiast structured logging
- Brak graceful shutdown (utrata danych przy restarcie)
- Cache bez TTL (stale data forever)
- Synchroniczne operacje blokujące event loop (Node.js)
- Brak health check endpoints (orchestrator nie wie o stanie serwisu)
- Hardcoded config values zamiast env variables
