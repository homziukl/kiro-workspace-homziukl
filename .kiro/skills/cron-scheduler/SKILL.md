---
name: "Cron Scheduler"
version: "1.0.0"
description: "Cron syntax, job queues (Celery, Bull, Sidekiq), distributed scheduling, failure recovery"
tags:
  - cron
  - scheduler
  - job-queue
  - celery
  - bull
  - sidekiq
  - background-jobs
---

# Cron Scheduler

## Kiedy używać
Aktywuj ten skill gdy:
- Konfiguracja cron jobs (system cron, cloud schedulers)
- Implementacja job queues (Celery, Bull/BullMQ, Sidekiq)
- Distributed scheduling z failure recovery i idempotency
- Projektowanie retry logic, dead letter queues, job prioritization
- Pliki `**/workers/**`, `**/jobs/**`, `**/queues/**` aktywują ten skill

## Instrukcje

### Cron Syntax Reference
```
┌───────────── minute (0-59)
│ ┌───────────── hour (0-23)
│ │ ┌───────────── day of month (1-31)
│ │ │ ┌───────────── month (1-12)
│ │ │ │ ┌───────────── day of week (0-7, 0=Sun)
│ │ │ │ │
* * * * *

Common patterns:
  */5 * * * *     Every 5 minutes
  0 * * * *       Every hour (at :00)
  0 0 * * *       Daily at midnight
  0 9 * * 1-5     Weekdays at 9 AM
  0 0 1 * *       First day of month
  0 0 * * 0       Every Sunday at midnight
```

### Celery (Python)
```python
from celery import Celery
from celery.schedules import crontab

app = Celery('tasks', broker='redis://localhost:6379/0', backend='redis://localhost:6379/1')

# Periodic tasks
app.conf.beat_schedule = {
    'cleanup-expired-sessions': {
        'task': 'tasks.cleanup_sessions',
        'schedule': crontab(minute=0, hour='*/6'),  # every 6 hours
    },
    'generate-daily-report': {
        'task': 'tasks.daily_report',
        'schedule': crontab(minute=0, hour=8),  # daily at 8 AM
        'args': ('sales',),
    },
}

@app.task(bind=True, max_retries=3, default_retry_delay=60)
def process_order(self, order_id: str):
    try:
        order = fetch_order(order_id)
        process(order)
    except TransientError as exc:
        raise self.retry(exc=exc, countdown=2 ** self.request.retries * 60)

@app.task(acks_late=True, reject_on_worker_lost=True)
def critical_task(data):
    """Task acknowledged only after completion — survives worker crash."""
    process_critical(data)
```

### BullMQ (Node.js)
```typescript
import { Queue, Worker, QueueScheduler } from 'bullmq';

const connection = { host: 'localhost', port: 6379 };

// Queue with scheduler
const orderQueue = new Queue('orders', { connection });

// Add repeatable job (cron-like)
await orderQueue.add('daily-report', { type: 'sales' }, {
  repeat: { cron: '0 8 * * *' },  // daily at 8 AM
});

// Add job with retry
await orderQueue.add('process-order', { orderId: '123' }, {
  attempts: 3,
  backoff: { type: 'exponential', delay: 1000 },
  removeOnComplete: 1000,  // keep last 1000 completed
  removeOnFail: 5000,      // keep last 5000 failed
});

// Worker
const worker = new Worker('orders', async (job) => {
  switch (job.name) {
    case 'process-order':
      await processOrder(job.data.orderId);
      break;
    case 'daily-report':
      await generateReport(job.data.type);
      break;
  }
}, { connection, concurrency: 5 });

worker.on('failed', (job, err) => {
  console.error(`Job ${job?.id} failed: ${err.message}`);
});
```

### Sidekiq (Ruby)
```ruby
class OrderWorker
  include Sidekiq::Worker
  sidekiq_options queue: :critical, retry: 5, backtrace: true

  def perform(order_id)
    order = Order.find(order_id)
    OrderProcessor.new(order).process!
  end
end

# Schedule with sidekiq-cron
Sidekiq::Cron::Job.create(
  name: 'Daily cleanup',
  cron: '0 2 * * *',
  class: 'CleanupWorker'
)
```

### Distributed Scheduling Best Practices
```
1. IDEMPOTENCY: jobs may run more than once — design for it
   - Use unique job IDs
   - Check "already processed" before executing
   - Use database constraints to prevent duplicates

2. LEADER ELECTION: only one scheduler instance should create periodic jobs
   - Redis lock (SETNX) for scheduler leadership
   - Cloud-native: AWS EventBridge, GCP Cloud Scheduler (managed)

3. FAILURE RECOVERY:
   - acks_late: acknowledge after completion, not before
   - Dead Letter Queue: capture permanently failed jobs
   - Alerting: notify on DLQ growth or repeated failures

4. MONITORING:
   - Queue depth (growing = workers can't keep up)
   - Job latency (time from enqueue to start)
   - Failure rate (% of jobs failing)
   - Processing time (p50, p95, p99)
```

### Cloud Schedulers
| Service | Provider | Use Case |
|---------|----------|----------|
| EventBridge Scheduler | AWS | Trigger Lambda/Step Functions on schedule |
| Cloud Scheduler | GCP | HTTP/Pub/Sub triggers on cron schedule |
| Azure Logic Apps | Azure | Workflow triggers with recurrence |
| Kubernetes CronJob | K8s | Container-based scheduled tasks |

## Przykłady

### Example: Reliable order processing pipeline
```
API → Redis Queue → Worker Pool (3 workers)
                        ↓ (on failure after 3 retries)
                    Dead Letter Queue → Alert → Manual review
```

## Anty-wzorce

1. **No idempotency**: job runs twice and creates duplicate records — always design for at-least-once
2. **Unbounded retries**: infinite retries on permanent failures waste resources — set max retries + DLQ
3. **No monitoring**: silent failures accumulate — alert on queue depth, failure rate, DLQ size
4. **Cron on single server**: server dies, jobs stop — use distributed scheduler or cloud-native
5. **Long-running cron jobs**: job takes longer than interval → overlapping executions — use locks or skip-if-running
6. **No timeout**: stuck jobs block workers forever — set job timeout and kill after limit
7. **Acking before completion**: worker crashes after ack → job lost — use acks_late / manual ack
8. **Hardcoded schedules**: changing schedule requires deploy — use config or admin UI
