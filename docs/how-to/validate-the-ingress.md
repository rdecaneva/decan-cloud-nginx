# How to validate the ingress

Check all HTTP redirects and HTTPS responses:

```sh
python3 scripts/check-routes.py --trusted
```

Stats intentionally requires authentication; SSO can redirect to its login flow.

Validate the generated nginx configuration on each replica:

```sh
docker compose exec nginx-a nginx -t
docker compose exec nginx-b nginx -t
```

## Test replica failure

1. Stop `nginx-a`.
2. Run the checker while `nginx-b` serves traffic.
3. Start `nginx-a` again.
4. Repeat for `nginx-b`.

Do not stop both replicas at once.

## After the GoDaddy WAF is active

Check both the ingress and the public DNS path:

```sh
python3 scripts/check-routes.py --trusted
python3 scripts/check-routes.py --public --trusted
```

The public check requires the same canonical HTTP 308 redirects and expected HTTPS statuses as the origin. An edge redirect with a different status is reported for review. Successful HTTP checks alone do not verify WAF activation, SSO, WebSockets, or protection against direct-origin access. See [How to roll out GoDaddy Website Security](roll-out-godaddy-website-security.md).
