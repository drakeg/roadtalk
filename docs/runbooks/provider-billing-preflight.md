# Provider, billing, store and cost preflight

S16-D09 / #484 — S16-R09/R10/R11 and S16-T09/T10/T11.

## Activation checklist (all outstanding)

| Gate | Evidence required before separate approval |
| --- | --- |
| Provider | Named owner, exact product/plan, terms and data handling review |
| Credentials | Environment-scoped managed secret references; no credentials in repository or logs |
| Sandbox | Separate accounts, endpoints, keys and callbacks; test purchases cannot become live entitlements |
| Billing | Named billing owner, fee schedule, currency, renewal, refunds and reconciliation |
| Store | Review distribution eligibility, store policies, disclosures and cancellation flow |
| Tax | Identify applicable tax and invoicing obligations before accepting money; no compliance claim |
| Budget | Explicit approved monthly cap, usage limits, alerts, and tested stop mechanism; alerts alone are not hard caps |
| Kill switch | Named operator, disable procedure, verified denial of new charges/entitlements and reconciliation of pending events |

## Safe default

Committed baseline is disabled with zero authorized spend. The historical $10 ceiling is not spending authorization. No live provider account, credentials, store submission, payment, tax determination, or recurring cost is authorized.

Before any activation, prepare a separately reviewed, time-bounded approval tied to the exact release, provider, environment and fee/cost limits. Sandbox evidence must remain labeled sandbox. A failed or ambiguous payment callback must not grant an entitlement. Disable new purchases/provider calls on kill-switch activation; reconcile existing transactions without silently deleting records or promising refunds.

The CI checker validates the disabled baseline and rejects unsafe mutations. It does not implement provider activation, enforce a runtime spending cap, verify actual invoices, or prove live kill-switch behavior. Those remain blockers for real-money or provider activation.
