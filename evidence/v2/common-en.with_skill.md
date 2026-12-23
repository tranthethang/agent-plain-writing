## Staging PostgreSQL RAM resize

The staging PostgreSQL cluster (`db-stage-02`) moves from 16 GB to 32 GB of RAM on 2026-12-03 at 04:00 UTC.

The resize causes 8 minutes of downtime. During that window, staging connections drop and queued CI jobs retry after 30 seconds. Connection strings and credentials stay unchanged.
