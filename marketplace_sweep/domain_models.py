from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SellerAsset(BaseModel):
    asset_id: str
    seller_id: str
    status: Literal["active", "stale", "archived"]
    updated_at: datetime


class BuyerUpdate(BaseModel):
    update_id: str
    order_id: str
    buyer_id: str
    note: str
    created_at: datetime


class OrderRecord(BaseModel):
    order_id: str
    seller_id: str
    buyer_id: str
    status: Literal["open", "awaiting_handoff", "handoff_queued", "completed"]
    asset_id: str


class MarketplaceSnapshot(BaseModel):
    seller_assets: list[SellerAsset] = Field(default_factory=list)
    buyer_updates: list[BuyerUpdate] = Field(default_factory=list)
    orders: list[OrderRecord] = Field(default_factory=list)


class OrderHandoffMessage(BaseModel):
    order_id: str
    seller_id: str
    buyer_id: str
    asset_id: str
    archived_asset_ids: list[str]
    buyer_notes: list[str]
    next_status: Literal["handoff_queued"]


class CleanupPlan(BaseModel):
    archive_asset_ids: list[str]
    handoff_messages: list[OrderHandoffMessage]
