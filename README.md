# System Design Part 1 - Load Balancers and Database Indexes (Concert Ticket App)

By Aventure Cloud

Round-robin, least-connections and IP-hash load balancing with health checks, plus index-vs-scan lookup (sorted composite key, B-tree idea) for NorthHarvest Tickets seats.

Fictional data only: NorthHarvest Tickets, seat B12, example domains/IPs.
Offline, standard-library-only Python. No API keys, no cloud resources,
nothing deployed. This is a teaching simulation, not production code.

Companion: System Design Part 2 covers related building blocks from a
general platform angle; this lab stays specific to the concert ticket app.

## Run

```bash
PYTHONPATH=src python3 -m load_balancer_index   # demo
python3 eval_gate.py              # eval gate (bypass + reject cases)
python3 -m pytest -q              # 12 tests
```

## Demo output (real run)

```text
round robin: ['web-1', 'web-2', 'web-3', 'web-1', 'web-2', 'web-3']
least connections: web-2
ip hash sticky: web-3 web-3
healthy after check: ['web-1', 'web-3']
round robin without web-2: ['web-1', 'web-3', 'web-1', 'web-3']
index lookup evt-9/S099: {'row': {'event': 'evt-9', 'seat': 'S099', 'status': 'available'}, 'comparisons': 10, 'method': 'index'}
scan lookup evt-9/S099 comparisons: 1000
seats for evt-1 via composite range: 100
```

## Eval gate output (real run)

```text
PASS unhealthy backend never receives traffic
PASS all-backends-down fails loudly, no silent routing
PASS composite-key index returns the exact seat row
EVAL GATE: PASS
```

## Key ideas

- Round robin spreads evenly; least-connections reacts to load; IP hash gives stickiness.
- Health checks remove dead backends; all-down must fail loudly.
- An index (sorted/B-tree) turns a full scan into about log2(n) probes.
- Composite key (event_id, seat) also serves per-event range reads.

## Honest limits

- Simulation only: in-memory state, no network, no database, no deployment.
- Numbers come from the deterministic demo/tests above, not benchmarks.
- 12 self-written regression tests covering the behaviours in
  `tests/test_core.py` and the reject cases in `eval_gate.py`.

## Layout

- `src/load_balancer_index/core.py` - implementation
- `src/load_balancer_index/__main__.py` - demo (`python -m load_balancer_index`)
- `tests/test_core.py` - pytest suite
- `eval_gate.py` - gate script, exits non-zero on any failed check
- `knowledge/notes.md` - study notes
