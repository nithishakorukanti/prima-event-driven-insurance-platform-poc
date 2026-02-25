from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from ..domain.events import DomainEvent
from ..infrastructure.event_bus import InMemoryEventBus


@dataclass
class PolicyReadModel:
    policy_id: str
    customer_id: str
    vehicle_type: str
    status: str = "PENDING_PRICING"
    premium: float = 0.0
    notification_channel: str = ""


class PolicyReadModelProjector:
    def __init__(self, bus: InMemoryEventBus) -> None:
        self._store: Dict[str, PolicyReadModel] = {}
        bus.subscribe("PolicyCreated", "read-model-projector", self._on_policy_created)
        bus.subscribe("PremiumCalculated", "read-model-projector", self._on_premium_calculated)
        bus.subscribe("PolicyActivated", "read-model-projector", self._on_policy_activated)
        bus.subscribe("NotificationQueued", "read-model-projector", self._on_notification_queued)

    def _on_policy_created(self, event: DomainEvent) -> None:
        policy_id = event.payload["policy_id"]
        self._store[policy_id] = PolicyReadModel(
            policy_id=policy_id,
            customer_id=event.payload["customer_id"],
            vehicle_type=event.payload["vehicle_type"],
            status="PENDING_PRICING",
        )

    def _on_premium_calculated(self, event: DomainEvent) -> None:
        policy = self._store[event.payload["policy_id"]]
        policy.premium = float(event.payload["premium"])
        policy.status = "PRICED"

    def _on_policy_activated(self, event: DomainEvent) -> None:
        policy = self._store[event.payload["policy_id"]]
        policy.status = event.payload["status"]

    def _on_notification_queued(self, event: DomainEvent) -> None:
        policy = self._store[event.payload["policy_id"]]
        policy.notification_channel = event.payload["channel"]

    def get_policy(self, policy_id: str) -> Optional[PolicyReadModel]:
        return self._store.get(policy_id)

    def as_dict(self) -> Dict[str, Dict[str, object]]:
        return {policy_id: vars(model).copy() for policy_id, model in self._store.items()}

