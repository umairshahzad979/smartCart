# SmartCart

SmartCart is the backend for a quick-commerce platform. Customers order groceries and essentials, which are picked in neighbourhood dark stores and delivered in 15 minutes.

## What it will do

- **Catalog and inventory:** vendors sell products through stores, and stock is reserved at checkout so it is never oversold.
- **Orders:** checkout, picking, cancellation and live order status.
- **Payments:** card, wallet and cash on delivery, with refunds, vendor payouts and a double-entry ledger.
- **Delivery:** assigning riders to orders and tracking them live.
- **Promotions:** coupons, delivery fees and cashback.
- **Notifications and analytics:** order messages, receipts, order history and dashboards.

App screens, real payment gateways and the GenAI features are out of scope.

## Status

In development, one service at a time. The Identity Service has its foundation: settings and a health check.

## Setup

1. Clone the repository.
2. Install [uv](https://docs.astral.sh/uv/). It installs each service's packages, and Python if needed.

### Run the Identity Service

From `services/identity`:

```bash
uv run uvicorn --factory identity_service.main:create_app --reload
```

Then open <http://127.0.0.1:8000/health>. To change settings, copy `.env.example` to `.env` and add `--env-file .env` after `uv run`.

Run its tests with:

```bash
uv run pytest
```

## Documentation

- [Documentation index](docs/README.md): every document, what it covers and what is planned.
- [AGENTS.md](AGENTS.md): instructions for coding agents.
