# Sprint 17 D03 — location and reconnect safeguards

## Implementation and acceptance

- Resume after foreground/screen changes rechecks native location services and permission. A denied permission or unavailable service prevents creation of a new watch; no automatic permission prompt.
- A watch generation owns its callbacks. Late fixes/errors from a previous watch cannot upload a location or change the new foreground watch's state.
- A late failed upload cannot overwrite the new generation's UI state.
- Regression: after a media channel switch, obsolete room reconnect/disconnect events cannot release the new receive grant or restore the old channel state.
- Existing database tests verify stale location and consent exclusion; existing PTT and location tests cover cleanup and reconnect.

Run from `mobile/` with dependencies installed: `npm test -- --runInBand LocationLifecycleController.test.ts MediaLifecycleController.test.ts`. Full mobile checks are required in CI. Local dependency runner unavailable; automated acceptance pending CI. No claim of real device/network/audio acceptance. Public beta remains NO-GO.
