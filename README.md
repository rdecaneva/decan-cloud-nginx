# decan-cloud-nginx

Shared HTTPS ingress for Decan Cloud. HAProxy distributes connections across two nginx replicas; a separate Certbot container is the only certificate writer. nginx detects certificate/config changes, validates them, and reloads gracefully. Only this stack owns host ports 80 and 443.

## Quick start

```sh
cp .env.example .env            # set LETSENCRYPT_EMAIL
docker network create decan-cloud-services   # once
docker compose up -d --build
python3 scripts/check-routes.py --trusted
```

Full steps, including DNS prerequisites: [How to deploy the ingress](docs/how-to/deploy-the-ingress.md).

## Documentation

See [docs/README.md](docs/README.md), organised as how-to guides, reference, and explanation ([Diátaxis](https://diataxis.fr/)). Common entry points:

- [Routes, ports, and volumes](docs/reference/routes-and-ports.md)
- [How to add a service](docs/how-to/add-a-service.md)
- [How to validate the ingress](docs/how-to/validate-the-ingress.md)
- [About availability and failover](docs/explanation/availability-and-failover.md)
- [How to roll out GoDaddy Website Security](docs/how-to/roll-out-godaddy-website-security.md) (prepared rollout; it does not mean the WAF is active)

External references: [nginx proxy configuration](https://nginx.org/en/docs/http/ngx_http_proxy_module.html), [Certbot operation](https://eff-certbot.readthedocs.io/en/stable/using.html).
