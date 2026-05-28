---
name: "Email Systems"
version: "1.0.0"
description: "SendGrid, AWS SES, Postmark, MJML, React Email, deliverability (SPF/DKIM/DMARC), bounce handling"
tags:
  - email
  - sendgrid
  - ses
  - postmark
  - mjml
  - deliverability
  - spf
  - dkim
  - dmarc
---

# Email Systems

## Kiedy używać
Aktywuj ten skill gdy:
- Choosing an email service provider (SendGrid, SES, Postmark)
- Building responsive email templates (MJML, React Email)
- Setting up email deliverability (SPF, DKIM, DMARC)
- Implementing transactional email workflows
- Handling bounces, complaints, and unsubscribes
- Designing email sending architecture (queues, rate limiting)

## Instrukcje

### Provider Selection
```
AWS SES:
  Best for: high volume, AWS ecosystem, cost ($0.10/1000 emails)
  Setup: verify domain, request production access
  Strengths: cheapest at scale, SNS notifications for bounces

SendGrid:
  Best for: marketing + transactional, analytics, templates
  Setup: API key, domain authentication
  Strengths: template editor, A/B testing, detailed analytics

Postmark:
  Best for: transactional only, highest deliverability
  Setup: server token, domain verification
  Strengths: fastest delivery, dedicated IP, message streams
```

### Email Template Development
```
MJML (recommended for responsive emails):
  <mjml>
    <mj-body>
      <mj-section>
        <mj-column>
          <mj-text font-size="20px">Welcome, {{name}}!</mj-text>
          <mj-button href="{{confirmUrl}}">Confirm Email</mj-button>
        </mj-column>
      </mj-section>
    </mj-body>
  </mjml>
  → Compiles to responsive HTML compatible with all email clients

React Email (modern approach):
  import { Html, Button, Text } from '@react-email/components';
  export default function Welcome({ name, confirmUrl }) {
    return (
      <Html>
        <Text>Welcome, {name}!</Text>
        <Button href={confirmUrl}>Confirm Email</Button>
      </Html>
    );
  }
```

### Deliverability Setup
```
SPF (Sender Policy Framework):
  DNS TXT record: v=spf1 include:sendgrid.net include:amazonses.com ~all
  Purpose: declares which servers can send email for your domain

DKIM (DomainKeys Identified Mail):
  DNS CNAME/TXT record: provider-specific public key
  Purpose: cryptographic signature proving email wasn't tampered

DMARC (Domain-based Message Authentication):
  DNS TXT record: v=DMARC1; p=quarantine; rua=mailto:dmarc@example.com
  Purpose: policy for handling SPF/DKIM failures
  Progression: p=none (monitor) → p=quarantine → p=reject

Checklist:
  ✓ SPF record includes all sending services
  ✓ DKIM signing enabled and verified
  ✓ DMARC policy set (start with p=none)
  ✓ Dedicated sending domain (mail.example.com)
  ✓ Warm up new IP/domain gradually (start with engaged users)
```

### Bounce and Complaint Handling
```
Hard bounce: invalid email → remove from list immediately
Soft bounce: temporary issue → retry 3 times, then suppress
Complaint (spam report): unsubscribe immediately, never email again
Unsubscribe: honor within 24 hours (CAN-SPAM, GDPR requirement)

Architecture:
  Email sent → webhook/SNS notification → process event
    → bounce: mark email as invalid in DB
    → complaint: add to suppression list
    → delivery: update last_delivered timestamp
```

## Przykłady

### Example: AWS SES with Node.js
```typescript
import { SESv2Client, SendEmailCommand } from '@aws-sdk/client-sesv2';

const ses = new SESv2Client({ region: 'us-east-1' });

await ses.send(new SendEmailCommand({
  FromEmailAddress: 'noreply@mail.example.com',
  Destination: { ToAddresses: ['user@example.com'] },
  Content: {
    Simple: {
      Subject: { Data: 'Welcome!' },
      Body: { Html: { Data: htmlContent } },
    },
  },
}));
```

## Anty-wzorce

1. **No SPF/DKIM/DMARC**: emails land in spam — set up all three before sending
2. **Sending from main domain**: use subdomain (mail.example.com) — protects main domain reputation
3. **No bounce handling**: continued sending to invalid addresses destroys sender reputation
4. **HTML tables for layout**: use MJML or React Email — raw HTML email is painful and error-prone
5. **No unsubscribe link**: legally required (CAN-SPAM, GDPR) — always include one-click unsubscribe
6. **Sending bulk from transactional IP**: separate transactional and marketing email streams
