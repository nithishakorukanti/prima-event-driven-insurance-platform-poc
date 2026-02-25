from __future__ import annotations

import json

from .infrastructure.event_bus import InMemoryEventBus
from .services.notification_service import NotificationService
from .services.policy_service import PolicyService
from .services.pricing_service import PricingService
from .services.read_model import PolicyReadModelProjector


def run_demo() -> None:
    bus = InMemoryEventBus()

    read_model = PolicyReadModelProjector(bus)
    _pricing = PricingService(bus)
    notifications = NotificationService(bus)
    policy_service = PolicyService(bus)

    first_policy_id = policy_service.create_policy(
        customer_id="customer-1001",
        vehicle_type="car",
        base_risk_score=1.4,
    )
    _second_policy_id = policy_service.create_policy(
        customer_id="customer-1002",
        vehicle_type="van",
        base_risk_score=2.1,
    )

    print("=== Policy Read Model ===")
    print(json.dumps(read_model.as_dict(), indent=2))
    print("\n=== Notification Outbox ===")
    for item in notifications.outbox:
        print(f"- {item}")
    print("\n=== Dead Letters ===")
    print(bus.dead_letters)

    first = read_model.get_policy(first_policy_id)
    if first:
        print("\n=== Sample Query ===")
        print(
            f"Policy {first.policy_id} status: {first.status}, "
            f"premium: {first.premium}, "
            f"notification channel: {first.notification_channel}"
        )


if __name__ == "__main__":
    run_demo()

