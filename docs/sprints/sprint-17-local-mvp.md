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

## D01 evidence

PR #546 merged. [CI run 50442063765](https://github.com/drakeg/roadtalk/actions/runs/50442063765) passed, including the isolated Compose runtime smoke. Physical LAN and audio remain unverified.

## D02 implementation

The database integration test `test_local_mvp_two_client_private_channel_ptt_round_trip` creates separate sender and receiver accounts, joins both to a private channel and issues distinct receive grants. A nearby third account receives in a different channel. The clients take turns authorizing, publishing, and releasing microphone grants through the real service and PostgreSQL/PostGIS eligibility query. Only the intended listener is subscribed; the outsider cannot release either client's grant. Release revokes database authority and clears simulated subscriptions.

Run in a migrated **disposable** database: `ROADTALK_RUN_DATABASE_TESTS=1 pytest tests/test_ptt_proximity_database.py -k local_mvp_two_client` from `backend/`. Included in existing database-backed CI. Media transport uses the deterministic fake provider; this is control-plane evidence only, not a physical audio, UI, or network test. D02 automated acceptance passed in [CI 50489905712](https://github.com/drakeg/roadtalk/actions/runs/50489905712) on merged #550; real audio remains outstanding.

## D03 evidence

Merged #551; [CI 50490064744](https://github.com/drakeg/roadtalk/actions/runs/50490064744) passed. See [location and reconnect evidence](../evidence/sprint-17-d03-location-reconnect.md). Physical-device acceptance remains outstanding.

## D04 implementation

[Two-device demo quickstart](../runbooks/local-demo.md) and `make lan-smoke` verify the local gateway with the exported CA, including a non-default HTTPS port in CI. CI and physical walkthrough are pending; no live public-beta authorization.

Initial [CI run 50569018399](https://github.com/drakeg/roadtalk/actions/runs/50569018399) passed backend/mobile and runtime restart checks but failed the new IP-literal TLS handshake. The corrective change sets Caddy's default SNI to the configured LAN IP and captures gateway diagnostics on failure. Certificate verification is unchanged; corrected CI is pending.
