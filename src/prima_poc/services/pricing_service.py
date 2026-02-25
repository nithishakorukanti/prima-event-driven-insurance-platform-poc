from __future__ import annotations

from ..domain.events import DomainEvent
from ..infrastructure.event_bus import InMemoryEventBus


class PricingService:
    VEHICLE_MULTIPLIER = {
        "car": 1.0,
        "motorbike": 1.15,
        "van": 1.35,
    }

    def __init__(self, bus: InMemoryEventBus) -> None:
        self._bus = bus
        self._bus.subscribe("PolicyCreated", "pricing-service", self._on_policy_created)

    def _on_policy_created(self, event: DomainEvent) -> None:
        base_risk = float(event.payload["base_risk_score"])
        vehicle_type = event.payload["vehicle_type"]
        vehicle_multiplier = self.VEHICLE_MULTIPLIER.get(vehicle_type, 1.1)

        premium = round(300.0 + (base_risk * 150.0 * vehicle_multiplier), 2)

        self._bus.publish(
            DomainEvent(
                event_type="PremiumCalculated",
                correlation_id=event.correlation_id,
                payload={
                    "policy_id": event.payload["policy_id"],
                    "premium": premium,
                    "pricing_version": "v1",
                },
            )
        )

