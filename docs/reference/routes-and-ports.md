# Routes, ports, and volumes

| URL | Backend alias | Internal port |
| --- | --- | --- |
| https://mtg.decaneva.cloud | mtg-prod | 3000 |
| https://mtg-dev.decaneva.cloud | mtg-dev | 3000 |
| https://orbit.decaneva.cloud | imperium | 5173 |
| https://imperium.decaneva.cloud (legacy) | imperium | 5173 |
| https://stats.decaneva.cloud | stats | 8000 |
| https://tailcoat.decaneva.cloud | tailcoat | 80 |
| https://sso.decaneva.cloud | authentik-sso | 9000 |

Routes are defined in `config/routes.json`: hostname, unique service alias,
certificate name, and body-size limit.

## Behavior

- Only this stack owns host ports 80 and 443.
- HTTP redirects to the canonical HTTPS hostname.
- Unknown TLS names are rejected.
- All routes support WebSockets.
- The original client IP is preserved with the PROXY protocol between HAProxy and nginx.
- Incoming forwarded headers are overwritten at nginx.
- The service network (`decan-cloud-services`) must contain trusted applications only; nginx traffic ports are never published directly.

## Certificates

- MTG production and dev share the original certificate; other services receive separate certificates.
- Missing certificates temporarily use a self-signed bootstrap certificate, which browsers do not trust.
- Issuance is retried hourly; renewal checks also run hourly.
- Challenges are HTTP-01, served from a shared webroot by both nginx replicas.
- nginx detects certificate/config changes every ten seconds, validates them, and reloads gracefully. Existing WebSocket connections continue during reloads.

## Persistent named volumes

| Volume | Contents |
| --- | --- |
| `letsencrypt` | accounts, renewal config, private keys |
| `bootstrap` | self-signed bootstrap certificates |
| `challenges` | HTTP-01 challenge webroot |

Do not delete volumes during upgrades, run multiple certificate writers against one volume, or commit keys/`.env`.

## Scripts

| Script | Purpose |
| --- | --- |
| `scripts/check-routes.py` | Checks HTTP redirects and HTTPS responses. Flags: `--trusted`, `--public`, `--address ORIGIN_IP`. Stats intentionally requires authentication; SSO can redirect to its login flow. |
| `scripts/connect-services.sh` | Attaches the currently deployed containers to `decan-cloud-services` without recreating them. |
| `scripts/cutover.sh` | Validates nginx, stops the previous MTG proxy, starts shared ingress, and verifies the MTG endpoint with retries. Restores the previous proxy on failure. |
| `scripts/update-tailcoat-clients.py` | Documents the one-time in-place Tailcoat migration; reads credentials from a read-only file and never prints them. |
| `scripts/runtime.py` | Runtime for the certificate writer and nginx replicas: loads `config/routes.json` and performs validated automatic reloads. |
| `ha/keepalived.conf.example` | Example Keepalived/VRRP floating-IP configuration. |
| `ha/check-decan-ingress.example` | Example health check (installed as `/usr/local/sbin/check-decan-ingress`) that verifies a real end-to-end ingress request, for Keepalived. |
