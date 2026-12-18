"""Matter intake, signed-document delivery, and deadline follow-up."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from infrai_client import InfraiClient


@dataclass(frozen=True)
class MatterIntake:
    matter_id: str
    subscriber_ids: tuple[str, ...]
    signed_document_url: str
    deadline_task_url: str


def fan_out_matter(matter: MatterIntake, client: InfraiClient) -> int:
    """Publish one durable, uniquely keyed message for each subscriber."""
    sent = 0
    for subscriber_id in matter.subscriber_ids:
        client.publish({
            "event_id": f"{matter.matter_id}:{subscriber_id}",
            "matter_id": matter.matter_id,
            "subscriber_id": subscriber_id,
            "kind": "signed_document_delivery",
            "signed_document_url": matter.signed_document_url,
        })
        sent += 1
    client.schedule_follow_up("0 9 * * *", matter.deadline_task_url)
    return sent


def deliver_batch(client: InfraiClient, max_messages: int = 10) -> list[dict[str, Any]]:
    """Consume a batch, acknowledge each message, and return delivered payloads."""
    batch = client.consume(max_messages=max_messages, visibility_timeout=60)
    messages = batch.get("items") or []
    delivered: list[dict[str, Any]] = []
    for message in messages:
        delivered.append(message.get("payload") or {})
        client.ack(message["message_id"])
    return delivered


if __name__ == "__main__":
    import os

    client = InfraiClient()
    matter = MatterIntake(
        matter_id=os.environ["MATTER_ID"],
        subscriber_ids=tuple(os.environ["SUBSCRIBER_IDS"].split(",")),
        signed_document_url=os.environ["SIGNED_DOCUMENT_URL"],
        deadline_task_url=os.environ["DEADLINE_TASK_URL"],
    )
    print({"published": fan_out_matter(matter, client), "delivered": deliver_batch(client)})
