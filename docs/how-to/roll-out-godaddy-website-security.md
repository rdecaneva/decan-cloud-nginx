# How to roll out GoDaddy Website Security

Status: prepared locally on November 6, 2026. No Website Security subscription,
firewall activation, DNS cutover, or origin restriction has been verified or
performed as part of this preparation. Keep DNS hosting and registration with
GoDaddy; this deployment does not require changing nameservers.

## Account setup and coverage

In GoDaddy My Products, open Website Security and Backups. Confirm the purchased
plan, available site credits, and exact hostname coverage before activating it.
GoDaddy documents scanning coverage per exact domain/subdomain; do not assume a
root-domain subscription includes WAF protection for every subdomain. Obtain
explicit WAF/CDN coverage confirmation for all routes below.

| Hostname | Backend | Cutover checks |
| --- | --- | --- |
| mtg.decaneva.cloud | mtg-prod:3000 | Login, game updates, WebSockets, uploads |
| mtg-dev.decaneva.cloud | mtg-dev:3000 | Independent dev routing and WebSockets |
| orbit.decaneva.cloud | imperium:5173 | Orbit: decanID login, registration, callback, logout, game updates |
| imperium.decaneva.cloud (legacy) | imperium:5173 | Legacy browser sessions and OAuth callbacks |
| stats.decaneva.cloud | stats:8000 | Authentication and authorized data access |
| tailcoat.decaneva.cloud | tailcoat:80 | Existing OAuth issuer and client redirects |
| sso.decaneva.cloud | authentik-sso:9000 | OIDC discovery, token exchange, enrollment, email verification |

Record the WAF generation (GoDaddy supports differing product generations),
assigned edge DNS records, origin IP, required origin Host/SNI, trusted source
ranges, documented visitor-IP header behavior, upload limits, and WebSocket
support from the actual product dashboard or support. Do not substitute a generic
Cloudflare IP list just because GoDaddy's newer WAF uses Cloudflare.

## Before changing DNS

1. Save the current records and TTLs for each app hostname, including A, AAAA,
   and CNAME records. Keep Resend mail, SPF, DKIM, MX, and DMARC records intact.
2. Check MTG's **Admin → Dynamic DNS (GoDaddy)** configuration. The implementation
   in `../../mtg-tabletop/server/godaddy.js` checks every ten minutes and overwrites
   its configured A record with the server's public IP. If enabled for a hostname
   being protected, disable it before cutover. An enabled updater could otherwise
   undo WAF activation. Do not retarget it to another record without confirming
   how GoDaddy's WAF updates its origin when the home public IP changes.
3. Run `python3 scripts/check-routes.py --trusted` on the ingress host and record
   the baseline. Check the origin certificates are valid for each hostname.
4. Resolve the visitor-IP trust configuration described below before declaring
   the rollout complete. It depends on the actual WAF generation and headers.

## Activate one hostname at a time

Follow GoDaddy's WAF/CDN setup flow and configure the public ingress as the
origin on HTTPS port 443, preserving each route's Host header and TLS SNI.
Keep the current HAProxy/nginx topology and Let's Encrypt certificates.

Choose Full HTTPS to encrypt the origin hop. Ask GoDaddy to enable strict origin
certificate validation if it requires support for this product generation;
GoDaddy documents that Full HTTPS alone may accept self-signed certificates.
Do not use an HTTP-only origin mode: this ingress redirects HTTP to HTTPS.

Apply only the firewall DNS records supplied by GoDaddy for that hostname.
Check for stale AAAA records that would route IPv6 visitors directly to the
origin. Verify the edge certificate before considering the hostname cut over.
Start with a hostname whose app can tolerate testing, then repeat for each
remaining hostname. Keep a record of which hostnames are actually protected.

Ensure authenticated pages, APIs, OAuth/OIDC endpoints, and responses carrying
session cookies are not cached as public content. Confirm token requests,
non-browser API clients, and WebSocket upgrades pass without interactive browser
challenges. Use narrow rule adjustments for verified false positives.

The existing Certbot service uses HTTP-01. Ensure
`/.well-known/acme-challenge/` remains reachable without caching, authentication,
redirect loops, or WAF challenges through the new public route. Verify with a
fresh challenge file and a controlled renewal dry run before relying on renewals.

## Visitor IPs and origin protection

Current nginx uses `real_ip_header proxy_protocol`: HAProxy sends the TCP peer's
address. Once traffic is proxied by the WAF, that address is the WAF, not the
visitor. Current nginx overwrites forwarded headers, so simply activating the
WAF will lose visitor IPs in application headers and logs.

GoDaddy's standard nginx X-Forwarded-For example assumes a direct connection to
nginx. It cannot be copied unchanged into this TCP HAProxy/PROXY-protocol stack.
Before deployment, implement header trust gated on the WAF peer address supplied
by PROXY protocol, using the verified header semantics and source ranges for the
actual plan. Test that a direct request with forged forwarded headers cannot
choose its apparent visitor IP. Do not trust visitor-IP headers from all sources.

After public traffic and renewals work, restrict origin web access to the
verified WAF sources and explicitly required operational paths. Account for
Docker port publishing when enforcing host firewall rules. Test from an external
network that direct requests to the origin IP with an app Host/SNI cannot reach
the app. Allowlisting shared provider ranges alone does not prove a request came
through your own WAF configuration; use the plan's supported origin-authentication
mechanism where available. Keep a working management path.

## Validation and rollback

Run both paths from the ingress host:

```sh
python3 scripts/check-routes.py --trusted
python3 scripts/check-routes.py --public --trusted
```

For direct testing from another trusted machine, use `--address ORIGIN_IP`
instead of the default loopback address. That path should be denied externally
after origin lockdown unless it is an explicitly allowed management source.
The public mode uses DNS rather than curl's `--resolve`; the local mode alone
cannot demonstrate that traffic traverses the WAF.

In addition to status checks, verify:

- GoDaddy shows each hostname active and records test traffic in firewall logs.
- HTTP redirects to the same canonical HTTPS hostname and public TLS is trusted.
- Login, enrollment/email verification, callback, refresh, logout, and Stats
  authentication work without shared-cache leaks or browser challenges on APIs.
- WebSocket clients connect, exchange updates, and reconnect; representative
  uploads within the existing per-route limits work.
- Applications receive the real visitor IP; direct forged headers are ignored.
- ACME renewal succeeds, origin restrictions prevent bypass, and the documented
  process handles a change to the home public IP without overwriting WAF records.

To roll back a hostname, first restore its permitted direct-origin access,
then restore its saved DNS records through GoDaddy's product controls. Product-
managed records may require the dashboard or support to change. Keep the origin
certificates and volumes. Re-run trusted origin and public checks after DNS
propagation. Restore DDNS only for hostnames intentionally returned to direct
hosting. Rolling back removes WAF protection for that hostname.

## References

- [GoDaddy WAF/CDN setup](https://www.godaddy.com/help/set-up-my-web-application-firewall-waf-and-cdn-26813)
- [Exact domain/subdomain scanning coverage](https://www.godaddy.com/help/which-of-my-domains-will-be-scanned-26789)
- [GoDaddy SSL modes](https://www.godaddy.com/en-ca/help/ssl-modes-for-the-web-application-firewall-waf-41651)
- [GoDaddy forwarded client IP guidance](https://www.godaddy.com/help/enabling-the-xff-header-41626)
- [Preventing WAF bypass](https://www.godaddy.com/help/prevent-web-application-firewall-waf-bypass-32308)
- [Differences in the newer WAF/CDN](https://www.godaddy.com/help/is-my-wafcdn-missing-features-42122)
