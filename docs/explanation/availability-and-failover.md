# About availability and failover

The two nginx replicas cover failure of either nginx container. HAProxy removes an unhealthy replica after two failed health checks and restores it after two successful checks. Existing connections to a failed container disconnect and clients must reconnect.

The edge HAProxy, Docker host, application databases, and application containers currently remain single points of failure. This deployment **does not survive loss of the current host**.

Proxy HA cannot make a single-host database available after host loss, which is why node failover also depends on each application's own state replication. To act on this, see [How to prepare for node failover](../how-to/set-up-node-failover.md).
