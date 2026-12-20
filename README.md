# RoadTalk

[![License](https://img.shields.io/github/license/drakeg/roadtalk)](https://github.com/drakeg/roadtalk/blob/main/LICENSE)


<!-- madmallard-badges:start -->
[![CI](https://github.com/drakeg/roadtalk/actions/workflows/ci.yml/badge.svg)](https://github.com/drakeg/roadtalk/actions/workflows/ci.yml) [![Tests](https://img.shields.io/github/actions/workflow/status/drakeg/roadtalk/ci.yml?branch=main&label=tests)](https://github.com/drakeg/roadtalk/actions/workflows/ci.yml) [![Security](https://img.shields.io/github/actions/workflow/status/drakeg/roadtalk/ci.yml?branch=main&label=security)](https://github.com/drakeg/roadtalk/actions/workflows/ci.yml) [![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](backend/pyproject.toml) [![FastAPI 0.168.x](https://img.shields.io/badge/FastAPI-0.168.x-009688?logo=fastapi&logoColor=white)](backend/pyproject.toml) [![React Native 0.86.3](https://img.shields.io/badge/React_Native-0.86.3-61DAFB?logo=react&logoColor=black)](mobile/package.json) [![Expo SDK 57](https://img.shields.io/badge/Expo_SDK-57-000020?logo=expo&logoColor=white)](mobile/package.json)

[![PostgreSQL 17](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)](compose.yaml) [![PostGIS 3.5](https://img.shields.io/badge/PostGIS-3.5-336791?logo=postgresql&logoColor=white)](compose.yaml) [![Redis 8](https://img.shields.io/badge/Redis-8-DC382D?logo=redis&logoColor=white)](compose.yaml) [![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](compose.yaml) [![Terraform 1.17.3](https://img.shields.io/badge/Terraform-1.17.3-844FBA?logo=terraform&logoColor=white)](.github/workflows/ci.yml)

[![Open issues](https://img.shields.io/github/issues/drakeg/roadtalk)](https://github.com/drakeg/roadtalk/issues) [![Pull requests](https://img.shields.io/github/issues-pr/drakeg/roadtalk)](https://github.com/drakeg/roadtalk/pulls)
<!-- madmallard-badges:end -->

RoadTalk is a location-aware, voice-first communication platform inspired by classic CB radio culture and designed for modern travelers.

## Project status

Sprints 0–15 are complete through deterministic production-readiness acceptance. Sprint 16 — **Public-beta readiness** — is complete through merged PR #518. Sprint 17 local MVP validation is active; use `make local-smoke` to verify a running local stack. Live public beta remains NO-GO. For secure voice testing, follow the [two-device demo quickstart](docs/runbooks/local-demo.md) and use `make lan-smoke` after exporting the local CA.

RoadTalk remains fail-closed for public-beta traffic, production DNS cutover, destructive failure injection, real-money/provider/store activation, and recurring spend unless separately authorized. The local Docker Compose path remains the primary test environment and includes a LAN HTTPS override.

The repository now follows the [Mad Mallard Repository Standards](https://github.com/drakeg/madmallard-repository-standards) where they do not override stricter RoadTalk-specific security, privacy, cost, or release gates. Root [SPRINTS.md](SPRINTS.md), [BACKLOG.md](BACKLOG.md), [RELEASES.md](RELEASES.md), and [SECURITY.md](SECURITY.md) summarize the current operating state.

## Repository layout

| Path | Purpose | Current boundary |
|---|---|---|
| `mobile/` | React Native, Expo development-build, and TypeScript mobile application | Accepted channel, route, map/presence, notification, and deterministic campground experiences; named physical-device/provider evidence remains pending |
| `backend/` | FastAPI modular-monolith API, migrations, and backend tests | Accepted identity through campground contracts and composition; external notification/campground providers remain disabled |
| `infrastructure/` | Terraform bootstrap, environment roots, and reusable modules | Disabled by default; no Sprint 7–10 AWS resource or recurring spend |
| `scripts/` | Cross-project developer and operational helper scripts | Privacy, hardening, scale, provider, and review gates through Sprint 10 |
| `docs/` | Architecture, sprint records, ADRs, security, privacy, design, evidence, and runbooks | Accepted sprint evidence through Sprint 10 and explicit named limitations |
| `.github/` | Pull-request, issue, CI, quality, and security workflows | Main CI plus route-awareness, map/presence, and notification boundary workflows |

## Start here

1. Read [DEVELOPMENT.md](DEVELOPMENT.md).
2. Read [repository guidance](AGENTS.md) and [contribution rules](CONTRIBUTING.md).
3. Confirm the issue belongs to the approved active-sprint tracker or separately documented planning decision.
4. Create a focused branch from `main`.
5. Implement only the linked requirement/deliverable.
6. Record tests, privacy impact, cost impact, and evidence in the pull request.

Current and incremental local/CI implementation cost remains $0 AWS and $0 LiveKit.
While RoadTalk earns $0, the operating target is $0 and the initial hard ceiling
is $10/month. LiveKit Build is free within hard limits. AWS is used only in separately
approved scheduled test windows, projected around $4–$6 in an active testing month,
and stopped or destroyed afterward. Always-on infrastructure, paid LiveKit, or any
projected recurring spend above $10/month requires a new written approval and
completed applicable Sprint 1 exceptions.

S04-D08 operations preserve lower controlled-test stops of 3,000 participant-minutes,
10 GB downstream transfer, 25 concurrent participants, and $10 incremental monthly
cost. Crossing any stop pauses testing; budgets, CI checks, and provider quotas never
authorize automatic upgrade or continued spend.

Sprint 4 is accepted by merged PR #108, Sprint 5 by PR #127, Sprint 6 by PR #149,
Sprint 7 by PR #185, Sprint 8 by PR #219, Sprint 9 by PR #244, and Sprint 10 by
PR #267. Field testing, cloud/provider activation, and spend remain blocked unless
separately approved.

## Commercialization

RoadTalk is treated as a potential revenue-generating product, but no demand or revenue is claimed yet. The first SMB hypotheses are campgrounds/RV parks, small guided-tour/outdoor operators, and small convoy/event teams that may benefit from location-aware push-to-talk coordination. The fastest validation path is a bounded paid pilot after Sprint 16 readiness, not a broad public launch. See [docs/COMMERCIALIZATION.md](docs/COMMERCIALIZATION.md).

## Source of truth

This repository is authoritative for:

- project and sprint plans
- requirements and acceptance tests
- sprint deliverables and reviews
- Agile/Kanban working agreements
- architecture decision records
- implementation and validation history

See [Project Governance](docs/PROJECT_GOVERNANCE.md), [Agile Workflow](docs/AGILE_WORKFLOW.md), and the [documentation index](docs/README.md).

## Scope rule

Keep changes scoped to the active sprint and linked work item. Changes to approved scope require a documented decision before implementation.
