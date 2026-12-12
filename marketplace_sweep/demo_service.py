from __future__ import annotations

from datetime import datetime, timezone
import os

from .cleanup_sweep import plan_cleanup
from .domain_models import BuyerUpdate, MarketplaceSnapshot, OrderRecord, SellerAsset
from .handoff_worker import ensure_queue, publish_handoffs
from .scheduler import schedule_cleanup_sweep


def sample_snapshot() -> MarketplaceSnapshot:
    now = datetime.now(timezone.utc)
    return MarketplaceSnapshot(
        seller_assets=[
            SellerAsset(asset_id="asset-1", seller_id="seller-1", status="stale", updated_at=now),
            SellerAsset(asset_id="asset-2", seller_id="seller-2", status="active", updated_at=now),
        ],
        buyer_updates=[
            BuyerUpdate(
                update_id="upd-1",
                order_id="order-1",
                buyer_id="buyer-1",
                note="Buyer confirmed the revised delivery window.",
                created_at=now,
            )
        ],
        orders=[
            OrderRecord(
                order_id="order-1",
                seller_id="seller-1",
                buyer_id="buyer-1",
                status="awaiting_handoff",
                asset_id="asset-1",
            )
        ],
    )


def run_cleanup_cycle() -> int:
    ensure_queue()
    plan = plan_cleanup(sample_snapshot())
    return publish_handoffs(plan)


def main() -> None:
    task_url = os.environ.get("MARKETPLACE_SWEEP_TASK_URL", "https://example.com/tasks/marketplace-sweep")
    job_id = schedule_cleanup_sweep(task_url=task_url)
    queued = run_cleanup_cycle()
    print(f"scheduled cleanup job: {job_id}")
    print(f"queued handoffs: {queued}")


if __name__ == "__main__":
    main()
