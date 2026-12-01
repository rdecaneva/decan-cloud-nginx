# How to roll back the MTG proxy cutover

`scripts/cutover.sh` restores the previous proxy automatically if verification fails. To roll back manually:

```sh
docker compose stop edge
docker start mtg-tabletop-web-1
```

This restores MTG routing only.

Avoid running the MTG compose `legacy-proxy` profile while shared ingress owns ports 80/443.

Background on the migration: [About the MTG migration](../explanation/mtg-migration.md).
