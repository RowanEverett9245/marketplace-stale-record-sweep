from __future__ import annotations

from collections import defaultdict

from .domain_models import CleanupPlan, MarketplaceSnapshot, OrderHandoffMessage


def plan_cleanup(snapshot: MarketplaceSnapshot) -> CleanupPlan:
    stale_asset_ids = [asset.asset_id for asset in snapshot.seller_assets if asset.status == "stale"]

    updates_by_order: dict[str, list[str]] = defaultdict(list)
    for update in snapshot.buyer_updates:
        updates_by_order[update.order_id].append(update.note)

    handoff_messages: list[OrderHandoffMessage] = []
    for order in snapshot.orders:
        if order.status != "awaiting_handoff":
            continue
        if order.asset_id not in stale_asset_ids:
            continue
        notes = updates_by_order.get(order.order_id, [])
        if not notes:
            continue
        handoff_messages.append(
            OrderHandoffMessage(
                order_id=order.order_id,
                seller_id=order.seller_id,
                buyer_id=order.buyer_id,
                asset_id=order.asset_id,
                archived_asset_ids=[order.asset_id],
                buyer_notes=notes,
                next_status="handoff_queued",
            )
        )

    return CleanupPlan(
        archive_asset_ids=stale_asset_ids,
        handoff_messages=handoff_messages,
    )
