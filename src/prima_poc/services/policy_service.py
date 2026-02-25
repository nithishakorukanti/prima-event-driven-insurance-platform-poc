from __future__ import annotations

from dataclasses import dataclass
from typing import Dict
from uuid import uuid4

from ..domain.events import DomainEvent
from ..infrastructure.event_bus import InMemoryEventBus


@dataclass
class PolicyState:
    customer_id: str
    vehicle_type: str
    status: str = "PENDING_PRICING"
    premium: float = 0.0


class PolicyService:
    def __init__(self, bus: InMemoryEventBus) -> None:
        self._bus = bus
        self._policy_state: Dict[str, PolicyState] = {}
        self._bus.subscribe("PremiumCalculated", "policy-service", self._on_premium_calculated)

    def create_policy(self, customer_id: str, vehicle_type: str, base_risk_score: float) -> str:
        policy_id = str(uuid4())
        self._policy_state[policy_id] = PolicyState(
            customer_id=customer_id,
            vehicle_type=vehicle_type,
            status="PENDING_PRICING",
        )
        self._bus.publish(
            DomainEvent(
                event_type="PolicyCreated",
                correlation_id=policy_id,
                payload={
                    "policy_id": policy_id,
                    "customer_id": customer_id,
                    "vehicle_type": vehicle_type,
                    "base_risk_score": base_risk_score,
                },
            )
        )
        return policy_id

    def _on_premium_calculated(self, event: DomainEvent) -> None:
        policy_id = event.payload["policy_id"]
        state = self._policy_state[policy_id]
        premium = float(event.payload["premium"])
        state.premium = premium
        state.status = "ACTIVE"

        self._bus.publish(
            DomainEvent(
                event_type="PolicyActivated",
                correlation_id=policy_id,
                payload={
                    "policy_id": policy_id,
                    "customer_id": state.customer_id,
                    "premium": premium,
                    "status": state.status,
                },
            )
        )

