# How to deploy the ingress

1. Point each hostname at the public ingress IP and forward TCP 80/443 to this host. Remove stale AAAA records unless IPv6 also reaches ingress.
2. Copy `.env.example` to `.env` and set `LETSENCRYPT_EMAIL`.
3. Create `docker network create decan-cloud-services` once. Connect application services using the external network aliases listed in the [routes reference](../reference/routes-and-ports.md); see each application's compose file. `scripts/connect-services.sh` attaches the currently deployed containers without recreating them.
4. Run `docker compose up -d --build`.
5. Run `python3 scripts/check-routes.py --trusted`.

## If a certificate was not issued

Missing certificates use an untrusted bootstrap certificate; never treat that as successful issuance.

- Once DNS is ready, run `docker compose restart certificates` to trigger a prompt retry.
- Run `docker compose logs certificates` to see issuance failures.
- Back up the Let's Encrypt volume securely.

See [About TLS certificates](../explanation/tls-certificates.md) for why issuance behaves this way.
