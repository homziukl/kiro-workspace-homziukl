---
name: "Policy Generator"
version: "1.0.0"
description: "Privacy policy, Terms of Service, acceptable use, cookie policy generation"
tags:
  - policy
  - privacy
  - terms-of-service
  - legal
  - compliance
  - cookie
---

# Policy Generator

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik potrzebuje privacy policy dla aplikacji lub strony
- Tworzenie Terms of Service (ToS) lub Terms of Use
- Generowanie cookie policy zgodnej z GDPR/ePrivacy
- Tworzenie Acceptable Use Policy (AUP)
- Aktualizacja istniejących polityk po zmianach w produkcie

## Instrukcje

### Privacy Policy Structure
```markdown
# Privacy Policy
Last updated: [Date]

## 1. Introduction
Who we are, what this policy covers, contact information.

## 2. Information We Collect
- Information you provide (account data, payment, communications)
- Information collected automatically (IP, device, cookies, usage data)
- Information from third parties (OAuth providers, analytics)

## 3. How We Use Your Information
- Provide and maintain the service
- Process transactions
- Send communications (transactional, marketing with consent)
- Improve the service (analytics, A/B testing)
- Security and fraud prevention

## 4. How We Share Your Information
- Service providers (list categories: hosting, payment, analytics)
- Legal requirements (court orders, law enforcement)
- Business transfers (merger, acquisition)
- With your consent

## 5. Data Retention
How long we keep each category of data and why.

## 6. Your Rights
- Access, correction, deletion, portability (GDPR)
- Opt-out of sale/sharing (CCPA)
- How to exercise rights (email, in-app, form)

## 7. Cookies and Tracking
Link to cookie policy or inline description.

## 8. Security
Measures we take to protect data (encryption, access controls).

## 9. Children's Privacy
COPPA compliance if applicable (under 13/16).

## 10. Changes to This Policy
How we notify users of changes.

## 11. Contact Us
DPO contact, email, physical address.
```

### Terms of Service Structure
```markdown
# Terms of Service

## 1. Acceptance of Terms
## 2. Description of Service
## 3. User Accounts (registration, responsibilities, termination)
## 4. Acceptable Use (what's allowed, what's prohibited)
## 5. Intellectual Property (who owns what)
## 6. User Content (license grant, responsibility, moderation)
## 7. Payment Terms (pricing, billing, refunds)
## 8. Disclaimers (as-is, no warranty)
## 9. Limitation of Liability (cap on damages)
## 10. Indemnification
## 11. Termination
## 12. Governing Law and Disputes
## 13. Changes to Terms
## 14. Contact Information
```

### Cookie Policy Requirements
- List all cookies by category: strictly necessary, functional, analytics, marketing
- For each cookie: name, provider, purpose, expiry, type (first/third party)
- Explain how to manage cookie preferences
- Link to consent management tool

### Policy Generation Checklist
- [ ] Jurisdiction identified (EU, US, California, global)
- [ ] All data processing activities covered
- [ ] Third-party services listed with purposes
- [ ] User rights clearly explained with exercise mechanism
- [ ] Retention periods specified per data category
- [ ] Contact information for privacy inquiries
- [ ] Last updated date included
- [ ] Plain language (readable by non-lawyers)

### Customization by Business Type
- **SaaS B2B**: emphasize DPA, sub-processors, data ownership, SLA
- **E-commerce**: payment processing, shipping data, marketing consent
- **Mobile app**: device permissions, push notifications, location data
- **Marketplace**: user-generated content, seller/buyer responsibilities
- **Healthcare**: HIPAA notice, PHI handling, BAA requirements

## Przykłady

### Example: Cookie table
```
| Cookie Name    | Provider | Purpose              | Expiry  | Type        |
|---------------|----------|----------------------|---------|-------------|
| session_id    | Us       | Session management   | Session | Necessary   |
| csrf_token    | Us       | Security (CSRF)      | Session | Necessary   |
| _ga           | Google   | Analytics            | 2 years | Analytics   |
| _fbp          | Facebook | Ad targeting         | 3 months| Marketing   |
| preferences   | Us       | User preferences     | 1 year  | Functional  |
```

## Anty-wzorce

1. **Copy-paste from another site**: policies must reflect YOUR actual data practices
2. **Legalese overload**: write in plain language — users should understand their rights
3. **Set and forget**: policies must be updated when data practices change
4. **Missing cookie consent**: placing analytics/marketing cookies before consent (GDPR violation)
5. **No contact mechanism**: users must be able to exercise their rights easily
6. **Overpromising security**: don't claim "100% secure" — say "commercially reasonable measures"
