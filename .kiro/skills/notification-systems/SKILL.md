---
name: "Notification Systems"
version: "1.0.0"
description: "FCM, APNs, in-app notifications, user preferences, queuing, multi-channel orchestration"
tags:
  - notifications
  - push-notifications
  - fcm
  - apns
  - in-app
  - multi-channel
---

# Notification Systems

## Kiedy używać
Aktywuj ten skill gdy:
- Implementing push notifications (FCM, APNs)
- Building in-app notification systems (bell icon, notification center)
- Designing multi-channel notification orchestration (push, email, SMS, in-app)
- Implementing user notification preferences and opt-out
- Setting up notification queuing and delivery guarantees
- Handling notification deduplication and rate limiting

## Instrukcje

### Multi-Channel Architecture
```
Event Source → Notification Service → Channel Router → Delivery
                    │
                    ├── Check user preferences (opt-in/out per channel)
                    ├── Apply rate limiting (max 5 push/hour)
                    ├── Deduplicate (same event within 5 min)
                    └── Route to channels:
                        ├── Push (FCM/APNs) — urgent, real-time
                        ├── Email — detailed, non-urgent
                        ├── SMS — critical alerts only
                        ├── In-app — always, notification center
                        └── Slack/Teams — team notifications
```

### Push Notification Setup
```
Firebase Cloud Messaging (FCM) — Android + iOS + Web:
  1. Create Firebase project, download google-services.json
  2. Register device token on app startup
  3. Send via FCM HTTP v1 API

APNs (Apple Push Notification service) — iOS native:
  1. Create APNs key in Apple Developer portal
  2. Register device token via UIApplication
  3. Send via APNs HTTP/2 API

Payload structure (FCM):
  {
    "message": {
      "token": "device-token",
      "notification": { "title": "New Order", "body": "Order #123 received" },
      "data": { "orderId": "123", "type": "order_created" },
      "android": { "priority": "high" },
      "apns": { "payload": { "aps": { "sound": "default", "badge": 1 } } }
    }
  }
```

### User Preferences
```
Preference model:
  user_id | channel | category      | enabled | quiet_hours
  usr-123 | push    | order_updates | true    | 22:00-08:00
  usr-123 | email   | marketing     | false   | null
  usr-123 | sms     | security      | true    | null

Categories: security (always on), order_updates, marketing, social, system
Channels: push, email, sms, in-app
Quiet hours: suppress non-critical during specified hours
```

### In-App Notifications
```typescript
// Notification model
interface Notification {
  id: string;
  userId: string;
  type: 'info' | 'warning' | 'success' | 'error';
  title: string;
  body: string;
  actionUrl?: string;
  read: boolean;
  createdAt: Date;
}

// Real-time delivery: WebSocket or SSE
// Unread count: badge on bell icon
// Mark as read: on click or "mark all as read"
// Retention: 30 days, then archive/delete
```

### Rate Limiting and Deduplication
```
Rate limits per channel:
  Push: max 5/hour per user (avoid notification fatigue)
  Email: max 3/day per user (transactional exempt)
  SMS: max 2/day per user (cost + annoyance)

Deduplication:
  Key: hash(userId + eventType + entityId)
  Window: 5 minutes
  Action: drop duplicate, keep first
```

## Przykłady

### Example: Node.js notification service
```typescript
async function sendNotification(userId: string, event: NotificationEvent) {
  const prefs = await getUserPreferences(userId);
  const channels = getEnabledChannels(prefs, event.category);

  for (const channel of channels) {
    if (isQuietHours(prefs, channel)) continue;
    if (await isRateLimited(userId, channel)) continue;
    if (await isDuplicate(userId, event)) continue;

    await enqueueNotification({ userId, channel, event });
  }
}
```

## Anty-wzorce

1. **No user preferences**: users must control what they receive — provide granular opt-out
2. **Same message on all channels**: tailor content per channel — push is short, email is detailed
3. **No rate limiting**: notification spam causes users to disable all notifications
4. **Ignoring quiet hours**: sending push at 3am — respect user timezone and quiet hours
5. **No delivery tracking**: track sent/delivered/opened per channel — measure effectiveness
6. **Synchronous sending**: notification delivery should be async (queue) — don't block the main flow
