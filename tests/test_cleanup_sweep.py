from datetime import datetime, timezone

from marketplace_sweep.cleanup_sweep import plan_cleanup
from marketplace_sweep.domain_models import BuyerUpdate, MarketplaceSnapshot, OrderRecord, SellerAsset


def test_stale_asset_with_buyer_update_moves_order_to_handoff_queue() -> None:
    now = datetime(2024, 1, 1, tzinfo=timezone.utc)
    snapshot = MarketplaceSnapshot(
        seller_assets=[
            SellerAsset(asset_id="asset-1", seller_id="seller-1", status="stale", updated_at=now),
            SellerAsset(asset_id="asset-2", seller_id="seller-2", status="active", updated_at=now),
        ],
        buyer_updates=[
            BuyerUpdate(
                update_id="upd-1",
                order_id="order-1",
                buyer_id="buyer-1",
                note="Please send the final license transfer steps.",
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
            ),
            OrderRecord(
                order_id="order-2",
                seller_id="seller-2",
                buyer_id="buyer-2",
                status="open",
                asset_id="asset-2",
            ),
        ],
    )

    plan = plan_cleanup(snapshot)

    assert plan.archive_asset_ids == ["asset-1"]
    assert len(plan.handoff_messages) == 1
    handoff = plan.handoff_messages[0]
    assert handoff.order_id == "order-1"
    assert handoff.archived_asset_ids == ["asset-1"]
    assert handoff.buyer_notes == ["Please send the final license transfer steps."]
    assert handoff.next_status == "handoff_queued"
