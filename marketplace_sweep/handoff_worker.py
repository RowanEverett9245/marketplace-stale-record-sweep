from __future__ import annotations

import os
from typing import Any

from . import infrai
from .domain_models import CleanupPlan

QUEUE_NAME = os.environ.get("MARKETPLACE_SWEEP_QUEUE", "marketplace-handoffs")


def ensure_queue() -> dict[str, Any]:
    return infrai.queue.create(name=QUEUE_NAME)


def publish_handoffs(plan: CleanupPlan) -> int:
    count = 0
    for message in plan.handoff_messages:
        infrai.queue.publish(queue=QUEUE_NAME, payload=message.model_dump(mode="json"))
        count += 1
    return count


def consume_once(max_messages: int = 10, visibility_timeout: int = 30) -> list[dict[str, Any]]:
    data = infrai.queue.consume(queue=QUEUE_NAME, max_messages=max_messages, visibility_timeout=visibility_timeout)
    return data.get("messages") or []


def ack_message(message_id: str) -> dict[str, Any]:
    return infrai.queue.ack(queue=QUEUE_NAME, message_id=message_id)
