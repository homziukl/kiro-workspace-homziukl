---
name: "Auth Patterns Advanced"
version: "1.0.0"
description: "All OAuth2 grants, SAML, passkeys/WebAuthn, magic link, social login, session management, token storage, multi-tenant"
tags:
  - authentication
  - oauth2
  - saml
  - passkeys
  - webauthn
  - session-management
  - multi-tenant
  - social-login
---

# Auth Patterns Advanced

## Kiedy używać
Aktywuj ten skill gdy:
- Implementing OAuth2 flows (authorization code, PKCE, client credentials, device code)
- Integrating SAML for enterprise SSO
- Adding passkeys/WebAuthn for passwordless authentication
- Implementing magic link or OTP-based login
- Building social login (Google, GitHub, Apple Sign-In)
- Designing session management and token storage strategies
- Building multi-tenant authentication

## Instrukcje

### OAuth2 Grant Types
```
Authorization Code + PKCE (recommended for SPAs and mobile):
  1. Client generates code_verifier + code_challenge
  2. Redirect to /authorize?response_type=code&code_challenge=...
  3. User authenticates, gets authorization code
  4. Client exchanges code + code_verifier for tokens
  Best for: public clients (SPA, mobile, CLI)

Client Credentials (machine-to-machine):
  POST /token { grant_type: client_credentials, client_id, client_secret }
  Best for: service-to-service, no user context

Device Code (smart TV, CLI):
  1. POST /device/code → returns device_code + user_code + verification_uri
  2. Show user_code and URL to user
  3. Poll /token until user completes auth on another device
  Best for: input-constrained devices

Refresh Token:
  POST /token { grant_type: refresh_token, refresh_token }
  Rotate refresh token on each use (one-time use)
  Store refresh token securely (httpOnly cookie or secure storage)
```

### Passkeys / WebAuthn
```typescript
// Registration
const credential = await navigator.credentials.create({
  publicKey: {
    challenge: serverChallenge,
    rp: { name: "My App", id: "example.com" },
    user: { id: userId, name: email, displayName: name },
    pubKeyCredParams: [{ alg: -7, type: "public-key" }], // ES256
    authenticatorSelection: {
      authenticatorAttachment: "platform", // built-in (Touch ID, Windows Hello)
      residentKey: "required",            // discoverable credential
      userVerification: "required",
    },
  },
});
// Send credential to server → store public key

// Authentication
const assertion = await navigator.credentials.get({
  publicKey: { challenge: serverChallenge, rpId: "example.com" },
});
// Send assertion to server → verify signature with stored public key
```

### Session Management
```
Stateful sessions (server-side):
  Session ID in httpOnly, Secure, SameSite=Lax cookie
  Session data in Redis/DB (user, roles, expiry)
  Pros: revocable, no token size limit
  Cons: requires session store, sticky sessions or shared store

Stateless tokens (JWT):
  Access token: short-lived (15 min), in memory
  Refresh token: long-lived (7-30 days), httpOnly cookie
  Pros: no server state, scalable
  Cons: not revocable until expiry (use blocklist for logout)

Hybrid (recommended):
  JWT access token (15 min) + server-side refresh token (rotated)
  Revocation: delete refresh token from DB on logout
```

### Token Storage
```
Browser:
  Access token: in-memory variable (NOT localStorage)
  Refresh token: httpOnly, Secure, SameSite=Strict cookie
  NEVER store tokens in localStorage (XSS vulnerable)

Mobile:
  iOS: Keychain (SecItemAdd)
  Android: EncryptedSharedPreferences or Keystore
  NEVER store in AsyncStorage/SharedPreferences (unencrypted)

Server-side:
  Encrypt at rest, use secrets manager for service tokens
```

### Multi-Tenant Authentication
```
Tenant identification:
  Subdomain: tenant1.app.com → extract tenant from host
  Path: app.com/tenant1/... → extract from URL
  Header: X-Tenant-ID (for APIs)
  Login: user selects org, or email domain maps to tenant

Isolation:
  Separate DB per tenant (strongest isolation)
  Shared DB, tenant_id column (most common)
  Separate auth provider per tenant (enterprise SSO)
```

## Przykłady

### Example: Magic link authentication
```typescript
// Generate magic link
const token = crypto.randomBytes(32).toString('hex');
await redis.set(`magic:${token}`, userId, 'EX', 600); // 10 min expiry
const link = `https://app.com/auth/magic?token=${token}`;
await sendEmail(email, 'Login Link', `Click here: ${link}`);

// Verify magic link
app.get('/auth/magic', async (req, res) => {
  const userId = await redis.get(`magic:${req.query.token}`);
  if (!userId) return res.status(401).json({ error: 'Invalid or expired link' });
  await redis.del(`magic:${req.query.token}`); // one-time use
  const session = await createSession(userId);
  res.cookie('session', session.id, { httpOnly: true, secure: true });
  res.redirect('/dashboard');
});
```

## Anty-wzorce

1. **Tokens in localStorage**: XSS can steal them — use httpOnly cookies for refresh tokens
2. **Long-lived access tokens**: 24h+ access tokens are dangerous — use 15 min + refresh token rotation
3. **No PKCE for public clients**: authorization code without PKCE is vulnerable to interception
4. **Same secret for all tenants**: each tenant should have isolated credentials and sessions
5. **No token rotation**: refresh tokens should be one-time use — rotate on each refresh
6. **Password-only auth**: offer passkeys, magic link, or social login — reduce password dependency
7. **No rate limiting on auth endpoints**: brute force protection is essential — 5-10 attempts then lockout
