# RoadTalk Documentation

## Authoritative documents

- [Project Governance](PROJECT_GOVERNANCE.md)
- [Approved Sprint Plan](SPRINT_PLAN.md)
- [Original RoadTalk Development Plan](reference/RoadTalk_Development_Plan.docx)
- [Agile Workflow](AGILE_WORKFLOW.md)

## Current roadmap and commercial validation

- [Root sprint roadmap](../SPRINTS.md)
- [Prioritized backlog](../BACKLOG.md)
- [Release policy](../RELEASES.md)
- [Security policy](../SECURITY.md)
- [Commercialization hypotheses](COMMERCIALIZATION.md)

## Sprint 16 — Public-beta readiness (active)

- [Sprint 16 specification](sprints/sprint-16-public-beta.md)
- [Sprint 16 readiness](sprints/sprint-16-readiness.md)
- Implementation tracker #486; D01–D09 are complete and D10 #485 is active
- [Final readiness review](evidence/sprint-16-d10-final-review.md) — pending merge; live launch NO-GO
- Sprint 16 creates fail-closed preflight evidence only; it does not authorize public-beta traffic, DNS cutover, real-money/provider/store activation, destructive production changes, or recurring spend

## Sprint 15 — Production readiness (complete)

- [Sprint 15 production specification](sprints/sprint-15-production.md)
- [Sprint 15 readiness](sprints/sprint-15-readiness.md)
- [Sprint 15 final production-readiness evidence](evidence/sprint-15-d10-final-production-readiness.md)
- Deterministic production-readiness contracts are accepted; live production evidence remains separately gated

## Sprint 12 — Moderation (planning)

- [Sprint 12: Moderation](sprints/sprint-12-moderation.md)
- [Sprint 12 readiness](sprints/sprint-12-readiness.md)
- Planning issue #305; implementation tracker #306; delivery issues #296–#304
- Implementation remains blocked until the D01 planning PR is merged
- Incremental recurring implementation cost is locked at $0; no external moderation/AI/cloud activation

## Sprint 11 — Convoys (complete and accepted)

- [Sprint 11: Convoys](sprints/sprint-11-convoys.md)
- [Sprint 11 readiness](sprints/sprint-11-readiness.md)
- Implementation tracker #284; ordered deliverables #274–#282
- D02–D10 are merged and Sprint 11 is accepted by PR #295
- [Sprint 11 final evidence and review](evidence/sprint-11-d10-final-review.md)
- Convoy state may narrow or label existing authorization only; it never grants communication eligibility
- External providers, AWS/LiveKit Cloud activation, background location/audio, durable movement history and recurring spend remain unauthorized

## Sprint 10 — Campgrounds (complete and accepted)

- [Sprint 10: Campgrounds](sprints/sprint-10-campgrounds.md)
- [Sprint 10 readiness](sprints/sprint-10-readiness.md)
- [Sprint 10 final evidence and review](evidence/sprint-10-d10-final-review.md)
- Accepted by merged PR #267; deterministic local/CI catalog only
- External campground/place/reservation providers, live-data claims, booking,
  campsite-level presence, occupancy/member enumeration, and recurring spend remain
  unauthorized

## Sprint 9 — Notifications (complete and accepted)

- [Sprint 9: Notifications](sprints/sprint-9-notifications.md)
- [Sprint 9 readiness](sprints/sprint-9-readiness.md)
- [Sprint 9 final evidence and review](evidence/sprint-9-d10-final-review.md)
- Accepted by merged PR #244; in-app deterministic/disabled provider boundary only
- External notification providers, guaranteed/emergency delivery claims, background
  location/audio, and recurring spend remain unauthorized

## Sprint 8 — Map & Presence (complete and accepted)

- [Sprint 8: Map Experience](sprints/sprint-8-map-experience.md)
- [Sprint 8 readiness](sprints/sprint-8-readiness.md)
- [Sprint 8 traceability](sprints/sprint-8-traceability.md)
- [Sprint 8 review](sprints/sprint-8-review.md)
- Accepted by merged PR #219; provider behavior remains deterministic and local/CI

## Sprint 7 — Route Awareness (complete and accepted)

- [Sprint 7: Route Awareness](sprints/sprint-7-route-awareness.md)
- [Sprint 7 readiness](sprints/sprint-7-readiness.md)
- [Sprint 7 traceability](sprints/sprint-7-traceability.md)
- [Sprint 7 review](sprints/sprint-7-review.md)
- [Sprint 7 evidence index](evidence/sprint-7/README.md)
- [Route-context provider boundary](reference/route-context-provider.md) — S07-D03 internal provider contract
- Accepted by merged PR #185; Nearby remains the default and Same road remains an
  explicit restrictive mode
- No destination/navigation history, external routing provider activation, cloud
  resource, or recurring spend was authorized

## Sprint 6 — Channels (complete and accepted)

- [Sprint 6: Channels](sprints/sprint-6-channels.md) — APPROVED
- [Sprint 6 readiness](sprints/sprint-6-readiness.md) — READY
- [Sprint 6 traceability](sprints/sprint-6-traceability.md) — COMPLETE
- [Sprint 6 review](sprints/sprint-6-review.md) — APPROVED BY MERGED PR #149
- [Sprint 6 synthetic channel evidence](evidence/sprint-6/README.md)
- Product-owner approval recorded in [#129](https://github.com/drakeg/roadtalk/issues/129)
- Implementation tracker [#139](https://github.com/drakeg/roadtalk/issues/139)
- Deliverable issues [#130](https://github.com/drakeg/roadtalk/issues/130)–[#138](https://github.com/drakeg/roadtalk/issues/138)
- D08 hardening/evidence merged in PR #147; D09 review merge records final acceptance
- Current/incremental local/CI implementation cost: $0 AWS + $0 LiveKit
- Provider/cloud activation, paid plans, production/public beta, and recurring spend remain unauthorized

## Sprint 5 — Proximity Engine (complete)

- [Sprint 5: Proximity Engine](sprints/sprint-5-proximity.md) — APPROVED
- [Sprint 5 readiness](sprints/sprint-5-readiness.md) — READY
- [Sprint 5 traceability](sprints/sprint-5-traceability.md) — COMPLETE
- [Sprint 5 review](sprints/sprint-5-review.md) — APPROVED BY MERGED PR #127
- [Sprint 5 synthetic proximity evidence](evidence/sprint-5/README.md)
- Completed approval issue [#109](https://github.com/drakeg/roadtalk/issues/109)
- Implementation tracker [#119](https://github.com/drakeg/roadtalk/issues/119)
- Current/incremental local/CI implementation cost: $0 AWS + $0 LiveKit
- Provider/cloud activation, paid plans, and recurring spend remain unauthorized

## Sprint 4 — Push-to-Talk (complete)

- [Sprint 4: Push-to-Talk](sprints/sprint-4-push-to-talk.md) — APPROVED
- [Sprint 4 readiness](sprints/sprint-4-readiness.md) — READY
- [Sprint 4 traceability](sprints/sprint-4-traceability.md) — COMPLETE
- [Sprint 4 review](sprints/sprint-4-review.md) — APPROVED
- Completed planning/approval issue [#90](https://github.com/drakeg/roadtalk/issues/90)
- Implementation tracker [#100](https://github.com/drakeg/roadtalk/issues/100)
- [Sprint 4 synthetic PTT evidence](evidence/sprint-4/README.md)
- Current and incremental local/CI implementation cost: $0 AWS + $0 LiveKit
- Cloud activation, paid plans, and recurring spend above $10/month remain unauthorized

## Sprint 3 — Location (complete)

- [Sprint 3: Location](sprints/sprint-3-location.md) — APPROVED
- [Sprint 3 readiness](sprints/sprint-3-readiness.md) — READY
- [Sprint 3 traceability and evidence](sprints/sprint-3-traceability.md)
- [Sprint 3 review record](sprints/sprint-3-review.md)
- [Sprint 3 synthetic foreground-location evidence](evidence/sprint-3/README.md)
- Planning issue [#71](https://github.com/drakeg/roadtalk/issues/71)
- Completed implementation tracker [#81](https://github.com/drakeg/roadtalk/issues/81)

## Sprint 2 — Identity (complete)

- [Sprint 2: Identity](sprints/sprint-2-identity.md)
- [Sprint 2 readiness](sprints/sprint-2-readiness.md)
- [Sprint 2 traceability and evidence](sprints/sprint-2-traceability.md)
- [Sprint 2 review record](sprints/sprint-2-review.md)
- [Sprint 2 synthetic identity evidence](evidence/sprint-2/README.md)
- Planning issue [#49](https://github.com/drakeg/roadtalk/issues/49)
- Implementation tracker [#61](https://github.com/drakeg/roadtalk/issues/61)

## Sprint 1 — Complete (conditional acceptance)

- [Sprint 1: Project Foundation](sprints/sprint-1-project-foundation.md) — APPROVED
- [Sprint 1 readiness](sprints/sprint-1-readiness.md) — READY
- [Sprint 1 traceability and evidence](sprints/sprint-1-traceability.md)
- [Sprint 1 review record](sprints/sprint-1-review.md)
- [Sprint 1 acceptance exceptions](sprints/sprint-1-acceptance-exceptions.md)
- [Sprint 1 manual evidence records](evidence/sprint-1/README.md)

## Sprint 0 — Complete

- [Sprint 0 specification](sprints/sprint-0-planning-architecture.md)
- [Sprint 0 traceability](sprints/sprint-0-traceability.md)
- [Sprint 0 review record](sprints/sprint-0-review.md)

## Architecture

- [System architecture](architecture/system-architecture.md)
- [API architecture](architecture/api-architecture.md)
- [Logical data model](architecture/data-model.md)
- [AWS architecture](architecture/aws-architecture.md)
- [AWS cost model](architecture/aws-cost-model.md)
- [Terraform design](architecture/terraform-design.md)
- [Non-functional requirements](architecture/non-functional-requirements.md)
- [Accepted Architecture Decision Records](adr/README.md)

## Product, security, and privacy

- [MVP wireframes](design/mvp-wireframes.md)
- [Phone-screen wireframe sheet](design/wireframes/mvp-phone-screens.svg)
- [Threat model](security/threat-model.md)
- [Privacy model](privacy/privacy-model.md)

## Operations

- [Provider and billing preflight](runbooks/provider-billing-preflight.md)

- [Public-beta support preflight](runbooks/public-beta-support.md)
- [Retention and deletion preflight](privacy/retention-deletion.md)
- [Public-beta terms review draft](legal/public-beta-terms-draft.md)
- [Public-beta privacy notice review draft](legal/public-beta-privacy-notice-draft.md)

- [Runbook index](runbooks/README.md)
- [Clean setup](runbooks/clean-setup.md)
- [Authentication operations](runbooks/authentication-operations.md)
- [Identity and recovery operations](runbooks/identity-recovery-operations.md)
- [Foreground location operations](runbooks/location-operations.md)
- [Push-to-Talk operations and cost controls](runbooks/ptt-operations.md)
- [Proximity operations](runbooks/proximity-operations.md)
- [Channel operations](runbooks/channel-operations.md)
- [CI quality and security](runbooks/ci-quality-security.md)
- [Field-test deployment and rollback](runbooks/field-test-deployment.md)
- [Database backup and restore](runbooks/database-backup-restore.md)
- [Credential rotation](runbooks/credential-rotation.md)
- [Monitoring and cost controls](runbooks/monitoring-cost-controls.md)

## Templates

- [Sprint specification](templates/SPRINT_TEMPLATE.md)
- [Architecture decision record](templates/ADR_TEMPLATE.md)
