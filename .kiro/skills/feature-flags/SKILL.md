---
name: "Feature Flags"
version: "1.0.0"
description: "LaunchDarkly, Unleash, gradual rollouts, kill switches, flag lifecycle, stale flags"
tags:
  - feature-flags
  - launchdarkly
  - unleash
  - gradual-rollout
  - kill-switch
  - toggles
---

# Feature Flags

## Kiedy używać
Aktywuj ten skill gdy:
- Implementacja feature flags (LaunchDarkly, Unleash, Flagsmith, custom)
- Gradual rollout strategy (percentage, user segment, geography)
- Kill switches dla szybkiego wyłączania funkcjonalności
- Flag lifecycle management (creation → rollout → cleanup)
- Pliki `**/flags/**`, `**/experiments/**`, `**/features/**` aktywują ten skill

## Instrukcje

### Feature Flag Types
| Type | Purpose | Lifespan | Example |
|------|---------|----------|---------|
| Release | Decouple deploy from release | Days-weeks | New checkout flow |
| Experiment | A/B test variants | Weeks | Button color test |
| Ops | Runtime config, kill switch | Permanent | Maintenance mode |
| Permission | User-level access control | Permanent | Beta features |

### LaunchDarkly Integration
```typescript
import * as LaunchDarkly from 'launchdarkly-node-server-sdk';

const client = LaunchDarkly.init(process.env.LD_SDK_KEY!);
await client.waitForInitialization();

// Evaluate flag for user
const user = { key: 'user-123', email: 'alice@example.com', custom: { plan: 'pro' } };
const showNewCheckout = await client.variation('new-checkout-flow', user, false);

if (showNewCheckout) {
  renderNewCheckout();
} else {
  renderLegacyCheckout();
}
```

### Unleash (Open Source)
```typescript
import { initialize } from 'unleash-client';

const unleash = initialize({
  url: 'http://unleash:4242/api',
  appName: 'my-app',
  customHeaders: { Authorization: process.env.UNLEASH_API_KEY },
});

// Simple boolean flag
if (unleash.isEnabled('new-checkout')) {
  renderNewCheckout();
}

// Gradual rollout (built-in strategy)
// Configure in Unleash UI: gradualRollout with 25% → 50% → 100%
```

### Gradual Rollout Strategy
```
Phase 1: Internal (employees only)     — 0.1% of traffic
Phase 2: Beta users (opt-in)           — 1% of traffic
Phase 3: Canary (random 5%)            — 5% of traffic
Phase 4: Expand (25% → 50% → 75%)     — monitor metrics at each step
Phase 5: Full rollout (100%)           — flag becomes permanent
Phase 6: Cleanup                       — remove flag code, delete flag

Rollback trigger:
  - Error rate > 2x baseline
  - Latency p99 > 2x baseline
  - Customer complaints spike
  → Immediately set flag to OFF (kill switch)
```

### Kill Switch Pattern
```typescript
// Wrap risky features in kill switches
async function processPayment(order: Order) {
  if (await flags.isEnabled('kill-switch-payments')) {
    throw new ServiceUnavailableError('Payments temporarily disabled');
  }
  return await paymentGateway.charge(order);
}

// Kill switch should:
// 1. Default to OFF (feature enabled)
// 2. Be evaluable without network call (cached locally)
// 3. Have instant propagation (<1 second)
// 4. Be accessible from ops dashboard (no deploy needed)
```

### Flag Lifecycle Management
```markdown
## Flag Lifecycle

1. CREATE: developer creates flag with description, owner, expiry date
2. DEVELOP: code behind flag, tests for both states
3. TEST: QA tests both flag ON and OFF paths
4. ROLLOUT: gradual rollout with monitoring
5. FULL ON: 100% of users, flag is always true
6. CLEANUP: remove flag from code, delete from system
7. ARCHIVE: flag removed, documented in changelog

Stale flag detection:
  - Flag created > 30 days ago and still at 0% → alert owner
  - Flag at 100% for > 14 days → schedule cleanup
  - Flag not evaluated in > 7 days → candidate for removal
```

### Testing with Feature Flags
```typescript
describe('Checkout', () => {
  it('renders new checkout when flag is ON', async () => {
    mockFlags({ 'new-checkout': true });
    const { getByText } = render(<Checkout />);
    expect(getByText('Express Checkout')).toBeTruthy();
  });

  it('renders legacy checkout when flag is OFF', async () => {
    mockFlags({ 'new-checkout': false });
    const { getByText } = render(<Checkout />);
    expect(getByText('Standard Checkout')).toBeTruthy();
  });
});
```

## Przykłady

### Example: Feature flag decision tree
```
Is it a new feature?
  ├── Yes → Release flag (temporary, remove after full rollout)
  └── No
      Is it an experiment?
        ├── Yes → Experiment flag (temporary, remove after decision)
        └── No
            Is it operational control?
              ├── Yes → Ops flag (permanent, kill switch)
              └── No → Permission flag (permanent, user-level)
```

## Anty-wzorce

1. **Flag debt**: flags never cleaned up → codebase full of dead branches — set expiry dates, enforce cleanup
2. **Nested flags**: flag A depends on flag B depends on flag C → combinatorial explosion — keep flags independent
3. **No default value**: flag service down → app crashes — always provide sensible default (usually OFF)
4. **Testing only one path**: only testing flag=ON → flag=OFF path breaks — test both states
5. **Flags in data layer**: flag controlling DB schema → inconsistent data — keep flags in application layer
6. **No ownership**: nobody knows who owns the flag — assign owner at creation, alert on stale
7. **Too many flags**: 500+ active flags → impossible to reason about — limit active flags, enforce cleanup
8. **Long-lived release flags**: release flag active for months → it's not a release flag anymore — max 30 days
