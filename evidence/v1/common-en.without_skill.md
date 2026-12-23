# Maintenance Notice: Staging PostgreSQL Cluster RAM Resize

**Window:** 2026-12-03 at 04:00 UTC  
**Target:** Staging PostgreSQL cluster (`db-stage-02`)  
**Expected Downtime:** 8 minutes  

### Summary
The staging PostgreSQL cluster (`db-stage-02`) moves from 16 GB to 32 GB of RAM on 2026-12-03 at 04:00 UTC. 

### Impact
- **Downtime and Connections:** The resize takes 8 minutes, creating a window of downtime during which staging connections drop.
- **CI Pipelines:** Queued CI jobs retry after 30 seconds.
- **Configuration:** Connection strings and credentials stay unchanged.
