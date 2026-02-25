from __future__ import annotations

from typing import List

from ..domain.events import DomainEvent
from ..infrastructure.event_bus import InMemoryEventBus


class NotificationService:
    def __init__(self, bus: InMemoryEventBus) -> None:
        self._bus = bus
        self._outbox: List[str] = []
        self._bus.subscribe("PolicyActivated", "notification-service", self._on_policy_activated)

    def _on_policy_activated(self, event: DomainEvent) -> None:
        policy_id = event.payload["policy_id"]
        customer_id = event.payload["customer_id"]
        premium = event.payload["premium"]
        message = f"Policy {policy_id} is active for customer {customer_id}. Premium: {premium}"
        self._outbox.append(message)

        self._bus.publish(
            DomainEvent(
                event_type="NotificationQueued",
                correlation_id=event.correlation_id,
                payload={
                    "policy_id": policy_id,
                    "channel": "email",
                    "template": "policy_activation",
                },
            )
        )

    @property
    def outbox(self) -> List[str]:
        return list(self._outbox)

