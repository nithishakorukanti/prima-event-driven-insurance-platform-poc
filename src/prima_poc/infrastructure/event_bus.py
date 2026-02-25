from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Callable, DefaultDict, Dict, List, Set, Tuple

from ..domain.events import DomainEvent

EventHandler = Callable[[DomainEvent], None]


@dataclass(frozen=True)
class _Subscription:
    consumer_name: str
    handler: EventHandler


@dataclass(frozen=True)
class DeadLetterRecord:
    event_id: str
    event_type: str
    consumer_name: str
    reason: str


class InMemoryEventBus:
    def __init__(self) -> None:
        self._subscriptions: DefaultDict[str, List[_Subscription]] = defaultdict(list)
        self._processed: Set[Tuple[str, str]] = set()
        self._dead_letters: List[DeadLetterRecord] = []

    def subscribe(self, event_type: str, consumer_name: str, handler: EventHandler) -> None:
        self._subscriptions[event_type].append(_Subscription(consumer_name=consumer_name, handler=handler))

    def publish(self, event: DomainEvent) -> None:
        for sub in self._subscriptions[event.event_type]:
            dedupe_key = (sub.consumer_name, event.event_id)
            if dedupe_key in self._processed:
                continue

            try:
                sub.handler(event)
                self._processed.add(dedupe_key)
            except Exception as exc:  # pragma: no cover - branch kept for operational behavior
                self._dead_letters.append(
                    DeadLetterRecord(
                        event_id=event.event_id,
                        event_type=event.event_type,
                        consumer_name=sub.consumer_name,
                        reason=str(exc),
                    )
                )

    @property
    def dead_letters(self) -> List[DeadLetterRecord]:
        return list(self._dead_letters)

    @property
    def subscriptions(self) -> Dict[str, int]:
        return {event_type: len(subs) for event_type, subs in self._subscriptions.items()}

