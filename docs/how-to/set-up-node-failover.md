# How to prepare for node failover

Read [About availability and failover](../explanation/availability-and-failover.md) first; the current deployment does not survive loss of the host.

On a shared LAN, run this stack per host and put a floating IP in front of the two edge instances with Keepalived/VRRP (example in `ha/keepalived.conf.example`); the router must forward ports 80/443 to that floating IP. On separate networks use a health-checked external load balancer instead. DNS round robin alone does not supply reliable failover.

Before enabling node failover:

- Replace local Docker backend aliases on secondary nodes with reachable private backend addresses or replicated backend services. Docker bridge aliases are local to a host.
- Keep one certificate writer and distribute certificates atomically and securely to secondary nodes, or provide shared storage with correct permissions. HTTP-01 challenges must be reachable through every ingress node; share the challenge webroot or route challenges to the certificate writer. Ordinary Docker named volumes are local to a host.
- Replicate application state using each app's supported model; do not run multiple writers against copied SQLite files.
- Test loss of each ingress node and the certificate writer before declaring node HA operational.

References: [Keepalived failover](https://www.keepalived.org/documentation/user-guide/quick-start/).
