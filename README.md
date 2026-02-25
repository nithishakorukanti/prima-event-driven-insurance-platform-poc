# Prima Event-Driven Insurance Platform POC

Runnable proof-of-concept aligned to Prima's London Software Engineer role.

## What this POC includes

- Event-driven microservice-style modules with clear domain boundaries
- In-memory message bus with:
  - idempotent consumer handling
  - dead-letter capture on handler failure
- CQRS-style split:
  - command side in domain services
  - read model projection for fast queries
- DDD-inspired modules:
  - policy
  - pricing
  - notification

## Project structure

```text
prima-event-driven-insurance-platform-poc/
  src/prima_poc/
    app.py
    domain/
      events.py
    infrastructure/
      event_bus.py
    services/
      policy_service.py
      pricing_service.py
      notification_service.py
      read_model.py
  tests/
    test_policy_flow.py
```

## Run

From this folder:

```powershell
python -m src.prima_poc.app
```

## Test

```powershell
python -m unittest discover -s tests -v
```

## Notes on role alignment

- **Backend development**: modular services, maintainable code, deterministic flow
- **Event-driven architecture**: async-style event publication/consumption
- **Microservices and DDD**: bounded services and explicit domain events
- **TDD mindset**: end-to-end workflow tests
- **Messaging systems**: Kafka/RabbitMQ-like pattern modeled via event bus abstraction
