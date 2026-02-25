from __future__ import annotations

import unittest

from src.prima_poc.domain.events import DomainEvent
from src.prima_poc.infrastructure.event_bus import InMemoryEventBus
from src.prima_poc.services.notification_service import NotificationService
from src.prima_poc.services.policy_service import PolicyService
from src.prima_poc.services.pricing_service import PricingService
from src.prima_poc.services.read_model import PolicyReadModelProjector


class PolicyFlowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bus = InMemoryEventBus()
        self.read_model = PolicyReadModelProjector(self.bus)
        self.pricing = PricingService(self.bus)
        self.notifications = NotificationService(self.bus)
        self.policy_service = PolicyService(self.bus)

    def test_end_to_end_policy_lifecycle(self) -> None:
        policy_id = self.policy_service.create_policy(
            customer_id="cust-1",
            vehicle_type="car",
            base_risk_score=1.2,
        )

        policy = self.read_model.get_policy(policy_id)
        self.assertIsNotNone(policy)
        self.assertEqual(policy.status, "ACTIVE")
        self.assertGreater(policy.premium, 0.0)
        self.assertEqual(policy.notification_channel, "email")
        self.assertEqual(len(self.notifications.outbox), 1)
        self.assertEqual(self.bus.dead_letters, [])

    def test_idempotent_consumer_skips_duplicate_event(self) -> None:
        processed = {"count": 0}

        def handler(_: DomainEvent) -> None:
            processed["count"] += 1

        event = DomainEvent(
            event_type="PolicyCreated",
            correlation_id="policy-xyz",
            payload={"policy_id": "policy-xyz", "customer_id": "c", "vehicle_type": "car", "base_risk_score": 1.0},
        )

        self.bus.subscribe("PolicyCreated", "custom-consumer", handler)
        self.bus.publish(event)
        self.bus.publish(event)

        self.assertEqual(processed["count"], 1)


if __name__ == "__main__":
    unittest.main()

