# About the MTG migration

The original `mtg-tabletop_letsencrypt` volume was copied to this stack before cutover. The original volume and the stopped `mtg-tabletop-web-1` container are retained for rollback. The MTG compose `web` service now requires the profile `legacy-proxy`; normal app deployment no longer starts it.

`scripts/cutover.sh` validates nginx, stops the previous proxy, starts shared ingress, and verifies the existing trusted MTG endpoint with retries while HAProxy health checks initialize. Failure restores the previous proxy. To undo it manually, see [How to roll back the MTG proxy cutover](../how-to/roll-back-the-mtg-cutover.md).

Sign-in is provided separately by `decanid-sso` at `https://sso.decaneva.cloud`.
