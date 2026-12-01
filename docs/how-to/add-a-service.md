# How to add a service

1. Add its hostname, unique service alias, certificate name, and body-size limit to `config/routes.json`.
2. Join the app to `decan-cloud-services` with that alias.
3. Add DNS.
4. Restart `certificates` to create its bootstrap/certificate files, **before** restarting the nginx replicas.
5. Verify using the checker (see [How to validate the ingress](validate-the-ingress.md)) and inspect the issuer and expiry of the public certificate.

Keep dev and prod aliases and data volumes separate.
