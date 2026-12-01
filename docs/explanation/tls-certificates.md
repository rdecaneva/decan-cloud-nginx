# About TLS certificates

Certbot runs in a separate container and is the only certificate writer. Both nginx replicas read the certificates and the shared HTTP-01 challenge webroot, so a single writer avoids conflicting renewals against one volume.

When a certificate does not exist yet, ingress serves a self-signed bootstrap certificate so nginx can start. Browsers do not trust it, so it is never evidence that issuance succeeded. Issuance is retried hourly and renewal is checked hourly.

MTG production and dev share the original certificate (copied from the earlier MTG stack); other services get separate certificates.

Concrete values (volumes, timings) are in the [routes reference](../reference/routes-and-ports.md).
