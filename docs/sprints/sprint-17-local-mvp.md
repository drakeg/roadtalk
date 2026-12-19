# Sprint 17 — Local MVP validation

Goal: demonstrate repeatable, zero-paid-service local deployment and a usable two-client workflow. Sprint 16 preflight is accepted via #518; live launch remains NO-GO.

| Deliverable | Acceptance |
|---|---|
| D01 Runtime smoke | Fresh Compose boot, PostGIS query, all migration heads, HTTP liveness/readiness; restart backend and repeat; CI evidence |
| D02 Channel and PTT | Two independent clients join a channel, acquire/release transmit authority and verify receive isolation; actual audio separately tested |
| D03 Location and reconnect | Permission denial, stale location, reconnect and channel switching remain fail-closed |
| D04 Demo onboarding | Repeatable operator quickstart, two-device LAN walkthrough and explicit outstanding physical-device checks |

D01 adds a read-only smoke command and an isolated CI runtime exercise. Existing local data must not be reset. No paid providers, production deployment, or public traffic. CI success does not establish physical-device or audio evidence.

Run locally: `make up && make local-smoke`. For an existing LAN stack use `make local-smoke` after `make up-lan`; the checks execute inside the shared backend/database containers and do not validate gateway certificate trust or device audio. The CI exercise restarts only its own ephemeral backend and repeats the smoke. Local runs do not restart or remove services.
