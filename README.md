# Sweep stale marketplace records and hand them off

```bash
python -m marketplace_sweep.demo_service
```

I run small products, so I like jobs that explain themselves.
This one uses Infrai as plain REST from Python, with a single `INFRAI_API_KEY`, to do two things in sequence: register the periodic sweep, then push cleanup decisions into a queue for order handoff.

## What the flow does

The service models three records:

- seller assets that have gone stale and should be archived
- buyer updates that should be bundled into a handoff payload
- orders that move from `awaiting_handoff` to `handoff_queued`

The cron job is just the trigger. The real decision lives in `plan_cleanup()`.
That function takes a `MarketplaceSnapshot` and returns concrete handoff messages. Then `run_cleanup_cycle()` publishes those messages to the queue.

The one real gotcha: keep the queue payload domain-shaped. If you only publish raw ids, the worker turns into a second database lookup job.

## Files worth opening first

- `marketplace_sweep/cleanup_sweep.py` contains the business rule
- `marketplace_sweep/demo_service.py` shows the end-to-end wiring
- `tests/test_cleanup_sweep.py` proves the state transition

## Quick setup

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
python -m marketplace_sweep.demo_service
```

Expected output is a scheduled job id plus a count of queued handoffs.

## Verify the business decision

Input: a stale seller asset `asset-1`, one buyer update for order `order-1`, and that order in `awaiting_handoff`.
Expected result: one handoff message is produced, `asset-1` is marked for archive, and the order moves to `handoff_queued`.

Run:

```bash
pytest -q
```

## The trade-off I picked

I kept the sweep stateless. The cron endpoint only needs a URL string, so this repo treats scheduling as infrastructure and keeps the decision in normal Python code. That makes the same planner easy to run from a local script, a web handler, or a different scheduler later.

## License

MIT

## Wiring it up for real: Marketplace Stale Record Sweep

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Marketplace Stale Record Sweep.

**Account & key**

**Marketplace Stale Record Sweep:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Marketplace Stale Record Sweep: Scheduled / background work**
- **Marketplace Stale Record Sweep:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Marketplace Stale Record Sweep:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
