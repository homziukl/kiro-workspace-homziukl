---
name: "Webhook Patterns"
version: "1.0.0"
description: "Webhook design, HMAC signing, retry/backoff, idempotency, delivery guarantees, testing"
tags:
  - webhooks
  - hmac
  - retry
  - idempotency
  - event-delivery
  - callbacks
---

# Webhook Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie webhook systemu (sender lub receiver)
- Implementacja HMAC signature verification
- Retry logic z exponential backoff dla failed deliveries
- Idempotency handling (deduplikacja powtórzonych webhooków)
- Testowanie webhooków (ngrok, local tunnels, mock servers)

## Instrukcje

### Webhook Sender (Provider)
```typescript
import crypto from 'crypto';

async function sendWebhook(url: string, event: WebhookEvent, secret: string) {
  const payload = JSON.stringify(event);
  const timestamp = Math.floor(Date.now() / 1000).toString();
  const signature = crypto
    .createHmac('sha256', secret)
    .update(`${timestamp}.${payload}`)
    .digest('hex');

  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Webhook-Signature': `sha256=${signature}`,
      'X-Webhook-Timestamp': timestamp,
      'X-Webhook-ID': event.id,  // for idempotency
    },
    body: payload,
    signal: AbortSignal.timeout(10000),  // 10s timeout
  });

  if (!response.ok) throw new WebhookDeliveryError(response.status);
}
```

### Webhook Receiver (Consumer)
```typescript
import crypto from 'crypto';

function verifyWebhookSignature(
  payload: string, signature: string, timestamp: string, secret: string
): boolean {
  // Prevent replay attacks — reject if timestamp > 5 minutes old
  const age = Math.floor(Date.now() / 1000) - parseInt(timestamp);
  if (age > 300) return false;

  const expected = crypto
    .createHmac('sha256', secret)
    .update(`${timestamp}.${payload}`)
    .digest('hex');

  // Timing-safe comparison to prevent timing attacks
  return crypto.timingSafeEqual(
    Buffer.from(signature), Buffer.from(`sha256=${expected}`)
  );
}

app.post('/webhooks/orders', async (req, res) => {
  const signature = req.headers['x-webhook-signature'] as string;
  const timestamp = req.headers['x-webhook-timestamp'] as string;
  const webhookId = req.headers['x-webhook-id'] as string;

  // 1. Verify signature
  if (!verifyWebhookSignature(req.rawBody, signature, timestamp, WEBHOOK_SECRET)) {
    return res.status(401).json({ error: 'Invalid signature' });
  }

  // 2. Idempotency check
  if (await isAlreadyProcessed(webhookId)) {
    return res.status(200).json({ status: 'already processed' });
  }

  // 3. Respond immediately (200 OK), process async
  res.status(200).json({ status: 'accepted' });

  // 4. Process in background
  await processWebhookAsync(req.body);
  await markAsProcessed(webhookId);
});
```

### Retry Strategy (Sender Side)
```
Attempt 1: immediate
Attempt 2: 1 minute
Attempt 3: 5 minutes
Attempt 4: 30 minutes
Attempt 5: 2 hours
Attempt 6: 8 hours
Attempt 7: 24 hours (final)

After all retries exhausted:
  → Mark as failed
  → Notify webhook owner (email/dashboard)
  → Allow manual retry from admin UI
```

```typescript
const RETRY_DELAYS = [0, 60, 300, 1800, 7200, 28800, 86400]; // seconds

async function deliverWithRetry(webhook: Webhook, attempt = 0): Promise<void> {
  try {
    await sendWebhook(webhook.url, webhook.event, webhook.secret);
    await markDelivered(webhook.id);
  } catch (error) {
    if (attempt >= RETRY_DELAYS.length - 1) {
      await markFailed(webhook.id);
      await notifyOwner(webhook);
      return;
    }
    await scheduleRetry(webhook, attempt + 1, RETRY_DELAYS[attempt + 1]);
  }
}
```

### Idempotency Pattern
```typescript
// Redis-based idempotency (receiver side)
async function isAlreadyProcessed(webhookId: string): Promise<boolean> {
  const key = `webhook:processed:${webhookId}`;
  const result = await redis.set(key, '1', 'NX', 'EX', 86400 * 7); // 7 days TTL
  return result === null; // null = key already existed = already processed
}
```

### Webhook Event Design
```json
{
  "id": "evt_abc123",
  "type": "order.completed",
  "created_at": "2024-01-15T10:30:00Z",
  "api_version": "2024-01-01",
  "data": {
    "object": {
      "id": "ord_xyz789",
      "status": "completed",
      "amount": 9999,
      "currency": "usd"
    }
  }
}
```

Design rules:
- Include event `id` for idempotency
- Include `type` for routing (dot-notation: `resource.action`)
- Include `api_version` for backward compatibility
- Include full object in `data` (not just ID — avoid extra API calls)
- Use consistent naming: `created`, `updated`, `deleted`

### Testing Webhooks
```bash
# Local development with ngrok
ngrok http 3000
# Use the ngrok URL as webhook endpoint for testing

# CLI testing with curl
curl -X POST http://localhost:3000/webhooks/orders \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Signature: sha256=abc123" \
  -H "X-Webhook-ID: test-001" \
  -d '{"type":"order.completed","data":{"id":"123"}}'
```

## Przykłady

### Example: Webhook delivery pipeline
```
Event occurs → Webhook Queue (Redis/SQS)
                    ↓
              Delivery Worker → HTTP POST to subscriber
                    ↓ (on failure)
              Retry Queue (exponential backoff)
                    ↓ (after max retries)
              Dead Letter → Dashboard notification
```

## Anty-wzorce

1. **No signature verification**: anyone can send fake webhooks — always verify HMAC signature
2. **Synchronous processing**: slow processing blocks response → sender retries → duplicate work — respond 200 immediately, process async
3. **No idempotency**: retries cause duplicate processing — track webhook IDs, deduplicate
4. **No replay protection**: old webhooks can be replayed — check timestamp freshness (<5 min)
5. **String comparison for signatures**: vulnerable to timing attacks — use crypto.timingSafeEqual
6. **No retry on sender side**: single delivery attempt means lost events — implement exponential backoff
7. **Sending only IDs**: receiver must call API to get data → extra latency, rate limits — include full payload
8. **No webhook management UI**: subscribers can't see delivery status — provide logs, retry button, health dashboard
