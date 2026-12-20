# RoadTalk: two-device local demo

Use a trusted private LAN and synthetic accounts. No cloud account, paid service,
router forwarding, production data or public DNS is needed.

## Operator setup

1. Install Docker with Compose v2, Make and Python 3. Clone the repository and run
   the following from its root. Replace the example address with the Docker host's
   actual private IPv4 address.
   
   ```sh
   export ROADTALK_LAN_HOST=192.168.1.100
   make up-lan
   make local-smoke
   make lan-ca
   make lan-smoke
   ```
   
   Set ROADTALK_LAN_HTTPS_PORT in .env or export it before starting to change 8443.
   The smoke command resolves the Compose port, verifies certificate trust and
   checks both health endpoints and the home page. It does not test audio.
2. Connect both devices to the same trusted LAN. Allow inbound TCP 8443 (or the
   configured HTTPS port), TCP 7881 and UDP 7882 (or configured RTC host ports).
   Do not expose these development services to the internet.
3. Transfer only .local/roadtalk-local-ca.crt to each test device and trust it
   using the platform's certificate settings. On iOS, enable full trust for the
   installed root certificate. Never copy the CA private key or disable TLS checks.
4. Open the HTTPS URL printed by lan-smoke in both browsers. For native testing,
   install the Expo development build using the [mobile guide](../../mobile/README.md)
   and set EXPO_PUBLIC_API_BASE_URL to that HTTPS origin plus /api/v1 before building.
   Native certificate trust is platform-specific; a browser pass does not prove
   native trust. Do not bypass native certificate validation.

## Demo and acceptance record

Use two independent devices or browser profiles; do not share account credentials.
Create distinct synthetic identities, then exercise the following in order.
Record pass/fail/not run, device OS/browser version and the tested commit.
Do not record coordinates, invite secrets, audio, or credentials.

| Check | Expected result | Result |
|---|---|---|
| HTTPS page and account setup on A and B | Both load and establish separate sessions | Not run |
| Location opt-in on both, while nearby | Purpose before permission; only semantic nearby status | Not run |
| Private channel create on A and invite join on B | Both select the same channel | Not run |
| Enable live audio on both | Receive-ready without microphone capture | Not run |
| A holds PTT then releases | B hears A; capture stops on release | Not run |
| B holds PTT then releases | A hears B; capture stops on release | Not run |
| B switches to another channel | A's private-channel audio is not heard by B | Not run |
| Background and resume, then revoke location permission in settings | No stale location watch resumes; no automatic permission prompt | Not run |
| Interrupt network while transmitting and reconnect | Capture stops; fresh authorized action needed | Not run |

If the UI reports no nearby listeners, check foreground location and selected
channel on both devices before retrying. If HTTPS fails, verify the host IP,
gateway port, firewall and CA trust. If signaling works but audio fails, verify
RTC TCP/UDP reachability and the advertised LAN IP. Use make logs for local
diagnostics; redact secrets and location data before sharing.

Stop with `make down-lan` using the same host and port; data persists.
Remove the test CA trust from devices when no longer needed. Never use
`make reset` to troubleshoot a demo unless deliberately deleting local data.

Automated control-plane and gateway checks are separate from this physical
walkthrough. A completed walkthrough is not authorization for public beta.

The gateway explicitly selects the configured IP certificate for clients that omit TLS SNI on IP-literal URLs. Certificate chain and IP identity verification remain mandatory.
