# Notes - System Design Part 1 - Load Balancers and Database Indexes (Concert Ticket App)

By Aventure Cloud

- Round robin spreads evenly; least-connections reacts to load; IP hash gives stickiness.
- Health checks remove dead backends; all-down must fail loudly.
- An index (sorted/B-tree) turns a full scan into about log2(n) probes.
- Composite key (event_id, seat) also serves per-event range reads.
